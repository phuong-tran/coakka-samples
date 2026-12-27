import coakka.http.BodyPolicy
import coakka.http.DrainException
import coakka.http.DrainState
import coakka.http.Handler
import coakka.http.Header
import coakka.http.Headers
import coakka.http.Responses
import coakka.http.ResultCode
import coakka.http.Service
import coakka.http.ServiceBuilder
import coakka.http.ServiceStartupException
import coakka.logger.jvm.CoakkaLoggerLevel
import coakka.logger.jvm.CoakkaLoggerStatus
import coakka.logger.jvm.JvmLogger
import coakka.logger.jvm.JvmLoggerSpec
import coakka.logger.jvm.LoggerStatusException
import coakka.v2.connector.ConnectorOrchestrator
import coakka.v2.connector.DeadletterException
import coakka.v2.connector.RuntimeAskTimeoutException
import coakka.v2.connector.RuntimeClient
import coakka.v2.connector.RuntimeStartSpec
import coakka.v2.connector.protocol.ConnectorDeadletterReason
import java.net.HttpURLConnection.HTTP_ENTITY_TOO_LARGE
import java.net.HttpURLConnection.HTTP_NOT_FOUND
import java.net.HttpURLConnection.HTTP_OK
import java.net.HttpURLConnection.HTTP_UNAVAILABLE
import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse
import java.time.Duration
import java.util.UUID
import java.util.concurrent.TimeoutException
import kotlinx.coroutines.runBlocking

private const val HOST = "127.0.0.1"
private const val TARGET = "inventory.lookup"
private const val MISSING = "inventory.missing"
private const val CATEGORY = "stock.lookup"
private const val ID_HEADER = "x-correlation-id"
private const val CAPACITY = 2
private const val BODY_LIMIT = 64
private const val UUID_VERSION = 4
private const val PRESSURE_REQUESTS = 4L
private const val HTTP_TIMEOUT_SECONDS = 4L

private data class Reply(val status: Int, val body: String)

private fun record(id: String, status: Int) = """{"requestId":"$id","status":$status}"""

private suspend fun ConnectorOrchestrator.lookup(target: String, sku: String): Reply =
    try {
        val body =
            kotlin.askText(
                source = "stock-api",
                target = target,
                payloadUtf8 = sku,
                timeoutMs = 1000,
            )
        Reply(if (body == "unknown") HTTP_NOT_FOUND else HTTP_OK, body)
    } catch (failure: DeadletterException) {
        val event = failure.deadletter
        if (
            event.reason != ConnectorDeadletterReason.ROUTE_MISS ||
                event.originalEnvelope?.target != target
        ) {
            throw failure
        }
        Reply(HTTP_UNAVAILABLE, "unavailable")
    } catch (_: RuntimeAskTimeoutException) {
        Reply(HTTP_UNAVAILABLE, "unavailable")
    }

private fun stock(runtime: ConnectorOrchestrator, logger: JvmLogger, target: String) =
    Handler { request ->
        val id = UUID.randomUUID().toString()
        val sku = request.bytes().decodeToString()
        // The HTTP handler is synchronous. The Runtime ask bounds its wait for the worker.
        val reply = runBlocking { runtime.lookup(target, sku) }
        try {
            val sequence = logger.info(CATEGORY, record(id, reply.status))
            checkNotNull(sequence) { "Unexpectedly filtered INFO record" }
        } catch (failure: LoggerStatusException) {
            // A full queue loses only this log record. Other errors stay visible.
            if (failure.status != CoakkaLoggerStatus.QUEUE_FULL) throw failure
        }
        Responses.text(
            reply.body,
            status = reply.status,
            headers = Headers.of(Header(name = ID_HEADER, value = id)),
        )
    }

private fun listener(
    runtime: ConnectorOrchestrator,
    logger: JvmLogger,
    failures: Boolean,
): Service {
    val policy =
        BodyPolicy(
            enabled = true,
            acceptAbsent = true,
            acceptOther = true,
            maxBodyBytes = BODY_LIMIT.toLong(),
        )
    val builder = ServiceBuilder().listen(HOST, 0)
    builder.route("POST", "/stock", policy, stock(runtime, logger, TARGET))
    if (failures) {
        // Only this test endpoint asks for a target absent from the route table.
        builder.route("POST", "/stock/missing", policy, stock(runtime, logger, MISSING))
    }
    return builder.start()
}

private class StockClient(private val port: Int) {
    private val client =
        HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .proxy(HttpClient.Builder.NO_PROXY)
            .connectTimeout(Duration.ofSeconds(HTTP_TIMEOUT_SECONDS))
            .build()
    private val seen = mutableSetOf<String>()

    private fun post(path: String, sku: String, expected: Reply): HttpResponse<String> {
        val request =
            HttpRequest.newBuilder(URI.create("http://$HOST:$port$path"))
                .timeout(Duration.ofSeconds(HTTP_TIMEOUT_SECONDS))
                .header("Content-Type", "text/plain")
                .POST(HttpRequest.BodyPublishers.ofString(sku))
                .build()
        val response = client.send(request, HttpResponse.BodyHandlers.ofString())
        check(response.version() == HttpClient.Version.HTTP_1_1)
        val actual = Reply(response.statusCode(), response.body())
        check(actual == expected) { "Expected $expected, got $actual" }
        return response
    }

    fun checkStock(sku: String, expected: Reply, path: String = "/stock"): String {
        val response = post(path, sku, expected)
        val id = response.headers().allValues(ID_HEADER).single()
        val uuid = UUID.fromString(id)
        check(uuid.version() == UUID_VERSION && uuid.toString() == id && seen.add(id))
        println("HTTP $sku ${response.statusCode()} ${response.body()} $id")
        return record(id, response.statusCode())
    }

    fun checkBodyLimit() {
        val oversized = "x".repeat(BODY_LIMIT + 1)
        val response =
            post("/stock", oversized, Reply(HTTP_ENTITY_TOO_LARGE, "request body too large\n"))
        check(response.headers().allValues(ID_HEADER).isEmpty())
        println("HTTP oversized ${response.statusCode()}")
    }
}

private fun JvmLogger.readRecord(): String {
    val event = checkNotNull(poll()) { "Missing accepted log record" }
    check(event.category == CATEGORY)
    println("LOG ${event.message}")
    return event.message
}

private fun checkPressure(client: StockClient, logger: JvmLogger): List<String> {
    val first = client.checkStock("tea", Reply(HTTP_OK, "7"))
    val second = client.checkStock("ink", Reply(HTTP_NOT_FOUND, "unknown"))
    client.checkStock("tea", Reply(HTTP_OK, "7"))
    check(logger.stats().droppedCount == 1L)
    // Free one slot after the third write was refused.
    check(logger.readRecord() == first)
    val fourth = client.checkStock("tea", Reply(HTTP_OK, "7"))
    return listOf(second, fourth)
}

private fun checkFailures(client: StockClient): List<String> {
    client.checkBodyLimit()
    val missing =
        client.checkStock("tea", Reply(HTTP_UNAVAILABLE, "unavailable"), path = "/stock/missing")
    val recovery = client.checkStock("tea", Reply(HTTP_OK, "7"))
    return listOf(missing, recovery)
}

private fun ConnectorOrchestrator.checkDelivery(failures: Boolean) {
    // A timeout would also return 503. Require a matched route miss and a fresh reply.
    val misses = if (failures) 1L else 0L
    check(stats().routeMissCount == misses)
    with(clientStats()) {
        check(matchedDeadletters == misses && pendingRequests == 0)
        check(matchedResponses == if (failures) 1L else PRESSURE_REQUESTS)
    }
}

private fun JvmLogger.report(failures: Boolean, expected: List<String>?) {
    val remaining = stats().queueDepth
    check(remaining in 0..CAPACITY)
    val actual = List(remaining) { readRecord() }
    with(stats()) {
        println("Logger emitted=$emittedCount delivered=$deliveredCount dropped=$droppedCount")
        if (expected != null) {
            check(actual == expected) { "Logged IDs and statuses differ from the HTTP replies" }
            check(queueCapacity == CAPACITY && queueHighWatermark == CAPACITY && queueDepth == 0)
            check(emittedCount == if (failures) 2L else PRESSURE_REQUESTS - 1)
            check(deliveredCount == emittedCount)
            check(droppedCount == if (failures) 0L else 1L)
        }
    }
}

private class StockApi(private val failures: Boolean) : AutoCloseable {
    private val logger =
        JvmLogger.start(
            spec =
                JvmLoggerSpec(
                    systemName = "stock-api",
                    queueCapacity = CAPACITY,
                    categoryCapacity = 64,
                    messageCapacity = 256,
                    minLevel = CoakkaLoggerLevel.INFO,
                )
        )
    private var runtime: ConnectorOrchestrator? = null
    private var service: Service? = null
    private var startup: ServiceStartupException? = null
    private var expectedLogs: List<String>? = null

    fun run() {
        val spec =
            RuntimeStartSpec(
                systemName = "shop",
                nodeId = "local-shop",
                routes = listOf(RuntimeClient.localRoute(TARGET)),
            )
        val worker = ConnectorOrchestrator.start(startSpec = spec)
        runtime = worker
        worker.registerTextHandler(TARGET) { if (it == "tea") "7" else "unknown" }
        val http =
            try {
                listener(worker, logger, failures)
            } catch (failure: ServiceStartupException) {
                startup = failure
                throw failure
            }
        service = http
        val client = StockClient(http.port)
        expectedLogs = if (failures) checkFailures(client) else checkPressure(client, logger)
        worker.checkDelivery(failures)
    }

    private fun stopHttp() {
        // Failed startup can retain handlers that still need Runtime and Logger.
        startup?.close()
        val http = service ?: return
        try {
            http.close()
        } catch (_: TimeoutException) {
            // Give an admitted handler one more bounded interval to finish.
            http.close()
        }
    }

    private fun Service.checkDrain() {
        val drain = checkNotNull(drainOutcome())
        check(drain.state == DrainState.COMPLETE && drain.status == ResultCode.OK) { drain }
        pollError()?.let { throw it }
    }

    override fun close() {
        val drainError =
            try {
                stopHttp()
                null
            } catch (failure: DrainException) {
                // HTTP released its resources despite this drain failure.
                failure
            }
        logger.use {
            val worker = runtime ?: return
            // The orchestrator exposes suspending shutdown. Keep any earlier failure primary.
            val shutdown = AutoCloseable { runBlocking { worker.kotlin.shutdown() } }
            shutdown.use {
                if (service != null) logger.report(failures, expectedLogs)
                if (drainError != null) throw drainError
                service?.checkDrain()
            }
        }
    }
}

fun main(args: Array<String>) {
    require(args.isEmpty() || args.contentEquals(arrayOf("--failures"))) {
        "Usage: StockKt [--failures]"
    }
    StockApi(failures = args.isNotEmpty()).use { it.run() }
}

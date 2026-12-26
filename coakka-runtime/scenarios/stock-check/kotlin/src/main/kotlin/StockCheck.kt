import coakka.v2.connector.ConnectorOrchestrator
import coakka.v2.connector.DeadletterException
import coakka.v2.connector.RuntimeAskTimeoutException
import coakka.v2.connector.RuntimeClient
import coakka.v2.connector.RuntimeEndpointFlags
import coakka.v2.connector.RuntimeEndpointSpec
import coakka.v2.connector.RuntimeNetworkConfig
import coakka.v2.connector.RuntimeRouteSpec
import coakka.v2.connector.RuntimeRouteStrategy
import coakka.v2.connector.RuntimeStartSpec
import coakka.v2.connector.protocol.ConnectorDeadletterReason
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking

private const val HOST = "127.0.0.1"
private const val TARGET = "inventory.stock"
private const val MISSING = "inventory.missing"
private const val USAGE =
    "Usage: StockCheckKt local|miss or StockCheckKt client|worker|slow-worker|unavailable|deadline PORT"

private fun stock(request: String): String = if (request == "sku:tea") "available:7" else "unknown-sku"

private fun configuration(
    mode: String,
    port: Int,
): RuntimeStartSpec =
    when (mode) {
        "local", "miss" ->
            RuntimeStartSpec(
                systemName = "stock-demo",
                nodeId = "stock-client",
                routes = listOf(RuntimeClient.localRoute(TARGET)),
            )
        "worker", "slow-worker" ->
            RuntimeStartSpec(
                systemName = "stock-demo",
                nodeId = "stock-worker",
                routes = listOf(RuntimeClient.localRoute(TARGET, port)),
                network =
                    RuntimeNetworkConfig.networkNode(
                        bindHost = HOST,
                        bindPort = port,
                        advertiseHost = HOST,
                        advertisePort = port,
                    ),
            )
        else -> {
            val worker =
                RuntimeEndpointSpec(
                    host = HOST,
                    port = port.toLong(),
                    weight = 1,
                    flags = RuntimeEndpointFlags.NONE,
                )
            val route =
                RuntimeRouteSpec(
                    target = TARGET,
                    endpoints = listOf(worker),
                    strategy = RuntimeRouteStrategy.SINGLE_OWNER,
                )
            RuntimeStartSpec(
                systemName = "stock-demo",
                nodeId = "stock-client",
                routes = listOf(route),
                network = RuntimeNetworkConfig.outboundOnly(),
            )
        }
    }

private fun worker(
    runtime: ConnectorOrchestrator,
    slow: Boolean,
) {
    if (slow) {
        // Only this demonstration suspends a handler beyond the caller's budget.
        runtime.registerHandler(TARGET) { request ->
            println("HANDLING")
            System.out.flush()
            delay(1200)
            RuntimeClient.replyTextTo(request, TARGET, stock(request.payloadUtf8()))
        }
    } else {
        runtime.registerTextHandler(TARGET, ::stock)
    }
    val network = runtime.networkConfig()
    println("READY ${network.bindHost}:${network.bindPort}")
    System.out.flush()
    do {
        val next = System.`in`.read()
    } while (next != -1 && next != '\n'.code)
}

private suspend fun ConnectorOrchestrator.ask(
    request: String,
    target: String = TARGET,
    timeoutMs: Long = 3000,
): String =
    kotlin.askText(
        source = "store",
        target = target,
        payloadUtf8 = request,
        timeoutMs = timeoutMs,
    )

private suspend fun verifyStock(runtime: ConnectorOrchestrator) {
    val tea = runtime.ask("sku:tea")
    val ink = runtime.ask("sku:ink")
    check(tea == "available:7" && ink == "unknown-sku") { "Unexpected stock replies" }
    println("sku:tea -> $tea")
    println("sku:ink -> $ink")
}

private suspend fun verifyFailure(
    runtime: ConnectorOrchestrator,
    mode: String,
) {
    val target = if (mode == "miss") MISSING else TARGET
    try {
        runtime.ask("sku:tea", target, timeoutMs = if (mode == "deadline") 350 else 3000)
        error("Expected failure for $mode")
    } catch (timeout: RuntimeAskTimeoutException) {
        if (mode == "miss") throw timeout
        println("RuntimeAskTimeoutException target=$target")
    } catch (failure: DeadletterException) {
        val deadletter = failure.deadletter
        val reason = deadletter.reason
        val expected =
            when (mode) {
                "miss" -> reason == ConnectorDeadletterReason.ROUTE_MISS
                "unavailable" ->
                    reason == ConnectorDeadletterReason.REMOTE_TRANSPORT_FAILED ||
                        reason == ConnectorDeadletterReason.ENDPOINT_UNAVAILABLE ||
                        reason == ConnectorDeadletterReason.REMOTE_REPLY_TIMEOUT
                "deadline" -> reason == ConnectorDeadletterReason.REMOTE_REPLY_TIMEOUT
                else -> false
            }
        if (!expected || deadletter.originalEnvelope?.target != target) throw failure
        println("Deadletter target=$target reason=${reason.value}")
    }
}

fun main(args: Array<String>) =
    runBlocking {
        val mode = args.firstOrNull() ?: error(USAGE)
        val local = mode == "local" || mode == "miss"
        val serving = mode == "worker" || mode == "slow-worker"
        val caller = mode == "client" || mode == "unavailable" || mode == "deadline"
        require(local || serving || caller) { USAGE }
        require(args.size == if (local) 1 else 2) { USAGE }
        val port = if (local) 0 else args[1].toIntOrNull()
        require(port != null && (local || port in 1..65535)) { "PORT must be between 1 and 65535" }

        val runtime = ConnectorOrchestrator.start(startSpec = configuration(mode, port))
        var primary: Throwable? = null
        try {
            if (local) runtime.registerTextHandler(TARGET, ::stock)
            when (mode) {
                "worker", "slow-worker" -> worker(runtime, slow = mode == "slow-worker")
                "local", "client" -> verifyStock(runtime)
                else -> verifyFailure(runtime, mode)
            }
        } catch (failure: Throwable) {
            primary = failure
            throw failure
        } finally {
            try {
                runtime.kotlin.shutdown()
            } catch (cleanup: Throwable) {
                if (primary == null) throw cleanup
                primary.addSuppressed(cleanup)
            }
        }
        val label = if (mode == "local" || mode == "client") "stock" else mode
        println(if (serving) "STOPPED" else "PASS $label")
    }

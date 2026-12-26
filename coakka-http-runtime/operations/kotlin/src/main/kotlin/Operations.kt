import coakka.http.BodyPolicy
import coakka.http.Handler
import coakka.http.InspectionOptions
import coakka.http.Limits
import coakka.http.Listener
import coakka.http.ListenerProtocol
import coakka.http.MonitorCategory
import coakka.http.MonitorCollection
import coakka.http.MonitorOptions
import coakka.http.OutboundEndpoint
import coakka.http.OutboundReason
import coakka.http.OutboundRequest
import coakka.http.OutboundStrategy
import coakka.http.OutboundTarget
import coakka.http.Responses
import coakka.http.RouteControlCode
import coakka.http.RouteRebind
import coakka.http.ServerSentEvent
import coakka.http.ServerSentEventsProducer
import coakka.http.Service
import coakka.http.ServiceBuilder
import coakka.http.ServiceWebSocketHandler
import coakka.http.StaticMount
import coakka.http.TlsReloadReason
import coakka.http.TlsReloadRequest
import coakka.http.TransportSecurity
import coakka.http.WebSocketEventKind
import java.nio.file.Path
import java.util.concurrent.atomic.AtomicReference

private const val HOST = "127.0.0.1"
private const val ORIGIN = "origin"
private const val REPLACEMENT = 100L

private fun serve(
    root: Path,
    port: Int,
): Service {
    val endpoint = OutboundEndpoint("loopback", HOST, port, "$HOST:$port")
    val target = OutboundTarget(ORIGIN, 1, OutboundStrategy.SINGLE_OWNER, listOf(endpoint))
    val inspection =
        InspectionOptions(
            bearerFile = root.resolve("inspect.token").toString(),
            runtimeInstanceId = 1,
            runtimeGeneration = 1,
            allowPlaintextLoopback = true,
        )
    val upload = BodyPolicy(enabled = true, acceptAbsent = true, acceptOther = true, maxBodyBytes = 4096)
    // Request.bytes() gives the application a copy. Downloads take one snapshot of the slot.
    val stored = AtomicReference<ByteArray?>()
    return ServiceBuilder()
        .listen(HOST, 0)
        .limits(Limits(maxConnections = 2, maxHandlerBindings = 8))
        .monitor(MonitorOptions(collection = MonitorCollection.AGGREGATES, categories = MonitorCategory.EXCHANGE.bit))
        .outboundTarget(target)
        .staticMount(StaticMount("/app", root.resolve("public").toString(), indexFile = "index.html"))
        .get("/version") { Responses.text("v1") }
        .get("/api/status") { Responses.text("online") }
        .route("PUT", "/upload", upload) { request ->
            stored.set(request.bytes())
            Responses.empty(204)
        }.get("/download") {
            stored.get()?.let { bytes -> Responses.bytes(bytes) } ?: Responses.empty(404)
        }.get("/events") {
            Responses.serverSentEvents(
                ServerSentEventsProducer { writer ->
                    writer.write(ServerSentEvent("ready".toByteArray()))
                },
            )
        }.webSocket("/socket") {
            Responses.webSocket(
                ServiceWebSocketHandler { session, event ->
                    if (event.kind == WebSocketEventKind.TEXT) session.sendText(event.bytes().decodeToString())
                },
            )
        }.start(inspection)
}

private fun secure(credentials: Path): Service {
    val listener =
        Listener(
            bindAddress = HOST,
            port = 0,
            protocol = ListenerProtocol.HTTP_1_1,
            security = TransportSecurity.MUTUAL_TLS,
            credentialGeneration = 1,
            credentialId = "server-a",
            certificateChainFile = credentials.resolve("server.pem").toString(),
            privateKeyFile = credentials.resolve("server.key").toString(),
            trustRootsFile = credentials.resolve("ca.pem").toString(),
        )
    return ServiceBuilder()
        .listener(listener)
        .get("/api/status") { Responses.text("online") }
        .start()
}

private fun Service.rotate(credentials: Path) {
    val outcome =
        reloadTlsCredentials(
            TlsReloadRequest(
                security = TransportSecurity.MUTUAL_TLS,
                expectedGeneration = 1,
                credentialGeneration = 2,
                credentialId = "server-b",
                certificateChainFile = credentials.resolve("server.pem").toString(),
                privateKeyFile = credentials.resolve("server.key").toString(),
                trustRootsFile = credentials.resolve("ca.pem").toString(),
            ),
        )
    check(outcome.reason == TlsReloadReason.APPLIED && outcome.changed && outcome.effective.generation == 2L) {
        "Credential reload failed: ${outcome.reason}"
    }
    println("ROTATED")
}

private fun Service.fetch() {
    val call = submitOutbound(OutboundRequest(ORIGIN, "GET", "/source", timeoutMillis = 3000))
    // One command at a time. Expiry of the local wait is not an outbound terminal.
    val terminal = checkNotNull(takeOutbound(5000)) { "Missing outbound terminal" }
    check(terminal.call == call) { "Mismatched outbound terminal" }
    when (terminal.reason) {
        OutboundReason.RESPONSE -> {
            check(terminal.responseStatus == 200 && terminal.responseBody().contentEquals("origin".toByteArray())) {
                "Unexpected upstream response"
            }
            println("FETCH origin")
        }
        OutboundReason.PROVIDER_FAILURE, OutboundReason.DEADLINE_EXCEEDED -> {
            println("Outbound ${terminal.reason} phase=${terminal.phase} provider=${terminal.providerCode}")
            println("FETCH failed")
        }
        else -> error("Unexpected outbound result: ${terminal.reason}")
    }
}

private fun Service.stats() {
    val health = health()
    val stats = monitorSnapshot()
    check(health.ready && stats.collecting) { "Service or monitor is not ready" }
    println("connections=${health.activeConnections} admitted=${stats.admittedRequests} completed=${stats.exchangeCompleted}")
    println("STATS ready")
}

private class VersionSwitch(
    private val service: Service,
) {
    // /version is the first registered route. Keep the original revision to demonstrate stale writes.
    private val initial = service.routes
    private val version = initial.routes.single { it.routeId == 1L }
    private var activation = 0L

    init {
        service.prepareHandler(REPLACEMENT, Handler { Responses.text("v2") })
    }

    fun apply() {
        val result =
            service.rebindHandler(
                RouteRebind(++activation, initial.routeGeneration, version.routeId, version.bindingRevision, REPLACEMENT),
            )
        when {
            result.code == RouteControlCode.APPLIED && result.changed -> println("SWITCHED")
            result.code == RouteControlCode.REVISION_MISMATCH && !result.changed -> println("STALE")
            else -> error("Unexpected rebind result: ${result.code}")
        }
    }
}

fun main(args: Array<String>) {
    val secureMode = args.size == 2 && args[0] == "secure"
    require(secureMode || (args.size == 3 && args[0] == "serve")) {
        "Usage: OperationsKt serve ROOT UPSTREAM_PORT | secure ROOT"
    }
    val root = Path.of(args[1]).toAbsolutePath().normalize()
    val service = if (secureMode) secure(root.resolve("a")) else serve(root, args[2].toInt())
    service.use {
        val version = if (secureMode) null else VersionSwitch(service)
        if (!secureMode) check(service.effectiveLimits().maxConnections == 2)
        val scheme = if (secureMode) "https" else "http"
        println("READY $scheme://$HOST:${service.port}")
        System.out.flush()
        while (true) {
            val command = readlnOrNull() ?: break
            when {
                command == "stop" -> break
                secureMode && command == "rotate" -> service.rotate(root.resolve("b"))
                !secureMode && command == "fetch" -> service.fetch()
                !secureMode && command == "stats" -> service.stats()
                version != null && command == "switch" -> version.apply()
                else -> error("Unknown command for this mode")
            }
            System.out.flush()
        }
    }
    println("STOPPED")
}

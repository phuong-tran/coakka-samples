import coakka.v2.connector.ConnectorOrchestrator
import coakka.v2.connector.RuntimeClient
import coakka.v2.connector.RuntimeEndpointFlags
import coakka.v2.connector.RuntimeEndpointSpec
import coakka.v2.connector.RuntimeNetworkConfig
import coakka.v2.connector.RuntimeRouteSpec
import coakka.v2.connector.RuntimeRouteStrategy
import coakka.v2.connector.RuntimeStartSpec
import kotlinx.coroutines.runBlocking
import java.nio.file.Path
import java.util.HexFormat

private const val TARGET = "warehouse.bin"
private const val NOTICE = "stock.changed:tea:7"
private const val LOCAL = "127.0.0.1"
private const val USAGE =
    "Usage: WarehouseKt worker HOST PORT A|B, client|publish HOST PORT, " +
        "replicas|reload PORT_A PORT_B, file ROOT SHA256HEX, pressure ROOT, or stream"

private fun port(input: String): Int {
    val number = input.toIntOrNull()
    require(number != null && number in 1..65535) { "PORT must be between 1 and 65535" }
    return number
}

private fun endpoint(
    host: String,
    number: String,
) = RuntimeEndpointSpec(host, port(number).toLong(), 1, RuntimeEndpointFlags.NONE)

private fun route(vararg endpoints: RuntimeEndpointSpec) =
    RuntimeRouteSpec(
        target = TARGET,
        endpoints = endpoints.toList(),
        strategy = if (endpoints.size == 1) RuntimeRouteStrategy.SINGLE_OWNER else RuntimeRouteStrategy.WEIGHTED_ROUND_ROBIN,
    )

private fun start(
    node: String,
    route: RuntimeRouteSpec,
    network: RuntimeNetworkConfig,
): ConnectorOrchestrator =
    ConnectorOrchestrator.start(
        startSpec =
            RuntimeStartSpec(
                systemName = "warehouse-demo",
                nodeId = node,
                routes = listOf(route),
                network = network,
            ),
    )

private fun handle(
    request: String,
    label: String,
): String =
    when (request) {
        "locate" -> label
        NOTICE -> {
            // Record the event in the worker log before acknowledging it.
            println("RECEIVED $request")
            System.out.flush()
            "recorded"
        }
        else -> "unknown"
    }

private suspend fun worker(
    host: String,
    port: Int,
    label: String,
) {
    require(label == "A" || label == "B") { USAGE }
    val network = RuntimeNetworkConfig.networkNode(bindHost = host, bindPort = port, advertiseHost = host, advertisePort = port)
    val runtime = start("bin-$label", RuntimeClient.localRoute(TARGET, port), network)
    try {
        runtime.registerTextHandler(TARGET) { handle(it, label) }
        val active = runtime.networkConfig()
        println("READY ${active.bindHost}:${active.bindPort}")
        System.out.flush()
        do {
            val next = System.`in`.read()
        } while (next != -1 && next != '\n'.code)
    } finally {
        runtime.kotlin.shutdown()
    }
}

private suspend fun ConnectorOrchestrator.ask(message: String): String =
    kotlin.askText(
        source = "store",
        target = TARGET,
        payloadUtf8 = message,
        timeoutMs = 3000,
    )

private suspend fun ConnectorOrchestrator.locate(): String {
    val label = ask("locate")
    check(label == "A" || label == "B") { "Unexpected bin: $label" }
    return label
}

private suspend fun ConnectorOrchestrator.replicas() {
    val labels = List(4) { locate() }
    labels.forEach { println("BIN $it") }
    check(labels.count { it == "A" } == 2) { "Expected two replies from each bin" }
}

private suspend fun ConnectorOrchestrator.reload(
    first: RuntimeRouteSpec,
    second: RuntimeRouteSpec,
) {
    check(locate() == "A") { "Expected bin A" }
    applySnapshot(2, listOf(second), "store")
    check(locate() == "B") { "Expected bin B" }
    val before = stats()
    try {
        applySnapshot(1, listOf(first), "store")
    } catch (refused: IllegalStateException) {
        // JVM 3.4.1 provides no structured cause here. Verify Core's rejection and active route.
        val after = stats()
        if (before.appliedGeneration != 2L || after.appliedGeneration != 2L ||
            after.controlRejectedCount != before.controlRejectedCount + 1 || locate() != "B"
        ) {
            throw refused
        }
        println("generation=${after.appliedGeneration} rejected=${after.controlRejectedCount}")
        return
    }
    error("Stale snapshot was accepted")
}

private suspend fun caller(
    mode: String,
    first: String,
    second: String,
): String {
    val pair = mode == "replicas" || mode == "reload"
    val a = if (pair) endpoint(LOCAL, first) else endpoint(first, second)
    val initial = if (mode == "replicas") route(a, endpoint(LOCAL, second)) else route(a)
    val runtime = start("store-client", initial, RuntimeNetworkConfig.outboundOnly())
    try {
        when (mode) {
            "client" -> return "BIN ${runtime.locate()}"
            "publish" -> check(runtime.ask(NOTICE) == "recorded") { "No acknowledgment" }
            "replicas" -> runtime.replicas()
            "reload" -> runtime.reload(initial, route(endpoint(LOCAL, second)))
            else -> error(USAGE)
        }
    } finally {
        runtime.kotlin.shutdown()
    }
    return "PASS $mode"
}

fun main(args: Array<String>) {
    val mode = args.firstOrNull() ?: error(USAGE)
    val expected =
        when (mode) {
            "worker" -> 4
            "client", "publish", "replicas", "reload", "file" -> 3
            "pressure" -> 2
            "stream" -> 1
            else -> error(USAGE)
        }
    require(args.size == expected) { USAGE }
    when (mode) {
        "worker" -> {
            runBlocking { worker(args[1], port(args[2]), args[3]) }
            println("STOPPED")
        }
        "client", "publish", "replicas", "reload" -> println(runBlocking { caller(mode, args[1], args[2]) })
        "file" -> {
            transferFile(Path.of(args[1]).toAbsolutePath(), HexFormat.of().parseHex(args[2]))
            println("PASS file")
        }
        "pressure" -> {
            exercisePressure(Path.of(args[1]).toAbsolutePath())
            println("PASS pressure")
        }
        "stream" -> {
            streamFrames()
            println("PASS stream")
        }
    }
}

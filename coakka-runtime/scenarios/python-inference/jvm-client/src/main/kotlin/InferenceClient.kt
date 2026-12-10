import coakka.v2.connector.ConnectorOrchestrator
import coakka.v2.connector.DeadletterException
import coakka.v2.connector.RuntimeEndpointFlags
import coakka.v2.connector.RuntimeEndpointSpec
import coakka.v2.connector.RuntimeNetworkConfig
import coakka.v2.connector.RuntimeRouteSpec
import coakka.v2.connector.RuntimeRouteStrategy
import coakka.v2.connector.RuntimeStartSpec
import kotlinx.coroutines.runBlocking
import kotlin.system.exitProcess

private const val TARGET = "ai.classify"

private suspend fun classify(port: Long, timeoutMs: Long, text: String): String {
    val runtime = ConnectorOrchestrator.start(
        startSpec = RuntimeStartSpec(
            systemName = "inference-demo",
            nodeId = "jvm-client",
            routes = listOf(
                RuntimeRouteSpec(
                    target = TARGET,
                    endpoints = listOf(
                        RuntimeEndpointSpec(
                            host = "127.0.0.1",
                            port = port,
                            weight = 1,
                            flags = RuntimeEndpointFlags.NONE,
                        ),
                    ),
                    strategy = RuntimeRouteStrategy.SINGLE_OWNER,
                ),
            ),
            network = RuntimeNetworkConfig.outboundOnly(),
        ),
    )
    try {
        return runtime.kotlin.askText(
            source = "jvm-client",
            target = TARGET,
            payloadUtf8 = text,
            timeoutMs = timeoutMs,
        )
    } finally {
        runtime.kotlin.shutdown()
    }
}

fun main(args: Array<String>) {
    val port = if (args.isNotEmpty()) args[0].toLongOrNull() else 19_328L
    val timeoutMs = if (args.size >= 2) args[1].toLongOrNull() else 2_000L
    if (args.size > 3 || port == null || port !in 1L..65_535L ||
        timeoutMs == null || timeoutMs !in 1L..60_000L
    ) {
        System.err.println("Usage: InferenceClientKt [port] [timeout-ms] [text]")
        exitProcess(2)
    }
    val text = args.getOrElse(2) { "Where is my invoice?" }
    try {
        val reply = runBlocking {
            classify(port = port, timeoutMs = timeoutMs, text = text)
        }
        println("Python classified: $reply")
    } catch (failure: DeadletterException) {
        System.err.println("request $TARGET failed: deadletter ${failure.deadletter.reason}")
        exitProcess(1)
    } catch (failure: Exception) {
        System.err.println("request $TARGET failed: ${failure.message}")
        exitProcess(1)
    }
}

import coakka.v2.connector.LaneOwnerConfig
import coakka.v2.connector.StreamConsumerDecision
import coakka.v2.connector.StreamDirection
import coakka.v2.connector.StreamDirection.PUBLISH
import coakka.v2.connector.StreamDirection.SUBSCRIBE
import coakka.v2.connector.StreamLane
import coakka.v2.connector.StreamLaneConfig
import coakka.v2.connector.StreamPublishSpec
import coakka.v2.connector.StreamResult
import coakka.v2.connector.StreamSessionSnapshot
import coakka.v2.connector.StreamSource
import coakka.v2.connector.StreamSourceResult
import coakka.v2.connector.StreamState
import java.nio.ByteBuffer
import java.util.UUID
import java.util.concurrent.ArrayBlockingQueue

private val frames = listOf("frame-1", "frame-2", "frame-3")

private class Source : StreamSource {
    private var index = 0

    override fun next(destination: ByteBuffer): StreamSourceResult {
        if (index == frames.size) return StreamSourceResult.End
        val frame = frames[index++].toByteArray()
        destination.put(frame)
        return StreamSourceResult.Frame(size = frame.size)
    }
}

private fun publication() =
    StreamPublishSpec(
        sessionId = UUID.randomUUID().toString(),
        authorizationToken = UUID.randomUUID().toString(),
        formatId = 1,
        maxFrameBytes = 64,
        source = Source(),
    )

private fun StreamLane.terminal(
    id: String,
    direction: StreamDirection,
): StreamSessionSnapshot {
    var sequence = 0L
    val started = System.nanoTime()
    // A progress update advances the cursor without resetting the wait budget.
    while (true) {
        val elapsedMs = (System.nanoTime() - started) / 1_000_000
        if (elapsedMs >= 3000) break
        val status = waitSession(id, direction, sequence, 3000 - elapsedMs.toInt())
        if (status.terminal) return status
        sequence = status.updateSequence
    }
    error("No stream terminal for $direction")
}

internal fun streamFrames() {
    // This loopback example uses both directions of one lane, with a record for each direction.
    val owner = LaneOwnerConfig("warehouse-publisher", "127.0.0.1")
    val delivered = ArrayBlockingQueue<String>(frames.size)
    StreamLane.openOwned(StreamLaneConfig(), owner).use { lane ->
        val grant = lane.preparePublishGrant(publication())
        val subscription =
            grant.toSubscribeSpec(256, 3000) { bytes, _ ->
                // Frame memory is only borrowed for this callback. Retain decoded text.
                delivered.add(Charsets.UTF_8.decode(bytes).toString())
                StreamConsumerDecision.CONTINUE
            }
        lane.subscribe(subscription)
        val sent = lane.terminal(grant.sessionId, PUBLISH)
        val received = lane.terminal(grant.sessionId, SUBSCRIBE)
        check(sent.completed && received.completed && delivered.toList() == frames) { "Stream mismatch: ${sent.result}/${received.result}" }

        val pending = publication()
        lane.preparePublish(pending)
        check(lane.session(pending.sessionId, PUBLISH).state == StreamState.PREPARED) { "Publisher was not prepared" }
        lane.cancel(pending.sessionId, PUBLISH)
        val canceled = lane.terminal(pending.sessionId, PUBLISH)
        check(canceled.result == StreamResult.CANCELED_BY_HOST) { "Cancel result: ${canceled.result}" }
        println("frames=$delivered canceled=${canceled.result}")
    }
}

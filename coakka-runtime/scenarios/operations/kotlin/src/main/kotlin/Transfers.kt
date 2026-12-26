import coakka.v2.connector.CoakkaStatus
import coakka.v2.connector.FileLane
import coakka.v2.connector.FileLaneConfig
import coakka.v2.connector.FileLaneException
import coakka.v2.connector.FileLaneFlags
import coakka.v2.connector.FileReceiveSpec
import coakka.v2.connector.FileTransferDirection
import coakka.v2.connector.FileTransferDirection.RECEIVE
import coakka.v2.connector.FileTransferDirection.SEND
import coakka.v2.connector.FileTransferResult
import coakka.v2.connector.FileTransferSnapshot
import coakka.v2.connector.LaneOwnerConfig
import java.nio.file.Files
import java.nio.file.Path
import java.util.UUID

private const val HOST = "127.0.0.1"

private fun receive(
    destination: Path,
    size: Long,
    digest: ByteArray,
) = FileReceiveSpec(
    transferId = UUID.randomUUID().toString(),
    authorizationToken = UUID.randomUUID().toString(),
    destinationPath = destination,
    expectedSize = size,
    expectedSha256 = digest,
)

private fun FileLane.terminal(
    id: String,
    direction: FileTransferDirection,
): FileTransferSnapshot {
    var sequence = 0L
    val started = System.nanoTime()
    // A progress update advances the cursor without resetting the wait budget.
    while (true) {
        val elapsedMs = (System.nanoTime() - started) / 1_000_000
        if (elapsedMs >= 3000) break
        val status = waitTransfer(id, direction, sequence, 3000 - elapsedMs.toInt())
        if (status.terminal) return status
        sequence = status.updateSequence
    }
    error("No file terminal for $direction")
}

private fun FileLane.cancelReservation(id: String) {
    cancel(id, RECEIVE)
    val canceled = terminal(id, RECEIVE)
    check(canceled.result == FileTransferResult.CANCELED_BY_HOST) { "Cancel result: ${canceled.result}" }
    forget(id, RECEIVE)
}

internal fun transferFile(
    root: Path,
    expected: ByteArray,
) {
    val input = root.resolve("input.bin")
    val output = root.resolve("output.bin")
    val rejected = root.resolve("rejected.bin")
    val size = Files.size(input)
    val owner = LaneOwnerConfig("warehouse-receiver", HOST)
    val config = FileLaneConfig(flags = FileLaneFlags.RECEIVER, bindHost = HOST)
    FileLane.openOwned(config, owner).use { receiver ->
        FileLane.open(FileLaneConfig(flags = FileLaneFlags.SENDER)).use { sender ->
            // The grant pins this transfer to the listening receiver and carries a one-use token.
            val grant = receiver.prepareReceiveGrant(receive(output, size, expected))
            sender.submitSend(grant.toSendSpec(input, 3000))
            val sent = sender.terminal(grant.transferId, SEND)
            // A rejected source can leave the receiver waiting. Closing the lane releases it.
            check(sent.completed) { "Send failed: ${sent.result}" }
            val received = receiver.terminal(grant.transferId, RECEIVE)
            check(received.completed) { "Receive failed: ${received.result}" }
            val digest = FileLane.sha256(output)
            check(digest.size == size && expected.contentEquals(digest.sha256)) { "Copy verification failed" }

            // The sender checks the retained source against the grant before connecting.
            val wrong = expected.clone()
            wrong[0] = (wrong[0].toInt() xor 1).toByte()
            val mismatch = receiver.prepareReceiveGrant(receive(rejected, size, wrong))
            sender.submitSend(mismatch.toSendSpec(input, 3000))
            val failure = sender.terminal(mismatch.transferId, SEND)
            check(failure.result == FileTransferResult.SOURCE_CHANGED) { "Wrong digest result: ${failure.result}" }
            receiver.cancelReservation(mismatch.transferId)
            check(Files.notExists(rejected)) { "Rejected file was published" }
            println("bytes=${digest.size} wrongDigest=${failure.result}")
        }
    }
}

internal fun exercisePressure(root: Path) {
    // Hold the only receive slot. No sender can consume either reservation.
    val config = FileLaneConfig(flags = FileLaneFlags.RECEIVER, bindHost = HOST, queueCapacity = 1)
    FileLane.open(config).use { lane ->
        val held = receive(root.resolve("held.bin"), 1, ByteArray(32))
        val next = receive(root.resolve("next.bin"), 1, ByteArray(32))
        lane.prepareReceive(held)
        try {
            lane.prepareReceive(next)
            error("Unexpected second reservation")
        } catch (refusal: FileLaneException) {
            val stats = lane.stats()
            if (refusal.status != CoakkaStatus.ERR_WOULD_BLOCK || stats.preparedReceives != 1L || stats.queueCapacity != 1L) throw refusal
            println("capacity=${stats.queueCapacity} prepared=${stats.preparedReceives} status=${refusal.status}")
        }
        lane.cancelReservation(held.transferId)
        lane.prepareReceive(next)
        lane.cancelReservation(next.transferId)
        check(lane.stats().retainedRecords == 0L) { "Reservations remain" }
    }
}

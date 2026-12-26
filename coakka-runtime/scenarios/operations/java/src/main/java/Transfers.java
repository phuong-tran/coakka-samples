import static coakka.v2.connector.FileTransferDirection.RECEIVE;
import static coakka.v2.connector.FileTransferDirection.SEND;

import coakka.v2.connector.CoakkaStatus;
import coakka.v2.connector.FileLane;
import coakka.v2.connector.FileLaneConfig;
import coakka.v2.connector.FileLaneException;
import coakka.v2.connector.FileLaneFlags;
import coakka.v2.connector.FileReceiveSpec;
import coakka.v2.connector.FileTransferDirection;
import coakka.v2.connector.FileTransferResult;
import coakka.v2.connector.FileTransferSnapshot;
import coakka.v2.connector.LaneOwnerConfig;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.UUID;

final class Transfers {
    private static final String HOST = "127.0.0.1";

    private static FileLaneConfig config(int role, int queueCapacity) {
        // The remaining zero limits ask Core for its normal defaults.
        return new FileLaneConfig(role, HOST, 0, queueCapacity, 0, 0, 0, 0, 0, 0, 0, null);
    }

    private static FileReceiveSpec receive(Path destination, long size, byte[] digest) {
        return new FileReceiveSpec(
                UUID.randomUUID().toString(),
                UUID.randomUUID().toString(),
                destination,
                size,
                digest);
    }

    private static FileTransferSnapshot terminal(
            FileLane lane, String id, FileTransferDirection direction) {
        long sequence = 0;
        long started = System.nanoTime();
        // A progress update advances the cursor without resetting the wait budget.
        while (true) {
            long elapsedMs = (System.nanoTime() - started) / 1_000_000;
            if (elapsedMs >= 3000) break;
            var status = lane.waitTransfer(id, direction, sequence, 3000 - (int) elapsedMs);
            if (status.getTerminal()) return status;
            sequence = status.getUpdateSequence();
        }
        throw new IllegalStateException("No file terminal for " + direction);
    }

    private static void cancel(FileLane receiver, String id) {
        receiver.cancel(id, RECEIVE);
        var canceled = terminal(receiver, id, RECEIVE);
        if (canceled.getResult() != FileTransferResult.CANCELED_BY_HOST)
            throw new IllegalStateException("Cancel result: " + canceled.getResult());
        receiver.forget(id, RECEIVE);
    }

    static void file(Path root, byte[] expected) throws IOException {
        Path source = root.resolve("input.bin");
        Path output = root.resolve("output.bin");
        Path rejected = root.resolve("rejected.bin");
        long size = Files.size(source);
        var owner = new LaneOwnerConfig("warehouse-receiver", HOST);
        try (var receiver = FileLane.openOwned(config(FileLaneFlags.RECEIVER, 0), owner, null);
                var sender = FileLane.open(config(FileLaneFlags.SENDER, 0), null)) {
            // An owner grant pins this transfer to the listening receiver and carries its one-use
            // token.
            var grant = receiver.prepareReceiveGrant(receive(output, size, expected));
            sender.submitSend(grant.toSendSpec(source, 3000));
            var sent = terminal(sender, grant.getTransferId(), SEND);
            // A rejected source can leave the receiver waiting. Closing the lane releases it.
            if (!sent.getCompleted()) {
                throw new IllegalStateException("Send failed: " + sent.getResult());
            }
            var received = terminal(receiver, grant.getTransferId(), RECEIVE);
            if (!received.getCompleted()) {
                throw new IllegalStateException("Receive failed: " + received.getResult());
            }
            var digest = FileLane.sha256(output, null);
            if (digest.getSize() != size || !Arrays.equals(expected, digest.getSha256())) {
                throw new IllegalStateException("Copy verification failed");
            }

            // The sender checks the retained source against the grant before connecting.
            byte[] wrong = expected.clone();
            wrong[0] ^= 1;
            var mismatch = receiver.prepareReceiveGrant(receive(rejected, size, wrong));
            sender.submitSend(mismatch.toSendSpec(source, 3000));
            var failure = terminal(sender, mismatch.getTransferId(), SEND);
            if (failure.getResult() != FileTransferResult.SOURCE_CHANGED)
                throw new IllegalStateException("Wrong digest result: " + failure.getResult());
            cancel(receiver, mismatch.getTransferId());
            if (!Files.notExists(rejected))
                throw new IllegalStateException("Rejected file was published");
            System.out.println("bytes=" + digest.getSize() + " wrongDigest=" + failure.getResult());
        }
    }

    static void pressure(Path root) {
        // Hold the only receive slot. No sender can consume either reservation.
        try (var lane = FileLane.open(config(FileLaneFlags.RECEIVER, 1), null)) {
            var held = receive(root.resolve("held.bin"), 1, new byte[32]);
            var next = receive(root.resolve("next.bin"), 1, new byte[32]);
            lane.prepareReceive(held);
            try {
                lane.prepareReceive(next);
                throw new IllegalStateException("Unexpected second reservation");
            } catch (FileLaneException refusal) {
                var stats = lane.stats();
                if (refusal.getStatus() != CoakkaStatus.ERR_WOULD_BLOCK
                        || stats.getPreparedReceives() != 1
                        || stats.getQueueCapacity() != 1) throw refusal;
                System.out.println(
                        "capacity="
                                + stats.getQueueCapacity()
                                + " prepared="
                                + stats.getPreparedReceives()
                                + " status="
                                + refusal.getStatus());
            }
            cancel(lane, held.getTransferId());
            lane.prepareReceive(next);
            cancel(lane, next.getTransferId());
            if (lane.stats().getRetainedRecords() != 0)
                throw new IllegalStateException("Reservations remain");
        }
    }
}

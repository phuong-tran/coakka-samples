import static coakka.v2.connector.StreamDirection.PUBLISH;
import static coakka.v2.connector.StreamDirection.SUBSCRIBE;

import coakka.v2.connector.LaneOwnerConfig;
import coakka.v2.connector.StreamConsumerDecision;
import coakka.v2.connector.StreamDirection;
import coakka.v2.connector.StreamLane;
import coakka.v2.connector.StreamLaneConfig;
import coakka.v2.connector.StreamPublishSpec;
import coakka.v2.connector.StreamResult;
import coakka.v2.connector.StreamSessionSnapshot;
import coakka.v2.connector.StreamSource;
import coakka.v2.connector.StreamSourceResult;
import coakka.v2.connector.StreamState;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.ArrayBlockingQueue;

final class Frames {
    private static final List<String> FRAMES = List.of("frame-1", "frame-2", "frame-3");

    private static final class Source implements StreamSource {
        private int next;

        @Override
        public StreamSourceResult next(ByteBuffer destination) {
            if (next == FRAMES.size()) return StreamSourceResult.End.INSTANCE;
            byte[] frame = FRAMES.get(next++).getBytes(StandardCharsets.UTF_8);
            destination.put(frame);
            return new StreamSourceResult.Frame(frame.length, 0, 0, 0);
        }
    }

    private static StreamPublishSpec publication() {
        return new StreamPublishSpec(
                UUID.randomUUID().toString(), UUID.randomUUID().toString(), 1, 64, new Source());
    }

    private static StreamSessionSnapshot terminal(
            StreamLane lane, String id, StreamDirection direction) {
        long sequence = 0;
        long started = System.nanoTime();
        // A progress update advances the cursor without resetting the wait budget.
        while (true) {
            long elapsedMs = (System.nanoTime() - started) / 1_000_000;
            if (elapsedMs >= 3000) break;
            var status = lane.waitSession(id, direction, sequence, 3000 - (int) elapsedMs);
            if (status.getTerminal()) return status;
            sequence = status.getUpdateSequence();
        }
        throw new IllegalStateException("No stream terminal for " + direction);
    }

    static void run() {
        // This loopback example uses both directions of one lane, with a record for each direction.
        var owner = new LaneOwnerConfig("warehouse-publisher", "127.0.0.1");
        var frames = new ArrayBlockingQueue<String>(FRAMES.size());
        try (var lane = StreamLane.openOwned(new StreamLaneConfig(), owner, null)) {
            var grant = lane.preparePublishGrant(publication());
            String id = grant.getSessionId();
            lane.subscribe(
                    grant.toSubscribeSpec(
                            256,
                            3000,
                            (bytes, metadata) -> {
                                // Frame memory is only borrowed for this callback. Retain decoded
                                // text.
                                frames.add(StandardCharsets.UTF_8.decode(bytes).toString());
                                return StreamConsumerDecision.CONTINUE;
                            }));
            var sent = terminal(lane, id, PUBLISH);
            var received = terminal(lane, id, SUBSCRIBE);
            if (!sent.getCompleted()
                    || !received.getCompleted()
                    || !List.copyOf(frames).equals(FRAMES))
                throw new IllegalStateException(
                        "Stream mismatch: " + sent.getResult() + "/" + received.getResult());

            var pending = publication();
            lane.preparePublish(pending);
            String pendingId = pending.getSessionId();
            if (lane.session(pendingId, PUBLISH).getState() != StreamState.PREPARED)
                throw new IllegalStateException("Publisher was not prepared");
            lane.cancel(pendingId, PUBLISH);
            var canceled = terminal(lane, pendingId, PUBLISH);
            if (canceled.getResult() != StreamResult.CANCELED_BY_HOST)
                throw new IllegalStateException("Cancel result: " + canceled.getResult());
            System.out.println("frames=" + frames + " canceled=" + canceled.getResult());
        }
    }
}

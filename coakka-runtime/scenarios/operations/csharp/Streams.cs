using CoAkka.Runtime;
using static CoAkka.Runtime.StreamDirection;

internal static class Streams
{
    public static void Run()
    {
        using var publisher = StreamLane.OpenOwned(new StreamLaneConfig(StreamLaneFlags.Publisher),
            new LaneOwnerConfig("warehouse", "127.0.0.1"));
        using var subscriber = StreamLane.Open(new StreamLaneConfig(StreamLaneFlags.Subscriber));
        var deadline = new LaneDeadline();
        var frames = new Frames();
        var grant = publisher.PreparePublishGrant(Session(frames.Produce));
        subscriber.Subscribe(grant.ToSubscribeSpec(initialWindowBytes: 4096, frames.Consume, timeoutMs: 3_000));

        var sent = Wait(publisher, grant.SessionId, Publish, deadline);
        var received = Wait(subscriber, grant.SessionId, Subscribe, deadline);
        if (!sent.Succeeded || !received.Succeeded || sent.Frames != 3 || received.Frames != 3)
            throw new IOException($"Unexpected stream terminal: {sent.Result}, {received.Result}");
        frames.Verify();
        publisher.Forget(grant.SessionId, Publish);
        subscriber.Forget(grant.SessionId, Subscribe);

        // No subscriber connects to this second session.
        var pending = Session(_ => StreamSourceResult.End);
        publisher.PreparePublish(pending);
        if (publisher.Session(pending.SessionId, Publish).State != StreamState.Prepared)
            throw new InvalidOperationException("Expected a prepared publisher.");
        publisher.Cancel(pending.SessionId, Publish);
        var canceled = Wait(publisher, pending.SessionId, Publish, deadline);
        if (canceled.State != StreamState.Canceled || canceled.Result != StreamResult.CanceledByHost)
            throw new InvalidOperationException($"Unexpected cancellation: {canceled.State} {canceled.Result}");
        publisher.Forget(pending.SessionId, Publish);
    }

    private static StreamPublishSpec Session(StreamSource source) =>
        new(Guid.NewGuid().ToString("N"), Guid.NewGuid().ToString("N"), FormatId: 1, MaxFrameBytes: 1024, source);

    private static StreamSessionSnapshot Wait(StreamLane lane, string id, StreamDirection direction,
        LaneDeadline deadline)
    {
        ulong sequence = 0;
        while (true)
        {
            var snapshot = lane.WaitSession(id, direction, sequence, deadline.RemainingMs());
            if (snapshot.Terminal)
                return snapshot;
            sequence = snapshot.UpdateSequence;
        }
    }

    // Lane callbacks may use different threads. Both spans are borrowed just for the call.
    private sealed class Frames
    {
        private readonly object gate = new();
        private readonly byte[][] expected = ["frame-1"u8.ToArray(), "frame-2"u8.ToArray(), "frame-3"u8.ToArray()];
        private int produced;
        private int consumed;

        public StreamSourceResult Produce(Span<byte> destination)
        {
            lock (gate)
            {
                if (produced == expected.Length)
                    return StreamSourceResult.End;
                var frame = expected[produced++];
                frame.AsSpan().CopyTo(destination);
                return StreamSourceResult.Frame(frame.Length);
            }
        }

        public StreamConsumerDecision Consume(ReadOnlySpan<byte> data, StreamFrameMetadata metadata)
        {
            lock (gate)
            {
                if (consumed == expected.Length || !data.SequenceEqual(expected[consumed]))
                    return StreamConsumerDecision.Stop;
                consumed++;
                return StreamConsumerDecision.Continue;
            }
        }

        public void Verify()
        {
            lock (gate)
            {
                if (consumed != expected.Length || produced != expected.Length)
                    throw new InvalidDataException("Expected three frames in order.");
            }
        }
    }
}

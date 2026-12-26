using CoAkka.Runtime;
using static CoAkka.Runtime.FileTransferDirection;

internal static class Files
{
    private static FileReceiveSpec ReceiveSpec(string path, ulong size, byte[] digest) =>
        new(Guid.NewGuid().ToString("N"), Guid.NewGuid().ToString("N"), path, size, digest);

    public static void Transfer(string root, string expectedHex)
    {
        string source = Path.Combine(root, "input.bin");
        string output = Path.Combine(root, "output.bin");
        string rejected = Path.Combine(root, "rejected.bin");
        if (Path.Exists(output) || Path.Exists(rejected))
            throw new IOException("Use a fresh directory with just input.bin.");

        var input = FileLane.Sha256(source);
        if (input.Size != 65_537 || Convert.ToHexString(input.Sha256).ToLowerInvariant() != expectedHex)
            throw new InvalidDataException("Unexpected input size or digest.");

        using var receiver = FileLane.OpenOwned(new FileLaneConfig(FileLaneFlags.Receiver),
            new LaneOwnerConfig("warehouse", "127.0.0.1"));
        using var sender = FileLane.Open(new FileLaneConfig(FileLaneFlags.Sender));
        var deadline = new LaneDeadline();

        FileTransferSnapshot Submit(FileReceiveSpec spec)
        {
            var grant = receiver.PrepareReceiveGrant(spec);
            sender.SubmitSend(grant.ToSendSpec(source, 3_000));
            return Wait(sender, spec.TransferId, Send, deadline);
        }

        var accepted = ReceiveSpec(output, input.Size, input.Sha256);
        var sent = Submit(accepted);
        if (!sent.Succeeded)
            throw new IOException($"Send failed: {sent.State} {sent.Result}");
        var received = Wait(receiver, accepted.TransferId, Receive, deadline);
        if (!received.Succeeded)
            throw new IOException($"Receive failed: {received.State} {received.Result}");
        var published = FileLane.Sha256(output);
        if (published.Size != input.Size || !published.Sha256.AsSpan().SequenceEqual(input.Sha256))
            throw new InvalidDataException("Published file differs from input.");
        sender.Forget(accepted.TransferId, Send);
        receiver.Forget(accepted.TransferId, Receive);

        // The sender checks source identity before it contacts the prepared receiver.
        var wrong = input.Sha256.ToArray();
        wrong[0] ^= 1;
        var mismatch = ReceiveSpec(rejected, input.Size, wrong);
        var failure = Submit(mismatch);
        if (failure.State != FileTransferState.Failed || failure.Result != FileTransferResult.SourceChanged)
            throw new InvalidDataException($"Expected digest refusal, got {failure.State} {failure.Result}.");
        sender.Forget(mismatch.TransferId, Send);
        CancelReceive(receiver, mismatch.TransferId, deadline);
        if (Path.Exists(rejected))
            throw new IOException("Unexpected output for refused transfer.");
        Console.WriteLine($"Digest mismatch: {failure.Result}");
    }

    public static void Pressure(string root)
    {
        using var receiver = FileLane.OpenOwned(new FileLaneConfig(FileLaneFlags.Receiver, QueueCapacity: 1),
            new LaneOwnerConfig("warehouse", "127.0.0.1"));
        var deadline = new LaneDeadline();
        FileReceiveSpec Slot(string name) => ReceiveSpec(Path.Combine(root, name), 1, new byte[32]);

        var first = Slot("first");
        receiver.PrepareReceive(first);
        try
        {
            receiver.PrepareReceive(Slot("overflow"));
            throw new InvalidOperationException("A second receive exceeded the requested capacity.");
        }
        catch (FileLaneException error) when (error.Status == (int)CoAkkaStatus.WouldBlock)
        {
            var stats = receiver.Stats();
            Console.WriteLine($"status={error.Status} capacity={stats.QueueCapacity} prepared={stats.PreparedReceives}");
            if (stats.QueueCapacity != 1 || stats.PreparedReceives != 1 || stats.RetainedRecords != 1)
                throw new InvalidOperationException("Unexpected receive admission state.");
        }

        CancelReceive(receiver, first.TransferId, deadline);
        var next = Slot("next");
        receiver.PrepareReceive(next);
        CancelReceive(receiver, next.TransferId, deadline);
        if (receiver.Stats().RetainedRecords != 0)
            throw new InvalidOperationException("Canceled receives still retained.");
    }

    private static void CancelReceive(FileLane lane, string id, LaneDeadline deadline)
    {
        if (lane.Transfer(id, Receive).State != FileTransferState.Prepared)
            throw new InvalidOperationException("Expected a prepared receive.");
        lane.Cancel(id, Receive);
        var canceled = Wait(lane, id, Receive, deadline);
        if (canceled.State != FileTransferState.Canceled || canceled.Result != FileTransferResult.CanceledByHost)
            throw new InvalidOperationException($"Unexpected cancellation: {canceled.State} {canceled.Result}");
        lane.Forget(id, Receive);
    }

    private static FileTransferSnapshot Wait(FileLane lane, string id, FileTransferDirection direction,
        LaneDeadline deadline)
    {
        ulong sequence = 0;
        while (true)
        {
            var snapshot = lane.WaitTransfer(id, direction, sequence, deadline.RemainingMs());
            if (snapshot.Terminal)
                return snapshot;
            sequence = snapshot.UpdateSequence;
        }
    }
}

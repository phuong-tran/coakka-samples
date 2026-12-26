using System.Globalization;
using System.Net;
using System.Text;
using CoAkka.Runtime;

const string systemName = "warehouse-demo";
const string target = "warehouse.bin";
const string notification = "stock.changed:tea:7";

try
{
    switch (args)
    {
        case ["worker", var host, var port, "A" or "B"]:
            Serve(Address(host), Port(port), args[3]);
            Console.WriteLine("STOPPED");
            break;
        case ["client" or "publish", var address, var servicePort]:
            Call(args[0], new RuntimeRouteSpec(target, [new RuntimeEndpointSpec(Address(address), Port(servicePort))]));
            break;
        case ["replicas", var first, var second]:
            Call("replicas", new RuntimeRouteSpec(target,
                [new RuntimeEndpointSpec("127.0.0.1", Port(first)), new RuntimeEndpointSpec("127.0.0.1", Port(second))],
                RuntimeRouteStrategy.WeightedRoundRobin));
            break;
        case ["reload", _, _]:
            throw new NotSupportedException("Use a routing peer for snapshot updates with CoAkka.Runtime 3.4.1.");
        case ["file", var directory, var digest]:
            Files.Transfer(Path.GetFullPath(directory), digest);
            break;
        case ["pressure", var root]:
            Files.Pressure(Path.GetFullPath(root));
            break;
        case ["stream"]:
            Streams.Run();
            break;
        default:
            Console.Error.WriteLine("Usage: Operations worker HOST PORT A|B | (client|publish) HOST PORT | " +
                "replicas PORT_A PORT_B | file ROOT SHA256HEX | pressure ROOT | stream");
            return 2;
    }

    // Wait for every host and lane to close before reporting success.
    if (args[0] is not ("worker" or "client"))
        Console.WriteLine($"PASS {args[0]}");
    return 0;
}
catch (Exception error)
{
    Console.Error.WriteLine($"{error.GetType().Name}: {error.Message}");
    return 1;
}

static string Address(string value) =>
    IPAddress.TryParse(value, out var address) && address.ToString() == value
        ? value : throw new ArgumentException("Use a numeric IP address.");

static ushort Port(string value) =>
    ushort.TryParse(value, NumberStyles.None, CultureInfo.InvariantCulture, out var port) && port > 0
        ? port : throw new ArgumentException("Use a port in 1..65535.");

static void Serve(string address, ushort port, string label)
{
    using var worker = RuntimeHost.Start(new ConnectorStartSpec(
        SystemName: systemName, NodeId: $"bin-{label}",
        Routes: [RuntimeHost.LocalRoute(target, diagnosticPort: port)],
        Network: RuntimeNetworkConfig.NetworkNode(address, port, address, port)));

    worker.RegisterPayloadHandler(target, request =>
    {
        if (request.Span.SequenceEqual("locate"u8))
            return Encoding.UTF8.GetBytes(label);
        if (!request.Span.SequenceEqual(Encoding.UTF8.GetBytes(notification)))
            return "unknown"u8.ToArray();

        // This application acknowledges the notification after recording it.
        Console.WriteLine($"RECEIVED {notification}");
        Console.Out.Flush();
        return "recorded"u8.ToArray();
    });

    Console.WriteLine($"READY {address}:{port}");
    Console.Out.Flush();
    Console.ReadLine();
}

static void Call(string mode, RuntimeRouteSpec route)
{
    using var client = RuntimeHost.Start(new ConnectorStartSpec(
        SystemName: systemName, NodeId: "store-client",
        Routes: [route], Network: RuntimeNetworkConfig.OutboundOnly()));

    if (mode == "publish")
    {
        var ack = client.AskPayload("store", target, Encoding.UTF8.GetBytes(notification), timeoutMs: 3_000);
        if (!ack.AsSpan().SequenceEqual("recorded"u8))
            throw new InvalidOperationException("Notification was not acknowledged.");
        return;
    }

    int countA = 0;
    int requests = mode == "replicas" ? 4 : 1;
    for (int index = 0; index < requests; index++)
    {
        var reply = client.AskPayload("store", target, "locate"u8.ToArray(), timeoutMs: 3_000);
        if (reply.AsSpan().SequenceEqual("A"u8))
            countA++;
        else if (!reply.AsSpan().SequenceEqual("B"u8))
            throw new InvalidOperationException("Expected bin A or B.");
        Console.WriteLine($"BIN {Encoding.UTF8.GetString(reply)}");
    }
    if (mode == "replicas" && countA != 2)
        throw new InvalidOperationException($"Expected two replies from each bin, got {countA} from A.");
}

// Progress updates share a single budget, even across both ends of a lane.
internal sealed class LaneDeadline
{
    private readonly long expires = Environment.TickCount64 + 8_000;

    public uint RemainingMs()
    {
        long remaining = expires - Environment.TickCount64;
        return remaining > 0 ? (uint)remaining : throw new TimeoutException("Lane operation timed out.");
    }
}

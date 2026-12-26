using System.Globalization;
using System.Text;
using CoAkka.Runtime;

const string systemName = "stock-demo";
const string target = "inventory.stock";
const string address = "127.0.0.1";
const string source = "store";

ushort port = 0;
if (args is not ["local" or "miss"] &&
    !(args is ["client" or "worker" or "slow-worker" or "unavailable" or "deadline", var text] &&
      ushort.TryParse(text, NumberStyles.None, CultureInfo.InvariantCulture, out port) && port > 0))
{
    Console.Error.WriteLine("Usage: StockCheck local | miss | (client|worker|slow-worker|unavailable|deadline) PORT");
    return 2;
}

string mode = args[0];
bool worker = mode is "worker" or "slow-worker";
try
{
    using (var host = Start())
    {
        if (worker || mode == "local")
            RegisterInventory(host, mode == "slow-worker");

        if (worker)
        {
            Console.WriteLine($"READY {address}:{port}");
            Console.Out.Flush();
            Console.ReadLine();
        }
        else if (mode is "local" or "client")
        {
            CheckReply(host, "sku:tea", "available:7");
            CheckReply(host, "sku:ink", "unknown-sku");
        }
        else
        {
            CheckFailure(host, mode);
        }
    }

    // Report success only after the application owner has closed the host.
    Console.WriteLine(worker ? "STOPPED" : mode is "local" or "client" ? "PASS stock" : $"PASS {mode}");
    return 0;
}
catch (Exception error)
{
    Console.Error.WriteLine($"{error.GetType().Name}: {error.Message}");
    return 1;
}

RuntimeHost Start()
{
    if (mode is "local" or "miss")
        return RuntimeHost.StartLocal(systemName, target, nodeId: "stock-client");

    if (worker)
    {
        return RuntimeHost.Start(new ConnectorStartSpec(
            SystemName: systemName, NodeId: "stock-worker",
            Routes: [RuntimeHost.LocalRoute(target, diagnosticPort: port)],
            Network: RuntimeNetworkConfig.NetworkNode(address, port, address, port)));
    }

    return RuntimeHost.Start(new ConnectorStartSpec(
        SystemName: systemName, NodeId: "stock-client",
        Routes: [new RuntimeRouteSpec(target, [new RuntimeEndpointSpec(address, port)])],
        Network: RuntimeNetworkConfig.OutboundOnly()));
}

static void RegisterInventory(RuntimeHost host, bool slow)
{
    host.RegisterPayloadHandler(target, request =>
    {
        if (slow)
        {
            // Only this fixture delays work beyond the caller's 350 ms wait.
            Console.WriteLine("HANDLING");
            Console.Out.Flush();
            Thread.Sleep(1_200);
        }
        return request.Span.SequenceEqual("sku:tea"u8) ? "available:7"u8.ToArray() : "unknown-sku"u8.ToArray();
    });
}

static void CheckReply(RuntimeHost host, string sku, string expected)
{
    var reply = host.AskPayload(source, target, Encoding.UTF8.GetBytes(sku), timeoutMs: 3_000);
    if (!reply.AsSpan().SequenceEqual(Encoding.UTF8.GetBytes(expected)))
        throw new InvalidOperationException($"Unexpected reply for {sku}");
}

static void CheckFailure(RuntimeHost host, string mode)
{
    string destination = mode == "miss" ? "inventory.missing" : target;
    int waitMs = mode == "deadline" ? 350 : 3_000;
    try
    {
        host.AskPayload(source, destination, "sku:tea"u8.ToArray(), timeoutMs: waitMs);
        throw new InvalidOperationException($"Unexpected reply for {mode}");
    }
    catch (DeadletterException error)
    {
        var letter = error.Deadletter;
        // Compare Core's stable reason codes, never the diagnostic text.
        bool expected = mode switch
        {
            "miss" => letter.ReasonCode == 2, // Route miss
            "unavailable" => letter.ReasonCode is 7 or 10 or 11, // Transport, endpoint or reply timeout
            "deadline" => letter.ReasonCode == 11, // Remote reply timeout
            _ => false
        };
        if (!expected || letter.OriginalEnvelope.Target != destination)
            throw;
        Console.WriteLine($"{letter.Reason} ({letter.ReasonCode}) target={destination}");
    }
    catch (TimeoutException error) when (mode is "unavailable" or "deadline")
    {
        // A caller timeout leaves the worker's eventual outcome unknown.
        Console.WriteLine($"TimeoutException target={destination} waitMs={waitMs}: {error.Message}");
    }
}

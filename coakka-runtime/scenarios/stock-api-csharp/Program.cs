using System.Diagnostics;
using System.Text;
using CoAkka.Http;
using CoAkka.Logger;
using CoAkka.Runtime;

if (args is not ([] or ["--failures"]))
{
    Console.Error.WriteLine("Usage: StockApi [--failures]");
    return 2;
}

try
{
    await Run(args.Length == 1);
    return 0;
}
catch (Exception error)
{
    Console.Error.WriteLine($"Stock check failed: {error.Message}");
    return 1;
}

static async Task Run(bool failures)
{
    using var logger = LoggerHost.Start(new LoggerStartSpec("stock-api", QueueCapacity: 2, MinLevel: LoggerLevel.Info));
    using var runtime = RuntimeHost.StartLocal("shop", StockApi.Target, nodeId: "local-shop");
    runtime.RegisterPayloadHandler(StockApi.Target, StockApi.Lookup);
    LoggerStats counts;

    try
    {
        using var service = StockApi.CreateListener(failures);
        service.Start();
        try
        {
            await RunChecks(service);
        }
        finally
        {
            // All handlers run inline. Keep Runtime and Logger available until HTTP has stopped.
            service.BeginDrain();
            var drain = service.WaitDrained(5000);
            service.Stop();
            if (drain is not (CoreStatus.Ok, DrainState.Complete))
                throw new InvalidOperationException($"Drain failed: {drain.State} ({drain.Status})");
        }
    }
    finally
    {
        // The sole producer has stopped. Read only the remaining records, even on client failure.
        var remaining = logger.Stats().QueueDepth;
        for (var i = 0; i < remaining; i++)
            ReadOne();
        counts = logger.Stats();
        Console.WriteLine($"Logger emitted={counts.EmittedCount} delivered={counts.DeliveredCount} dropped={counts.DroppedCount}");
    }

    ulong accepted = failures ? 2UL : 3UL;
    if (counts.EmittedCount != accepted || counts.DeliveredCount != accepted ||
        counts.DroppedCount != (failures ? 0UL : 1UL))
        throw new InvalidOperationException("Unexpected log counters");

    void ReadOne()
    {
        var record = logger.AwaitNext(1000) ?? throw new InvalidOperationException("Missing record");
        Console.WriteLine($"LOG {record.Message}");
    }

    async Task RunChecks(HttpService service)
    {
        using var client = new HttpClient(new HttpClientHandler { UseProxy = false })
        {
            BaseAddress = new Uri($"http://127.0.0.1:{service.Port}"),
            Timeout = TimeSpan.FromSeconds(4)
        };

        if (failures)
        {
            await Check("/stock", new string('x', 65), 413, "request body too large\n");
            await Check("/stock/missing", "tea", 503, "unavailable");
            await Check("/stock", "tea", 200, "7");
            // A timeout could also yield 503. Require a matched deadletter and a subsequent reply.
            var stats = runtime.ClientStats();
            if (runtime.Stats().RouteMissCount != 1 || stats.MatchedDeadletters != 1 ||
                stats.MatchedResponses != 1 || stats.PendingRequests != 0)
                throw new InvalidOperationException("Expected one matched route miss and one worker reply");
        }
        else
        {
            await Check("/stock", "tea", 200, "7");
            await Check("/stock", "ink", 404, "unknown");
            await Check("/stock", "tea", 200, "7");
            ReadOne(); // Make room for request 4 after record 3 was refused.
            await Check("/stock", "tea", 200, "7");
        }

        async Task Check(string path, string sku, int expected, string expectedBody)
        {
            using var content = new StringContent(sku, Encoding.UTF8, "text/plain");
            var pending = client.PostAsync(path, content);

            // Run one request at a time. Core can reject the body without invoking a handler.
            var clock = Stopwatch.StartNew();
            while (!pending.IsCompleted && clock.ElapsedMilliseconds < 4000)
            {
                if (service.Take(50) is not { Kind: EventKind.Request } request)
                    continue;
                if (expected == 413)
                    throw new InvalidOperationException("Oversized input reached the handler");
                StockApi.Respond(service, request, runtime, logger);
                break;
            }

            using var response = await pending;
            string body = await response.Content.ReadAsStringAsync();
            if (response.Version != new Version(1, 1) || (int)response.StatusCode != expected || body != expectedBody)
                throw new InvalidOperationException($"Unexpected HTTP/{response.Version} {(int)response.StatusCode} {body}");

            if (expected == 413)
            {
                if (response.Headers.Contains("x-correlation-id"))
                    throw new InvalidOperationException("Unexpected handler ID on a rejected request");
                Console.WriteLine("HTTP oversized 413");
                return;
            }

            string id = response.Headers.GetValues("x-correlation-id").Single();
            Console.WriteLine($"HTTP {sku} {(int)response.StatusCode} {body} {id}");
        }
    }
}

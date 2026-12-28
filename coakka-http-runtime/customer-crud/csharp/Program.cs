using System.Globalization;
using System.Runtime.InteropServices;
using CoAkka.Http;
using Microsoft.Data.Sqlite;

ushort port = 8080;
string? database = null;
for (int i = 0; i < args.Length; i += 2)
{
    if (i + 1 < args.Length && args[i + 1].Length != 0)
    {
        if (args[i] == "--port" && ushort.TryParse(args[i + 1], NumberStyles.None, CultureInfo.InvariantCulture, out port))
            continue;
        if (args[i] == "--db")
        {
            database = args[i + 1];
            continue;
        }
    }
    Console.Error.WriteLine("Usage: CustomerApi [--port PORT] [--db PATH]");
    return 2;
}

using var shutdown = new CancellationTokenSource();
void RequestStop(PosixSignalContext context)
{
    context.Cancel = true;
    shutdown.Cancel();
}

using var interrupt = PosixSignalRegistration.Create(PosixSignal.SIGINT, RequestStop);
using var terminate = PosixSignalRegistration.Create(PosixSignal.SIGTERM, RequestStop);
try
{
    Serve(port, database, shutdown.Token);
    Console.WriteLine("STOPPED");
    return 0;
}
catch (Exception error)
{
    Console.Error.WriteLine($"Customer API failed: {error.Message}");
    return 1;
}

static void Serve(ushort port, string? database, CancellationToken shutdown)
{
    // Reverse disposal order closes HTTP before the database, even on startup failure.
    using ICustomerRepository repository = database is null ? new MemoryCustomers() : new SqliteCustomers(database);
    var api = new CustomerApi(repository);
    var listener = HttpListenerOptions.Standalone(HttpProtocol.Http11, bindAddress: "127.0.0.1", port: port);
    var web = Environment.GetEnvironmentVariable("CUSTOMER_WEB");
    StaticMount[] mounts = string.IsNullOrEmpty(web) ? [] :
    [
        new("/app", Path.Combine(web, "app"), IndexFile: "index.html",
            SpaFallbackFile: "index.html", CacheControl: "no-cache"),
        new("/assets", Path.Combine(web, "assets"), CacheControl: "public, max-age=31536000, immutable")
    ];
    using var service = new HttpService(listener, CustomerApi.Routes, staticMounts: mounts);
    service.Start();
    Console.WriteLine($"READY http://127.0.0.1:{service.Port}");

    while (!shutdown.IsCancellationRequested)
    {
        if (service.Take(250) is not { Kind: EventKind.Request } request)
            continue;

        BufferedReply reply;
        try
        {
            reply = api.Handle(request);
        }
        catch (SqliteException)
        {
            reply = CustomerApi.Json(500, new { error = "storage_error" });
        }

        // A client can disconnect after a successful mutation. Never repeat it.
        var status = service.Respond(request.Exchange, reply.Status, reply.Body, reply.Headers);
        if (status is not (CoreStatus.Ok or CoreStatus.StaleExchange))
            throw new InvalidOperationException($"Response refused: {status}");
    }

    service.BeginDrain();
    var drain = service.WaitDrained(5000);
    service.Stop();
    if (drain is not (CoreStatus.Ok, DrainState.Complete))
        throw new InvalidOperationException($"Drain failed: {drain.State} ({drain.Status})");
}

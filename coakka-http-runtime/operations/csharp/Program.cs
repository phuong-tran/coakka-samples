using System.Globalization;
using CoAkka.Http;

const string address = "127.0.0.1";
ushort upstream = 0;
if (args is not ["secure", _] &&
    !(args is ["serve", _, var text] &&
      ushort.TryParse(text, NumberStyles.None, CultureInfo.InvariantCulture, out upstream) && upstream > 0))
{
    Console.Error.WriteLine("Usage: Operations serve ROOT UPSTREAM_PORT | secure ROOT");
    return 2;
}

try
{
    var root = Path.GetFullPath(args[1]);
    bool secure = args[0] == "secure";
    using (var service = CreateService(root, secure, upstream))
    {
        service.Start();
        if (service.ReadLimits().MaxConnections != 2)
            throw new InvalidOperationException("Unexpected connection limit.");

        var handlers = new Handlers(service);
        var controls = new Controls(service, root, secure);
        var scheme = secure ? "https" : "http";
        Console.WriteLine($"READY {scheme}://{address}:{service.Port}");
        Console.Out.Flush();

        // Only stdin blocks on another thread. All service calls and app state
        // belong to this reader. Keep at most one command outstanding.
        var input = Task.Run(Console.ReadLine);
        while (true)
        {
            if (input.IsCompleted)
            {
                string? command = input.GetAwaiter().GetResult();
                if (command is null or "stop")
                    break;
                controls.Execute(command);
                Console.Out.Flush();
                input = Task.Run(Console.ReadLine);
            }

            if (service.Take(25) is { } request)
                handlers.Receive(request);
            if (!secure && service.TakeWebSocket(0) is { } socket)
                handlers.Echo(socket);
        }

        service.BeginDrain();
        var drain = service.WaitDrained(5000);
        service.Stop();
        if (drain is not (CoreStatus.Ok, DrainState.Complete))
            throw new InvalidOperationException($"Drain failed: {drain.State} ({drain.Status})");
    }
    Console.WriteLine("STOPPED");
    return 0;
}
catch (CoreException error)
{
    Console.Error.WriteLine($"Service error: {error.Status} {error.Startup?.Reason} {error.Startup?.Detail}");
    return 1;
}
catch (Exception error)
{
    Console.Error.WriteLine(error.Message);
    return 1;
}

static HttpService CreateService(string root, bool secure, ushort upstream)
{
    var tls = secure ? Controls.Identity(root, "a", 1) : null;
    var listener = HttpListenerOptions.Standalone(HttpProtocol.Http11, address, tls: tls)
        .WithLimits(new HttpLimits { MaxConnections = 2 });
    if (secure)
        return new HttpService(listener, [Handlers.StatusRoute]);

    var options = new ServiceOptions
    {
        Inspection = new(1, 1, Path.Combine(root, "inspect.token"), AllowPlaintextLoopback: true)
    };
    var endpoint = new OutboundEndpoint("loopback", address, upstream, "localhost");
    return new HttpService(listener.WithOptions(options), Handlers.Routes,
        staticMounts: [new("/app", Path.Combine(root, "public"))],
        fileAuthorities: null,
        monitor: new(MonitorCategories.Exchange),
        outbound: new([new("origin", 1, [endpoint])]));
}

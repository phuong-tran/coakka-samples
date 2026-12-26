using CoAkka.Http;

internal sealed class Controls(HttpService service, string root, bool secure)
{
    private readonly RouteSnapshot initial = service.ReadRoutes();
    private ulong activation;

    public static TlsOptions Identity(string root, string name, ulong generation) =>
        new(name, generation, Path.Combine(root, name, "server.pem"),
            Path.Combine(root, name, "server.key"), Path.Combine(root, name, "ca.pem"));

    public void Execute(string command)
    {
        switch (command)
        {
            case "rotate" when secure:
                var updated = service.ReloadTls(new(1, TlsSecurity.MutualTls, Identity(root, "b", 2)));
                if (updated is not
                    {
                        Changed: true, Reason: TlsReloadReason.Applied,
                        Effective: { Security: TlsSecurity.MutualTls, Generation: 2, CredentialId: "b" }
                    })
                    throw new InvalidOperationException($"Credential reload failed: {updated.Reason}");
                Console.WriteLine("ROTATED");
                break;
            case "fetch" when !secure:
                Fetch();
                break;
            case "stats" when !secure:
                var health = service.ReadHealth();
                var stats = service.ReadMonitor();
                if (!health.Ready || !stats.Collecting)
                    throw new InvalidOperationException("Service or monitor is not ready.");
                Console.WriteLine($"admitted={stats.AdmittedRequests} completed={stats.Completed} failed={stats.Failed}");
                Console.WriteLine("STATS ready");
                break;
            case "switch" when !secure:
                SwitchVersion();
                break;
            default:
                throw new ArgumentException("Unsupported command for this listener.");
        }
    }

    private void SwitchVersion()
    {
        // A new activation with the original revision tests stale writes.
        // Reusing the same activation would test idempotent replay instead.
        var route = initial.Routes.Single(item => item.RouteId == Handlers.VersionRoute);
        var intent = new RebindRequest(++activation, initial.Identity.RouteGeneration,
            route.RouteId, route.BindingRevision, Handlers.VersionTwo);
        var (status, result) = service.RebindHandler(intent);
        if (status != CoreStatus.Ok || result is null)
            throw new InvalidOperationException($"Rebind failed: {status}");

        if (activation == 1 && result.Code == RebindCode.Applied && result.Changed &&
            result.EffectiveBindingId == Handlers.VersionTwo)
            Console.WriteLine("SWITCHED");
        else if (activation > 1 && result.Code == RebindCode.RevisionMismatch && !result.Changed)
            Console.WriteLine("STALE");
        else
            throw new InvalidOperationException($"Unexpected rebind outcome: {result.Code}");
    }

    private void Fetch()
    {
        var call = service.SubmitOutbound(new("origin", "GET", "/source", 2500));
        var result = service.TakeOutbound(3500) ?? throw new TimeoutException("Missing outbound terminal.");
        if (result.Call != call || result.LogicalTarget != "origin")
            throw new InvalidOperationException("Unexpected outbound result.");
        if (result.Reason == OutboundReason.Response && result.ResponseStatus == 200 &&
            result.Body.AsSpan().SequenceEqual("origin"u8))
        {
            Console.WriteLine("FETCH origin");
            return;
        }
        if (result.Reason is not (OutboundReason.ProviderFailure or OutboundReason.DeadlineExceeded))
            throw new InvalidOperationException($"Unexpected origin result: {result.Reason} HTTP {result.ResponseStatus}");
        Console.WriteLine($"reason={result.Reason} phase={result.Phase} provider={result.ProviderCode}");
        Console.WriteLine("FETCH failed");
    }
}

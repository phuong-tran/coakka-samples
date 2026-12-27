using System.Text.Json;
using CoAkka.Http;
using CoAkka.Logger;
using CoAkka.Runtime;

internal static class StockApi
{
    public const string Target = "inventory.lookup";
    private const string MissingTarget = "inventory.missing";
    private const ulong Stock = 1;
    private const ulong Missing = 2;

    public static ReadOnlyMemory<byte> Lookup(ReadOnlyMemory<byte> sku) =>
        sku.Span.SequenceEqual("tea"u8) ? "7"u8.ToArray() : "unknown"u8.ToArray();

    public static HttpService CreateListener(bool failures)
    {
        var listener = HttpListenerOptions.Standalone(HttpProtocol.Http11, bindAddress: "127.0.0.1", port: 0);
        var policy = new BufferedBodyPolicy(64, AcceptAbsent: true, AcceptOther: true);
        var routes = new List<HttpRoute> { new(Stock, Stock, "POST", "/stock", policy) };
        if (failures)
            routes.Add(new HttpRoute(Missing, Missing, "POST", "/stock/missing", policy));
        return new HttpService(listener, routes);
    }

    public static void Respond(HttpService service, RequestEvent request, RuntimeHost runtime, LoggerHost logger)
    {
        string target = request.BindingId switch
        {
            Stock => Target,
            Missing => MissingTarget,
            _ => throw new InvalidOperationException("Unexpected stock route")
        };
        string requestId = Guid.NewGuid().ToString();
        uint status;
        byte[] body;
        try
        {
            body = runtime.AskPayload("stock-api", target, request.Body, timeoutMs: 1000);
            status = body.AsSpan().SequenceEqual("unknown"u8) ? 404u : 200u;
        }
        catch (Exception error) when (error is DeadletterException or TimeoutException)
        {
            status = 503;
            body = "unavailable"u8.ToArray();
        }

        // False means the queue is full. The lookup still stands. Other log errors propagate.
        string message = JsonSerializer.Serialize(new { requestId, status });
        _ = logger.TryInfo("stock.lookup", message, out _);

        HttpField[] headers = [new("content-type", "text/plain; charset=utf-8"), new("x-correlation-id", requestId)];
        var result = service.Respond(request.Exchange, status, body, headers);
        if (result != CoreStatus.Ok)
            throw new InvalidOperationException($"Response refused: {result}");
    }
}

using CoAkka.Http;

internal sealed class Handlers(HttpService service)
{
    public const ulong VersionRoute = 6;
    public const ulong VersionTwo = 7;
    public static readonly HttpRoute StatusRoute = new(1, 1, "GET", "/api/status");
    public static readonly HttpRoute[] Routes =
    [
        StatusRoute,
        new(2, 2, "PUT", "/upload", new(4096, AcceptAbsent: true, AcceptOther: true)),
        new(3, 3, "GET", "/download"),
        new(4, 4, "GET", "/events"),
        new(5, 5, "GET", "/socket", WebSocket: true),
        new(VersionRoute, VersionRoute, "GET", "/version")
    ];

    private readonly HashSet<Exchange> pendingEvents = [];
    private byte[]? upload;

    public void Receive(RequestEvent request)
    {
        var exchange = request.Exchange;
        switch (request.Kind)
        {
            case EventKind.Request:
                Reply(request);
                break;
            case EventKind.ResponseWritable when pendingEvents.Remove(exchange):
                // Start and write are separate steps. Send only once, even
                // if Core signals writability again before the stream closes.
                if (Accepted(service.WriteServerSentEvent(exchange, new("ready"))))
                    Accepted(service.FinishResponseStream(exchange));
                break;
            case EventKind.Cancelled:
            case EventKind.Terminal:
                pendingEvents.Remove(exchange);
                break;
        }
    }

    private void Reply(RequestEvent request)
    {
        var exchange = request.Exchange;
        void Text(byte[] body) => Accepted(service.Respond(exchange, 200, body,
            [new("content-type", "text/plain; charset=utf-8")]));

        // Core captures the binding at admission. Keep both versions available
        // so an earlier request can finish after a live change.
        switch (request.BindingId)
        {
            case 1:
                Text("online"u8.ToArray());
                break;
            case 2:
                // The connector returns an owned copy, bounded by the route policy.
                upload = request.Body;
                Accepted(service.Respond(exchange, 204, []));
                break;
            case 3:
                if (upload is null)
                    Accepted(service.Respond(exchange, 404, []));
                else
                    Accepted(service.Respond(exchange, 200, upload, [new("content-type", "application/octet-stream")]));
                break;
            case 4:
                if (Accepted(service.StartServerSentEvents(exchange)))
                    pendingEvents.Add(exchange);
                break;
            case 5:
                Accepted(service.AcceptWebSocket(exchange));
                break;
            case VersionRoute:
                Text("v1"u8.ToArray());
                break;
            case VersionTwo:
                Text("v2"u8.ToArray());
                break;
            default:
                throw new InvalidOperationException($"Unknown binding: {request.BindingId}");
        }
    }

    public void Echo(WebSocketEvent socket)
    {
        if (socket.Kind is WebSocketEventKind.Text or WebSocketEventKind.Binary)
            Accepted(service.SendWebSocket(socket.Session, socket.Kind, socket.Data));
    }

    // A peer may disappear between dequeue and response. Never retry a write
    // against a closed exchange or repeat an upload on another request.
    private static bool Accepted(CoreStatus status) => status switch
    {
        CoreStatus.Ok => true,
        CoreStatus.StaleExchange => false,
        _ => throw new InvalidOperationException($"Response refused: {status}")
    };
}

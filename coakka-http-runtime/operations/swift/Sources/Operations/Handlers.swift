import CoAkkaHttp

final class Handlers {
    static let versionRoute: UInt64 = 6
    static let versionTwo: UInt64 = 7
    static let statusRoute = HttpRoute(routeID: 1, bindingID: 1, method: "GET", pattern: "/api/status")
    static let routes = [
        statusRoute,
        HttpRoute(
            routeID: 2, bindingID: 2, method: "PUT", pattern: "/upload",
            bodyPolicy: BufferedBodyPolicy(maxBodyBytes: 4096, acceptAbsent: true, acceptOther: true)),
        HttpRoute(routeID: 3, bindingID: 3, method: "GET", pattern: "/download"),
        HttpRoute(routeID: 4, bindingID: 4, method: "GET", pattern: "/events"),
        HttpRoute(routeID: 5, bindingID: 5, method: "GET", pattern: "/socket", webSocket: true),
        HttpRoute(routeID: versionRoute, bindingID: versionRoute, method: "GET", pattern: "/version"),
    ]

    private let service: HttpService
    private var pendingEvents: [Exchange] = []
    private var upload: [UInt8]?

    init(_ service: HttpService) {
        self.service = service
    }

    func receive(_ request: RequestEvent) throws {
        let exchange = request.exchange
        switch request.kind {
        case .request:
            try reply(request)
        case .responseWritable:
            // Write only once per stream. Each of the two HTTP/1.1 connections
            // can have at most one pending event on this serial reader.
            guard let index = pendingEvents.firstIndex(of: exchange) else { return }
            pendingEvents.remove(at: index)
            if try accepted(service.writeServerSentEvent(to: exchange, event: ServerSentEvent(data: "ready")))
            {
                try accepted(service.finishResponseStream(to: exchange))
            }
        case .cancelled, .terminal:
            pendingEvents.removeAll { $0 == exchange }
        default:
            break
        }
    }

    private func reply(_ request: RequestEvent) throws {
        let exchange = request.exchange
        func text(_ value: String) throws {
            try accepted(
                service.respond(
                    to: exchange, status: 200, body: Array(value.utf8),
                    headers: [HttpField("content-type", "text/plain; charset=utf-8")]))
        }

        // Use the binding captured by Core. Both implementations remain valid
        // while earlier requests complete across a live change.
        switch request.bindingID {
        case 1:
            try text("online")
        case 2:
            // The connector returns an owned copy bounded by the route policy.
            upload = request.body
            try accepted(service.respondWithoutBody(to: exchange, status: 204))
        case 3:
            if let upload {
                try accepted(
                    service.respond(
                        to: exchange, status: 200, body: upload,
                        headers: [HttpField("content-type", "application/octet-stream")]))
            } else {
                try accepted(service.respondWithoutBody(to: exchange, status: 404))
            }
        case 4:
            if try accepted(service.startServerSentEvents(to: exchange)) {
                pendingEvents.append(exchange)
            }
        case 5:
            try accepted(service.acceptWebSocket(exchange))
        case Self.versionRoute:
            try text("v1")
        case Self.versionTwo:
            try text("v2")
        default:
            throw SampleError.unexpected("Unknown binding: \(request.bindingID)")
        }
    }

    func echo(_ socket: WebSocketEvent) throws {
        if socket.kind == .text || socket.kind == .binary {
            try accepted(service.sendWebSocket(to: socket.session, kind: socket.kind, data: socket.data))
        }
    }

    // If a peer disconnects after an upload, never repeat the mutation.
    @discardableResult
    private func accepted(_ status: CoreStatus) throws -> Bool {
        if status == .staleExchange { return false }
        guard status == .ok else { throw status }
        return true
    }
}

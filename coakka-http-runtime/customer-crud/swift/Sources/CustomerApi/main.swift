import CoAkkaHttp
import Dispatch
import Foundation

#if canImport(Darwin)
    import Darwin
#else
    import Glibc
#endif

enum ServerError: Error {
    case usage
    case drainFailed(DrainState, CoreStatus)
}

struct Options {
    var port: UInt16 = 8080
    var database: String?

    init() throws {
        var arguments = CommandLine.arguments.dropFirst().makeIterator()
        while let key = arguments.next() {
            guard let value = arguments.next(), !value.isEmpty else { throw ServerError.usage }
            switch key {
            case "--port":
                guard let number = UInt16(value), !value.hasPrefix("+") else { throw ServerError.usage }
                port = number
            case "--db": database = value
            default: throw ServerError.usage
            }
        }
    }
}

func serve(_ service: HttpService, api: CustomerAPI) throws {
    // Signals request shutdown. The one reader finishes its current handler before draining.
    let shutdown = DispatchSemaphore(value: 0)
    let sources = [SIGINT, SIGTERM].map { number in
        signal(number, SIG_IGN)
        let source = DispatchSource.makeSignalSource(signal: number, queue: .global())
        source.setEventHandler { shutdown.signal() }
        source.resume()
        return source
    }
    defer {
        for source in sources {
            source.cancel()
        }
    }

    try service.start()
    let ready = "READY http://127.0.0.1:\(try service.port)\n"
    try FileHandle.standardOutput.write(contentsOf: Data(ready.utf8))

    while shutdown.wait(timeout: .now()) == .timedOut {
        guard let request = try service.take(timeoutMilliseconds: 250), request.kind == .request else {
            continue
        }
        let reply: BufferedReply
        do {
            reply = try api.handle(request)
        } catch is StorageError {
            reply = BufferedReply(
                status: 500, body: Array(#"{"error":"storage_error"}"#.utf8),
                headers: [HttpField("content-type", "application/json")])
        }

        let status: CoreStatus
        if reply.status == 204 {
            status = try service.respondWithoutBody(to: request.exchange, status: 204)
        } else {
            status = try service.respond(
                to: request.exchange, status: reply.status, body: reply.body, headers: reply.headers)
        }
        // A client can disconnect after a successful mutation. Never repeat it.
        guard status == .ok || status == .staleExchange else { throw status }
    }

    try service.beginDrain()
    let drain = try service.waitDrained(timeoutMilliseconds: 5000)
    try service.stop()
    guard drain.status == .ok, drain.state == .complete else {
        throw ServerError.drainFailed(drain.state, drain.status)
    }
}

func run() throws {
    let options = try Options()
    let repository: any CustomerRepository
    if let path = options.database {
        repository = try SQLiteCustomers(path: path)
    } else {
        repository = MemoryCustomers()
    }

    // Keep the database alive until the HTTP service has closed, including on startup failure.
    try withExtendedLifetime(repository) {
        let listener = HttpListener.standalone(protocol: .http11, address: "127.0.0.1", port: options.port)
        var mounts: [StaticMount] = []
        if let web = ProcessInfo.processInfo.environment["CUSTOMER_WEB"], !web.isEmpty {
            let root = URL(fileURLWithPath: web)
            mounts = [
                StaticMount(
                    urlPrefix: "/app", root: root.appendingPathComponent("app").path,
                    indexFile: "index.html", spaFallbackFile: "index.html", cacheControl: "no-cache"),
                StaticMount(
                    urlPrefix: "/assets", root: root.appendingPathComponent("assets").path,
                    cacheControl: "public, max-age=31536000, immutable"),
            ]
        }
        let service = try HttpService(listener: listener, routes: Operation.routes, staticMounts: mounts)
        do {
            try serve(service, api: CustomerAPI(customers: repository))
        } catch {
            try service.close()
            throw error
        }
        try service.close()
    }
}

do {
    try run()
    print("STOPPED")
} catch ServerError.usage {
    FileHandle.standardError.write(Data("Usage: CustomerApi [--port PORT] [--db PATH]\n".utf8))
    exit(2)
} catch {
    FileHandle.standardError.write(Data("Customer API failed: \(error)\n".utf8))
    exit(1)
}

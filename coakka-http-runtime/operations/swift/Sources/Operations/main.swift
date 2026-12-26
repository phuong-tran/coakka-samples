import CoAkkaHttp
import Foundation

#if canImport(Darwin)
    import Darwin
#else
    import Glibc
#endif

enum SampleError: Error {
    case usage
    case invalidCommand
    case unexpected(String)
    case operationAndClose(any Error, any Error)
}

func announce(_ text: String) {
    FileHandle.standardOutput.write(Data("\(text)\n".utf8))
}

let address = "127.0.0.1"

func makeService(root: URL, upstream: UInt16?) throws -> HttpService {
    var limits = HttpLimits()
    limits.maxConnections = 2
    guard let upstream else {
        let tls = Controls.identity(root: root, name: "a", generation: 1)
        return try HttpService(
            listener: .standalone(protocol: .http11, address: address, tls: tls),
            routes: [Handlers.statusRoute], limits: limits)
    }

    let endpoint = OutboundEndpoint(
        nodeID: "loopback", connectHost: address, connectPort: upstream, httpAuthority: "localhost")
    let origin = OutboundTarget(name: "origin", generation: 1, endpoints: [endpoint])
    let inspection = InspectionOptions(
        runtimeInstanceID: 1, runtimeGeneration: 1,
        bearerFile: root.appendingPathComponent("inspect.token").path, allowPlaintextLoopback: true)
    return try HttpService(
        listener: .standalone(protocol: .http11, address: address), routes: Handlers.routes,
        staticMounts: [StaticMount(urlPrefix: "/app", root: root.appendingPathComponent("public").path)],
        monitor: MonitorOptions(categories: .exchange),
        outbound: OutboundOptions(targets: [origin]), limits: limits,
        options: ServiceOptions(inspection: inspection))
}

// Keep the request reader responsive even when a pipe delivers only part of
// a command. No background reader retains the service during shutdown.
struct ConsoleInput {
    private var line: [UInt8] = []

    mutating func nextCommand() throws -> String? {
        var input = pollfd(fd: STDIN_FILENO, events: Int16(POLLIN), revents: 0)
        while true {
            let ready = poll(&input, 1, 0)
            if ready == 0 || (ready < 0 && errno == EINTR) { return nil }
            guard ready > 0 else { throw SampleError.invalidCommand }
            var byte: UInt8 = 0
            let count = read(STDIN_FILENO, &byte, 1)
            if count == 0 { return "stop" }
            if count < 0 && errno == EINTR { continue }
            guard count == 1, line.count < 32 else { throw SampleError.invalidCommand }
            if byte == 10 {
                defer { line.removeAll(keepingCapacity: true) }
                if line.last == 13 { line.removeLast() }
                return String(decoding: line, as: UTF8.self)
            }
            line.append(byte)
        }
    }
}

func serve(_ service: HttpService, root: URL, secure: Bool) throws {
    try service.start()
    guard try service.readLimits().maxConnections == 2 else {
        throw SampleError.unexpected("Unexpected connection limit")
    }
    let handlers = Handlers(service)
    let controls = try Controls(service, root: root, secure: secure)
    var input = ConsoleInput()
    let scheme = secure ? "https" : "http"
    announce("READY \(scheme)://\(address):\(try service.port)")

    while true {
        if let command = try input.nextCommand() {
            if command == "stop" { break }
            try controls.execute(command)
        }
        if let request = try service.take(timeoutMilliseconds: 25) {
            try handlers.receive(request)
        }
        if !secure, let socket = try service.takeWebSocket(timeoutMilliseconds: 0) {
            try handlers.echo(socket)
        }
    }

    try service.beginDrain()
    let drain = try service.waitDrained(timeoutMilliseconds: 5000)
    try service.stop()
    guard drain.state == .complete, drain.status == .ok else {
        throw SampleError.unexpected("Drain failed: \(drain)")
    }
}

func run() throws {
    let args = CommandLine.arguments
    let upstream: UInt16?
    if args.count == 3, args[1] == "secure" {
        upstream = nil
    } else if args.count == 4, args[1] == "serve", !args[3].hasPrefix("+"),
        let port = UInt16(args[3]), port > 0
    {
        upstream = port
    } else {
        throw SampleError.usage
    }

    let root = URL(fileURLWithPath: args[2], isDirectory: true)
    let service = try makeService(root: root, upstream: upstream)
    let outcome = Result { try serve(service, root: root, secure: upstream == nil) }
    do {
        try service.close()
    } catch {
        if case .failure(let primary) = outcome { throw SampleError.operationAndClose(primary, error) }
        throw error
    }
    try outcome.get()
}

do {
    try run()
    announce("STOPPED")
} catch SampleError.usage {
    FileHandle.standardError.write(Data("Usage: Operations serve ROOT UPSTREAM_PORT | secure ROOT\n".utf8))
    exit(2)
} catch {
    FileHandle.standardError.write(Data("Operations failed: \(error)\n".utf8))
    exit(1)
}

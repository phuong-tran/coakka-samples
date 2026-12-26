import CoAkkaRuntime
import Foundation

#if canImport(Darwin)
    import Darwin
#elseif canImport(Glibc)
    import Glibc
#endif

private let systemName = "warehouse-demo"
private let target = "warehouse.bin"
private let notification = "stock.changed:tea:7"

enum SampleError: Error {
    case unexpected(String)
    case operationAndClose(any Error, any Error)
}

// Close each opened host or lane on every path, preserving both errors if necessary.
func withClose(_ close: () throws -> Void, perform operation: () throws -> Void) throws {
    let result = Result(catching: operation)
    do {
        try close()
    } catch {
        if case .failure(let primary) = result {
            throw SampleError.operationAndClose(primary, error)
        }
        throw error
    }
    try result.get()
}

// Progress updates share a single budget across both ends of a lane.
struct LaneDeadline {
    private let expires = DispatchTime.now() + .seconds(8)

    func remainingMs() throws -> UInt32 {
        let now = DispatchTime.now()
        guard now < expires else { throw SampleError.unexpected("Lane operation timed out.") }
        return max(1, UInt32((expires.uptimeNanoseconds - now.uptimeNanoseconds) / 1_000_000))
    }
}

func announce(_ message: String) {
    FileHandle.standardOutput.write(Data("\(message)\n".utf8))
}

private func address(_ value: String) throws -> String {
    var ipv4 = in_addr()
    var ipv6 = in6_addr()
    guard inet_pton(AF_INET, value, &ipv4) == 1 || inet_pton(AF_INET6, value, &ipv6) == 1 else {
        throw SampleError.unexpected("Use a numeric IP address.")
    }
    return value
}

private func port(_ text: String) throws -> UInt16 {
    guard text.utf8.allSatisfy({ (48...57).contains($0) }), let value = UInt16(text), value > 0 else {
        throw SampleError.unexpected("Use a port in 1..65535.")
    }
    return value
}

private func serve(host: String, port: UInt16, label: String) throws {
    let worker = try RuntimeHost.start(
        ConnectorStartSpec(
            systemName: systemName, nodeID: "bin-\(label)",
            routes: [.local(target, port: port)],
            network: .networkNode(bindHost: host, bindPort: port, advertiseHost: host, advertisePort: port)))
    try withClose(worker.close) {
        try worker.registerPayloadHandler(target) { request in
            if request == Data("locate".utf8) { return Data(label.utf8) }
            guard request == Data(notification.utf8) else { return Data("unknown".utf8) }
            // Acknowledge the application notification after recording it.
            announce("RECEIVED \(notification)")
            return Data("recorded".utf8)
        }
        announce("READY \(host):\(port)")
        _ = readLine()
    }
    announce("STOPPED")
}

private func call(host: String, port: UInt16, publish: Bool) throws {
    let client = try RuntimeHost.start(
        ConnectorStartSpec(
            systemName: systemName, nodeID: "store-client",
            routes: [.remote(target, host: host, port: port)],
            network: .outboundOnly()))
    try withClose(client.close) {
        let payload = Data((publish ? notification : "locate").utf8)
        let reply = try client.askPayload(source: "store", target: target, payload: payload, timeoutMs: 3_000)
        if publish {
            guard reply == Data("recorded".utf8) else {
                throw SampleError.unexpected("Notification was not acknowledged.")
            }
        } else {
            guard reply == Data("A".utf8) || reply == Data("B".utf8) else {
                throw SampleError.unexpected("Expected bin A or B.")
            }
            announce("BIN \(String(decoding: reply, as: UTF8.self))")
        }
    }
}

@main
enum Operations {
    static func main() {
        let args = CommandLine.arguments
        guard args.count >= 2 else { usage() }
        let mode = args[1]
        do {
            switch (mode, args.count) {
            case ("worker", 5) where ["A", "B"].contains(args[4]):
                try serve(host: address(args[2]), port: port(args[3]), label: args[4])
                return
            case ("client", 4), ("publish", 4):
                try call(host: address(args[2]), port: port(args[3]), publish: mode == "publish")
                if mode == "client" { return }
            case ("reload", 4), ("replicas", 4):
                throw SampleError.unexpected("Use a routing peer for \(mode) with CoAkkaRuntime 3.4.1.")
            case ("file", 4):
                try Files.transfer(root: URL(fileURLWithPath: args[2]), expectedHex: args[3])
            case ("pressure", 3):
                try Files.pressure(root: URL(fileURLWithPath: args[2]))
            case ("stream", 2):
                try Streams.run()
            default:
                usage()
            }
            announce("PASS \(mode)")
        } catch {
            FileHandle.standardError.write(Data("\(error)\n".utf8))
            exit(1)
        }
    }

    static func usage() -> Never {
        let usage =
            "Usage: Operations worker HOST PORT A|B | (client|publish) HOST PORT | file ROOT SHA256HEX | pressure ROOT | stream"
        FileHandle.standardError.write(Data("\(usage)\n".utf8))
        exit(2)
    }
}

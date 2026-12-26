import CoAkkaRuntime
import Foundation

private let systemName = "stock-demo"
private let target = "inventory.stock"
private let address = "127.0.0.1"
private let source = "store"

private enum SampleError: Error {
    case unexpectedReply(String)
    case operationAndClose(any Error, any Error)
}

private enum Mode: String {
    case local, miss, client, worker, unavailable, deadline
    case slowWorker = "slow-worker"

    var isWorker: Bool { self == .worker || self == .slowWorker }
    var isLocal: Bool { self == .local || self == .miss }

    func start(port: UInt16) throws -> RuntimeHost {
        if isLocal {
            return try RuntimeHost.startLocal(systemName: systemName, target: target, nodeID: "stock-client")
        }
        if isWorker {
            return try RuntimeHost.start(
                ConnectorStartSpec(
                    systemName: systemName, nodeID: "stock-worker",
                    routes: [.local(target, port: port)],
                    network: .networkNode(
                        bindHost: address, bindPort: port, advertiseHost: address, advertisePort: port)))
        }
        return try RuntimeHost.start(
            ConnectorStartSpec(
                systemName: systemName, nodeID: "stock-client",
                routes: [.remote(target, host: address, port: port)],
                network: .outboundOnly()))
    }
}

// Write status lines immediately even when another process reads them over a pipe.
private func announce(_ message: String) {
    FileHandle.standardOutput.write(Data("\(message)\n".utf8))
}

private func registerInventory(_ host: RuntimeHost, slow: Bool) throws {
    try host.registerPayloadHandler(target) { request in
        if slow {
            // Only this fixture delays work beyond the caller's 350 ms wait.
            announce("HANDLING")
            Thread.sleep(forTimeInterval: 1.2)
        }
        return request == Data("sku:tea".utf8) ? Data("available:7".utf8) : Data("unknown-sku".utf8)
    }
}

private func checkReply(_ host: RuntimeHost, sku: String, expected: String) throws {
    let reply = try host.askPayload(
        source: source, target: target, payload: Data(sku.utf8), timeoutMs: 3_000)
    guard reply == Data(expected.utf8) else { throw SampleError.unexpectedReply(sku) }
}

private func checkFailure(_ host: RuntimeHost, mode: Mode) throws {
    let destination = mode == .miss ? "inventory.missing" : target
    let waitMs: UInt32 = mode == .deadline ? 350 : 3_000
    do {
        _ = try host.askPayload(
            source: source, target: destination, payload: Data("sku:tea".utf8), timeoutMs: waitMs)
        throw SampleError.unexpectedReply(mode.rawValue)
    } catch RuntimeError.deadletter(let letter) {
        // Compare Core's stable reason codes, never the diagnostic text.
        let expected =
            switch mode {
            case .miss: letter.reasonCode == 2  // Route miss
            case .unavailable: [7, 10, 11].contains(letter.reasonCode)  // Transport, endpoint, timeout
            case .deadline: letter.reasonCode == 11  // Remote reply timeout
            default: false
            }
        guard expected, letter.originalTarget == destination else { throw RuntimeError.deadletter(letter) }
        announce("\(letter.reason) (\(letter.reasonCode)) target=\(destination)")
    } catch RuntimeError.timeout(let messageID) where mode == .deadline || mode == .unavailable {
        // A caller timeout leaves the worker's eventual outcome unknown.
        announce("timeout target=\(destination) waitMs=\(waitMs) request=\(messageID)")
    }
}

private func run(mode: Mode, port: UInt16) throws {
    let host = try mode.start(port: port)
    let operation = Result {
        if mode.isWorker || mode == .local {
            try registerInventory(host, slow: mode == .slowWorker)
        }
        switch mode {
        case .worker, .slowWorker:
            announce("READY \(address):\(port)")
            _ = readLine()
        case .local, .client:
            try checkReply(host, sku: "sku:tea", expected: "available:7")
            try checkReply(host, sku: "sku:ink", expected: "unknown-sku")
        case .miss, .unavailable, .deadline:
            try checkFailure(host, mode: mode)
        }
    }

    // A throwing close must preserve a failure from the operation too.
    do {
        try host.close()
    } catch {
        if case .failure(let primary) = operation { throw SampleError.operationAndClose(primary, error) }
        throw error
    }
    try operation.get()
    switch mode {
    case .worker, .slowWorker: announce("STOPPED")
    case .local, .client: announce("PASS stock")
    default: announce("PASS \(mode.rawValue)")
    }
}

@main
enum StockCheck {
    static func main() {
        let args = CommandLine.arguments
        guard args.count >= 2, let mode = Mode(rawValue: args[1]) else { usage() }
        var port: UInt16 = 0
        if mode.isLocal {
            guard args.count == 2 else { usage() }
        } else {
            guard args.count == 3, args[2].utf8.allSatisfy({ (48...57).contains($0) }),
                let value = UInt16(args[2]), value > 0
            else { usage() }
            port = value
        }
        do {
            try run(mode: mode, port: port)
        } catch {
            FileHandle.standardError.write(Data("\(error)\n".utf8))
            exit(1)
        }
    }

    static func usage() -> Never {
        let usage = "Usage: StockCheck local | miss | (client|worker|slow-worker|unavailable|deadline) PORT"
        FileHandle.standardError.write(Data("\(usage)\n".utf8))
        exit(2)
    }
}

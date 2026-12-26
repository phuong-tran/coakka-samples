import CoAkkaRuntime
import Foundation

enum Files {
    private static func receiveSpec(path: String, size: UInt64, digest: Data) -> FileReceiveSpec {
        FileReceiveSpec(
            transferID: UUID().uuidString, authorizationToken: UUID().uuidString,
            destinationPath: path, expectedSize: size, expectedSHA256: digest)
    }

    private static func openReceiver(capacity: Int = 0) throws -> FileLane {
        var config = FileLaneConfig()
        config.flags = [.receiver]
        config.queueCapacity = capacity
        return try FileLane.openOwned(
            config, owner: LaneOwnerConfig(ownerInstanceID: "warehouse", advertisedHost: "127.0.0.1"))
    }

    static func transfer(root: URL, expectedHex: String) throws {
        let source = root.appendingPathComponent("input.bin").path
        let output = root.appendingPathComponent("output.bin").path
        let rejected = root.appendingPathComponent("rejected.bin").path
        guard !FileManager.default.fileExists(atPath: output),
            !FileManager.default.fileExists(atPath: rejected)
        else {
            throw SampleError.unexpected("Use a fresh directory with just input.bin.")
        }

        let input = try FileLane.sha256(path: source)
        let hex = input.sha256.map { String(format: "%02x", $0) }.joined()
        guard input.size == 65_537, hex == expectedHex else {
            throw SampleError.unexpected("Unexpected input size or digest.")
        }

        let receiver = try openReceiver()
        try withClose(receiver.close) {
            var config = FileLaneConfig()
            config.flags = [.sender]
            let sender = try FileLane.open(config)
            try withClose(sender.close) {
                let deadline = LaneDeadline()
                func submit(_ spec: FileReceiveSpec) throws -> FileTransferSnapshot {
                    let grant = try receiver.prepareReceiveGrant(spec)
                    try sender.submitSend(grant.sendSpec(sourcePath: source, timeoutMs: 3_000))
                    return try wait(sender, spec.transferID, .send, deadline)
                }

                let accepted = receiveSpec(path: output, size: input.size, digest: input.sha256)
                let sent = try submit(accepted)
                guard sent.succeeded else {
                    throw SampleError.unexpected("Send failed: \(sent.result)")
                }
                let received = try wait(receiver, accepted.transferID, .receive, deadline)
                guard received.succeeded else {
                    throw SampleError.unexpected("Receive failed: \(received.result)")
                }
                guard try FileLane.sha256(path: output) == input else {
                    throw SampleError.unexpected("Published file differs from input.")
                }
                try sender.forget(accepted.transferID, direction: .send)
                try receiver.forget(accepted.transferID, direction: .receive)

                // The sender checks source identity before contacting the prepared receiver.
                var wrong = input.sha256
                wrong[0] ^= 1
                let mismatch = receiveSpec(path: rejected, size: input.size, digest: wrong)
                let failure = try submit(mismatch)
                guard failure.state == .failed, failure.result == .sourceChanged else {
                    throw SampleError.unexpected("Expected digest refusal, got \(failure.result).")
                }
                try sender.forget(mismatch.transferID, direction: .send)
                try cancelReceive(receiver, mismatch.transferID, deadline)
                guard !FileManager.default.fileExists(atPath: rejected) else {
                    throw SampleError.unexpected("Unexpected output for refused transfer.")
                }
                announce("Digest mismatch: \(failure.result)")
            }
        }
    }

    static func pressure(root: URL) throws {
        let receiver = try openReceiver(capacity: 1)
        try withClose(receiver.close) {
            let deadline = LaneDeadline()
            func slot(_ name: String) -> FileReceiveSpec {
                receiveSpec(path: root.appendingPathComponent(name).path, size: 1, digest: Data(count: 32))
            }

            let first = slot("first")
            try receiver.prepareReceive(first)
            do {
                try receiver.prepareReceive(slot("overflow"))
                throw SampleError.unexpected("A second receive exceeded the requested capacity.")
            } catch RuntimeError.nativeStatus(let status, _) where status == CoAkkaStatus.wouldBlock.rawValue
            {
                let stats = try receiver.stats()
                announce(
                    "status=\(status) capacity=\(stats.queueCapacity) prepared=\(stats.preparedReceives)")
                guard stats.queueCapacity == 1, stats.preparedReceives == 1, stats.retainedRecords == 1 else {
                    throw SampleError.unexpected("Unexpected receive admission state.")
                }
            }

            try cancelReceive(receiver, first.transferID, deadline)
            let next = slot("next")
            try receiver.prepareReceive(next)
            try cancelReceive(receiver, next.transferID, deadline)
            guard try receiver.stats().retainedRecords == 0 else {
                throw SampleError.unexpected("Canceled receives still retained.")
            }
        }
    }

    private static func cancelReceive(_ lane: FileLane, _ id: String, _ deadline: LaneDeadline) throws {
        guard try lane.transfer(id, direction: .receive).state == .prepared else {
            throw SampleError.unexpected("Expected a prepared receive.")
        }
        try lane.cancel(id, direction: .receive)
        let canceled = try wait(lane, id, .receive, deadline)
        guard canceled.state == .canceled, canceled.result == .canceledByHost else {
            throw SampleError.unexpected("Unexpected cancellation: \(canceled.result)")
        }
        try lane.forget(id, direction: .receive)
    }

    private static func wait(
        _ lane: FileLane, _ id: String, _ direction: FileTransferDirection,
        _ deadline: LaneDeadline
    ) throws -> FileTransferSnapshot {
        var sequence: UInt64 = 0
        while true {
            let snapshot = try lane.waitTransfer(
                id, direction: direction, afterSequence: sequence, timeoutMs: deadline.remainingMs())
            if snapshot.terminal { return snapshot }
            sequence = snapshot.updateSequence
        }
    }
}

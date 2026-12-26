import CoAkkaRuntime
import Foundation

enum Streams {
    static func run() throws {
        var outgoing = StreamLaneConfig()
        outgoing.flags = [.publisher]
        let publisher = try StreamLane.openOwned(
            outgoing, owner: LaneOwnerConfig(ownerInstanceID: "warehouse", advertisedHost: "127.0.0.1"))
        try withClose(publisher.close) {
            var incoming = StreamLaneConfig()
            incoming.flags = [.subscriber]
            let subscriber = try StreamLane.open(incoming)
            try withClose(subscriber.close) {
                let deadline = LaneDeadline()
                let frames = Frames()
                let grant = try publisher.preparePublishGrant(session { frames.produce($0) })
                try subscriber.subscribe(
                    grant.subscribeSpec(initialWindowBytes: 4096, timeoutMs: 3_000) { data, _ in
                        frames.consume(data)
                    })

                let sent = try wait(publisher, grant.sessionID, .publish, deadline)
                let received = try wait(subscriber, grant.sessionID, .subscribe, deadline)
                guard sent.succeeded, received.succeeded, sent.frames == 3, received.frames == 3 else {
                    throw SampleError.unexpected(
                        "Unexpected stream terminal: \(sent.result), \(received.result)")
                }
                try frames.verify()
                try publisher.forget(grant.sessionID, direction: .publish)
                try subscriber.forget(grant.sessionID, direction: .subscribe)

                // No subscriber connects to this second session.
                let pending = session { _ in .end }
                try publisher.preparePublish(pending)
                guard try publisher.session(pending.sessionID, direction: .publish).state == .prepared else {
                    throw SampleError.unexpected("Expected a prepared publisher.")
                }
                try publisher.cancel(pending.sessionID, direction: .publish)
                let canceled = try wait(publisher, pending.sessionID, .publish, deadline)
                guard canceled.state == .canceled, canceled.result == .canceledByHost else {
                    throw SampleError.unexpected("Unexpected cancellation: \(canceled.result)")
                }
                try publisher.forget(pending.sessionID, direction: .publish)
            }
        }
    }

    private static func session(_ source: @escaping StreamSource) -> StreamPublishSpec {
        StreamPublishSpec(
            sessionID: UUID().uuidString, authorizationToken: UUID().uuidString,
            formatID: 1, maxFrameBytes: 1024, source: source)
    }

    private static func wait(
        _ lane: StreamLane, _ id: String, _ direction: StreamDirection,
        _ deadline: LaneDeadline
    ) throws -> StreamSessionSnapshot {
        var sequence: UInt64 = 0
        while true {
            let snapshot = try lane.waitSession(
                id, direction: direction, afterSequence: sequence, timeoutMs: deadline.remainingMs())
            if snapshot.terminal { return snapshot }
            sequence = snapshot.updateSequence
        }
    }
}

// Lane callbacks can run on different threads. Only the counters are mutable, both under lock.
// Each buffer belongs to its callback and is consumed before returning.
private final class Frames: @unchecked Sendable {
    private let lock = NSLock()
    private let expected = ["frame-1", "frame-2", "frame-3"].map { Data($0.utf8) }
    private var produced = 0
    private var consumed = 0

    func produce(_ destination: UnsafeMutableRawBufferPointer) -> StreamSourceResult {
        lock.lock()
        defer { lock.unlock() }
        guard produced < expected.count else { return .end }
        let frame = expected[produced]
        guard destination.count >= frame.count else { return .end }
        let count = frame.copyBytes(to: destination.bindMemory(to: UInt8.self))
        guard count == frame.count else { return .end }
        produced += 1
        return .frame(size: frame.count)
    }

    func consume(_ data: UnsafeRawBufferPointer) -> StreamConsumerDecision {
        lock.lock()
        defer { lock.unlock() }
        guard consumed < expected.count, data.elementsEqual(expected[consumed]) else { return .stop }
        consumed += 1
        return .continue
    }

    func verify() throws {
        lock.lock()
        defer { lock.unlock() }
        guard produced == expected.count, consumed == expected.count else {
            throw SampleError.unexpected("Expected three frames in order.")
        }
    }
}

import CoAkkaHttp
import Foundation

final class Controls {
    private let service: HttpService
    private let root: URL
    private let secure: Bool
    private let initial: RouteSnapshot
    private var activation: UInt64 = 0

    init(_ service: HttpService, root: URL, secure: Bool) throws {
        self.service = service
        self.root = root
        self.secure = secure
        self.initial = try service.readRoutes()
    }

    static func identity(root: URL, name: String, generation: UInt64) -> TlsOptions {
        let directory = root.appendingPathComponent(name)
        return TlsOptions(
            credentialID: name, generation: generation,
            certificateChainFile: directory.appendingPathComponent("server.pem").path,
            privateKeyFile: directory.appendingPathComponent("server.key").path,
            clientTrustRootsFile: directory.appendingPathComponent("ca.pem").path)
    }

    func execute(_ command: String) throws {
        switch (secure, command) {
        case (true, "rotate"):
            let credentials = Self.identity(root: root, name: "b", generation: 2)
            let update = TlsReloadRequest(
                expectedGeneration: 1, security: .mutualTls, credentials: credentials)
            let outcome = try service.reloadTls(update)
            guard outcome.changed, outcome.reason == .applied, outcome.effective.generation == 2,
                outcome.effective.security == .mutualTls, outcome.effective.credentialID == "b"
            else {
                throw SampleError.unexpected("Failed rotation: \(outcome.reason)")
            }
            announce("ROTATED")
        case (false, "fetch"):
            try fetch()
        case (false, "stats"):
            let health = try service.readHealth()
            let stats = try service.readMonitor()
            guard health.ready, stats.collecting else {
                throw SampleError.unexpected("Service or monitor is not ready")
            }
            announce("admitted=\(stats.admittedRequests) completed=\(stats.completed) failed=\(stats.failed)")
            announce("STATS ready")
        case (false, "switch"):
            try switchVersion()
        default:
            throw SampleError.invalidCommand
        }
    }

    private func switchVersion() throws {
        guard let route = initial.routes.first(where: { $0.routeID == Handlers.versionRoute }) else {
            throw SampleError.unexpected("Missing version route")
        }
        // Use a new activation ID and the original revision. Repeating the
        // first activation ID would ask Core to replay the accepted result.
        activation += 1
        let intent = RebindRequest(
            activationID: activation, expectedRouteGeneration: initial.identity.routeGeneration,
            routeID: route.routeID, expectedBindingRevision: route.bindingRevision,
            newBindingID: Handlers.versionTwo)
        let result = try service.rebindHandler(intent)
        if activation == 1, result.code == .applied, result.changed,
            result.effectiveBindingID == Handlers.versionTwo
        {
            announce("SWITCHED")
        } else if activation > 1, result.code == .revisionMismatch, !result.changed {
            announce("STALE")
        } else {
            throw SampleError.unexpected("Unexpected rebind outcome: \(result.code)")
        }
    }

    private func fetch() throws {
        let request = OutboundRequest(
            logicalTarget: "origin", method: "GET", target: "/source", timeoutMilliseconds: 2500)
        let call = try service.submitOutbound(request)
        guard let result = try service.takeOutbound(timeoutMilliseconds: 3500),
            result.call == call, result.logicalTarget == "origin"
        else {
            throw SampleError.unexpected("Missing or mismatched outbound terminal")
        }
        if result.reason == .response, result.responseStatus == 200, result.body == Array("origin".utf8) {
            announce("FETCH origin")
            return
        }
        guard result.reason == .providerFailure || result.reason == .deadlineExceeded else {
            throw SampleError.unexpected(
                "Unexpected origin result: \(result.reason) HTTP \(result.responseStatus)")
        }
        announce(
            "reason=\(result.reason.rawValue) phase=\(result.phase.rawValue) provider=\(result.providerCode)")
        announce("FETCH failed")
    }
}

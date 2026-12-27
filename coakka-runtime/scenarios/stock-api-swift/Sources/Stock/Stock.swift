import CoAkkaHttp
import CoAkkaLogger
import CoAkkaRuntime
import Foundation

struct SampleFailure: Error, CustomStringConvertible {
  let description: String

  init(_ message: String) {
    description = message
  }
}

// Release every acquired owner, preserving an earlier failure if cleanup fails too.
func using<T>(_ value: T, close: (T) throws -> Void, body: (T) throws -> Void) throws {
  var failure: Error?
  do {
    try body(value)
  } catch {
    failure = error
  }
  do {
    try close(value)
  } catch {
    if let failure {
      throw SampleFailure("\(failure). Cleanup also failed: \(error)")
    }
    throw error
  }
  if let failure { throw failure }
}

@main
enum Stock {
  static let lookup = "inventory.lookup"
  static let missing = "inventory.missing"

  static func main() {
    do {
      try run()
    } catch {
      FileHandle.standardError.write(Data("Stock: \(error)\n".utf8))
      exit(EXIT_FAILURE)
    }
  }

  static func run() throws {
    let arguments = Array(CommandLine.arguments.dropFirst())
    guard arguments.isEmpty || arguments == ["--failures"] else {
      throw SampleFailure("Usage: Stock [--failures]")
    }
    let failures = !arguments.isEmpty
    let spec = LoggerSpec(systemName: "stock-api", queueCapacity: 2, minLevel: .info)
    try using(
      Logger.start(spec: spec), close: { try $0.close() },
      body: { logger in
        let worker = try RuntimeHost.startLocal(systemName: "inventory", target: lookup)
        try using(
          worker, close: { try $0.close() },
          body: { host in
            try host.registerPayloadHandler(lookup) { sku in
              Data((sku == Data("tea".utf8) ? "7" : "unknown").utf8)
            }
            let service = try listener(failures: failures)
            try using(
              service, close: { try $0.close() },
              body: { http in
                try http.start()
                try using(http, close: finish) { running in
                  try checkRequests(running, host, logger, failures: failures)
                }
              })
            try checkResults(host, logger, failures: failures)
          })
      })
  }

  static func listener(failures: Bool) throws -> HttpService {
    var routes = [HttpRoute(routeID: 1, bindingID: 1, method: "POST", pattern: "/stock")]
    if failures {
      routes.append(HttpRoute(routeID: 2, bindingID: 2, method: "POST", pattern: "/stock/missing"))
    }
    var limits = HttpLimits()
    limits.maxRequestBodyBytes = 64
    return try HttpService(
      listener: .standalone(protocol: .http11, address: "127.0.0.1", port: 0),
      routes: routes, limits: limits)
  }

  static func finish(_ service: HttpService) throws {
    try using(
      service, close: { try $0.stop() },
      body: { running in
        try running.beginDrain()
        let result = try running.waitDrained(timeoutMilliseconds: 5000)
        guard result.state == .complete && result.status == .ok else {
          throw SampleFailure("HTTP drain failed: \(result.state) \(result.status)")
        }
      })
  }

  static func handle(
    _ request: RequestEvent, service: HttpService, host: RuntimeHost, logger: Logger
  ) throws {
    let target = request.bindingID == 2 ? missing : lookup
    let id = UUID().uuidString.lowercased()
    let status: UInt32
    let body: String
    do {
      let reply = try host.askPayload(
        source: "stock-api", target: target, payload: Data(request.body), timeoutMs: 1000)
      body = String(decoding: reply, as: UTF8.self)
      status = body == "unknown" ? 404 : 200
    } catch RuntimeError.deadletter(let failure)
      where failure.reason == "route_miss" && failure.originalTarget == target
    {
      body = "unavailable"
      status = 503
    }
    // A rejected write leaves the lookup intact. Use Logger's counters to
    // distinguish pressure from filtering, since either can return nil.
    let message = #"{"requestId":"\#(id)","status":\#(status)}"#
    try logger.info("stock.lookup", message)
    let result = try service.respond(
      to: request.exchange, status: status, body: Array(body.utf8),
      headers: [HttpField("content-type", "text/plain"), HttpField("x-correlation-id", id)])
    guard result == .ok else { throw SampleFailure("HTTP response refused: \(result)") }
  }
}

import CoAkkaHttp
import CoAkkaLogger
import CoAkkaRuntime
import Foundation
import struct os.OSAllocatedUnfairLock

private struct Reply: Sendable {
  let status: Int
  let body: Data
  let id: String?
}

extension Stock {
  static func checkRequests(
    _ http: HttpService, _ host: RuntimeHost, _ logger: Logger, failures: Bool
  ) throws {
    let client = URLSession(configuration: .ephemeral)
    defer { client.invalidateAndCancel() }
    let port = try http.port
    var handled = 0
    var ids = Set<String>()

    func post(_ sku: String, _ status: Int, _ expected: String, path: String = "/stock") throws {
      guard let url = URL(string: "http://127.0.0.1:\(port)\(path)") else {
        throw SampleFailure("Invalid loopback address")
      }
      var request = URLRequest(url: url, timeoutInterval: 4)
      request.httpMethod = "POST"
      request.httpBody = Data(sku.utf8)
      request.setValue("text/plain", forHTTPHeaderField: "Content-Type")

      // Only the client completion crosses queues. The current thread
      // owns the HTTP event loop, worker and manual log reads.
      let result = OSAllocatedUnfairLock<Result<Reply, Error>?>(initialState: nil)
      let task = client.dataTask(with: request) { data, response, error in
        let received = Result<Reply, Error> {
          if let error { throw error }
          guard let http = response as? HTTPURLResponse, let data else {
            throw SampleFailure("Missing HTTP response")
          }
          return Reply(
            status: http.statusCode, body: data,
            id: http.value(forHTTPHeaderField: "x-correlation-id"))
        }
        result.withLock { $0 = received }
      }
      task.resume()
      defer { task.cancel() }
      let deadline = ContinuousClock.now + .seconds(5)
      while result.withLock({ $0 == nil }) {
        guard ContinuousClock.now < deadline else {
          throw SampleFailure("Client deadline exceeded")
        }
        if let event = try http.take(timeoutMilliseconds: 20), event.kind == .request {
          handled += 1
          try handle(event, service: http, host: host, logger: logger)
        }
      }
      guard let reply = try result.withLock({ try $0?.get() }),
        reply.status == status, reply.body == Data(expected.utf8)
      else { throw SampleFailure("Unexpected response, expected \(status) \(expected)") }

      if status == 413 {
        guard reply.id == nil && handled == 0 else {
          throw SampleFailure("Oversized request reached handler")
        }
        print("HTTP oversized 413")
      } else {
        guard let id = reply.id, UUID(uuidString: id) != nil, ids.insert(id).inserted else {
          throw SampleFailure("Missing or duplicate correlation ID")
        }
        print("HTTP", sku, reply.status, expected, id)
      }
    }

    if failures {
      try post(String(repeating: "x", count: 65), 413, "request body too large\n")
      try post("tea", 503, "unavailable", path: "/stock/missing")
    } else {
      try post("tea", 200, "7")
      try post("ink", 404, "unknown")
      try post("tea", 200, "7")
      try readOne(logger)
    }
    try post("tea", 200, "7")
  }

  static func readOne(_ logger: Logger) throws {
    guard let entry = try logger.awaitNext(timeoutMs: 1000), entry.level == .info,
      entry.category == "stock.lookup"
    else { throw SampleFailure("Missing stock record") }
    print("LOG", entry.message)
  }

  static func checkResults(_ host: RuntimeHost, _ logger: Logger, failures: Bool) throws {
    let facts = host.clientStats()
    let stats = try host.stats()
    guard facts.matchedResponses == (failures ? 1 : 4),
      facts.matchedDeadletters == (failures ? 1 : 0),
      stats.routeMissCount == (failures ? 1 : 0)
    else { throw SampleFailure("Unexpected worker outcomes") }
    try readOne(logger)
    try readOne(logger)
    let counts = try logger.stats()
    guard counts.queueDepth == 0, counts.emittedCount == (failures ? 2 : 3),
      counts.deliveredCount == counts.emittedCount, counts.droppedCount == (failures ? 0 : 1)
    else { throw SampleFailure("Unexpected log counts") }
    print(
      "Logger emitted=\(counts.emittedCount) delivered=\(counts.deliveredCount) dropped=\(counts.droppedCount)"
    )
  }
}

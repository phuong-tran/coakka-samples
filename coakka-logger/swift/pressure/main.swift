import CoAkkaLogger
import SampleSupport

let category = "samples.logger.swift.pressure"
let spec = LoggerSpec(
  systemName: "swift-logger-pressure", queueCapacity: 2, messageCapacity: 256, minLevel: .info)

try withLogger(spec) { logger in
  do {
    _ = try logger.info(category, String(repeating: "x", count: 257))
    throw SampleFailure("Expected an oversized record refusal")
  } catch CoAkkaLoggerError.nativeStatus(_, _, let name) where name == "record_too_large" {
    print("coakka_logger_oversized status=\(name)")
  }

  // Both filtering and pressure can yield nil. Only pressure increments dropped.
  let filtered = try logger.debug(category, "filtered")
  let before = try logger.stats()
  guard filtered == nil, before.droppedCount == 0, before.emittedCount == 0 else {
    throw SampleFailure("Unexpected counters before filling the queue")
  }

  var accepted: [(UInt64, String)] = []
  for index in 0..<8 {
    let message = #"{"event":"pressure","index":\#(index)}"#
    if let sequence = try logger.info(category, message) {
      accepted.append((sequence, message))
    }
  }
  let full = try logger.stats()
  guard accepted.count == 2, full.queueDepth == 2, full.queueHighWatermark == 2,
    full.queueCapacity == 2, full.droppedCount == 6
  else { throw SampleFailure("Expected two accepted and six dropped records") }

  for (sequence, message) in accepted {
    guard let record = try logger.poll(), record.sequence == sequence,
      record.level == .info, record.category == category, record.message == message
    else { throw SampleFailure("Unexpected queue contents or order") }
  }
  let stats = try logger.stats()
  guard stats.emittedCount == 2, stats.deliveredCount == 2,
    stats.droppedCount == 6, stats.queueDepth == 0
  else { throw SampleFailure("Unexpected counters after drain") }

  print(
    "coakka_logger_pressure attempts=8 accepted=\(accepted.count) rejected=\(stats.droppedCount) capacity=\(stats.queueCapacity) highWatermark=\(stats.queueHighWatermark)"
  )
  print(
    "coakka_logger_stats emitted=\(stats.emittedCount) delivered=\(stats.deliveredCount) dropped=\(stats.droppedCount)"
  )
}

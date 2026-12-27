import CoAkkaLogger
import SampleSupport

let info = try Logger.readInfo()
let category = "samples.logger.swift.basic"
let message = #"{"event":"hello","language":"swift"}"#

try withLogger(LoggerSpec(systemName: "swift-logger-basic", minLevel: .info)) { logger in
  guard let sequence = try logger.info(category, message),
    let record = try logger.awaitNext(timeoutMs: 1000),
    record.sequence == sequence, record.level == .info,
    record.category == category, record.message == message
  else { throw SampleFailure("Missing or incorrect INFO record") }

  let stats = try logger.stats()
  guard stats.emittedCount == 1, stats.deliveredCount == 1,
    stats.droppedCount == 0, stats.queueDepth == 0
  else { throw SampleFailure("Unexpected Logger counters") }

  print(
    "coakka_logger_info abi=\(info.abiVersion) version=\(info.runtimeVersion) git=\(info.gitCommit)"
  )
  print(
    "coakka_logger_record sequence=\(sequence) level=\(record.levelName) category=\(record.category) message=\(record.message)"
  )
  print(
    "coakka_logger_stats emitted=\(stats.emittedCount) delivered=\(stats.deliveredCount) dropped=\(stats.droppedCount)"
  )
}

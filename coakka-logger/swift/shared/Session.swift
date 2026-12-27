import CoAkkaLogger

public struct SampleFailure: Error {
  let reason: String

  public init(_ reason: String) {
    self.reason = reason
  }
}

// Always attempt close and keep both failures visible if the check also failed.
public func withLogger(_ spec: LoggerSpec, run: (Logger) throws -> Void) throws {
  let logger = try Logger.start(spec: spec)
  do {
    try run(logger)
  } catch let operation {
    do {
      try logger.close()
    } catch {
      throw SampleFailure("\(operation). Close failed: \(error)")
    }
    throw operation
  }
  try logger.close()
}

import { BunLogger, CoakkaLoggerLevel, CoakkaLoggerStatus, LoggerStatusError } from "coakka-logger-bun";

const attempts = 8;
const category = "samples.logger.bun.pressure";
const logger = BunLogger.start({
  systemName: "bun-pressure-logger",
  queueCapacity: 2,
  messageCapacity: 256,
  minLevel: CoakkaLoggerLevel.INFO,
});

try {
  // A size refusal and a filtered write must not count as a full queue.
  try {
    logger.info(category, "x".repeat(257));
    throw new Error("Expected RECORD_TOO_LARGE");
  } catch (error) {
    if (!(error instanceof LoggerStatusError) || error.status !== CoakkaLoggerStatus.RECORD_TOO_LARGE) {
      throw error;
    }
  }
  const filtered = logger.debug(category, "filtered");
  const initial = logger.stats();
  if (filtered !== null || initial.emittedCount !== 0 || initial.droppedCount !== 0) {
    throw new Error("Unexpected Logger state before pressure");
  }

  const pending = [];
  let rejected = 0;
  for (let index = 0; index < attempts; index += 1) {
    const message = JSON.stringify({ event: "pressure", index });
    try {
      const sequence = logger.info(category, message);
      if (sequence == null) throw new Error("Unexpected INFO filter");
      pending.push({ sequence, message });
    } catch (error) {
      if (!(error instanceof LoggerStatusError) || error.status !== CoakkaLoggerStatus.QUEUE_FULL) {
        throw error;
      }
      rejected += 1;
    }
  }

  const accepted = pending.length;
  const beforeDrain = logger.stats();
  if (accepted !== 2 || rejected !== 6 || beforeDrain.queueDepth !== 2 || beforeDrain.queueHighWatermark !== 2) {
    throw new Error("Expected two admissions and six queue refusals");
  }
  for (const { sequence, message } of pending) {
    const record = logger.poll();
    if (record?.sequence !== sequence || record.category !== category || record.message !== message) {
      throw new Error("Unexpected record or read order");
    }
  }
  const afterDrain = logger.stats();
  if (afterDrain.queueDepth !== 0 || afterDrain.emittedCount !== accepted ||
      afterDrain.deliveredCount !== accepted || afterDrain.droppedCount !== rejected) {
    throw new Error("Unexpected counters after drain");
  }

  console.log(
    `coakka_logger_pressure attempts=${attempts} accepted=${accepted} rejected=${rejected} ` +
      `capacity=${afterDrain.queueCapacity} highWatermark=${afterDrain.queueHighWatermark}`,
  );
  console.log(
    `coakka_logger_stats emitted=${afterDrain.emittedCount} ` +
      `delivered=${afterDrain.deliveredCount} dropped=${afterDrain.droppedCount}`,
  );
} finally {
  logger.close();
}

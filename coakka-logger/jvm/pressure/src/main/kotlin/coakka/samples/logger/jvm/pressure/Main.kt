package coakka.samples.logger.jvm.pressure

import coakka.logger.jvm.CoakkaLoggerLevel
import coakka.logger.jvm.CoakkaLoggerStatus
import coakka.logger.jvm.JvmLogger
import coakka.logger.jvm.JvmLoggerSpec
import coakka.logger.jvm.LoggerStatusException

private const val CATEGORY = "samples.logger.jvm.pressure"
private const val MESSAGE_CAPACITY = 256
private const val ATTEMPTS = 8

private fun checkOversizedRecord(logger: JvmLogger) {
    // The queue is empty. This refusal must come from the message size limit.
    try {
        logger.info(CATEGORY, "x".repeat(MESSAGE_CAPACITY + 1))
        error("Expected RECORD_TOO_LARGE")
    } catch (failure: LoggerStatusException) {
        if (failure.status != CoakkaLoggerStatus.RECORD_TOO_LARGE) throw failure
    }
    val stats = logger.stats()
    check(stats.queueDepth == 0 && stats.droppedCount == 0L)
}

fun main() {
    val spec =
        JvmLoggerSpec(
            systemName = "jvm-pressure-logger",
            queueCapacity = 2,
            messageCapacity = MESSAGE_CAPACITY,
            minLevel = CoakkaLoggerLevel.INFO,
        )
    JvmLogger.start(spec = spec).use { logger ->
        checkOversizedRecord(logger)
        var accepted = 0
        var rejected = 0

        repeat(ATTEMPTS) { index ->
            try {
                val sequence = logger.info(CATEGORY, """{"event":"pressure","index":$index}""")
                checkNotNull(sequence) { "Unexpectedly filtered INFO record $index" }
                accepted += 1
            } catch (failure: LoggerStatusException) {
                if (failure.status != CoakkaLoggerStatus.QUEUE_FULL) throw failure
                rejected += 1
            }
        }

        val beforeDrain = logger.stats()
        check(accepted == spec.queueCapacity && rejected == ATTEMPTS - accepted)
        check(beforeDrain.queueHighWatermark == accepted && beforeDrain.queueDepth == accepted)
        repeat(accepted) { checkNotNull(logger.poll()) { "Missing accepted log record" } }
        val afterDrain = logger.stats()
        check(afterDrain.queueDepth == 0 && afterDrain.emittedCount == accepted.toLong())
        check(afterDrain.deliveredCount == accepted.toLong())
        check(afterDrain.droppedCount == rejected.toLong())

        println(
            "coakka_logger_pressure attempts=$ATTEMPTS accepted=$accepted rejected=$rejected " +
                "capacity=${afterDrain.queueCapacity} highWatermark=${afterDrain.queueHighWatermark}"
        )
        println(
            "coakka_logger_stats emitted=${afterDrain.emittedCount} " +
                "delivered=${afterDrain.deliveredCount} dropped=${afterDrain.droppedCount}"
        )
    }
}

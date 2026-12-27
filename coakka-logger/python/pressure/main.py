from __future__ import annotations

from coakka_logger import (
    CoakkaLoggerLevel,
    CoakkaLoggerStatus,
    Logger,
    LoggerSpec,
    LoggerStatusError,
)


def main() -> None:
    attempts = 8
    category = "samples.logger.python.pressure"

    with Logger.start(
        spec=LoggerSpec(
            system_name="python-pressure-logger",
            queue_capacity=2,
            message_capacity=256,
            min_level=CoakkaLoggerLevel.INFO,
        )
    ) as logger:
        # Check the size limit before any record can fill the queue.
        try:
            logger.info(category, "x" * 257)
            raise RuntimeError("expected RECORD_TOO_LARGE")
        except LoggerStatusError as error:
            if error.status != CoakkaLoggerStatus.RECORD_TOO_LARGE:
                raise
        filtered = logger.debug(category, "filtered")
        initial = logger.stats()
        if filtered is not None or initial.emitted_count or initial.dropped_count:
            raise RuntimeError("unexpected Logger state before pressure")

        pending = []
        rejected = 0
        for index in range(attempts):
            message = f'{{"event":"pressure","index":{index}}}'
            try:
                sequence = logger.info(category, message)
                if sequence is None:
                    raise RuntimeError("unexpected INFO filter")
                pending.append((sequence, message))
            except LoggerStatusError as error:
                if error.status != CoakkaLoggerStatus.QUEUE_FULL:
                    raise
                rejected += 1

        accepted = len(pending)
        full = logger.stats()
        if (accepted, rejected, full.queue_depth, full.queue_high_watermark) != (
            2,
            6,
            2,
            2,
        ):
            raise RuntimeError("expected two admissions and six queue refusals")
        for sequence, message in pending:
            record = logger.poll()
            if record is None or (record.sequence, record.category, record.message) != (
                sequence,
                category,
                message,
            ):
                raise RuntimeError("unexpected record or read order")
        after_drain = logger.stats()
        if (
            after_drain.queue_depth,
            after_drain.emitted_count,
            after_drain.delivered_count,
            after_drain.dropped_count,
        ) != (0, 2, 2, 6):
            raise RuntimeError("unexpected counters after drain")

        print(
            f"coakka_logger_pressure attempts={attempts} accepted={accepted} rejected={rejected} "
            f"capacity={after_drain.queue_capacity} highWatermark={after_drain.queue_high_watermark}"
        )
        print(
            f"coakka_logger_stats emitted={after_drain.emitted_count} "
            f"delivered={after_drain.delivered_count} dropped={after_drain.dropped_count}"
        )


if __name__ == "__main__":
    main()

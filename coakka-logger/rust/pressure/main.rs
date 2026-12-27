use coakka_logger_rs::{Logger, LoggerError, LoggerLevel, LoggerSpec};
use std::error::Error;

const CATEGORY: &str = "samples.logger.rust.pressure";
const CAPACITY: u32 = 2;
const ATTEMPTS: u32 = 8;
const MESSAGE_BYTES: u32 = 256;
// This archive exposes status codes as integers. See coakka/logger/core.h in Logger 1.2.1.
const RECORD_TOO_LARGE: i32 = 4;

fn check_size_and_filter(spec: LoggerSpec) -> Result<(), Box<dyn Error>> {
    let logger = Logger::start(spec)?;
    let oversized = "x".repeat(MESSAGE_BYTES as usize + 1);
    match logger.try_info(CATEGORY, &oversized) {
        Err(LoggerError::Native {
            operation: "log",
            status: RECORD_TOO_LARGE,
        }) => {}
        other => return Err(format!("expected RECORD_TOO_LARGE, received {other:?}").into()),
    }
    let empty = logger.stats()?;
    if empty.queue_depth != 0
        || empty.emitted_count != 0
        || empty.delivered_count != 0
        || empty.dropped_count != 0
    {
        return Err(format!("oversized write changed counters {empty:?}").into());
    }
    println!("coakka_logger_oversized status=record_too_large");

    // In this archive a filtered write returns sequence zero and increments
    // dropped. Use a separate logger so the pressure test starts at zero.
    let filtered = logger.try_log(LoggerLevel::Debug, CATEGORY, "filtered")?;
    let stats = logger.stats()?;
    if filtered != Some(0)
        || stats.queue_depth != 0
        || stats.emitted_count != 0
        || stats.delivered_count != 0
        || stats.dropped_count != 1
    {
        return Err(format!("unexpected filtered write {filtered:?} with {stats:?}").into());
    }
    println!("coakka_logger_filtered level=debug sequence=0 dropped=1");
    Ok(())
}

fn main() -> Result<(), Box<dyn Error>> {
    let mut spec = LoggerSpec::new("rust-logger-pressure");
    spec.queue_capacity = CAPACITY;
    spec.message_capacity = MESSAGE_BYTES;
    spec.min_level = LoggerLevel::Info;
    check_size_and_filter(spec.clone())?;

    let logger = Logger::start(spec)?;
    let mut accepted = Vec::with_capacity(CAPACITY as usize);
    let mut rejected = 0;
    // Leave both slots occupied until all eight enabled writes have returned.
    for index in 0..ATTEMPTS {
        let message = format!(r#"{{"event":"pressure","index":{index}}}"#);
        match logger.try_info(CATEGORY, &message)? {
            Some(sequence) if sequence != 0 && index < CAPACITY => {
                accepted.push((sequence, message));
            }
            None if index >= CAPACITY => rejected += 1,
            other => return Err(format!("unexpected INFO result at {index}: {other:?}").into()),
        }
    }

    let full = logger.stats()?;
    if full.queue_capacity != CAPACITY
        || full.queue_depth != CAPACITY
        || full.queue_high_watermark != CAPACITY
        || full.emitted_count != u64::from(CAPACITY)
        || full.delivered_count != 0
        || full.dropped_count != rejected
    {
        return Err(format!("unexpected full queue {full:?}").into());
    }

    for (sequence, message) in &accepted {
        let record = logger.await_next(1000)?.ok_or("missing accepted record")?;
        if record.sequence != *sequence
            || record.level != LoggerLevel::Info
            || record.category != CATEGORY
            || record.message != *message
        {
            return Err(format!("expected INFO sequence {sequence}, received {record:?}").into());
        }
    }

    let stats = logger.stats()?;
    if stats.queue_depth != 0
        || stats.emitted_count != u64::from(CAPACITY)
        || stats.delivered_count != stats.emitted_count
        || stats.dropped_count != u64::from(ATTEMPTS - CAPACITY)
    {
        return Err(format!("unexpected counters after reading {stats:?}").into());
    }
    drop(logger);

    println!(
        "coakka_logger_pressure attempts={ATTEMPTS} accepted={} rejected={rejected} \
         capacity={} highWatermark={} language=rust",
        accepted.len(),
        full.queue_capacity,
        full.queue_high_watermark
    );
    println!(
        "coakka_logger_stats emitted={} delivered={} dropped={} language=rust",
        stats.emitted_count, stats.delivered_count, stats.dropped_count
    );
    Ok(())
}

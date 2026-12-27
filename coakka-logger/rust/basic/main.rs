use coakka_logger_rs::{Logger, LoggerLevel, LoggerSpec};
use std::error::Error;

fn main() -> Result<(), Box<dyn Error>> {
    let info = Logger::read_info()?;
    let logger = Logger::start(LoggerSpec::new("rust-logger-basic"))?;
    let category = "samples.logger.rust.basic";
    let message = r#"{"event":"hello","language":"rust"}"#;

    let sequence = logger.try_info(category, message)?.ok_or("queue full")?;
    let record = logger.await_next(1000)?.ok_or("missing INFO record")?;
    if record.sequence != sequence
        || record.level != LoggerLevel::Info
        || record.category != category
        || record.message != message
    {
        return Err(format!("unexpected record {record:?}").into());
    }

    let stats = logger.stats()?;
    if stats.emitted_count != 1
        || stats.delivered_count != 1
        || stats.dropped_count != 0
        || stats.queue_depth != 0
    {
        return Err(format!("unexpected counters {stats:?}").into());
    }
    // The record and counters are owned copies. Drop stops and destroys the logger.
    drop(logger);

    println!(
        "coakka_logger_info abi={} version={} git={}",
        info.abi_version, info.runtime_version, info.git_commit
    );
    println!(
        "coakka_logger_record sequence={} level=info category={} message={}",
        record.sequence, record.category, record.message
    );
    println!(
        "coakka_logger_stats emitted={} delivered={} dropped={}",
        stats.emitted_count, stats.delivered_count, stats.dropped_count
    );
    Ok(())
}

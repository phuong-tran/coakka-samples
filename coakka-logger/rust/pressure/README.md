# Check Rust Logger filtering and queue pressure

Use the [Rust Logger prerequisites](../README.md#run-the-examples).
From the Samples root, run

```sh
bash run.sh coakka-logger rust pressure
```

[main.rs](main.rs) starts `coakka-logger-rs` 1.2.1 with a 256-byte
message limit and an INFO threshold. The first logger isolates two cases.

| Write | Result | Queue and counters |
| --- | --- | --- |
| 257-byte INFO message | `LoggerError::Native` with status 4 (`RECORD_TOO_LARGE`) | The queue stays empty. All three counters stay at zero. |
| DEBUG below INFO | `Ok(Some(0))` | No record enters the queue. This release adds one to `dropped`. |

A fresh logger starts the pressure check with zero counters. Two INFO
records fill both slots. The next six writes return `Ok(None)` while
the reader waits. The reader then checks the sequence, level, category
and message of each admitted record in order. The queue is empty before
the logger drops. Expect these final lines

```text
coakka_logger_pressure attempts=8 accepted=2 rejected=6 capacity=2 highWatermark=2 language=rust
coakka_logger_stats emitted=2 delivered=2 dropped=6 language=rust
```

The separate runs show why a drop counter alone cannot identify a full
queue. See [the Logger guide](../../../docs/coakka-logger/guides/ai-assisted-integration.md#review-a-logger-integration)
for the difference between queue delivery and successful output.

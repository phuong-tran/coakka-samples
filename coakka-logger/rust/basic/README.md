# Read one INFO record in Rust

Use the [Rust Logger prerequisites](../README.md#run-the-examples).
From the Samples root, run

```sh
bash run.sh coakka-logger rust basic
```

[main.rs](main.rs) starts `coakka-logger-rs` 1.2.1, writes one INFO record
with `try_info` and waits up to 1,000 ms with `await_next`. It checks the
sequence, level, category and message, confirms that the queue is empty
and drops the logger. Look for the final line

```text
coakka_logger_stats emitted=1 delivered=1 dropped=0
```

Next, [fill the queue](../pressure/README.md) and watch the reader catch up.

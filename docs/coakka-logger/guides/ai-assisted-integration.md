# AI-assisted integration with CoAkka Logger

Use Logger to record application events and observe what happens when a
consumer falls behind. Logger works on its own. When an HTTP handler or
a Runtime worker writes a record, track the outcome of the application
request separately from the outcome of the log write.

## Choose a host and an output

1. Start with the [language guides](../README.md#start-with-one-consumer)
   and [Logger packages](../../common/current-packages.md#coakka-logger).
   Match the language, OS, CPU and exact package. For an archive-based
   example such as [Rust](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/rust/README.md),
   use the archive in that example. Logger has its own release schedule.
2. Identify the consumer. In the basic examples the application reads
   the records itself. For a managed file or console writer, verify that
   the selected package exposes that mode and its failure reporting.
3. Use the [sample list](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/README.md#language-guides)
   to find the matching entry point. If a feature has no sample, check
   the exact package API before writing code. Use pseudocode if you can
   only verify the workflow.

## Run one record and a full queue

Run `bash run.sh coakka-logger list` from the root of
[coakka-samples](https://github.com/phuong-tran/coakka-samples). Choose a
pair below. The JVM examples use JDK 17 and the Gradle wrapper to
resolve [`io.github.phuong-tran.coakka:logger:1.2.2`](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-logger/jvm/README.md) from Maven Central.

| Host | Read one record | Exercise pressure |
| --- | --- | --- |
| [Go](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/go/README.md) · `coakka-logger-go@v1.2.6` | `bash run.sh coakka-logger go` | `bash run.sh coakka-logger go pressure` |
| [Java](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/jvm/README.md) | `bash run.sh coakka-logger java basic` | `bash run.sh coakka-logger java pressure` |
| [Kotlin](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/jvm/README.md) | `bash run.sh coakka-logger kotlin basic` | `bash run.sh coakka-logger kotlin pressure` |
| [C#](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/csharp/README.md) · `CoAkka.Logger` 1.2.3 | `bash run.sh coakka-logger csharp basic` | `bash run.sh coakka-logger csharp pressure` |
| [Node.js](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/node/README.md) · `coakka-logger-node@1.2.7` | `bash run.sh coakka-logger node basic` | `bash run.sh coakka-logger node pressure` |
| [Python](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/python/README.md) · `coakka-logger==1.2.2` | `bash run.sh coakka-logger python basic` | `bash run.sh coakka-logger python pressure` |
| [Swift](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/swift/basic/README.md) | `bash run.sh coakka-logger swift basic` | `bash run.sh coakka-logger swift pressure` |
| [Bun](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/bun/basic/README.md) | `bash run.sh coakka-logger bun basic` | `bash run.sh coakka-logger bun pressure` |
| [Rust](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/rust/basic/README.md) | `bash run.sh coakka-logger rust basic` | `bash run.sh coakka-logger rust pressure` |
| [C](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/native/basic/README.md) | `bash run.sh coakka-logger c basic` | `bash run.sh coakka-logger c pressure` |
| [C++](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/native/basic/README.md) | `bash run.sh coakka-logger cpp basic` | `bash run.sh coakka-logger cpp pressure` |

The basic examples submit one enabled INFO record and match the sequence, category and message. Expect
`emitted=1 delivered=1 dropped=0`. Compare the
[Node.js implementation](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/node/basic/main.mjs)
with the [Python context manager](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/python/basic/main.py)
for the exact read and close calls.

The [Node.js](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/node/pressure/main.mjs)
and [Python](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/python/pressure/main.py)
pressure examples attempt eight enabled writes before reading any records.
Only two fit. The consumer then reads both accepted records.

```text
coakka_logger_pressure attempts=8 accepted=2 rejected=6 capacity=2 highWatermark=2
coakka_logger_stats emitted=2 delivered=2 dropped=6
```

This result depends on the order of writes and reads. A concurrent reader
can free space during the burst. Check the actual write results and counters
before interpreting a different split.

Before the eight writes, test a 257-byte message against a 256-byte
limit and DEBUG below INFO. Neither should enqueue a record. Match the
sequence, category and message on each read. Count only full-queue
refusals in the burst. Check the [archive and platform requirements](../../common/current-packages.md#logger-source-and-native-archives)
for the native and Rust examples.

| Host | Filtered DEBUG | Full queue during enabled writes |
| --- | --- | --- |
| [Swift](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/swift/pressure/README.md) | `nil` with unchanged counters | `nil` with a new drop |
| [Node.js](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/node/pressure/README.md) and [Bun](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/bun/pressure/README.md) | `null` | `LoggerStatusError` with `QUEUE_FULL` |
| [Python](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/python/pressure/README.md) | `None` | `LoggerStatusError` with `QUEUE_FULL` |
| [Rust](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/rust/pressure/README.md) | `Ok(Some(0))` | `Ok(None)` |
| [C and C++](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/native/pressure/README.md) | Success with sequence zero | Queue-full status in C or status exception in C++ |
| [C#](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/csharp/pressure/README.md) | `TryLog` returns true with sequence zero | `TryInfo` returns false |

In C, C++, C# and Rust the filter check adds a drop. Start a fresh
Logger for the burst to measure the six refusals separately. For desktop
applications, check [when an intent can read a record](../../common/host-integrations.md#reading-desktop-logs).

In [Go](../../common/ai-assistants.md#go-stock-api), `Info` returns the
sequence, an acceptance flag and an error. Check `errors.As` for
`*logger.StatusError`. Count only `StatusQueueFull` as pressure. The
[pressure example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/go/pressure/main.go) verifies
`StatusRecordTooLarge` separately. A filtered write may return `false`
with no error. Preserve close errors and read accepted records with `Poll`
or `AwaitNext`. For deployment, [ship the native library](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-go/README.md#package-for-another-machine)
and pass its path to `Start`. A binary built with `-trimpath` cannot rely
on the module's location.

In [Java](../../common/ai-assistants.md#java-stock-api) and
[Kotlin](../../common/ai-assistants.md#kotlin-stock-api), inspect
`LoggerStatusException` with `getStatus()` or `status`. Count only
`CoakkaLoggerStatus.QUEUE_FULL` as queue pressure. The separate
257-byte check expects `RECORD_TOO_LARGE` against a 256-byte limit.
The Stock examples use `JvmLogger.poll()` to free one slot before
the fourth write and read the remaining records after HTTP stops.

In [C#](../../common/ai-assistants.md#csharp-stock-api), use `TryInfo` for
admission. A full queue returns `false`. The [pressure example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/csharp/pressure/Program.cs)
also checks that an oversized message raises `LoggerException` with
`Status == LoggerStatus.RecordTooLarge`. Read accepted records with
`AwaitNext` and inspect `Stats()` before disposal.

In Python, compare `LoggerStatusError.status` with `CoakkaLoggerStatus.QUEUE_FULL`
and propagate other errors. The [pressure test](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/python/pressure/test_pressure.py)
checks that an oversized record retains its own error.

## Review a Logger integration

| Question | Evidence to look for |
| --- | --- |
| Was the call enabled? | Use the host's level or category check before expensive formatting where available. An enabled check reserves no queue space. A disabled call can return before it reaches Core. |
| Did Logger accept the record? | Inspect the write result or status. Check queue depth and high-water mark. A drop counter alone cannot distinguish filtering from a full queue. |
| Who consumed the record? | Choose one owner for reading. A delivery counter records removal from the queue. A managed writer may still be writing the record. |
| Did output succeed? | Check the sink result or failure counters. A durability claim needs evidence from the storage system or collector. |
| How does shutdown finish? | Stop producers first. With manual reads, consume the required records before close. With a managed sink, account for the writer finishing and report output failures. Close on error paths too. |

Logger owns admission, storage bounds and counters. The application owns
redaction, correlation IDs, the response to a refused write and any buffers
it adds after reading. Bound these buffers and keep slow output off request
handlers. See the [counter definitions](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-logger/README.md#read-the-counters-precisely)
and the [Checkout example](../../common/ai-assistants.md#nodejs-with-a-python-worker)
for a request ID shared between an HTTP response and a log record.

## Run a long-lived service

The Stock API in [Swift](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-swift/README.md),
[Bun](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-bun/README.md),
[Rust](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-rust/README.md),
[C and C++](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-native/README.md),
[Go](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-go/README.md),
[Java](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-java/README.md),
[Kotlin](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-kotlin/README.md),
[C#](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-csharp/README.md),
[Python](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md)
and [Node.js](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-node/README.md)
fills a two-record queue on purpose. [Checkout](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products)
waits until shutdown to read up to 128 records. Both examples make pressure
easy to observe. A service that keeps running needs a plan for output.

1. Choose one consumer. Start a reader with the service or use a managed
   writer supported by the package. Keep slow output off request handlers.
   Limit any extra buffering and define what happens when it fills.
2. Decide what a refused write means for the application. Stock and
   Checkout keep the business response and count the drop. If an operation
   requires a durable audit trail, define how to confirm storage before
   reporting success. Reading a record only proves it left the queue.
3. Test a slow sink. Check the queue high-water mark, refused writes and
   output errors separately. Resume consumption and match a fresh request ID
   to its output. Keep a failed sink visible even if the queue drains.
4. Stop new work and drain active handlers while their dependencies remain
   available. Stop other producers, finish the reader or writer within the
   shutdown budget and report outstanding records and output failures.
   Close each resource only after its users have finished.

## Prompt for a Logger change

```text
Use CoAkka Logger in <language> on <OS and CPU> for <application event>.
Read docs/coakka-logger/guides/ai-assisted-integration.md and find the
matching package and sample. Identify the consumer and redact sensitive
fields. Show one accepted record, one refused write and a clean shutdown.
Explain which counters prove admission and reading, what proves output,
and how the application handles pressure. Cite the commands and separate
observed results from expected behavior.
```

[Choose another product](../../common/ai-assistants.md) · [Logger documentation](../README.md)

# Check CoAkka Logger queue pressure in Kotlin

[Main.kt](src/main/kotlin/coakka/samples/logger/jvm/pressure/Main.kt)
sets a 256-byte message limit and a two-record queue. With the queue
empty, it submits a 257-byte message and requires
`CoakkaLoggerStatus.RECORD_TOO_LARGE`. This check prints no extra line
and stays outside the eight valid writes.

The program then writes eight INFO records before reading any of them.
It counts a refusal only when a `LoggerStatusException` reports
`failure.status == CoakkaLoggerStatus.QUEUE_FULL`. A filtered INFO record
or an unexpected status fails the run.

## Run

Use JDK 17 and a full Samples checkout. [The Gradle build](build.gradle.kts)
pins `io.github.phuong-tran.coakka:logger:1.2.2` from Maven Central.
From the repository root, run

```sh
bash run.sh coakka-logger kotlin pressure
```

From this directory, use `bash run.sh`. To use Gradle directly from
the repository root, run `./gradlew :logger:jvm:pressure:run` or
`.\gradlew.bat :logger:jvm:pressure:run` in PowerShell.

## Expected output

```text
coakka_logger_pressure attempts=8 accepted=2 rejected=6 capacity=2 highWatermark=2
coakka_logger_stats emitted=2 delivered=2 dropped=6
```

`highWatermark=2` shows the queue filled. The consumer calls `poll()`
to read both accepted records, so `delivered=2` counts queue reads.
The six drops correspond to the six full-queue refusals.
Kotlin’s `use` block closes Logger even if a check fails.

[Read one record](../basic/README.md) · [Compare the JVM samples](../README.md)

The DEBUG check runs below the INFO threshold before the burst.
No filtered record should appear in the queue.

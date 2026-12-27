# CoAkka Logger for Java and Kotlin

Start with one INFO record, then see what happens when the producer fills
a two-record queue. Each example reads its own records and closes Logger
before exiting.

| Goal | Kotlin | Java |
| --- | --- | --- |
| Match one accepted record to its sequence, category and message | [Basic](basic/README.md) | [Basic](java-basic/README.md) |
| Distinguish an oversized message from a full queue | [Pressure](pressure/README.md) | [Pressure](java-pressure/README.md) |

## Run from the Samples root

Install JDK 17 for the sample toolchain. Use a full
[coakka-samples checkout](https://github.com/phuong-tran/coakka-samples)
so the Gradle wrapper and project settings are available. In an IDE, open
the repository root. Gradle resolves
[`io.github.phuong-tran.coakka:logger:1.2.2`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/logger/1.2.2)
from Maven Central. The JAR includes the native libraries.

```sh
bash run.sh coakka-logger kotlin basic
bash run.sh coakka-logger java basic
bash run.sh coakka-logger kotlin pressure
bash run.sh coakka-logger java pressure
```

Omit `basic` for the default example. The existing `jvm` commands still
work, for example `bash run.sh coakka-logger jvm java-pressure`.

In PowerShell, run the Gradle tasks directly.

```powershell
.\gradlew.bat :logger:jvm:basic:run
.\gradlew.bat :logger:jvm:java-basic:run
.\gradlew.bat :logger:jvm:pressure:run
.\gradlew.bat :logger:jvm:java-pressure:run
```

## Read the results

The basic run prints native version `1.2.1` and `emitted=1 delivered=1 dropped=0`.
The [JVM release record](../../docs/coakka-logger/releases/2026-08-17-logger-jvm-maven-central-1.2.2.md)
explains how the native build `1.2.1+f50756ebff0d` relates to JAR version `1.2.2`.

The pressure run checks `RECORD_TOO_LARGE` separately before eight valid
writes. Two fit and six raise `LoggerStatusException` with status
`QUEUE_FULL`. After two reads, expect
`emitted=2 delivered=2 dropped=6`. Here `delivered` counts records removed
from the queue. File writes and durable storage require separate checks.

The [Kotlin Stock API](../../coakka-runtime/scenarios/stock-api-kotlin/README.md)
and [Java Stock API](../../coakka-runtime/scenarios/stock-api-java/README.md)
show how reading one record makes room for a later request. For a service
that keeps running, see [choosing a log consumer](../../docs/coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).

# Read one CoAkka Logger record in Java

[Main.java](src/main/java/coakka/samples/logger/jvm/javabasic/Main.java)
calls `JvmLogger.start()`, writes one INFO record and waits up to
1,000 ms with `awaitNext`. The program fails if the record is missing
or its sequence, category or message differs from the accepted write.

## Run

Use JDK 17 and a full Samples checkout. [The Gradle build](build.gradle.kts)
pins `io.github.phuong-tran.coakka:logger:1.2.2` from Maven Central.
From the repository root, run

```sh
bash run.sh coakka-logger java basic
```

From this directory, use `bash run.sh`. To use Gradle directly from
the repository root, run `./gradlew :logger:jvm:java-basic:run` or
`.\gradlew.bat :logger:jvm:java-basic:run` in PowerShell.

## Expected output

```text
coakka_logger_info abi=10 version=1.2.1 git=f50756ebff0d language=java
coakka_logger_record sequence=1 level=info category=samples.logger.jvm.java.basic message={"event":"hello","language":"java"}
coakka_logger_stats emitted=1 delivered=1 dropped=0 language=java
```

The first line identifies the bundled native Logger. The counters show
one accepted record and one queue read. Java’s try-with-resources block
closes Logger on success or failure.

Next, [check a full queue](../java-pressure/README.md) or
[compare the JVM samples](../README.md).

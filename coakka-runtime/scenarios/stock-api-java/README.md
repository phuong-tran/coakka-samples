# Check stock with three CoAkka products in one Java process

Send a plain-text SKU to `POST /stock` and ask the local `inventory.lookup`
worker for its quantity. The third lookup succeeds even when Logger's two
slots are full. Read one record and see the next write succeed.

## What you need

Use JDK 17 and Maven in a full [Samples checkout](../../../README.md).
Check `mvn -version` and `java -version` in the same shell. Both should
use the same JDK and architecture. The [project](pom.xml) and its
[HTTP parent](../../../coakka-http-runtime/jvm/pom.xml) get the following
artifacts from Maven Central under `io.github.phuong-tran.coakka`.

| Product | Artifact and version | Package |
| --- | --- | --- |
| HTTP Runtime | `coakka-http-runtime-jvm:2.5.1` JAR and platform ZIP | `coakka.http` |
| Runtime | `runtime:3.4.1` | `coakka.v2.connector` |
| Logger | `logger:1.2.2` | `coakka.logger.jvm` |

Maven selects the HTTP ZIP for its JVM on macOS ARM64, Linux x64 or ARM64,
and Windows x64 or ARM64. The other JARs include their native libraries.
Keep the parent in place. No separate SDK download is needed.

## Run both scenarios

Start at the root of `coakka-samples`.

```sh
cd coakka-runtime/scenarios/stock-api-java
bash run.sh
bash run.sh --failures
```

In Windows PowerShell, use the following commands from the sample directory.

```powershell
mvn compile
$env:PATH = "$PWD\target\coakka\native;$env:PATH"
java "-Djava.library.path=target/coakka/native" -cp "target/classes;target/dependency/*" Stock
java "-Djava.library.path=target/coakka/native" -cp "target/classes;target/dependency/*" Stock --failures
```

[Stock.java](src/main/java/Stock.java) registers the worker, binds an HTTP/1.1
listener to an available port on `127.0.0.1` and makes one request at a
time. Each request has a four-second client timeout. The handler asks
Runtime for a reply within 1,000 ms and maps the result to HTTP.

`runtime.getJava().askText(...)` returns a future. Inspect the cause of
`ExecutionException` for a matching route miss or a Runtime ask timeout.
The three-second `Future.get` guard detects a stalled completion separately.
The application returns 503 for either expected delivery failure and
propagates unexpected errors.

| Call | Client receives | What happens to the log record |
| --- | --- | --- |
| 1. tea | 200, `7` | Logger accepts the first record. |
| 2. ink | 404, `unknown` | The worker answered. The second record fills the queue. |
| 3. tea | 200, `7` | Logger reports `QUEUE_FULL`. The reader then takes record 1. |
| 4. tea | 200, `7` | Logger accepts the fourth record in the freed slot. |

Match `x-correlation-id` on responses 1, 2 and 4 to `requestId` in
the three `LOG` lines. Only `LoggerStatusException` with `QUEUE_FULL`
allows the handler to skip a write. Expect `Logger emitted=3 delivered=3 dropped=1`.
Delivery here means the application read a record from the queue.

## Rejection and recovery

The `--failures` run adds the test route `POST /stock/missing`.

1. A 65-byte body exceeds the 64-byte limit. HTTP returns 413 before
   the handler assigns an ID, asks the worker or logs a record.
2. The test route asks for `inventory.missing`. Expect 503 with
   `unavailable`, one route miss and one matched deadletter.
3. The next `tea` lookup returns 200 with `7`. Expect one matched reply,
   zero pending requests, two log IDs and `Logger emitted=2 delivered=2 dropped=0`.

[Compare all six languages](../stock-api-python/README.md#compare-all-six-languages)
to check both scenarios against the same expected events.

## Shutdown and cleanup

Keep Runtime and Logger alive while HTTP drains and stops. Read the
remaining records, check `DrainState.COMPLETE` and `ResultCode.OK`,
and surface any handler failure from `pollError()`.
Wait for `runtime.getJava().shutdown().get(5, TimeUnit.SECONDS)`
before closing Logger. Both runs exit on their own.

Remove `target` to clean up. For a long-running service, use a
[continuous log reader](../../../docs/coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).

[Compare all eleven hosts](../stock-api-python/README.md#compare-all-eleven-hosts)
to check the same HTTP responses, UUIDs, log order and recovery.

# Using an AI assistant with CoAkka

Start with what crosses the boundary. “Send a request in Python” could
mean calling a URL or asking a named worker to do something. If the
destination is unclear, ask for an example request and its intended reply
before choosing a package.

| What the application needs | Where to start | What to verify |
| --- | --- | --- |
| Serve an API or files, call a URL, stream an HTTP response or handle a WebSocket | [CoAkka HTTP Runtime](../coakka-http-runtime/guides/ai-assisted-integration.md) | Method, URL, negotiated protocol, status and body or frames at the client |
| Call a named handler, publish an event or transfer data between Runtime peers | [CoAkka Runtime](../coakka-runtime/guides/ai-assisted-integration.md) | Target, handler, reply or delivery failure, and the selected lane's completion rules |
| Record an application event and observe logging pressure | [CoAkka Logger](../coakka-logger/guides/ai-assisted-integration.md) | Accepted and refused writes, queue reads, sink results and close |
| Expose an HTTP endpoint backed by a named worker | [Swift](#swift-stock-api), [Bun](#bun-stock-api), [Rust](#rust-stock-api), [C and C++](#native-stock-api), [Go](#go-stock-api), [Java](#java-stock-api), [Kotlin](#kotlin-stock-api), [C#](#csharp-stock-api), [Python](#one-process-with-python), [Node.js](#one-process-with-nodejs) or [Checkout](#nodejs-with-a-python-worker) | HTTP response, worker outcome and the application's mapping between them |

Each product works independently. A web handler can call ordinary local
application code. Add Runtime when the application actually needs a named
worker or another Runtime capability.

For Electron, Tauri, Android, Spring Boot, Quarkus, Zig, Mojo or TypeScript,
[check the host boundary](host-integrations.md) first. The framework or a
separate process may already own HTTP. Check which component can drain logs.

## Before generating code

1. Pick the product, language, OS and CPU. Find the exact install command in
   [current packages](current-packages.md). Use the package's own release
   notes for its Core version and platform evidence.
2. Open the linked sample in [coakka-samples](https://github.com/phuong-tran/coakka-samples).
   Check its manifest, lockfile where present, imports and shutdown path.
   [coakka-publish](https://github.com/phuong-tran/coakka-publish) owns the
   published packages, SDK downloads and checksums. Keep archived examples
   with the versions they actually use.
3. Match the requested feature to the selected language and version. Use
   a runnable example or a documented API in that exact package. If only a
   design or another language's implementation is available, give pseudocode
   and identify the missing evidence.
4. Show the working directory, prerequisites, command, expected result,
   one failure case and cleanup. State which steps you ran. A package
   containing a native library establishes packaging, while a platform
   execution claim needs a run on that platform.

## Two different requests in Rust

From the root of a [Samples checkout](https://github.com/phuong-tran/coakka-samples),
choose the command that matches the caller.

| Caller | Command | Observable result |
| --- | --- | --- |
| A browser or curl calls `GET /hello` | `bash run.sh coakka-http-runtime rust` | [Send an HTTP request](../coakka-http-runtime/guides/ai-assisted-integration.md#verify-one-request) and check for HTTP 200 and `hello`. |
| The program calls its local `greeting` handler | `bash run.sh coakka-runtime rust` | The [Runtime example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/rust/registry-basic/README.md) prints `{"message":"hello"}` and exits. |

## Combine products when the application needs both

### Swift Stock API

[Swift Stock](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-swift/README.md)
uses Apple silicon, macOS 14+ and Swift 6. Use `CoAkkaHttp` 2.5.1,
`CoAkkaRuntime` 3.4.1 and `CoAkkaLogger` 1.2.2 from the exact SwiftPM
[manifest](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-swift/Package.swift).
From the Samples root, run each block in a fresh shell.

```sh
cd coakka-runtime/scenarios/stock-api-swift
swift build --force-resolved-versions -c release
.build/release/Stock
.build/release/Stock --failures
```

[Stock.swift](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-swift/Sources/Stock/Stock.swift)
handles a buffered request with `HttpService.take` and calls `RuntimeHost.askPayload`.
Let the worker reply with `unknown` for an absent SKU. Map the matching
`route_miss` deadletter to 503. Check Logger counters when `info` returns nil.
Keep the worker and log reader alive while HTTP drains. Wait for complete,
stop, close, then release dependencies. Propagate close errors.

### Bun Stock API

The [Bun entry point](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-bun/stock.mjs)
imports `coakka-http-runtime-bun` 2.5.1, `coakka-runtime-bun` 3.4.1
and `coakka-logger-bun` 1.2.7. With Bun 1.3.14+ (1.4.0+ on Windows ARM64),
use the [Bun lockfile](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-bun/bun.lock).

```sh
cd coakka-runtime/scenarios/stock-api-bun
bun install --frozen-lockfile
bun stock.mjs
bun stock.mjs --failures
bun run test
```

The [application](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-node/application.mjs)
uses the modules passed by each host. Preserve `LoggerStatusError` values
other than `QUEUE_FULL`. A retained service after a failed HTTP close still
needs the worker and Logger.

### Rust Stock API

[Prepare the Rust example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-rust/README.md)
with Rust 1.77.2+ and a linker. The two Cargo dependencies are
`coakka-http-runtime-rust` 2.5.2 and `coakka-runtime-rust` 3.4.2.
The setup script verifies the separate `coakka-logger-rs` 1.2.1 archive.
That Logger binary requires macOS 26 on Apple silicon.

```sh
cd coakka-runtime/scenarios/stock-api-rust
bash prepare.sh
bash run.sh
bash run.sh --failures
```

Follow [main.rs](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-rust/src/main.rs)
for the 64-byte body limit, terminal exchange checks and drain. Keep the
prepared Logger directory in place. Use a separate Cargo target for a
different extraction.

### Native Stock API

[C11 and C++20](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-native/README.md)
use the public HTTP 2.5.0, Runtime 3.4 and Logger 1.2.1 SDKs.
Use Linux ARM64 or x86-64, or macOS 26+ on Apple silicon for the native
Logger library. Install CMake 3.24+, Bash and Python 3.10+ for the driver.
The Python driver sends requests to each executable. The application
owns the handler and maps the result of each Runtime ticket to HTTP.

```sh
cd coakka-runtime/scenarios/stock-api-native
bash build.sh
python3 run.py c
python3 run.py c --failures
python3 run.py cpp
python3 run.py cpp --failures
```

Check the original request ID and target on a route miss. Release each
ticket after consuming its result. Use the installed headers for ownership
and the [driver](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-native/run.py)
for the expected response and log order.

### Go Stock API

Use the [Go Stock API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-go/README.md)
with Go 1.23+, cgo and a C11 compiler. On native Windows ARM64 use
Go 1.25.5+ and a matching compiler. From the Samples root, use Bash
to install the HTTP SDK into a new directory. If you have SDK 2.5.0,
set `COAKKA_HTTP_SDK` to its root and skip the first command.

```sh
bash scripts/install-go-http-sdk.sh "$HOME/coakka-http-sdk-2.5.0"
export COAKKA_HTTP_SDK="$HOME/coakka-http-sdk-2.5.0"
cd coakka-runtime/scenarios/stock-api-go
bash run.sh
bash run.sh --failures
```

Use the [module pins](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-go/go.mod) under
`github.com/phuong-tran/`. Preserve the major version suffixes in imports.

| Module and version | Alias | Role in [main.go](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-go/main.go) |
| --- | --- | --- |
| `coakka-http-runtime-go/v2@v2.5.1` | `web` | `NewBuilder` accepts a buffered `POST /stock` on loopback with a 64-byte limit. |
| `coakka-runtime-go/v3@v3.4.1` | `runtime` | `StartRuntimeHost` registers a local route. `AskPayload` waits up to one second. |
| `coakka-logger-go@v1.2.6` | `logger` | `Start` opens a two-record queue. Check all three values returned by `Info`. |

The worker returns `unknown` for a valid lookup with no matching SKU.
The app maps it to 404. Check `*runtime.DeadletterError` and the original
target for a missing route. Only `*logger.StatusError` with
`StatusQueueFull` allows the third lookup to skip its log write.
[Check both scenarios](#check-rejection-and-recovery), including the
accepted log IDs. Close HTTP and inspect `PollError` before closing
Runtime and Logger. A retained HTTP owner needs a close retry.

For deployment, [package the application](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-go/README.md#package-for-another-machine)
with `bash package.sh`. Runtime embeds its native image. Copy the HTTP and
Logger libraries with the executable so a moved or `-trimpath` binary
can run without the build machine's Go module cache.

### Maven setup for Java and Kotlin

For the Java and Kotlin examples, use JDK 17 and Maven from a full
[Samples checkout](https://github.com/phuong-tran/coakka-samples).
The [shared Maven parent](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/jvm/pom.xml)
selects the HTTP ZIP for the OS and CPU of the JVM running Maven.
Use that same JDK to launch the app. All three artifacts use the group
`io.github.phuong-tran.coakka` on Maven Central.

| Artifact | Import from | Role in the application |
| --- | --- | --- |
| `coakka-http-runtime-jvm:2.5.1` JAR and ZIP | `coakka.http` | `ServiceBuilder` buffers up to 64 bytes on `POST /stock`. |
| `runtime:3.4.1` | `coakka.v2.connector` | `ConnectorOrchestrator` registers `inventory.lookup` and routes each ask. |
| `logger:1.2.2` | `coakka.logger.jvm` | `JvmLogger` accepts two records before a reader frees a slot. |

### Java Stock API

With [JDK 17 and Maven](#maven-setup-for-java-and-kotlin), run the [Java Stock API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-java/README.md)
from the Samples root. See [Stock.java](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-java/src/main/java/Stock.java)
for the complete lifecycle.

```sh
cd coakka-runtime/scenarios/stock-api-java
bash run.sh
bash run.sh --failures
```

Call `runtime.getJava().askText(...)` with a 1,000 ms deadline. Inspect
`ExecutionException.getCause()` to distinguish a typed Runtime failure
from a stalled Java wait. The app maps `unknown` to 404. For the third
lookup, `LoggerStatusException.getStatus()` reports `QUEUE_FULL` and
HTTP still returns 200. Keep Runtime and Logger alive through HTTP drain.
Wait for `runtime.getJava().shutdown()` before closing Logger.
Check [both sets of results](#check-rejection-and-recovery).

### Kotlin Stock API

With [JDK 17 and Maven](#maven-setup-for-java-and-kotlin), run the [Kotlin Stock API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-kotlin/README.md)
from the Samples root. [Stock.kt](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-kotlin/src/main/kotlin/Stock.kt)
shows the coroutine boundary and resource owners.

```sh
cd coakka-runtime/scenarios/stock-api-kotlin
bash run.sh
bash run.sh --failures
```

The synchronous HTTP handler uses `runBlocking` to call the suspending
`kotlin.askText(...)` with a 1,000 ms deadline. Check the deadletter reason
and target before mapping a missing route to 503. Only `QUEUE_FULL` lets
the handler skip the log write. Drain HTTP before calling the orchestrator's
suspending `worker.kotlin.shutdown()`, then close Logger.
Check [both sets of results](#check-rejection-and-recovery).

### CSharp Stock API

Run the [C# Stock API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-csharp/README.md)
from the Samples checkout. You need a .NET 8 or newer SDK and the
.NET 8 runtime. Look for `Microsoft.NETCore.App 8.0.x` in
`dotnet --list-runtimes`. NuGet supplies the native libraries.

| NuGet package | Namespace | Calls used here |
| --- | --- | --- |
| `CoAkka.Http.Runtime` 2.5.1 | `CoAkka.Http` | `HttpService.Take` and `Respond` for a buffered `POST /stock` |
| `CoAkka.Runtime` 3.4.1 | `CoAkka.Runtime` | `RuntimeHost.StartLocal`, `RegisterPayloadHandler` and `AskPayload` |
| `CoAkka.Logger` 1.2.3 | `CoAkka.Logger` | `LoggerHost.Start`, `TryInfo`, `AwaitNext` and `Stats` |

```sh
cd coakka-runtime/scenarios/stock-api-csharp
dotnet restore --locked-mode
dotnet build -c Release --no-restore
dotnet bin/Release/net8.0/StockApi.dll
dotnet bin/Release/net8.0/StockApi.dll --failures
```

Match the four replies (200, 404, 200, 200) to records 1, 2 and 4.
When the queue fills, `TryInfo` returns `false`. The third HTTP reply
still succeeds. Drain and stop HTTP before closing Runtime and Logger.
The second run checks body rejection, one missing Runtime route and
recovery (413, 503, 200). Use the [six-language check](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md#compare-all-six-languages)
to compare responses, request IDs, logs, counters and shutdown.

### One process with Python

Use the [Python Stock API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md)
to run all three products without Node.js. Choose standard CPython 3.11
or later. The distribution names differ from the Python imports.

| Install from PyPI | Import from | Calls used here |
| --- | --- | --- |
| `coakka-http-runtime-python==2.5.1` | `coakka_http` | `Builder.post`, `Response.text` |
| `coakka-runtime-python==3.4.1` | `coakka_v2_connector` | `RuntimeHost.start`, `register_payload_handler`, `ask_payload` |
| `coakka-logger==1.2.2` | `coakka_logger` | `Logger.start`, `info`, `poll`, `stats` |

From the Samples root on macOS or Linux, run

```sh
cd coakka-runtime/scenarios/stock-api-python
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python stock.py
.venv/bin/python stock.py --failures
.venv/bin/python test_stock.py
```

See the [PowerShell commands](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md#run-and-check-the-result)
for Windows. The Python and Node.js examples both return 200, 404, 200
and 200. Match the records to requests 1, 2 and 4. Only
`CoakkaLoggerStatus.QUEUE_FULL` counts as a full queue. After HTTP
drains, read the remaining records and counters, close Runtime, then close
Logger. The [optional comparison](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md#compare-with-nodejs)
checks both programs in order, including correlation IDs.

For a [missing route](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/python/deadletter/README.md),
use `bash run.sh coakka-runtime python deadletter` from the Samples root.
Look for `ROUTE_MISS` and one matched deadletter. An unknown SKU in the
Stock API gets a normal worker reply.

### One process with Node.js

Start with the [Stock API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-node/README.md)
for all three products in one terminal. From the Samples root with Node.js
22 or later and npm, run

```sh
cd coakka-runtime/scenarios/stock-api-node
npm ci
npm start
node stock.mjs --failures
npm test
```

HTTP Runtime receives `POST /stock`. Runtime calls the local
`inventory.lookup` worker. Logger accepts three of four records.
Match the `LOG` IDs to replies 1, 2 and 4. The third request succeeds
while the queue is full. The program exits on its own.

### Check rejection and recovery

For all eleven Stock API hosts the first run returns 200, 404,
200 and 200. Match the `x-correlation-id` header to `requestId` in records
for calls 1, 2 and 4. Expect `Logger emitted=3 delivered=3 dropped=1`.
[Compare all eleven hosts](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md#compare-all-eleven-hosts)
with `test_stock.py --compare-eleven` after building the examples.

Run `--failures` in the same sample. A 65-byte request exceeds the
64-byte limit and gets 413 without an application ID. The test endpoint
`/stock/missing` asks for an absent target. Check the 503, one route miss
and one matched deadletter, then a 200 from `/stock`. Check for zero
pending requests where the API reports them. For Swift, check the matched
reply and deadletter counters. For C and C++, check each completed ticket.
An empty ingress queue alone cannot prove that no reply is pending.
Expect `Logger emitted=2 delivered=2 dropped=0`. The normal 404
for an unknown SKU is a successful worker reply.

### Node.js with a Python worker

In [Checkout](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products),
Node.js accepts `POST /api/quote` through HTTP Runtime. Its handler makes one
Runtime call to `samples.order.quote`. Python owns pricing. Node.js chooses
the HTTP status and records the request ID through Logger.

Follow the sample's setup and start Python pricing. In a separate terminal
in the Checkout directory, run `node coakka-edge.mjs`. The supplied cart
returns 200, an unknown SKU returns 422, and a missing or slow worker
returns 503. These mappings belong to this application.

Press Ctrl+C in Node first. Checkout drains HTTP handlers, reads up to
128 log records and the counters, closes its Runtime caller, closes Logger
and prints the report. Stop Python, then run `npm run test:checkout-api`.
For a service that stays up, [choose a continuous log consumer](../coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).

## Prompt for a code review

```text
Review <operation> on <language, OS and CPU>. Start at docs/common/ai-assistants.md.
Name the products and exact packages in use. Trace one successful request
and one failure from the caller to the observed result and cleanup.
Show where the application owns the decision. Cite the relevant sample,
release record and API. Separate what you ran from what you inferred.
```

Choose the checklist for each part of the application.

- [Runtime architecture and delivery](../coakka-runtime/guides/ai-reviewer-onboarding.md)
- [HTTP services and outbound requests](../coakka-http-runtime/guides/ai-assisted-integration.md#review-an-http-service)
- [Logger admission, output and shutdown](../coakka-logger/guides/ai-assisted-integration.md#review-a-logger-integration)

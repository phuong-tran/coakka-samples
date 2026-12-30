# CoAkka HTTP Runtime Samples

CoAkka HTTP Runtime runs HTTP services and sends outbound requests from C, C++, Go,
Kotlin, Java, Python, Node.js, Bun, C#, Swift and Rust. Each service runs its own instance.
Application handlers use their language API while the native runtime handles
HTTP delivery, limits and shutdown.

[CoAkka Portal](https://coakka.io) · [HTTP documentation](../docs/coakka-http-runtime/README.md) · [Pi 5 benchmark](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/benchmark/README.md) · [Pi 5 replay guide](https://github.com/phuong-tran/coakka-publish/blob/main/docs/pi5-benchmark-quickstart.md) · [GitHub Sponsors](https://github.com/sponsors/phuong-tran) · [Ko-fi](https://ko-fi.com/phuongnamtran)

## Choose a runnable example

| Goal | Example | What to check |
| --- | --- | --- |
| Run a Rust server from crates.io | [Rust 2.5.2](rust/registry-basic/README.md) | Request `/hello` with curl, check the body and watch the service drain and close. |
| Serve your first request | [Protocol listeners](protocol-listeners/README.md) | `GET /hello` returns `200` and `hello`. Check the HTTP version with curl. |
| Operate a file service | [Uploads and live controls](operations/README.md) | Serve a web page, handle binary uploads, stream events, call a local origin, rotate credentials and check recovery under load. |
| Serve a web application | [Customer CRUD SPA](customer-crud/README.md#run-the-shared-frontend) | Use one frontend with any Customer API. Reload a bookmarked record, check cache headers and keep file and API errors separate. |
| Build a JSON API | [Customer CRUD](customer-crud/README.md) in 11 languages and runtimes | Create, read, update and delete a customer. Switch from memory to SQLite and read a saved record after restart. |
| Explore routes and export OpenAPI | [Inspect 2.5.0](inspect/README.md) with a Node.js 2.5.1 service | Send a request and find `/hello` in the exported document. |
| Check stock in one process | Stock API in [Swift](../coakka-runtime/scenarios/stock-api-swift/README.md), [Bun](../coakka-runtime/scenarios/stock-api-bun/README.md), [Rust](../coakka-runtime/scenarios/stock-api-rust/README.md), [C and C++](../coakka-runtime/scenarios/stock-api-native/README.md), [Go](../coakka-runtime/scenarios/stock-api-go/README.md), [Java](../coakka-runtime/scenarios/stock-api-java/README.md), [Kotlin](../coakka-runtime/scenarios/stock-api-kotlin/README.md), [C#](../coakka-runtime/scenarios/stock-api-csharp/README.md), [Python](../coakka-runtime/scenarios/stock-api-python/README.md) or [Node.js](../coakka-runtime/scenarios/stock-api-node/README.md) | A local worker answers four HTTP requests. The third response succeeds while the log queue is full. |
| Call Python from a Rust HTTP endpoint | [Rust HTTP edge](../coakka-runtime/scenarios/rust-python-billing-quote/README.md#rust-http-edge) | POST a quantity to `/api/quote`. Check the price, a stopped worker and a late reply. |
| Ask Python to price an order | [Order Quote](../coakka-runtime/scenarios/order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products), run `node coakka-edge.mjs` with Python pricing running | Node.js serves `POST /api/quote` through HTTP Runtime 2.5.1. Runtime 3.4.1 carries the pricing request and reply. Match `x-correlation-id` to `requestId` in the Node.js log. |
| Serve a live camera preview | [Raspberry Pi camera 1.1.3 source build](../coakka-runtime/demos/rpi-camera/README.md#build-from-public-source) | The host uses HTTP SDK 2.5.0 for the local UI and WebSocket controls. Runtime SDK 3.4 carries media from the Pi. The 1.1.2 binaries use older SDKs. |

See [shared scenario coverage](../SCENARIOS.md) to find the languages
and versions available for each example.

## Run the HTTP version samples

[Choose your language](../docs/coakka-http-runtime/getting-started.md) and
[prepare the checkout](protocol-listeners/README.md#prepare-the-samples).
From the Samples root, start one listener. For example, with Swift 6 or
newer on Apple silicon running macOS 14 or later, run

```sh
bash run.sh coakka-http-runtime swift
```

Once the listener is ready, send a request from a second terminal.

```sh
curl --noproxy '*' --http1.1 --fail --max-time 5 http://127.0.0.1:8080/hello
```

Expect `hello` and a clean exit. To change languages, replace `swift` with
`node`, `bun`, `python`, `csharp`, `go`, `java`, `kotlin`, `c` or `cpp`.
See the [listener commands and shutdown steps](protocol-listeners/README.md#run-from-the-samples-root)
for each host. Use `bash run.sh coakka-http-runtime rust` for the separate
[Rust HTTP/1.1 example](rust/registry-basic/README.md).

Go, C#, Java, Kotlin, Node.js, Bun, Python and Swift use connector **2.5.1**
on Core 2.5. Go requires the [matching SDK 2.5.0](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1).

The [C and C++ listener exercises](protocol-listeners/README.md#c-and-c)
use the same SDK as Go. Compare [explicit cleanup in C](protocol-listeners/server.c)
with [scope-based cleanup in C++](protocol-listeners/server.cpp). Have curl
ready before starting either executable. Each waits up to 15 seconds for a request.

Start with [HTTP/1.1](../docs/coakka-http-runtime/guides/http-versions/http1.md).
For HTTPS, try [HTTP/2 over TCP](../docs/coakka-http-runtime/guides/http-versions/http2.md)
or [HTTP/3 over QUIC and UDP](../docs/coakka-http-runtime/guides/http-versions/http3.md).
All ten examples offer [MultiProtocol](../docs/coakka-http-runtime/guides/http-versions/multi.md)
for buffered requests and replies over all three versions on one TLS port.

<a id="new-c-and-swift-231"></a>

### C# and Swift protocol exercises

| Language | Requirements and installation | Runnable sample |
| --- | --- | --- |
| C# | .NET 8 runtime and SDK with [CoAkka.Http.Runtime on NuGet](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/csharp/README.md) | [C# protocol project](protocol-listeners/README.md#c) |
| Swift | Swift 6.0 or later with [SwiftPM](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/swift/README.md) | [Swift protocol project](protocol-listeners/README.md#swift) |

Both projects drain the listener and exit after one request in `http1`,
`http2` or `http3` mode, or three requests in `multi` mode.

Find package versions in the [download catalog](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime)
and changes in the [release history](../docs/coakka-http-runtime/releases/README.md).

## CoAkka HTTP Runtime Inspect

<a name="http-runtime-inspect"></a>
Inspect can browse a service’s published routes, try requests and export
OpenAPI. Its packages target macOS ARM64 and Linux ARM64. The service must
enable inspection before the companion can connect.
[Try Inspect 2.5.0 with a Node.js 2.5.1 service](inspect/README.md) · [Integration status](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/inspect/metadata-and-openapi.md#current-package-integration)

## Historical examples for 2.0.1

[2.0.1 registry examples](registry-basic/README.md) · [2.0.1 C and C++ examples](native/host-server/README.md)

| Host | HTTP Runtime 2.0.1 |
| --- | --- |
| Node.js | [`coakka-http-runtime-node`](https://www.npmjs.com/package/coakka-http-runtime-node/v/2.0.1) |
| Bun | [`coakka-http-runtime-bun`](https://www.npmjs.com/package/coakka-http-runtime-bun/v/2.0.1) |
| Python | [`coakka-http-runtime-python`](https://pypi.org/project/coakka-http-runtime-python/2.0.1/) |
| JVM | [`io.github.phuong-tran.coakka:coakka-http-runtime-jvm:2.0.1`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/coakka-http-runtime-jvm/2.0.1) |
| Go | [`github.com/phuong-tran/coakka-http-runtime-go/v2@v2.0.1`](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.0.1) |

The [archived 1.0.0 feature examples](#languages) use their matching download and setup instructions.

Read `2.0.1` as Core generation `2.0` and connector revision `1`. A connector fix advances its own last number and keeps the same native SDK. A Core update changes the first two numbers, and each connector starts again at revision `1` when it adopts that Core. [Versions and SDK compatibility](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/versions.md).

## Languages

These archived feature applications use **1.0.0**. For a replay, set
`COAKKA_PUBLISH_ROOT` to the [coakka-publish](https://github.com/phuong-tran/coakka-publish)
checkout and `COAKKA_HTTP_SAMPLE_WORK_ROOT` to a writable build directory.
Select an archive command explicitly, for example
`bash run.sh coakka-http-runtime python smoke`. The `typescript` launcher
requires an archive command such as `check` or `smoke`. For current
JavaScript listeners, use `node` or `bun` in the
[first request guide](protocol-listeners/README.md#run-from-the-samples-root).

| Language and host | Feature guide | Archived feature sample |
| --- | --- | --- |
| C11 | [C integration](../docs/coakka-http-runtime/c/integration.md) | [C sample](c/README.md) |
| C++20 | [C++ integration](../docs/coakka-http-runtime/cpp/integration.md) | [C++ sample](cpp/README.md) |
| Go 1.23 or newer | [Go integration](../docs/coakka-http-runtime/go/integration.md) | [Go sample](go/README.md) |
| JVM: Kotlin and Java; Java 8 bytecode, JDK 17 sample compilation | [JVM integration](../docs/coakka-http-runtime/kotlin/integration.md) | [Kotlin and Java samples](kotlin/README.md) |
| Python 3.11 or newer | [Python integration](../docs/coakka-http-runtime/python/integration.md) | [Python sample](python/README.md) |
| TypeScript on Node.js 22+ and Bun 1.2.22+ | [Node/Bun integration](../docs/coakka-http-runtime/typescript/integration.md) | [TypeScript sample](typescript/README.md) |

## After one request

- [Choose a feature](../docs/coakka-http-runtime/reference/FEATURES.md) such as streaming, WebSocket or frontend delivery.
- [Read the HTTP model](../docs/coakka-http-runtime/explanation/introduction.md) and [file/upload guide](../docs/coakka-http-runtime/guides/file-delivery.md).
- [Observe a service](../docs/coakka-http-runtime/operations/monitoring.md).
- [Use Inspect](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/inspect/metadata-and-openapi.md).

## Verify a change

- For a listener, run the [protocol sample](protocol-listeners/README.md)
  with the version listed for your language and check the negotiated protocol.
- For Customer CRUD, [run the same checks](customer-crud/README.md#run-the-same-checks-against-each-sample)
  on macOS or Linux. Look for `PASS memory` and `PASS SQLite`.
- For native SDK 2.5.0, run [coakka-http-runtime-test](coakka-http-runtime-test.md).
  The C and C++ tests check request ownership, resource release and failure handling.

The command `bash coakka-http-runtime/run.sh verify` exercises the
[historical 1.0.0 feature examples](#languages) against their original
candidate archives. See [feature coverage](../docs/coakka-http-runtime/reference/FEATURES.md)
for the versions and scope of each recorded run.

The [Pi 5 benchmark](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/benchmark/README.md)
uses native SDK 2.5.0 with [Rust 2.5.2 in AUTO mode](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/benchmark/rust-full-runs-rpi5.md)
and 2.5.1 for the other connectors. A native client sends
`GET /fixed` to the app host over 64 persistent HTTP/1.1 connections.
Each response has a 32-byte body.

[HTTP documentation](../docs/coakka-http-runtime/README.md) · [HTTP version exercises](../docs/coakka-http-runtime/guides/http-versions/README.md) · [Other products](../README.md)

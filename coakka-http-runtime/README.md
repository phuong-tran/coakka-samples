# CoAkka HTTP Runtime Samples

CoAkka HTTP Runtime runs HTTP services and sends outbound requests from C, C++, Go,
Kotlin, Java, Python, Node.js, Bun, C# and Swift. Each service runs its own instance.
Application handlers use their language API while the native runtime handles
HTTP delivery, limits and shutdown.

[CoAkka Portal](https://coakka.io) · [HTTP documentation](../docs/coakka-http-runtime/README.md) · [Pi 5 benchmark](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/benchmark/README.md) · [Pi 5 replay guide](https://github.com/phuong-tran/coakka-publish/blob/main/docs/pi5-benchmark-quickstart.md) · [GitHub Sponsors](https://github.com/sponsors/phuong-tran) · [Ko-fi](https://ko-fi.com/phuongnamtran)

**[coakka-http-runtime-test](coakka-http-runtime-test.md)** — read and run the public C and C++
tests against the SDK you install. See how the tests check that requests
stay with the right service, resources are released, and failures are handled.

## Run the HTTP version samples

[Start with one HTTP request on 2.5.1](../docs/coakka-http-runtime/getting-started.md).
Install the exact published connector for your language through its registry
or package manager. Go 2.5.1 needs the [matching SDK 2.5.0](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1). For C/C++, see
[SDK 2.3.0 downloads, checksums and build instructions](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/native/README.md).

<a id="new-c-and-swift-231"></a>

### C# and Swift protocol exercises

| Language | Requirements and installation | Runnable sample |
| --- | --- | --- |
| C# | .NET 8 or later; [CoAkka.Http.Runtime on NuGet](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/csharp/README.md) | [C# protocol project](protocol-listeners/README.md#c) |
| Swift | Swift 6.0 or later; [SwiftPM installation](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/swift/README.md) | [Swift protocol project](protocol-listeners/README.md#swift) |

Choose `http1`, `http2`, `http3` or `multi` in either project. The
walkthrough shows the commands, certificate setup and expected responses.
The `multi` example serves all 3 HTTP versions on one TLS port.

The [protocol samples](protocol-listeners/README.md) use 2.5.1 for
Go, C#, Java, Kotlin, Node.js, Bun, Python and Swift.
The C and C++ exercises use SDK 2.3.0. They cover standalone HTTP/1.1, HTTP/2 and HTTP/3,
plus a shared TLS listener for Go, Node.js, Bun, Python, Java, Kotlin,
C# and Swift.

Find installed versions in the [download catalog](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime)
and changes in the [release history](../docs/coakka-http-runtime/releases/README.md). The published Pi 5 benchmark
records the connectors measured at 2.3.1.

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

## CoAkka HTTP Runtime Inspect

<a name="http-runtime-inspect"></a>
Inspect can browse a service’s published routes, try requests and export
OpenAPI. Its packages target macOS ARM64 and Linux ARM64. The service must
enable inspection before the companion can connect.
[Try Inspect 2.3.0 with a Node.js 2.3.2 service](inspect/README.md) · [Integration status](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/inspect/metadata-and-openapi.md#current-package-integration)

## Languages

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

For the current release, build and run the applicable
[protocol sample](protocol-listeners/README.md).
For package-level checks, run the [installed SDK 2.3.0 tests](coakka-http-runtime-test.md).

The command `bash coakka-http-runtime/run.sh verify` exercises the
[historical 1.0.0 feature examples](#languages) against their original
candidate archives. See [feature coverage](../docs/coakka-http-runtime/reference/FEATURES.md)
for the versions and scope of each recorded run.

[HTTP documentation](../docs/coakka-http-runtime/README.md) · [Other products](../README.md).

[HTTP version exercises](../docs/coakka-http-runtime/guides/http-versions/README.md) cover HTTP/1.1, HTTP/2, HTTP/3 and listener V1.

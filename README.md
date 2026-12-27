# CoAkka Samples

Run a CoAkka Runtime, HTTP Runtime or Logger example in your language.
Start with the guide for your product below. For an app-host sample, install
the exact published connector from its normal registry or package manager.

**Official Rust support** is available on crates.io for
[CoAkka HTTP Runtime 2.5.2](https://crates.io/crates/coakka-http-runtime-rust/2.5.2)
and [CoAkka Runtime 3.4.2](https://crates.io/crates/coakka-runtime-rust/3.4.2).
Cargo installs the matching native library for your target.
The [Tauri 3.4.2 adapter](https://crates.io/crates/coakka-runtime-tauri/3.4.2)
uses the same Runtime connector. Try the [HTTP server](coakka-http-runtime/rust/registry-basic/README.md),
[local request and reply](coakka-runtime/rust/registry-basic/README.md)
or [Tauri command](coakka-runtime/tauri/registry-basic/README.md).

[Using an AI assistant?](docs/common/ai-assistants.md) Choose the right package,
start from a runnable example and check the result. Try the Stock API in
[Swift](coakka-runtime/scenarios/stock-api-swift/README.md),
[Bun](coakka-runtime/scenarios/stock-api-bun/README.md),
[Rust](coakka-runtime/scenarios/stock-api-rust/README.md),
[C and C++](coakka-runtime/scenarios/stock-api-native/README.md),
[Go](coakka-runtime/scenarios/stock-api-go/README.md),
[Java](coakka-runtime/scenarios/stock-api-java/README.md),
[Kotlin](coakka-runtime/scenarios/stock-api-kotlin/README.md),
[C#](coakka-runtime/scenarios/stock-api-csharp/README.md),
[Python](coakka-runtime/scenarios/stock-api-python/README.md) or
[Node.js](coakka-runtime/scenarios/stock-api-node/README.md)
to use HTTP Runtime, Runtime and Logger in one process.
[Compare all eleven hosts](coakka-runtime/scenarios/stock-api-python/README.md#compare-all-eleven-hosts)
or [choose a desktop, Android or framework integration](docs/common/host-integrations.md).

**Raspberry Pi 5 benchmarks** · **[CoAkka Runtime](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/benchmark/README.md)** · **[CoAkka HTTP Runtime](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/benchmark/README.md)** · **[Run your first benchmark](https://github.com/phuong-tran/coakka-publish/blob/main/docs/pi5-benchmark-quickstart.md)**

## Choose what you want to build

[Compare runnable examples by language](SCENARIOS.md) or run
`bash run.sh coverage` to find a scenario before installing a package.
For HTTP, try [customer CRUD with SQLite](coakka-http-runtime/customer-crud/README.md).
For Runtime, [check stock in two languages](coakka-runtime/scenarios/stock-check/README.md).
Then run a [file service](coakka-http-runtime/operations/README.md) with live
controls or [route warehouse requests](coakka-runtime/scenarios/operations/README.md)
between two workers.

| I want to… | Product | Start here |
| --- | --- | --- |
| Call named application work across languages or processes | CoAkka Runtime | [Choose my language and run one example](docs/coakka-runtime/getting-started.md) |
| Build an HTTP API, web frontend or streaming endpoint | CoAkka HTTP Runtime | [Choose my HTTP language guide](docs/coakka-http-runtime/getting-started.md) |
| Record logs and see pressure when output falls behind | CoAkka Logger | [Choose my Logger example](docs/coakka-logger/README.md#start-with-one-consumer) |

### Try one Runtime request

On macOS or Linux with standard CPython 3.11 or later, run:

~~~sh
git clone https://github.com/phuong-tran/coakka-samples.git
cd coakka-samples
bash run.sh quickstart
~~~

The launcher installs `coakka-runtime-python==3.4.1` into a temporary virtual
environment and prints `accepted-hello`. For PowerShell or a manual install, see
the [Python first run](coakka-runtime/python/registry-basic/README.md).

<p align="center"><img src="docs/common/assets/brand/coakka-logo.png" alt="CoAkka" width="480"></p>

[CoAkka Portal](https://coakka.io) · [Documentation](docs/README.md) · [Current packages](docs/common/current-packages.md) · [Product layout and legacy locations](docs/common/product-layout.md)

**Contents**

[Choose a product](#choose-what-you-want-to-build) · [CoAkka Runtime](#coakka-runtime-languages-frameworks-and-app-hosts) · **[CoAkka HTTP Runtime](#coakka-http-runtime-shared-http-familiar-languages)** · [HTTP Inspect](#coakka-http-runtime-inspect) · [Runtime addons](#coakka-runtime-addons) · [Runtime Client / Inspect](#coakka-runtime-client-and-inspect) · [Node–Python demo](#try-the-nodepython-web-demo)

**Shared native cores. Familiar APIs across languages.**

CoAkka is a **polyglot, cross-platform ecosystem** built on shared native cores.
**CoAkka Runtime** is a **native-backed distributed runtime for
application-owned work**: for example, a Node.js checkout asking Python to
calculate a price. Your application keeps its handlers, business rules and data;
Runtime carries the request and reply across languages, processes and hosts.

Use **HTTP Runtime** to serve browser frontends and APIs, stream data or make
outbound HTTP requests. Use **Logger** for logging with bounded storage. Each
product can be adopted independently and has its own packages and versions.

**[Choose your language and run your first example](#choose-what-you-want-to-build)** ·
[Find packages, downloads and checksums](https://github.com/phuong-tran/coakka-publish/blob/main/docs/common/current-packages.md)

<a id="new-in-coakka-http-runtime-c-and-swift"></a>

## CoAkka HTTP Runtime protocol examples for C# and Swift

**C# 2.5.1** uses .NET 8 or later. **Swift 2.5.1** uses Swift 6.0 or later.
Both packages can serve HTTP/1.1, HTTP/2 and HTTP/3 on a shared TLS port.

| Language | Install and send a first request | Run the protocol examples |
| --- | --- | --- |
| C# | [CoAkka.Http.Runtime on NuGet](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/csharp/README.md) | [C# standalone and MultiProtocol](coakka-http-runtime/protocol-listeners/README.md#c) |
| Swift | [coakka-http-runtime-swift with SwiftPM](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/swift/README.md) | [Swift standalone and MultiProtocol](coakka-http-runtime/protocol-listeners/README.md#swift) |

[All HTTP Runtime examples](coakka-http-runtime/README.md) ·
[Current packages](docs/common/current-packages.md)

## Native examples and matching packages

Select the SDK for the product and host. Check the archive digest before
building. The HTTP examples use the same SDK as Go 2.5.1.

**[Runtime Core 3.4 SDK](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/native/README.md)** · **[HTTP Runtime SDK 2.5.0](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1)**

- [CoAkka Runtime C/C++ examples](coakka-runtime/native/README.md)
- [CoAkka HTTP Runtime protocol examples](coakka-http-runtime/protocol-listeners/README.md#c-and-c)
- [Runtime Test](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/coakka-runtime-test) · [HTTP Runtime Test](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/runtime-test)
- [Product layout and package downloads](docs/common/product-layout.md)

## Try the Node–Python web demo

Build a basket in your browser. Node.js sends it to a separate Python process,
which returns item prices, shipping and the total through CoAkka Runtime.

**[Run the demo and read the walkthrough](coakka-runtime/scenarios/order-quote-node-python/README.md)** · Runtime connectors for Node.js and Python **3.4.1** · Two terminals, no Docker required.

[![Node–Python demo: change the basket and receive an updated quote from Python.](docs/coakka-runtime/assets/node-python-order-quote-demo.gif)](coakka-runtime/scenarios/order-quote-node-python/README.md)

Change the quantities, request a quote and see Python return the updated total.
[View a still screenshot](docs/coakka-runtime/assets/node-python-order-quote-web.png).

## CoAkka Runtime: languages, frameworks and app hosts

CoAkka Runtime brings application-owned work to backend, desktop and device
applications through three complementary lanes:

### Message-Lane, File-Lane and Stream-Lane

| What your application needs | Runtime lane | Learn more |
| --- | --- | --- |
| Send commands, ask for results or publish events | **Message-Lane** | [Requests, replies and routing](docs/coakka-runtime/explanation/runtime-message-and-routing-model.md) |
| Move a stable file that already exists on the sending host | **File-Lane** | [File transfer](docs/coakka-runtime/guides/runtime-file-transfer.md) |
| Send live frames as they are produced, such as camera, audio or telemetry | **Stream-Lane** | [Streaming](docs/coakka-runtime/guides/runtime-streaming.md) |

Choose the integration that matches your code:

| Application language or host | Start here |
| --- | --- |
| JavaScript / TypeScript on Node.js and Bun; Python; Java and Kotlin; C#; Go; Swift | [Language-first Runtime examples](coakka-runtime/README.md#first-run-choose-your-language) |
| Spring Boot and Quarkus | [Framework customer applications](coakka-runtime/scenarios/customer-crud/framework-registry/README.md) |
| Electron desktop app and Tauri command | [Electron](coakka-runtime/electron/registry-basic/README.md) · [Tauri](coakka-runtime/tauri/registry-basic/README.md) |
| Rust | [Runtime 3.4.2 on crates.io](coakka-runtime/rust/registry-basic/README.md) |
| C / C++, Zig, Android and Mojo | [Source/archive guides and previews](coakka-runtime/README.md#other-languages-and-evaluations) |

Cargo installs the matching Core 3.4 library for Rust and Tauri.
C/C++ and Zig have versioned source or SDK guides. Android and Mojo are previews.

### Core and connector versions

Read a connector version such as `3.1.1` as Core generation `3.1`
and connector revision `1`, the connector's first release on that Core.
A connector fix can advance its own revision to `3.1.2` while using the
same Core SDK and native checksums. When the connector adopts Core `3.2`,
its first release on that generation is `3.2.1`.

On npm, Node.js, Bun and Electron `3.4.1` use Core 3.4. Electron installs
`coakka-runtime-node@3.4.1` as its exact dependency. See the [npm release record](docs/coakka-runtime/releases/2026-12-14-npm-node-bun-electron-runtime-3.4.1.md)
and [current package versions](docs/common/current-packages.md).

Go module `github.com/phuong-tran/coakka-runtime-go/v3` uses Core 3.4 at tag
`v3.4.1`. [Go installation and release record](docs/coakka-runtime/releases/2026-12-14-go-swift-runtime-3.4.1-github.md#go).

## CoAkka Runtime addons

**Artifact Source Addons** acquire and verify an exact model file from
**S3/MinIO**, **Hugging Face Hub**
or another provider, then deliver it through **File-Lane**. Already have a stable
local file? Use File-Lane directly.

**Native C is the maintained addon interface.** Use the catalog for package
requirements and the provider example for the Runtime version it actually
runs. The [Runtime 3.0.0 compatibility results](docs/coakka-runtime/guides/native-addons-runtime3.md)
document a separate verification on that release.

[Understand the workflow](docs/coakka-runtime/guides/runtime-addons.md) ·
[Choose a provider example](coakka-runtime/addons/README.md) ·
[Package and compatibility catalog](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/addons/README.md).

## CoAkka Runtime Client and Inspect

Try requests before writing another application, or inspect a request during
integration. Product names and released commands are listed separately:

| Product | Released command | Use it for |
| --- | --- | --- |
| [CoAkka Runtime Client](docs/coakka-runtime/operations/coakka-runtime-client.md) | `coakka-client` | Send requests from a terminal or script and inspect the result. |
| [CoAkka Runtime Inspect](docs/coakka-runtime/operations/coakka-runtime-inspect.md) | `coakka-runtime-inspect` | Explore Runtime facts and try request/reply in a browser. |

Each guide records the tool's version, connection setup and inspection scope.

## CoAkka HTTP Runtime: shared HTTP, familiar languages

**CoAkka HTTP Runtime** (`coakka-http-runtime`) provides a shared native HTTP
server and client. One service can deliver a browser frontend, run API handlers
in your chosen language and call other HTTP services.

- **Web frontends.** Serve built React, Vue, Svelte or other frontend assets
  alongside your API. Static mounts support index files, cache headers and
  single-page app (SPA) fallback. Explicit API routes take precedence over the
  fallback. [Serve frontend and backend](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/explanation/frontend-and-backend.md)
- **APIs and file transfers.** Route by method and path, accept buffered or
  streamed bodies, handle bounded uploads, and serve files with cache validators
  and byte ranges. [File delivery examples](docs/coakka-http-runtime/guides/file-delivery.md)
- **Streaming and realtime.** Stream response bodies, push browser updates
  with Server-Sent Events (SSE), or exchange messages over WebSocket.
  [Feature and example index](docs/coakka-http-runtime/reference/FEATURES.md)
- **Protocols and security.** Run standalone HTTP/1.1, HTTP/2 or HTTP/3
  listeners, or use MultiProtocol on one TLS port for buffered requests and
  responses. Use a standalone listener for streaming, SSE and WebSocket.
  TLS and mTLS options depend on the listener and package.
  [Listener examples](coakka-http-runtime/protocol-listeners/README.md)
- **Outbound HTTP.** Call other HTTP services with bounded capacity,
  deadlines, cancellation and TLS/mTLS where supported.
  [Client scope and roadmap](docs/coakka-http-runtime/explanation/introduction.md#outbound-http)
- **Operations.** Inspect health and liveness, enable bounded monitoring,
  replace handlers or publish route updates, and drain work on shutdown.
  [Capability matrix](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/reference/capabilities.md)

Language packages share HTTP behavior and fixes while handlers stay in your
language. An HTTP handler can ask CoAkka Runtime to perform named work; each
product can also be used independently.

**HTTP Runtime 2.5.1** is available for Node.js and Bun on npm, Python
on PyPI, Go through the `/v2` module, Java and Kotlin through Maven Central,
C# on NuGet and Swift through SwiftPM. Cargo installs [Rust 2.5.2 on crates.io](coakka-http-runtime/rust/registry-basic/README.md).

The first two numbers identify the Core generation. The last number
identifies the connector revision. Version 2.5.1 is revision 1 on Core 2.5.
See [how to read HTTP Runtime versions](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/versions.md)
and [run your first HTTP request](docs/coakka-http-runtime/getting-started.md).

### CoAkka HTTP Runtime Inspect

**Swagger-like exploration: browse routes, try HTTP requests and export
OpenAPI 3.0.3.** Inspect has its own browser UI and works with a service that
explicitly enables inspection.

Current Inspect archives cover **macOS ARM64** and **Linux ARM64**.
The Node.js example below declares route metadata and exports it as OpenAPI.

[Try Inspect with a local service](coakka-http-runtime/inspect/README.md) · [Inspect packages](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/inspect/README.md) · [Explore route metadata and OpenAPI](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/inspect/metadata-and-openapi.md).

## First time here?

1. Choose one product and your language above.
2. Follow that guide's prerequisites, run command and expected result.
3. Read its application source, then [choose a Runtime use case](docs/coakka-runtime/guides/examples-and-use-cases.md)
   or the selected product's next example.

## Explore further

- [New to CoAkka](docs/common/new-to-coakka.md) explains the products and the application model.
- [Documentation](docs/README.md) leads to integration, operation and reference.
- [All Runtime examples](coakka-runtime/README.md), [HTTP examples](coakka-http-runtime/README.md)
  and [Logger examples](coakka-logger/README.md) show their own language coverage.
- [Current packages](docs/common/current-packages.md) records released versions.
- [Troubleshooting](docs/coakka-runtime/operations/troubleshooting.md) helps with Runtime setup.

Repository helpers: run bash run.sh list to list examples, or bash run.sh doctor
to inspect prerequisites. You only need the tools for the example you choose.

Samples is a rolling repository. Follow each example's declared dependencies;
versioned source mirrors retain their original content.
[Publish](https://github.com/phuong-tran/coakka-publish) hosts package catalogs
and versioned downloads. [Product layout](docs/common/product-layout.md) explains the repository map.

[Contributing](CONTRIBUTING.md) · [Support](SUPPORT.md) · [Changelog](CHANGELOG.md)

## Support and contact

For help running a sample or integrating a connector, email [support@coakka.io](mailto:support@coakka.io).
For general inquiries or partnerships, email [contact@coakka.io](mailto:contact@coakka.io).
See [Contact and support](docs/common/contact-and-support.md) for issue trackers
and private reporting.

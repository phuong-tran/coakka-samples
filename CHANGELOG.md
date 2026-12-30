# Changelog

This rolling changelog summarizes changes to the public runnable sample
surface. It is not a repository release ledger. Artifact versions, manifests,
and checksums live in the versioned
[`coakka-publish`](https://github.com/phuong-tran/coakka-publish) warehouse.

## Rust Checkout and Python Billing — 2026-12-30

- Added an [HTTP edge](coakka-runtime/scenarios/rust-python-billing-quote/README.md#rust-http-edge)
  that reuses the same Python quote handler. Exercise HTTP status mapping,
  client disconnect, shutdown during a call and port reuse.
- Added a [two-process quote example](coakka-runtime/scenarios/rust-python-billing-quote/README.md)
  with pinned crates.io and PyPI packages. Try a missing route, stop and
  restart the worker, then check the next request after a late reply.

## Stock API and Logger across hosts — 2026-12-27

- Added [Swift](coakka-runtime/scenarios/stock-api-swift/README.md),
  [Bun](coakka-runtime/scenarios/stock-api-bun/README.md),
  [Rust](coakka-runtime/scenarios/stock-api-rust/README.md)
  and [C and C++](coakka-runtime/scenarios/stock-api-native/README.md)
  to the shared HTTP, worker and Logger examples. The
  [comparison](coakka-runtime/scenarios/stock-api-python/README.md#compare-all-eleven-hosts)
  runs eleven hosts with `--compare-eleven`. Use `--compare-six` for the previous set.
- Updated [assistant guidance](docs/common/ai-assistants.md) and
  [archive choices](docs/common/current-packages.md#logger-source-and-native-archives).
  The public launchers distinguish first runs from historical releases.
  Pressure examples separate size refusals and level filtering from a full queue.
  Published connector and Core artifacts are unchanged.

## Go Stock API and deployment — 2026-12-27

The [Go Stock API](coakka-runtime/scenarios/stock-api-go/README.md)
combines Runtime v3.4.1, HTTP Runtime v2.5.1 with SDK 2.5.0 and Logger
v1.2.6. The [six-language check](coakka-runtime/scenarios/stock-api-python/README.md#compare-all-six-languages)
includes Go alongside Java, Kotlin, Python, Node.js and C#. Public Go
launchers use the current modules. The SDK installer verifies the archive
checksum. Logger checks a full queue and an oversized record separately.
[Package the sample](coakka-runtime/scenarios/stock-api-go/README.md#package-for-another-machine)
to run it away from the build machine's SDK and Go cache.
[Go assistant guide](docs/common/ai-assistants.md#go-stock-api).

## Java and Kotlin Stock API — 2026-12-27

Run the [Java](coakka-runtime/scenarios/stock-api-java/README.md)
or [Kotlin](coakka-runtime/scenarios/stock-api-kotlin/README.md)
example using Runtime 3.4.1, HTTP Runtime 2.5.1 and Logger 1.2.2 from
Maven Central. The sample build selects the HTTP native ZIP for the JVM.
The [five-language check](coakka-runtime/scenarios/stock-api-python/README.md#compare-all-five-languages)
compares both examples with Python, Node.js and C# for queue pressure,
body rejection, a missing route and recovery. The [AI guide](docs/common/ai-assistants.md#java-stock-api)
covers both shutdown paths. The JVM Logger examples check oversized
records separately from full queues.

## C# Stock API and NuGet first run — 2026-12-27

The [C# Stock API](coakka-runtime/scenarios/stock-api-csharp/README.md)
uses the three NuGet packages in one process. [Compare all three languages](coakka-runtime/scenarios/stock-api-csharp/README.md#compare-all-three-languages)
to check log pressure, body rejection, a missing worker route and recovery.
The [Runtime launcher](coakka-runtime/csharp/registry-basic/README.md)
now starts the public NuGet example with `bash run.sh coakka-runtime csharp`.
The private feed remains a separate, explicit choice.

## Python Stock API and PyPI examples — 2026-12-27

The [Python Stock API](coakka-runtime/scenarios/stock-api-python/README.md)
matches the [Node.js example](coakka-runtime/scenarios/stock-api-node/README.md)
on four replies and three accepted records. An optional comparison checks
the response IDs, event order and counters. The
[Python Runtime examples](coakka-runtime/python/README.md)
use PyPI 3.4.1 by default. The [Logger pressure check](coakka-logger/python/pressure/README.md)
counts only `QUEUE_FULL` as a queue refusal.

## Node.js Stock API and Checkout shutdown — 2026-12-27

The [Stock API](coakka-runtime/scenarios/stock-api-node/README.md)
shows four HTTP requests, a local Runtime handler and a full Logger queue
that accepts new records after a read. The
[Checkout API](coakka-runtime/scenarios/order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products)
keeps handling stop signals while it drains and prints its report.
The [integration guide](docs/common/ai-assistants.md#combine-products-when-the-application-needs-both)
explains which records to expect and how to run a continuous reader.

## AI-assisted logging and native Runtime checks — 2026-12-27

The [Logger guide](docs/coakka-logger/guides/ai-assisted-integration.md)
shows how to verify a record, reproduce queue pressure and check shutdown
with Node.js or Python. The [native C and C++ example](coakka-runtime/native/basic/README.md)
and [C pressure example](coakka-runtime/native/pressure/README.md)
now show the Core 3.4 identity reported by the pinned SDK.

## AI assistants and HTTP services — 2026-12-27

The [assistant guide](docs/common/ai-assistants.md) distinguishes HTTP calls,
named Runtime work and logging. The [HTTP walkthrough](docs/coakka-http-runtime/guides/ai-assisted-integration.md)
covers a first request, a failed outbound call and recovery after connection
pressure. Repository instructions now point to the guide for each product.

## Rust sample and benchmark versions — 2026-12-27

The [HTTP guide](coakka-http-runtime/README.md) now identifies Rust 2.5.2
as the version used in the [Pi 5 AUTO comparison](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/benchmark/rust-full-runs-rpi5.md).
The [Runtime sample](coakka-runtime/rust/registry-basic/README.md) uses
3.4.2. The [Runtime benchmark](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/benchmark/README.md#rust)
retains the pre-release 3.4.1 results on the same Core 3.4 library.

## Registry commands for Rust and Tauri — 2026-12-27

From the Samples root, use `bash run.sh coakka-http-runtime rust` for
the HTTP server, `bash run.sh coakka-runtime rust` for a request and reply,
or `bash run.sh coakka-runtime tauri` for the command example. Each command
uses Cargo with a checked-in lockfile. The old source examples keep their
explicit names and release pins. The local archive check follows those pins.

The [protocol listeners](coakka-http-runtime/protocol-listeners/README.md)
now use Maven to prepare the Java and Kotlin dependencies. The Go example
resolves the module before linking with the native SDK.

## Tauri command on crates.io — 2026-12-27

The [Tauri 3.4.2 command](coakka-runtime/tauri/registry-basic/README.md) uses the published adapter
and Rust connector. Run it from the terminal with `cargo run --locked`.
The previous source archive examples keep their original dependencies.

## First runs for Rust packages — 2026-12-27

Run the checked-in [Rust HTTP server](coakka-http-runtime/rust/registry-basic/README.md)
or the [local Rust request and reply](coakka-runtime/rust/registry-basic/README.md)
with `cargo run --locked`. Each Cargo project pins the version and registry checksum.

See the release records for [HTTP Runtime 2.5.2](docs/coakka-http-runtime/releases/2026-12-27-crates-io-coakka-http-runtime-rust-2.5.2.md)
and [Runtime 3.4.2](docs/coakka-runtime/releases/2026-12-27-crates-io-coakka-runtime-rust-3.4.2.md)
for the bundled libraries, checksums and migration steps.

## Common exercises across ten hosts — 2026-12-26

- Try eight [HTTP file service exercises](coakka-http-runtime/operations/README.md)
  including binary transfers, WebSocket reconnect, live configuration,
  mutual TLS and Inspect with the 2.5.1 packages.
- Run seven [warehouse exercises](coakka-runtime/scenarios/operations/README.md)
  with Runtime 3.4.1. Check caller and worker combinations on loopback.
  Swift uses a peer for replica routing and snapshot replacement. C# uses
  one for snapshot replacement.
- Compare [examples by language](SCENARIOS.md) and check the source inventory
  with `bash run.sh coverage --check`.
- Use [HTTP Runtime 2.5.1](coakka-http-runtime/README.md) to serve the same
  JSON API with in-memory or SQLite storage. The C and C++ listeners now
  use SDK 2.5.0 and include MultiProtocol.
- Run [Runtime 3.4.1 stock lookup](coakka-runtime/scenarios/stock-check/README.md)
  locally or over loopback TCP. Switch the caller and worker languages, stop
  the worker and try a deadline.
- The Spring Boot customer launchers check port availability and stop only
  services they started. Use Ctrl+C in the original terminal.

## HTTP Runtime 2.5 companion examples — 2026-12-22

- The [Inspect walkthrough](coakka-http-runtime/inspect/README.md) uses
  Node.js 2.5.1 with Inspect 2.5.0. The [native tests](coakka-http-runtime/coakka-http-runtime-test.md)
  use HTTP Runtime SDK 2.5.0.
- The [Pi camera 1.1.3 source build](coakka-runtime/demos/rpi-camera/README.md#build-from-public-source)
  uses HTTP Runtime SDK 2.5.0 for the web gateway. The guide pairs it with
  Runtime 3.4 for media and keeps the older binary downloads separate.
  Live preview now continues past the first image and switches to a fresh
  HTTP response between frames as each response fills. See the
  [preview controls](coakka-runtime/demos/rpi-camera/README.md#watch-a-live-preview).
  The Pi configures the microphone at startup and begins capture on the
  first audio read to avoid a buffer overrun while the subscriber connects.
  The recorder now keeps the last video frame when the audio ends first.

## HTTP Runtime 2.5.1 — 2026-12-22

- [Customer CRUD](coakka-http-runtime/customer-crud/README.md) uses 2.5.1
  for Node.js, Python and Kotlin. The [Order Quote checkout API](coakka-runtime/scenarios/order-quote-node-python/README.md)
  also uses HTTP Runtime Node.js 2.5.1. Its pricing worker keeps Runtime 3.4.1.
- The [HTTP listener examples](coakka-http-runtime/protocol-listeners/README.md)
  use connector 2.5.1 for Python, C#, Node.js, Bun, Java, Kotlin, Go and Swift.
  Start a listener, request `GET /hello` and check for `200` and `hello`.
  See the [first request guide](docs/coakka-http-runtime/getting-started.md).
- The Go sample pairs its `/v2` module with SDK 2.5.0. The C# project pins
  `CoAkka.Http.Runtime` and the Swift package pins the exact SwiftPM tag.
  The standalone C and C++ listeners keep SDK 2.3.0.

## Runtime Core 3.4 — 2026-12-14

- The native C/C++ basic and queue-pressure samples build against the
  locked Core 3.4 SDK and verify its archive checksum.
  [Native examples](coakka-runtime/native/README.md).
- The registry and Git-based first runs use Runtime 3.4.1 connectors
  on Core 3.4. [Core 3.4 changelog](docs/coakka-runtime/CHANGELOG.md#core-34) ·
  [First-run index](docs/coakka-runtime/getting-started.md).

## Runtime Go and Swift 3.3.2 — 2026-12-04

- The [Go first run](coakka-runtime/go/registry-basic/) uses the public
  `/v3` module at `v3.3.2`. The [Swift first run](coakka-runtime/swift/registry-basic/)
  resolves Git tag `v3.3.2` through SwiftPM. Both print `accepted-hello`
  with bundled Core 3.3.

## Runtime Node.js, Bun and Electron 3.3.2 — 2026-12-04

- Updated the [Node.js](coakka-runtime/node/registry-basic/),
  [Bun](coakka-runtime/bun/registry-basic/) and
  [Electron](coakka-runtime/electron/registry-basic/) first runs with exact
  npm pins and lockfiles. Electron resolves Node.js 3.3.2. The
  [Node.js and Python quote](coakka-runtime/scenarios/order-quote-node-python/)
  sample pins Node.js 3.3.2 and Python 3.3.1.

## HTTP Runtime 2.3.1 — 2026-11-18

- Add runnable HTTP/1.1, HTTP/2, HTTP/3 and shared TLS listener samples
  for C# and Swift. See [HTTP version samples](coakka-http-runtime/protocol-listeners/README.md).
- Pin C# to `CoAkka.Http.Runtime` 2.3.1 on NuGet and Swift to the
  public `coakka-http-runtime-swift` 2.3.1 Git tag. All seven language
  connectors use Core SDK 2.3.0 and ABI 10.
- Highlight both new connectors on the repository and HTTP sample indexes,
  with installation, prerequisites and protocol walkthroughs.

## HTTP Runtime 2.2.1 — 2026-11-12

- Added separate [HTTP/1.1, HTTP/2, HTTP/3 and shared-port exercises](docs/coakka-http-runtime/guides/http-versions/README.md),
  with commands and expected protocol output.
- Added [runnable examples](coakka-http-runtime/protocol-listeners/README.md)
  for C, C++, Go, Node.js, Bun, Python, Java and Kotlin. The same-port
  example uses listener V1 in C, C++, Node.js or Bun.
  [Release notes](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/release-2.2.1.md)

## Runtime 3.2.1 — 2026-11-05

Pinned the JVM, Spring Boot, Quarkus, Node.js, Bun, Electron, Python, C#, Go
and Swift first runs to Runtime 3.2.1. The Rust, Tauri Intents, Zig and Mojo
examples use the published 3.2.1 source archives. The Android guide uses the
separate 3.2.1 preview AAR. See the
[first-run index](docs/coakka-runtime/getting-started.md) and
[Current Packages](docs/common/current-packages.md).

## HTTP Runtime 2.0.1 — 2026-11-04

- Updated first-request samples and the native contract suite to use HTTP
  Runtime `2.0.1`. The suite includes outbound address and TLS regressions.
  [First request](coakka-http-runtime/registry-basic/README.md)
- Switched the Raspberry Pi camera source to SDK `2.0.1` and removed its LAN
  IP workaround after testing live resolution changes on a Pi 5.
  [Camera sample](coakka-runtime/demos/rpi-camera/README.md)

## 3.0.0 — 2026-10-30

- Added examples using released Runtime 3.0.0 packages for Java/Kotlin, Spring Boot,
  Quarkus, Node.js, Bun, Electron, Python, C#, Go and Swift, reusing ordinary
  application handlers and business data. No separate Core installation is
  required for the normal package path.
- Grouped product navigation and documentation by CoAkka Runtime, HTTP Runtime
  and Logger, with shared guidance in docs/common. Historical pinned examples
  retain their named dependencies and scope.
- See the [Runtime 3.0.0 changelog](docs/coakka-runtime/CHANGELOG.md) for breaking
  changes, migration, Core defaults, platform scope and actual release receipts.
  Select matching source and package versions; other candidate/preview lanes
  are not published by this entry.

## 2026-08-21

- Expanded the repository front door so Node.js, Bun, and Electron have
  separate npm package and sample instructions. Tauri is identified as a
  checksum-pinned Rust source archive, and Android `1.2.0` as an Android preview
  candidate without a public Maven coordinate.
- Advanced the Client and Inspect samples, archive pins, Docker bundle pins,
  and Docker Hub defaults to Runtime
  `2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be`. Native package smoke passes on
  macOS ARM64; both published images pass their Linux amd64/arm64 live gates.

## 2026-08-20

- Advanced the direct JVM Runtime samples to Maven Central
  `io.github.phuong-tran.coakka:runtime:2.5.2`. Clean Java 8/current-JVM
  consumers pass over native generation
  `2.5.0+4b65d0b2256037bf7fc180bfa6df8c41efc1dd6a`; Spring Boot and Quarkus
  adapter coordinates remain independently pinned to `2.4.1`.
- Advanced npm, PyPI, NuGet, Go, and Swift Runtime samples to the
  connector-first replica-owner releases `2.5.2`, Go `v1.8.2`, and Swift
  `v2.5.2`. Public-registry and remote-tag consumers pass while the native
  generation remains `2.5.0+4b65d0b2256037bf7fc180bfa6df8c41efc1dd6a`.
- Advanced npm, PyPI, and NuGet Runtime samples to registry-verified `2.5.1`
  from connector source `11c1555`. The package-only patch keeps native
  generation `2.5.0+4b65d0b2256037bf7fc180bfa6df8c41efc1dd6a` unchanged;
  Node.js, Bun, Electron, Python, and C# public-registry consumers pass.
- Advanced Python runtime samples to registry-verified
  `coakka-v2-connector==2.5.0` over exact native generation
  `2.5.0+4b65d0b2256037bf7fc180bfa6df8c41efc1dd6a`. The public wheel is
  byte-identical to candidate `6b56a27`; basic request/reply, deadletter, and
  hot-reload samples install from PyPI in disposable environments.
- Advanced Node.js, Bun, Electron, and Spring Boot-to-Node runtime samples to
  registry-verified npm Runtime `2.5.0` over exact native generation
  `2.5.0+4b65d0b2256037bf7fc180bfa6df8c41efc1dd6a`. Clean Node.js request/reply
  and deadletter, Bun request/reply, and Electron intent smokes pass.
- Advanced the C# runtime sample to registry-verified
  `CoAkka.Runtime==2.5.0` over exact native generation
  `2.5.0+4b65d0b2256037bf7fc180bfa6df8c41efc1dd6a`. The downloaded repository-signed
  package passes request/reply and route-miss deadletter consumers on .NET 8,
  9, and 10.
- Advanced the Go runtime basic/deadletter samples to `v1.8.1` and the Swift
  runtime basic sample to exact `2.5.1`. Clean consumers resolve both remote
  tags, load native generation
  `2.5.0+4b65d0b2256037bf7fc180bfa6df8c41efc1dd6a`, and complete their expected
  request/reply or deadletter paths on macOS ARM64.

## 2026-08-18

- Retargeted the native C/C++ sample front door to five-platform Runtime
  candidate `2.5.0+4b65d0b2256037bf7fc180bfa6df8c41efc1dd6a`. File Lane and
  Stream Lane owner grants are available through the additive native C ABI;
  registry-backed high-level samples remain on their published 2.4.x
  coordinates until their own package trains are promoted.
- Advanced Node.js, Bun, and Electron samples to registry-verified Runtime
  `2.4.1` and Logger `1.2.7`, with Node.js 22, Bun 1.2.0, and Electron 42
  minimum hosts. Clean public-registry request/reply, emit/drain, and Electron
  intent smokes pass.
- Advanced Tauri samples to Runtime `2.4.1-source` and Logger `1.2.2-source`.
  The Rust command, Tauri v2 desktop scaffold, and logger intent consumers pass
  against the promoted source archives.

## 2026-08-17

- Moved the Spring Boot starter and Quarkus extension samples from the static
  GitHub Maven mirror to Maven Central coordinates
  `io.github.phuong-tran.coakka:spring-boot-starter:2.4.1` and
  `io.github.phuong-tran.coakka:quarkus-extension:2.4.1`.
- Advanced C# Runtime and Logger samples to NuGet `CoAkka.Runtime==2.4.1` and
  `CoAkka.Logger==1.2.3`. Disposable consumers now target `net8.0`; the same
  public packages are verified on .NET 8, 9, and 10 while retaining their
  existing native generations.
- Moved runnable JVM Runtime samples from the static GitHub Maven mirror to
  Maven Central coordinate `io.github.phuong-tran.coakka:runtime:2.4.1`. The
  distribution embeds native generation `2.4.0+c2f53117`; framework adapter
  samples retain their separately versioned coordinates.

## 2026-08-12

- Updated the public architecture path to show how CoAkka runtime TLS/mTLS,
  connection strategies, cluster routing, failover, generations, and runtime
  evidence replace the service-mesh data plane for CoAkka traffic.
- Added the startup development path to the public onboarding surface: begin
  embedded, debug multiple language processes locally when useful, and add
  containers or independent services only when the product has a concrete
  reason.
- Advanced the Swift runtime sample to the exact `v2.4.0` tag over native
  generation `2.4.0+c2f53117`; package readiness and a clean remote-tag
  request/reply consumer pass on macOS ARM64.
- Advanced `coakka-client` and `coakka-runtime-inspect` sample pins to the
  immutable five-platform `2.4.0+c2f53117` archives in `coakka-publish`.
- Advanced Python samples to registry-published
  `coakka-v2-connector==2.4.0` over native generation `2.4.0+c2f53117`.
  Disposable installs pass request/reply, matched deadletter, route hot reload,
  and local desktop CRUD; local routes use embedded delivery without a TCP
  listener.
- Advanced C# samples to registry-published `CoAkka.Runtime==2.4.0` over
  native generation `2.4.0+c2f53117`. A clean NuGet restore loads the package
  and passes request/reply plus matched deadletter; the Spring Boot-to-C#
  scenario completes live CRUD with explicit network-node listeners.
- Advanced Node.js, Bun, and Electron samples to registry-published npm runtime
  `2.4.0` over native generation `2.4.0+c2f53117`.

## 2026-08-10

- Advanced Python samples to registry-published
  `coakka-v2-connector==2.3.0` over native generation `2.3.0+a83ab412`.
  Clean request/reply, matched deadletter, hot reload, and local desktop CRUD
  pass; the package exposes File Lane and Stream Lane.
- Advanced the C# sample to registry-published `CoAkka.Runtime==2.3.0` over
  native generation `2.3.0+a83ab412`. The repository-signed package preserves
  every staged entry, clean request/reply/deadletter passes, and the package
  exposes File Lane and Stream Lane.
- Advanced Node.js, Bun, and Electron samples to registry-published npm runtime
  `2.3.0` over native generation `2.3.0+a83ab412`. Clean package-manager
  smokes cover Node.js and Bun request/reply, Node.js deadletter, and Electron
  main-process intent. The npm connectors now expose File Lane and Stream Lane.

## 2026-08-09

- Advanced Go and Swift samples to documentation-integrity patches `v1.5.1`
  and `v2.1.1`. Both keep native generation `2.1.0+60ddf70d`, use the
  canonical public file-lane contract, and pass clean consumer request/reply.
- Advanced Python samples to registry-published
  `coakka-v2-connector==2.1.0`; the clean consumer loads native
  `2.1.0+60ddf70d` and completes request/reply.
- Advanced Node.js, Bun, and Electron samples to npm runtime patch `2.1.1`,
  whose README links to the canonical public file-lane contract.
- Advanced C# samples to registry-published `CoAkka.Runtime==2.1.0`; the clean
  consumer loads native `2.1.0+60ddf70d` and passes request/reply/deadletter.
- Advanced the native, JVM/Maven, connector-archive, Go, Swift, coakka-client,
  and coakka-runtime-inspect samples to runtime `2.1.0+60ddf70d`. The Go module
  tag is `v1.5.1` because its established module path has no `/v2` suffix;
  SwiftPM uses `v2.1.1`.
- Added the public C11 file-lane runtime test and detailed file-transfer guide.
  The exact `9 MiB + 731 byte` archive-driven transfer passes with matching
  SHA-256 and durable receiver completion on macOS ARM64, Linux ARM64/x86-64,
  and Windows x86-64 under Windows 11 ARM64 emulation.
- Advanced npm Node.js, Bun, and Electron samples to registry-published
  `2.1.0`; clean Node.js and Bun installs complete native request/reply and
  Electron resolves its exact Node connector dependency.

## 2026-08-08

- Advanced all current runtime samples to the corrective five-platform train:
  native/JVM/source artifacts `1.4.1+9e02a51d`, npm and PyPI `1.4.6`, NuGet
  `1.4.7`, and Go/Swift `v1.4.1`. Native, JVM, Node, Bun, Python, Go, Swift,
  C#, Rust, Tauri, Zig, and Mojo consumer smokes load runtime `1.4.1` on macOS
  ARM64; immutable evidence-runner and Docker-demo lanes retain their own
  independently released versions.
- Added stale-pin checks for the superseded runtime coordinates so sample CI
  rejects future current-version drift.

## 2026-08-03

- Removed the hosted ASan/UBSan lane. Static-analysis and sanitizer controls
  remain in `runtime-test/` for explicit local or evaluator runs; normal sample
  CI keeps only bounded non-sanitized profiles.
- Added configurable public C11 `race` and route-snapshot `hot-reload` modes.
  They cover multi-producer terminal accounting, submit-versus-stop
  convergence, independent runtime lifecycle contention, per-generation
  snapshot observation, and explicit sanitizer scope. Regular CI uses small
  profiles; the same harness remains scalable for external runtime evaluation.
  Windows source builds derive the consumer import library from the checked-in
  public export definition without changing the published runtime DLL.
- Clarified that TLS/mTLS and connection strategies are available through full
  host-language runtime connectors, added Kotlin/JVM startup examples, and
  kept C/C++ snippets explicitly scoped to native and connector-level use.
  Root README and Q&A entrypoints now link directly to those canonical guides,
  and the edge/IoT guide identifies TLS/mTLS for secured network boundaries.
- Advanced the C# runtime samples to registry-verified
  `CoAkka.Runtime==1.4.6`, which fixes the NuGet gallery logo and public C#
  transport documentation link while retaining native runtime generation
  `1.4.0+2cee86bf` for macOS ARM64, Linux ARM64, and Windows x86-64.
- Advanced the Python runtime samples to registry-verified
  `coakka-v2-connector==1.4.5`, which embeds native runtime generation
  `1.4.0+2cee86bf`. Basic, deadletter, hot-reload, and desktop-local samples
  continue to install from PyPI in disposable environments.

## 2026-08-02

- Aligned public artifact pins and runnable archive consumers with runtime
  `1.4.0+2cee86bf`; macOS ARM64 tools select their 1.4.0 bundles while other
  tool platforms retain explicitly reported compatible generations.
- Moved the primary Linux public-surface and sanitizer evidence to Linux ARM64,
  the Linux platform included in the exact 1.4.0 native matrix. The sanitizer
  lane now executes both workload and four-mode connection-strategy contracts.
- Added immutable SHA-256 verification for the Linux x86-64 native compatibility
  package and Windows compatibility evidence runner.
- Refreshed Rust, Tauri, Mojo, and Zig archive samples to the 1.4.0 connector
  generation, including Zig's structured startup result and platform loader
  bridge.
- Promoted the auditable native public-ABI harness to root-level
  `runtime-test/`, kept the historical path as a compatibility wrapper, and
  made correctness and connection-strategy evidence visible before optional
  benchmark tooling.
- Added a Linux CI lane that runs Clang static analysis and the consumer
  harness with ASan/UBSan while preserving Windows, macOS, and Linux
  portability coverage.
- Added the canonical CoAkka guardian logo and brand guide, with shared assets
  synchronized from the runtime documentation source.
- Added canonical ecosystem, connection-strategy, TLS/mTLS, support, and
  troubleshooting guides.
- Made the multi-language and multi-platform ecosystem, verified compatibility
  boundary, and contact paths visible from the root README.
- Kept examples free of unverified benchmark claims.
- Clarified that Windows, macOS, and Linux remain distribution targets while
  bundled bytes, source compilation, and end-to-end execution are reported as
  separate evidence.
- Added strict public C11 connection-strategy evidence for all four modes,
  atomic rejection/rollback, complete runtime lifecycle, and post-start
  immutability, plus Clang static-analysis and consumer ASan/UBSan entrypoints.
- Documented connected `coakka-client runtime-info` snapshots and inspect
  transport diagnostics, including capability truth, connection-policy
  provenance, and non-secret TLS/mTLS state.

## 2026-07-31

- Extended the native public-ABI evidence harness across Linux, macOS, and
  Windows with platform-specific runners and the same JSON/invariant contract.
- Made controlled Linux the preferred deployment-oriented measurement host;
  Docker, CI, UTM, and other VM runs remain portability gates.

## 2026-07-25

- Pointed native `coakka-client`, `coakka-runtime-inspect`, `coakka-client`
  Docker bundle, and Docker Hub sample lanes at the `1.3.1+0da8c2d9`
  stop-backpressure hotfix artifacts/images.
- Refreshed artifact manifest checksum pins used by container rebuild docs and
  sample scripts.

## 2026-07-24

- Documented the public runnable sample surface in a root changelog.
- Added a public sample-lanes map and refreshed root sample tables for
  Bun, Tauri, and Electron logger lanes.
- Moved JavaScript coakka-runtime/logger samples to the published npm packages.
- Added a first-reader `New To CoAkka` entrypoint that explains the runtime,
  logger, package install path, and the relationship between `coakka-samples`
  and `coakka-publish`.

## 2026-07-23

- Added Runtime Bun samples that consume the public Bun runtime connector
  package.
- Added Runtime Tauri samples that send application intent to the native host
  boundary.
- Added Runtime Electron samples, including basic and desktop-intent paths.
- Added Logger Bun, Tauri, and Electron sample lanes.
- Added or refreshed walkthrough recordings and GIFs for runtime language
  lanes.
- Expanded desktop documentation with short before/after framing for the
  intent boundary.

## 2026-07-20

- Added `coakka-runtime-inspect` sample coverage across Linux, macOS, and
  Windows archive lanes.
- Added the runtime inspect browser walkthrough.
- Added the runtime inspect Docker wrapper and Docker Hub sample image path.
- Kept native dependency checks generic for inspect sample artifacts.

## 2026-07-19

- Added the `coakka-runtime-inspect` lane.
- Added runtime-client Docker Hub and Docker walkthrough sample paths.
- Embedded the runtime-client walkthrough GIF and clarified the public runtime
  client onboarding path.
- Pointed samples at public GitHub Release assets and manifest-backed artifact
  resolution.

## 2026-07-18

- Promoted runtime samples to the public `1.3.1` artifact train.
- Added runtime-client sample runners, smoke coverage, guide docs, direct
  download links, and automation recording.
- Made `runtime-client` the terminal-first sample path.
- Clarified sample repository boundaries and the public artifact repository
  relationship.

## 2026-07-06

- Promoted runtime samples to the `1.2.1` train.
- Promoted logger samples to the `1.2.1` train.
- Promoted Windows-parity runtime and logger sample coverage.
- Added public Q&A coverage for runtime boundaries, service-mesh boundaries,
  Dapr comparisons, and adoption posture.
- Added community repository templates and contribution/support entrypoints.

## 2026-07-05

- Refreshed samples and containers for updated runtime trains.
- Strengthened logger docs and public Q&A.
- Refreshed container screenshots and publish commands.

## 2026-05

- Opened the public runnable sample surface.
- Added artifact pin and checksum verification against the publish manifest.
- Added runtime native, JVM, Python, Node.js, Go, C#, Rust, Mojo, Zig, and
  native C/C++ sample lanes.
- Added logger JVM, Python, Node.js, Go, C#, Rust, Mojo, Zig, and native sample
  lanes.
- Added container samples, framework samples, cluster routing docs, runtime
  message/routing docs, and benchmark guardrail documentation.

# CoAkka Runtime Changelog

CoAkka Runtime is a polyglot, native-backed distributed runtime for
application-owned work. This page explains what changed for application
developers; the [current package ledger](../common/current-packages.md) owns
installation versions, and [release history](releases/README.md) retains the
individual release records and package details.

## Core 3.4

The standalone SDK uses C ABI 1 and the `tcp-frame/1` wire protocol. It
includes native libraries for Linux x86-64 and ARM64, macOS ARM64, and
Windows x86-64 and ARM64. Published Runtime connector revision 3.4.1 uses
this Core generation.

- **Request failover.** Core can try another eligible endpoint after a
  confirmed refusal before handoff. Each attempt uses the original request
  deadline. Ambiguous delivery produces one terminal result without an
  automatic resend.
- **Multiplexed TCP.** Expiry retires the affected stream and drops its late
  reply. Other in-flight requests keep their correlation and can continue
  using the connection.
- **mTLS on Windows.** Client-pool and single-flight connections report
  certificate rejection separately from an ordinary connection reset.
- **Shutdown.** The framed queue reports zero depth when joined stop returns.

[Download the SDK and verify its checksum](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/native/releases/3.4%2B2af7d7bbff82400ef7a4193ea74e764c67c8e5e8) ·
[Build and run the Core 3.4 regressions](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md#core-34-installed-regression-tests)

## Tauri 3.4.2

The [Tauri adapter](releases/2026-12-27-crates-io-coakka-runtime-tauri-3.4.2.md) now installs from crates.io.
It pins the Rust connector to `3.4.2`, so a new application gets the
matching Core 3.4 library when it builds. Replace both path dependencies
together when upgrading from the source checkout.

## Rust 3.4.2

[Revision 2](releases/2026-12-27-crates-io-coakka-runtime-rust-3.4.2.md)
includes the Core 3.4 library through a target-specific Cargo dependency.
Existing exact pins need a version update. The ABI and Rust imports stay the same.

## Rust 3.4.1

The [Rust package on crates.io](releases/2026-12-27-crates-io-coakka-runtime-rust-3.4.1.md)
used Core 3.4 with ABI 1 and required a separate native SDK. Existing
lockfiles can still select this revision. For a new install, use [3.4.2](#rust-342).

## Go and Swift 3.4.1

The Go module and SwiftPM package adopt Core 3.4 with C ABI 1. Core
preserves the original deadline across eligible failover and isolates
late replies to the expired stream on multiplexed TCP.
[Install and verify the GitHub releases](releases/2026-12-14-go-swift-runtime-3.4.1-github.md).

## JVM, Spring Boot and Quarkus 3.4.1

The three Maven Central packages use Core 3.4 and C ABI 1. The Runtime
JAR supports Java 8 or later. Spring Boot and Quarkus use Java 17 or later
on their documented compatible framework versions.
[Install and verify the Maven packages](releases/2026-12-14-jvm-spring-quarkus-runtime-3.4.1-maven-central.md).

## C# / .NET 3.4.1

`CoAkka.Runtime` adopts Core 3.4 with C ABI 1 and keeps its .NET 8 floor.
[Install and verify the NuGet package](releases/2026-12-14-nuget-csharp-runtime-3.4.1.md).

## Node.js, Bun and Electron 3.4.1

All six npm install names adopt Core 3.4 with C ABI 1. Core preserves the
original request deadline across eligible failover and isolates late replies
to the stream that expired on a multiplexed connection.
[Install and verify the npm packages](releases/2026-12-14-npm-node-bun-electron-runtime-3.4.1.md).

## Python 3.4.1

Both PyPI install names adopt Core 3.4 with C ABI 1. The original
`coakka_v2_connector` import works through either name.
[Install and verify the Python packages](releases/2026-12-14-pypi-python-runtime-3.4.1.md).

## Python, C#, Go and Swift 3.3.2

The registry and GitHub packages standardize installation, migration,
Portal and support details on Core 3.3, ABI 1.
[Install and verify the packages](releases/2026-12-04-python-csharp-go-swift-runtime-3.3.2.md).

## JVM, Spring Boot and Quarkus 3.3.2

The three Maven packages add quickstart and migration guides, updated Maven
project metadata and contact details. They use Core 3.3, ABI 1.
[Install and verify the Maven packages](releases/2026-12-04-jvm-spring-quarkus-runtime-3.3.2-maven-central.md).

## Node.js, Bun and Electron 3.3.2

Node.js and Bun prepare one additional request batch using the existing
reader and handler capacity. Electron uses Node.js 3.3.2 through its exact
npm dependency. All six install names use Core 3.3 and C ABI 1.
[Install, verified tarballs and Electron known issue](releases/2026-12-04-npm-node-bun-electron-runtime-3.3.2.md).

## Tauri Intents 3.3.2

The Tauri source aggregate now bundles the published Rust 3.3.2 connector.
The single-intent command, Core 3.3 and C ABI 1 are preserved.
[Download and verification](releases/2026-12-04-tauri-runtime-3.3.2-source.md).

## Rust 3.3.2

The Rust client decodes replies directly from the native frame before releasing
it. Application replies stay owned by Rust. The second Rust revision uses
Core 3.3, ABI 1 and Rust 1.77.2 or later.
[Download and verification](releases/2026-12-03-rust-runtime-3.3.2-source.md).

## Runtime 3.3.1

The 3.3.1 connector train uses Core 3.3, ABI 1. Use the
[current package ledger](../common/current-packages.md) for exact install
names and [first runs](getting-started.md) for the current sample pins.
Native SDK archives, companion tools and previews have their own release
records and versions.

### Native SDK 3.3

The standalone archive carries C ABI 1 and five native libraries built
from `16bdd692f`. [Download and verify the SDK](releases/2026-12-02-core-runtime-3.3.md).

### Runtime Client and Runtime Inspect 3.3.1

Both tools bundle Core 3.3 across five native packages.
[Install and verify the tools](releases/2026-12-03-runtime-tools-3.3.1.md).

### Android 3.3.1 preview

The standalone AAR bundles Core 3.3 on all four Android ABIs.
[Download, checksum and emulator scope](releases/2026-12-03-android-runtime-3.3.1-preview.md).

### Tauri Intents, Mojo and Zig 3.3.1

Released 2026-12-02 as source archives with Core 3.3 and ABI 1.
Tauri Intents keeps its single-intent adapter. Mojo exposes request and
reply through its installed module and uses WSL2 on Windows. Zig exposes
scoped request and ticket operations.
[Downloads, checksums and verified hosts](releases/2026-12-02-tauri-mojo-zig-runtime-3.3.1-source.md).

### Rust 3.3.1

Released 2026-12-02 as a source archive with Core 3.3 and ABI 1.
Use the included Cargo path dependency with Rust 1.77.2 or later.
[Download, checksum and installed verification](releases/2026-12-02-rust-runtime-3.3.1-source.md).

### JVM, Spring Boot and Quarkus 3.3.1

Released 2026-12-02 on Maven Central. Java and Kotlin applications can upgrade
their existing Runtime dependency. The framework adapters use the same Runtime
3.3.1 dependency and keep Java 17 as their minimum.
[Installation and verification](releases/2026-12-02-jvm-spring-quarkus-runtime-3.3.1-maven-central.md).

### Swift 3.3.1

Released 2026-12-02. The SwiftPM package adopts Core 3.3 and keeps the
`CoAkkaRuntime` product used by 3.2.1. All five native images include TCP
with TLS/mTLS, File Lane and Stream Lane. Windows ARM64 remains a preview.
[Installation and verification](releases/2026-12-02-swift-runtime-3.3.1-github.md).

### Go 3.3.1

Released 2026-12-02. Go applications can upgrade the existing `/v3` module
to `v3.3.1` for Core 3.3. All five native images support TCP TLS/mTLS, File
Lane and Stream Lane. [Installation and verified module](releases/2026-12-02-go-runtime-3.3.1-github.md).

### C# 3.3.1

Released 2026-12-02. The NuGet coordinate remains `CoAkka.Runtime`.
Version 3.3.1 bundles Core 3.3 on all five desktop targets, with TLS and
mutual TLS available for TCP connections. [Installation and verified package](releases/2026-12-02-nuget-csharp-runtime-3.3.1.md).

### Node.js, Bun and Electron 3.3.1

Released 2026-12-02 on Core 3.3. Install `coakka-runtime-node`,
`coakka-runtime-bun` or `coakka-runtime-electron` for new applications.
The previous install names now install their corresponding package at exactly
3.3.1 and support existing imports. [Migration and verified tarballs](releases/2026-12-02-npm-node-bun-electron-runtime-3.3.1.md).

### Python 3.3.1

Released 2026-12-02 on Core 3.3. New installations can use
`coakka-runtime-python==3.3.1`. Existing projects can upgrade
`coakka-v2-connector` to the same version and keep their Python imports.
[Migration and verified wheels](releases/2026-12-02-pypi-python-runtime-3.3.1.md).

## Core 3.2 native downloads

Released 2026-11-05. The standalone Community SDK exposes C ABI 1.
The five CoAkka Runtime Test archives bundle the same Core libraries and
run without a compiler. This release is unsigned.
[Download the SDK or a runner and verify SHA-256](releases/2026-11-05-core-runtime-test-3.2.md).

## 3.2.1

Released 2026-11-05. Connector revision 1 on Core generation 3.2. The bundled Core uses
build `f9e5a632d2d046a5b4e89d5ce0c9042aee5c7b45` and ABI 1.

| Channel | Release record |
| --- | --- |
| Maven Central | [JVM Runtime, Spring Boot and Quarkus](releases/2026-11-05-jvm-spring-quarkus-runtime-3.2.1-maven-central.md) |
| npm | [Node.js, Bun and Electron](releases/2026-11-05-npm-node-bun-electron-runtime-3.2.1.md) |
| PyPI | [Python](releases/2026-11-05-pypi-python-runtime-3.2.1.md) |
| NuGet | [C#](releases/2026-11-05-nuget-csharp-runtime-3.2.1.md) |
| Go modules / GitHub | [Go](releases/2026-11-05-go-runtime-3.2.1-github.md) |
| SwiftPM / GitHub | [Swift](releases/2026-11-05-swift-runtime-3.2.1-github.md) |
| coakka-publish native archives | [Client and Inspect](releases/2026-11-05-runtime-tools-3.2.1.md) |
| coakka-publish AAR preview | [Android](releases/2026-11-05-android-runtime-3.2.1-preview.md) |
| coakka-publish source archives | [Zig and the Mojo preview](releases/2026-11-05-zig-mojo-runtime-3.2.1-source.md) |
| coakka-publish source archives | [Rust and Tauri Intents](releases/2026-11-05-rust-tauri-runtime-3.2.1-source.md) |

Core validates configured IP addresses and hostnames at the native boundary.
On Windows, runtime shutdown can interrupt a blocked write to a host pipe.
The Go `/v3` import path and Swift `CoAkkaRuntime` product carry forward.
Electron `3.2.1` depends on Node `3.2.1`. The two Maven framework adapters
use Runtime `3.2.1`.

Android and Mojo are previews. The Android record lists the four packaged
ABIs and the two emulator configurations with passing app tests. Tauri Intents
WebView execution was verified on macOS ARM64.

Use [Current Packages](../common/current-packages.md) for install coordinates
and downloads. For upgrades from 2.x, see the [migration guidance](#breaking-changes-and-migration)
and choose the matching 3.x sample for your host.

## 3.0.0

Released **2026-10-30**. This consolidated changelog was added on 2026-11-01;
the published packages and release dates have not changed.

### Released packages

| Channel | Version 3.0.0 packages | Publication receipt |
| --- | --- | --- |
| NuGet | CoAkka.Runtime | [C#](releases/2026-10-30-nuget-csharp-runtime-3.0.0.md) |
| PyPI | coakka-v2-connector | [Python](releases/2026-10-30-pypi-python-runtime-3.0.0.md) |
| npm | coakka-v2-connector-node, coakka-v2-connector-bun, coakka-v2-connector-electron | [Node.js, Bun and Electron](releases/2026-10-30-npm-node-bun-electron-runtime-3.0.0.md) |
| Go modules / GitHub | github.com/phuong-tran/coakka-runtime-go/v3 at v3.0.0 | [Go](releases/2026-10-30-go-runtime-3.0.0-github.md) |
| SwiftPM / GitHub | coakka-runtime-swift at v3.0.0 | [Swift](releases/2026-10-30-swift-runtime-3.0.0-github.md) |
| Maven Central | io.github.phuong-tran.coakka:runtime, spring-boot-starter, quarkus-extension | [JVM, Spring Boot and Quarkus](releases/2026-10-30-jvm-spring-quarkus-runtime-3.0.0-maven-central.md) |

Core and the released connectors share version **3.0.0** for this Runtime
release. The normal package installation includes the required Runtime support.

### Changed

- Updated application APIs make accepted settings, available capabilities and
  request outcomes easier to inspect consistently across languages.
- Refined Python integration to reduce overhead when submitting requests and
  receiving results. Each language keeps a familiar application API.
- Updated Runtime, file-transfer and streaming APIs clarify when work has
  finished and how to shut down safely. File transfer and streaming already
  existed in 2.x.
- Spring Boot and Quarkus 3.0.0 depend exactly on JVM Runtime 3.0.0. The
  application continues to own HTTP, handlers and business data.
- Published packages include the matching Runtime components. Normal package
  installation does not require a separate Core installation.
- Samples now include examples using released Java/Kotlin, Spring/Quarkus, Node.js,
  Bun, Electron, Python, C#, Go and Swift entrypoints. Documentation and
  navigation are grouped by product under docs/coakka-runtime,
  docs/coakka-http-runtime, docs/coakka-logger and docs/common. Historical
  versioned artifact paths and receipts remain available.

### Breaking changes and migration

3.0.0 changes parts of the application API. Review existing code against the
matching 3.0.0 examples and rebuild compiled applications. Calls that remain
supported may work unchanged; compatibility with every earlier API is not
promised. Keep the matching package components together when deploying.

| Host | Upgrade action |
| --- | --- |
| Java / Kotlin | Use io.github.phuong-tran.coakka:runtime:3.0.0 and rebuild. Review the updated configuration, status and reply APIs in the current examples. |
| Spring Boot / Quarkus | Upgrade the adapter and Runtime together to 3.0.0. Use Java 17 and follow the framework guide for supported deployments. |
| C# | Upgrade CoAkka.Runtime to 3.0.0 and rebuild. Review the updated configuration and result types in the current examples. |
| Python | Upgrade to the matching 3.0.0 package and current APIs. Use a supported CPython build and follow the current examples for waiting on work and closing the application. |
| Node.js / Bun / Electron | Upgrade the matching package and application API together. Electron 3.0.0 depends exactly on the Node 3.0.0 connector; main-process ownership and the renderer boundary still apply. |
| Go | Change the old v1 import and module requirement to github.com/phuong-tran/coakka-runtime-go/v3 at v3.0.0. Recompile against the updated APIs. |
| Swift | Use an exact 3.0.0 SwiftPM requirement and rebuild. Host close is throwing; preserve both an operation failure and a cleanup failure. Deploy the application's dynamic library and resource bundle together. |

#### A short upgrade checklist

**Why update application code?** The updated APIs make startup settings,
request results and safe shutdown clearer and more consistent across languages.
Your application continues to own its business rules; review the integration
code that creates the Runtime, handles requests/replies and closes it.

1. Install the matching 3.0.0 packages, including any framework adapter, and
   compare your integration with the current example for your language.
2. Update changed imports, method calls and request/result handling, then
   rebuild or run the application. For example, Python message values are now
   read-only; use the sample's reply-building helpers instead of changing the
   incoming message.
3. Check a successful request/reply, a failed or timed-out request and clean
   shutdown before deploying. Successful startup alone does not exercise all
   of these paths.

**What if I only change the package version?** Some existing code may still
work. Code using a removed API or an older request/result type may instead
produce a build/import error, a missing-method error or an exception when a
handler runs. These indicate a call or type to update using the matching
example; changing CPU, connection or monitor settings does not fix them.

No monitor integration is required. When the corresponding options are omitted,
3.0.0 uses **AUTO**, **MULTIPLEXED** and **monitoring OFF**. Explicit settings
remain application choices. These defaults do not make every older API
compatible.

Start from the [getting-started guide](getting-started.md) and the
[matching source examples](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/README.md).
The per-channel receipts above contain the install command, qualification scope
and exact package identities.

### Defaults retained

**AUTO** CPU placement, **MULTIPLEXED** connections and **monitoring OFF**
remain the defaults. The normal path needs no advanced tuning.
Monitoring is opt-in; see
[defaults, monitoring and examples](operations/runtime-monitoring.md).

Application handlers and business rules remain application-owned. This release
does not move them into Core.

### Platform and application baselines

The package family includes **macOS ARM64, Linux ARM64/x64 and Windows ARM64/x64**.
No 32-bit or macOS Intel target is added. Consult the
[platform guide](reference/runtime-package-platform-evidence.md) for minimum
system versions and the checks completed for your language.

| Host | Application requirements and tested versions |
| --- | --- |
| JVM Runtime | Java 8; Windows ARM64 uses an ARM64 JDK 11+. |
| Spring Boot / Quarkus | Java 17. Published consumers cover Spring Boot 3.5.16 and Quarkus 3.35.2; the receipts distinguish earlier qualification from post-publication runs. |
| C# | .NET 8 package/application baseline. |
| Python | Standard CPython 3.11+. PyPy and experimental free-threaded builds are outside this release's qualification. |
| Node.js | Node 22.0.0+. |
| Bun | Bun 1.3.14+; native Windows ARM64 uses the 1.4.0+ profile. |
| Electron | Electron 42+, with its exact Node connector dependency. |
| Go | Go 1.22.12+; Windows ARM64 uses Go 1.25.5+. Follow the Go package's build prerequisites. |
| Swift | Swift 6.0 minimum. Tested profiles use Apple Swift 6.2 on macOS and Swift 6.0.3 on Linux/Windows x64. |

**Swift on Windows ARM64 alone remains an evaluation preview.** Swift itself
is a published release package. Support and test scope are recorded per platform.

### Verification and scope

Publication receipts record package downloads, installation checks and their
platform scope. This changelog backfill does not change the released packages
or introduce new performance or platform claims.

HTTP Runtime and Logger keep independent versions. Android and Mojo remain
previews and are not Maven Central releases. A 3.0.0 source/candidate directory
does not by itself publish the native SDK, Client/Inspect/runtime-test, Rust,
Tauri or Zig. Follow the [package ledger](../common/current-packages.md) for
those surfaces.

## Earlier releases

Use the [dated release history](releases/README.md) for 2.x and earlier package
identities. Existing tags, assets, package-manager archives, checksums and signed
publication receipts remain unchanged.

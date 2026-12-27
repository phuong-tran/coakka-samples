# Current Packages

This page lists current public packages for CoAkka Runtime, CoAkka HTTP
Runtime, and CoAkka Logger.

[Runtime](#coakka-runtime) · [HTTP Runtime](#coakka-http-runtime) ·
[Logger](#coakka-logger) · [Source archives and previews](#runtime-source-archives-and-previews)

Rust applications install [Runtime 3.4.2](../coakka-runtime/releases/2026-12-27-crates-io-coakka-runtime-rust-3.4.2.md)
or [HTTP Runtime 2.5.2](../coakka-http-runtime/releases/2026-12-27-crates-io-coakka-http-runtime-rust-2.5.2.md)
from crates.io. [Tauri 3.4.2](../coakka-runtime/releases/2026-12-27-crates-io-coakka-runtime-tauri-3.4.2.md)
uses the same Rust Runtime package. Cargo supplies the matching native library.

Choose the [Swift](ai-assistants.md#swift-stock-api),
[Bun](ai-assistants.md#bun-stock-api), [Rust](ai-assistants.md#rust-stock-api)
or [native Stock API](ai-assistants.md#native-stock-api) to run all three
products in one process. Check the minimum OS of all three packages.
For Rust, Cargo supplies both runtimes. Use the separate
[Logger archive](#logger-source-and-native-archives).

For the [Go Stock API](ai-assistants.md#go-stock-api), use Go 1.23+
and a C11 compiler. Install HTTP SDK 2.5.0 alongside the `/v2` module.
Runtime `/v3` embeds its library. Logger ships a separate library in the
module. [Package both external libraries](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-go/README.md#package-for-another-machine)
with the executable before moving it to another machine.

The [Java](ai-assistants.md#java-stock-api) and
[Kotlin](ai-assistants.md#kotlin-stock-api) Stock API projects use
`io.github.phuong-tran.coakka` on Maven Central. Install JDK 17 and
Maven. The sample build selects the HTTP Runtime 2.5.1 JAR and native
ZIP together. Runtime 3.4.1 and Logger 1.2.2 include native libraries
in their JARs.

C# Runtime `3.4.1` bundles Core 3.4 for .NET 8 or later.
[NuGet release record](../coakka-runtime/releases/2026-12-14-nuget-csharp-runtime-3.4.1.md).
For the [C# Stock API](ai-assistants.md#csharp-stock-api) install the
.NET 8 runtime alongside SDK 8 or later. The [Logger NuGet record](../coakka-runtime/releases/2026-08-17-dotnet-nuget-app-host-baseline.md)
includes the Logger 1.2.3 registry checksum and test results.

Node.js, Bun and Electron Runtime `3.4.1` use Core 3.4. The table lists
both install names for each host. First-run samples pin the recommended names.
[Install or upgrade](../coakka-runtime/releases/2026-12-14-npm-node-bun-electron-runtime-3.4.1.md).

Python Runtime `3.4.1` bundles Core 3.4. Both PyPI names resolve to
the same platform wheel. [Python release record](../coakka-runtime/releases/2026-12-14-pypi-python-runtime-3.4.1.md).

Runtime `3.4.1` is connector revision 1 on Core generation `3.4`, build
`2af7d7bbff82400ef7a4193ea74e764c67c8e5e8`, with ABI 1. Rust and Tauri `3.4.2` are revision 2 on the same Core.
Registry connectors include Core directly or through an exact dependency. CoAkka HTTP Runtime and
CoAkka Logger publish on their own version schedules.

The [Runtime changelog](../coakka-runtime/CHANGELOG.md) links each release
record. For Android, Mojo, Zig and earlier source distributions, see
[Source archives and previews](#runtime-source-archives-and-previews).

For package contents, execution evidence and platform limits, see
[Runtime Package And Platform Evidence](../coakka-runtime/reference/runtime-package-platform-evidence.md).

## Package And Source Entrypoints

Choose your product and host. The commands below install exact versions.
Each first run shows the prerequisites, command and expected result.

<!-- package-catalog -->

### CoAkka Runtime

| Host | Install or dependency coordinate | First run |
| --- | --- | --- |
| Node.js | [`npm install coakka-runtime-node@3.4.1`](https://www.npmjs.com/package/coakka-runtime-node/v/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/node/registry-basic) |
| Bun | [`bun add coakka-runtime-bun@3.4.1`](https://www.npmjs.com/package/coakka-runtime-bun/v/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/bun/registry-basic) |
| Electron | [`npm install coakka-runtime-electron@3.4.1`](https://www.npmjs.com/package/coakka-runtime-electron/v/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/electron/registry-basic) |
| Node.js (existing install name) | [`npm install coakka-v2-connector-node@3.4.1`](https://www.npmjs.com/package/coakka-v2-connector-node/v/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-runtime/releases/2026-12-14-npm-node-bun-electron-runtime-3.4.1.md#install-or-upgrade) |
| Bun (existing install name) | [`npm install coakka-v2-connector-bun@3.4.1`](https://www.npmjs.com/package/coakka-v2-connector-bun/v/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-runtime/releases/2026-12-14-npm-node-bun-electron-runtime-3.4.1.md#install-or-upgrade) |
| Electron (existing install name) | [`npm install coakka-v2-connector-electron@3.4.1`](https://www.npmjs.com/package/coakka-v2-connector-electron/v/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-runtime/releases/2026-12-14-npm-node-bun-electron-runtime-3.4.1.md#install-or-upgrade) |
| Python | [`python -m pip install coakka-runtime-python==3.4.1`](https://pypi.org/project/coakka-runtime-python/3.4.1/) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/python/registry-basic) |
| Python (existing install name) | [`python -m pip install coakka-v2-connector==3.4.1`](https://pypi.org/project/coakka-v2-connector/3.4.1/) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/python/registry-basic) |
| C# / .NET | [`dotnet add package CoAkka.Runtime --version 3.4.1`](https://www.nuget.org/packages/CoAkka.Runtime/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/csharp/registry-basic) |
| Java / Kotlin | [`io.github.phuong-tran.coakka:runtime:3.4.1`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/runtime/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/jvm/registry-basic) |
| Spring Boot | [`io.github.phuong-tran.coakka:spring-boot-starter:3.4.1`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/spring-boot-starter/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/scenarios/customer-crud/framework-registry) |
| Quarkus | [`io.github.phuong-tran.coakka:quarkus-extension:3.4.1`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/quarkus-extension/3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/scenarios/customer-crud/framework-registry) |
| Go | [`go get github.com/phuong-tran/coakka-runtime-go/v3@v3.4.1`](https://pkg.go.dev/github.com/phuong-tran/coakka-runtime-go/v3@v3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/go/registry-basic) |
| Swift | [`.package(url: "https://github.com/phuong-tran/coakka-runtime-swift.git", exact: "3.4.1")`](https://github.com/phuong-tran/coakka-runtime-swift/releases/tag/v3.4.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/swift/registry-basic) |
| Rust | [`cargo add coakka-runtime-rust@=3.4.2`](https://crates.io/crates/coakka-runtime-rust/3.4.2) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/rust/registry-basic) |
| Tauri | [`cargo add coakka-runtime-tauri@=3.4.2`](https://crates.io/crates/coakka-runtime-tauri/3.4.2) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/tauri/registry-basic) |

### CoAkka HTTP Runtime

| Host | Install or dependency coordinate | First run |
| --- | --- | --- |
| Node.js | [`npm install coakka-http-runtime-node@2.5.1`](https://www.npmjs.com/package/coakka-http-runtime-node/v/2.5.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#nodejs-or-bun) |
| Bun | [`bun add coakka-http-runtime-bun@2.5.1`](https://www.npmjs.com/package/coakka-http-runtime-bun/v/2.5.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#nodejs-or-bun) |
| Python | [`python -m pip install coakka-http-runtime-python==2.5.1`](https://pypi.org/project/coakka-http-runtime-python/2.5.1/) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#python) |
| Java / Kotlin | [`io.github.phuong-tran.coakka:coakka-http-runtime-jvm:2.5.1`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/coakka-http-runtime-jvm/2.5.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#java-and-kotlin) |
| Go | [`go get github.com/phuong-tran/coakka-http-runtime-go/v2@v2.5.1`](https://pkg.go.dev/github.com/phuong-tran/coakka-http-runtime-go/v2@v2.5.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#go) |
| C# / .NET | [`dotnet add package CoAkka.Http.Runtime --version 2.5.1`](https://www.nuget.org/packages/CoAkka.Http.Runtime/2.5.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md) |
| Swift | [`.package(url: "https://github.com/phuong-tran/coakka-http-runtime-swift.git", exact: "2.5.1")`](https://github.com/phuong-tran/coakka-http-runtime-swift/releases/tag/v2.5.1) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#swift) |
| Rust | [`cargo add coakka-http-runtime-rust@=2.5.2`](https://crates.io/crates/coakka-http-runtime-rust/2.5.2) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-http-runtime/rust/registry-basic) |

### CoAkka Logger

| Host | Install or dependency coordinate | First run |
| --- | --- | --- |
| Node.js | [`npm install coakka-logger-node@1.2.7`](https://www.npmjs.com/package/coakka-logger-node/v/1.2.7) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-logger/node/basic) |
| Bun | [`bun add coakka-logger-bun@1.2.7`](https://www.npmjs.com/package/coakka-logger-bun/v/1.2.7) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-logger/bun/basic) |
| Electron | [`npm install coakka-logger-electron@1.2.7`](https://www.npmjs.com/package/coakka-logger-electron/v/1.2.7) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-logger/electron/basic) |
| Python | [`python -m pip install coakka-logger==1.2.2`](https://pypi.org/project/coakka-logger/1.2.2/) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-logger/python/basic) |
| C# / .NET | [`dotnet add package CoAkka.Logger --version 1.2.3`](https://www.nuget.org/packages/CoAkka.Logger/1.2.3) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-logger/csharp/basic) |
| Java / Kotlin | [`io.github.phuong-tran.coakka:logger:1.2.2`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/logger/1.2.2) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-logger/jvm) |
| Go | [`go get github.com/phuong-tran/coakka-logger-go@v1.2.6`](https://pkg.go.dev/github.com/phuong-tran/coakka-logger-go@v1.2.6) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-logger/go) |
| Swift | [`.package(url: "https://github.com/phuong-tran/coakka-logger-swift.git", exact: "1.2.2")`](https://github.com/phuong-tran/coakka-logger-swift/releases/tag/v1.2.2) | [Run the sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-logger/swift/basic) |

<!-- /package-catalog -->

For the [Tauri command sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/tauri/registry-basic/Cargo.toml),
use the full manifest if you copy the code into another project. The example
also imports `coakka-runtime-rust` as `coakka_runtime` and uses `serde_json`.

For the [C and C++ listeners](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#c-and-c),
download [SDK 2.5.0 and SHA256SUMS](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1).
Choose the archive for your OS and CPU. CMake checks the exact SDK version.

## Logger source and native archives

Choose these downloads independently of the Runtime package above.
Use the sample instructions to verify the archive and match its native
library to your host. The name of a release directory may identify the
embedded Logger instead of the adapter.

| Application | Download from Publish | First run |
| --- | --- | --- |
| C and C++ | [`coakka-logger-native 1.2.1`](https://github.com/phuong-tran/coakka-publish/tree/main/logger/native/releases/1.2.1%2Bf50756ebff0d) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/native/README.md) |
| Rust | [`coakka-logger-rs 1.2.1`](https://github.com/phuong-tran/coakka-publish/tree/main/logger/rust/releases/1.2.1%2Bf50756ebff0d) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/rust/README.md) |
| Tauri | [`coakka-logger-tauri-intents 1.2.2`](https://github.com/phuong-tran/coakka-publish/tree/main/logger/tauri/releases/1.2.1%2Bf50756ebff0d-7718ce6) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/tauri/README.md) |
| Zig | [`coakka-logger-zig 1.2.1`](https://github.com/phuong-tran/coakka-publish/tree/main/logger/zig/releases/1.2.1%2Bf50756ebff0d-8264bba) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/zig/basic/README.md) |
| Mojo | [`coakka-logger-mojo 1.2.1`](https://github.com/phuong-tran/coakka-publish/tree/main/logger/mojo/releases/1.2.1%2Bf50756ebff0d-8264bba) | [Run the sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/mojo/basic/README.md) |

The Zig and Mojo examples in Samples call the native Logger C API directly.
For Tauri, run `cargo run --locked --manifest-path examples/log-command/Cargo.toml`
from the extracted source root. See [desktop and preview examples](host-integrations.md).

## Runtime source archives and previews

| Channel | Runtime package | Logger package | Sample or guide |
| --- | --- | --- | --- |
| Rust source archive (legacy) | [`coakka-runtime-rs` 3.3.2](https://raw.githubusercontent.com/phuong-tran/coakka-publish/2698310797bc1b95e3820382ea17e446ed1f7310/coakka-runtime/rust/releases/3.3.2%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-rs-3.3.2.tar.gz) | [Logger for Rust](#logger-source-and-native-archives) | [Checksum and host scope](../coakka-runtime/releases/2026-12-03-rust-runtime-3.3.2-source.md) |
| Tauri source archive (legacy) | [`coakka-runtime-tauri-intents` 3.3.2](https://raw.githubusercontent.com/phuong-tran/coakka-publish/c4a5db753c3df2c3238bf33e3fcb0a2742d91818/coakka-runtime/tauri/releases/3.3.2%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-tauri-intents-3.3.2-source.tar.gz) | [`coakka-logger-tauri-intents` 1.2.2 source](https://github.com/phuong-tran/coakka-publish/tree/main/logger/tauri/releases/1.2.1+f50756ebff0d-7718ce6) | [Checksum and host scope](../coakka-runtime/releases/2026-12-04-tauri-runtime-3.3.2-source.md) |
| Android preview | [coakka-runtime-android-3.3.1.aar](https://raw.githubusercontent.com/phuong-tran/coakka-publish/main/coakka-runtime/android/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-android-3.3.1.aar) | Use the app's Android logging policy | [Install and verify](../coakka-runtime/releases/2026-12-03-android-runtime-3.3.1-preview.md) |
| Zig source archive | [`coakka-runtime-zig` 3.3.1](https://raw.githubusercontent.com/phuong-tran/coakka-publish/3a675e2fffde08c5509f05b1524b77b6d4384583/coakka-runtime/zig/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-zig-3.3.1-source.tar.gz) | [Logger for Zig](#logger-source-and-native-archives) | [Checksum and host scope](../coakka-runtime/releases/2026-12-02-tauri-mojo-zig-runtime-3.3.1-source.md) |
| Mojo source archive | [`coakka-runtime-mojo` 3.3.1](https://raw.githubusercontent.com/phuong-tran/coakka-publish/22d885f240dd9c458249fe93854a8a7ec8ba0b4a/coakka-runtime/mojo/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-mojo-3.3.1-source.tar.gz) | [Logger for Mojo](#logger-source-and-native-archives) | [Checksum and host scope](../coakka-runtime/releases/2026-12-02-tauri-mojo-zig-runtime-3.3.1-source.md) |

The earlier [Tauri 3.4.1 source checkout](https://github.com/phuong-tran/coakka-runtime-tauri/tree/781a10752734d51f318043ee39529c727a48009d)
uses a paired Rust path dependency and a separate Core 3.4 SDK.

The legacy Rust and Tauri Intents 3.3.2 source archives bundle Core 3.3
and require Rust 1.77.2 or later. The Rust 3.4.2 crate brings Core 3.4 through Cargo. The Mojo and Zig 3.3.1 archives bundle Core 3.3. Mojo runs
on Linux and macOS. On Windows x64, use WSL2. See the release records for the verified host
and runtime floor of each source archive.

Android 3.3.1 is a standalone preview AAR with Core 3.3 and four ABIs.
Installed app tests passed on API 24 and API 37 x86-64 emulators.
See the [Android preview record](../coakka-runtime/releases/2026-12-03-android-runtime-3.3.1-preview.md).

## Runtime Artifact And Source-Package Entrypoints

The standalone Core 3.4 SDK includes five native builds. Runtime Test source
can be built against that SDK. The prebuilt Runtime Test runners and the
companion tools listed below bundle Core 3.3.

| Surface | Exact coordinate |
| --- | --- |
| Native C ABI | [Core 3.4 SDK and SHA-256](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/native/README.md) |
| Runtime Test | [Build the Core 3.4 regression suite](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md#core-34-installed-regression-tests) · [Core 3.3 runner downloads and SHA-256](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/coakka-runtime-test/releases/3.3%2B16bdd692faf918d1a959c073ad20318392659f4b) |
| Historical connector archives | `runtime/<lane>/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/` |
| coakka-client | [coakka-client 3.3.1](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/tools/coakka-client/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b) |
| coakka-runtime-inspect | [coakka-runtime-inspect 3.3.1](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/tools/coakka-runtime-inspect/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b) |

Client and Inspect 3.2.1 each bundle Core 3.2 and provide five native archives.
The [tool release record](../coakka-runtime/releases/2026-11-05-runtime-tools-3.2.1.md)
lists verified downloads and SHA-256 values. The Docker demos use their own
2.5.1 images.

## HTTP Runtime SDK

The [2.5.1 connectors](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/release-2.5.1.md)
and [Rust 2.5.2](../coakka-http-runtime/releases/2026-12-27-crates-io-coakka-http-runtime-rust-2.5.2.md)
share Core 2.5, SDK 2.5.0 and C ABI 10. The [last digit](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/versions.md)
identifies the connector revision. Cargo selects the native library for Rust.

For Go, install the `/v2` module at `v2.5.1`. Go, C and C++ use the same
[SDK 2.5.0 downloads](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1).
[Run a first request](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md).

## Runtime Addons

The [Runtime 3.0.0 native addon compatibility check](../coakka-runtime/guides/native-addons-runtime3.md)
records all twelve providers on WSL2 and the eleven Windows packages, including
the Windows WebDAV/SFTP limitations. No new addon version was published by this check.

[`runtime-addons/`](../coakka-runtime/guides/runtime-addons.md) is the independent release family for
optional native capabilities that compose with Runtime without entering the
default runtime package. Addons carry their own versions, compatibility
manifests, native dependency closure, and matching-host evidence.

The current Artifact Source Addons acquire a pinned external file, verify and
stage it locally, then compose with File Lane for bounded peer delivery. They
exist because File Lane transfers an already-realized file but intentionally
does not embed S3, Hugging Face, SFTP, or other provider clients in runtime
core. High-level language addon connectors are ready to wrap over the public C
ABI but remain demand-driven and are not currently released.

The 11-addon artifact-source wave is published at native
`1.1.0+d1032f6d`. HTTPS, S3/MinIO, Azure Blob, GCS, WebDAV, OCI Distribution,
Hugging Face Hub, GitHub release assets, Google Drive, and Dropbox carry five
native targets and require Runtime `2.4.0+`. Local Drop carries the three POSIX
targets. SFTP is independently published at replacement native
`1.2.0+88b9a047` and requires Runtime `2.3.0+`.

```text
coakka-runtime/addons/artifact-publisher-<source>/native/releases/1.1.0+d1032f6d/
coakka-runtime/addons/artifact-publisher-sftp/native/releases/1.2.0+88b9a047/
  coakka-runtime-addon-artifact-publisher-sftp-native-1.2.0.tar.gz
```

Run one exact native consumer with `bash run.sh coakka-runtime addons <addon>` or the
complete matrix with `bash run.sh coakka-runtime addons all published`.

## Main Public Repositories

| Repository | Use it for |
| --- | --- |
| [`coakka-samples`](https://github.com/phuong-tran/coakka-samples) | Runnable examples and code you can inspect first. |
| [`coakka-publish`](https://github.com/phuong-tran/coakka-publish) | Released packages, native archives, manifests, checksums, compatibility matrix, and release notes. |
| [`coakka-runtime-go`](https://github.com/phuong-tran/coakka-runtime-go) | Public Go module for CoAkka Runtime. |
| [`coakka-logger-go`](https://github.com/phuong-tran/coakka-logger-go) | Public Go module for CoAkka Logger. |
| [`coakka-runtime-swift`](https://github.com/phuong-tran/coakka-runtime-swift) | Public SwiftPM runtime package with five verified native payloads and macOS ARM64 Swift execution. |
| [`coakka-logger-swift`](https://github.com/phuong-tran/coakka-logger-swift) | Public SwiftPM logger package for macOS ARM64. |

For direct archive downloads, checksums, compatibility status, and release
notes, use
[`coakka-publish`](https://github.com/phuong-tran/coakka-publish).

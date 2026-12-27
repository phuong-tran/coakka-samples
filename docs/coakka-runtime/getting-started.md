# Start With CoAkka Runtime

**Choose your language, run one example and see a reply.**

The registry first-run apps use published connectors for Runtime **3.4**. Install
the pinned dependency through the language’s registry or package manager.
For Rust and Tauri, Cargo installs the connector and the matching Core 3.4 library.

## Get the examples

~~~sh
git clone https://github.com/phuong-tran/coakka-samples.git
cd coakka-samples
~~~

All paths below start from this repository root. If you enter an example
directory, return to the repository root before choosing another example.

## Choose your language

| Your application | Tools needed | First-run instructions and code |
| --- | --- | --- |
| Node.js | Node.js 22 and npm | [Node.js](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/node/registry-basic/README.md) |
| Bun | Bun 1.3.14; Windows ARM64: 1.4.0 | [Bun](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/bun/registry-basic/README.md) |
| Electron | Node.js/npm; the sample installs Electron 42 | [Electron](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/electron/registry-basic/README.md) |
| Python | Standard CPython 3.11 or later | [Python](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/python/registry-basic/README.md) |
| C# | .NET 8 runtime and SDK 8 or later | [C#](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/csharp/registry-basic/README.md) |
| Kotlin | JDK 17 to run the sample build | [Kotlin](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/jvm/registry-basic/README.md#kotlin) |
| Java | JDK 17 to run the sample build | [Java](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/jvm/registry-basic/README.md#java) |
| Go | Go 1.22.12 and a C compiler; Windows ARM64: Go 1.25.5 | [Go](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/go/registry-basic/README.md) |
| Rust | Rust 1.77.2 or newer and [Cargo with bundled Core 3.4](releases/2026-12-27-crates-io-coakka-runtime-rust-3.4.2.md) | [Rust from crates.io](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/rust/registry-basic/README.md) |
| Tauri | Rust 1.77.2 or newer for the [3.4.2 adapter](releases/2026-12-27-crates-io-coakka-runtime-tauri-3.4.2.md) | [Run the command in a terminal](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/tauri/registry-basic/README.md) |
| Swift | A supported Swift installation for your platform | [Swift](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/swift/registry-basic/README.md) |

The language README contains the exact command, expected result, source file
and close behavior. Follow that one path before adding another language.

Spring Boot or Quarkus user? After the plain JVM example, try the
[published framework application](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/customer-crud/framework-registry/README.md).

## Understand what succeeded

Most examples print:

~~~text
accepted-hello
~~~

Kotlin prints hello-runtime-jvm inside its response line; Java prints
hello-runtime-java. Electron opens a window with a reply and then exits.
For Rust, run `cargo run --locked` in `coakka-runtime/rust/registry-basic`.
The example prints `{"message":"hello"}` and drops the host.
For Tauri, run the same command in `coakka-runtime/tauri/registry-basic`.
The command checks the JSON reply and prints `CoAkka installed intent ok`.

The application starts one local Runtime, registers a handler, sends a request
to that handler and closes cleanly. Read those steps in your language's source.
This first run is intentionally in one process; choose a larger example next.

Try [Node.js checkout with Python pricing](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/order-quote-node-python/README.md)
for a two-terminal cart-and-quote example using the published 3.4.1 packages.

## Choose your next step

| I want to… | Continue here |
| --- | --- |
| Handle a customer operation or use a framework | [Examples and use cases](guides/examples-and-use-cases.md) |
| Add Runtime to my existing application | [Integration guide](guides/runtime-integration-guide.md) |
| Understand why and when to use Runtime | [The CoAkka story](explanation/coakka-story.md) |
| Connect work across processes or languages | [Process and language examples, with their versions](guides/examples-and-use-cases.md#work-across-processes-and-languages) |
| Inspect settings or enable monitoring | [Defaults and monitoring](operations/runtime-monitoring.md) |

## If the first run fails

- Confirm the working directory and required language version in the selected README.
- Use the complete sample and its declared package dependency together.
- Check the [platform requirements](reference/runtime-package-platform-evidence.md).
  The desktop SDK ships macOS ARM64, Linux ARM64/x86-64 and Windows ARM64/x86-64.
  Check each connector's own scope. Swift's Windows ARM64 path remains a preview.
- Follow [troubleshooting](operations/troubleshooting.md) before changing advanced settings.

The [package ledger](../common/current-packages.md) records exact released
coordinates. [The changelog](CHANGELOG.md) explains migration from 2.x.

## Other languages and evaluation paths

| Application | Current package and first step |
| --- | --- |
| C or C++ | [Core 3.4 SDK downloads, checksums and build instructions](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/native/README.md) · [Native C/C++ samples](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/native/README.md) |
| Rust (legacy) | [Rust 3.3.2 source archive](releases/2026-12-03-rust-runtime-3.3.2-source.md) · [Rust sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/rust/README.md) |
| Tauri (legacy) | [3.3.2 archive](releases/2026-12-04-tauri-runtime-3.3.2-source.md) and [matching samples](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/tauri/README.md#legacy-archive-examples) |
| Zig | [Zig 3.3.1 source archive](releases/2026-12-02-tauri-mojo-zig-runtime-3.3.1-source.md) · [Zig sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/zig/README.md) |
| Mojo preview | [Mojo 3.3.1 source archive](releases/2026-12-02-tauri-mojo-zig-runtime-3.3.1-source.md) · [Mojo sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/mojo/README.md) |
| Android preview | [Android 3.3.1 AAR](releases/2026-12-03-android-runtime-3.3.1-preview.md) · [Android integration](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/android/README.md) |

Mojo supports Linux ARM64, WSL2 Linux x86-64 and macOS ARM64 in this release.
The archive includes Windows Core libraries for artifact consistency. The Mojo
connector does not run on native Windows.

To try the C ABI before writing code, run the
[Runtime Test source and prebuilt runners](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/coakka-runtime-test)
for your operating system and CPU. The prebuilt runner includes the matching
Core and needs no compiler.

[Historical evaluation guides](previews/README.md) are for specific archived
packages. HTTP Runtime and Logger use their own [get-started paths](../README.md).

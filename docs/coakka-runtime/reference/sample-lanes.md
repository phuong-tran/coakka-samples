# Public Sample Lanes

This page is the quick map of runnable public samples. The root README keeps
the full product story, while each sample directory owns the local command and
expected output details.

## First Runs

| Goal | Command | What it proves |
| --- | --- | --- |
| Verify the published CLI lane | `bash run.sh coakka-runtime client` | Resolves the public `coakka-client` archive, checks its SHA256, and runs the CLI diagnostics. |
| Run a browser-visible container path | `bash run.sh coakka-runtime containers node-python` | Starts a Node.js web surface and Python store through the runtime path. |
| Ask a local JVM handler | `bash run.sh coakka-runtime java` or `bash run.sh coakka-runtime kotlin` | Check the reply and shutdown with JDK 17 and the Gradle wrapper. |
| Run a Bun runtime path | `bash run.sh coakka-runtime bun basic` | Uses the public Bun runtime package with no separate native install. |
| Serve a Rust HTTP request | `bash run.sh coakka-http-runtime rust` | Request `/hello` on port 8080 from another terminal. |
| Run a local Rust request | `bash run.sh coakka-runtime rust` | Check the JSON reply from the local handler. |
| Run a Tauri command without a window | `bash run.sh coakka-runtime tauri` | Send JSON through the Rust command and check its reply. |
| Run a logger smoke | `bash run.sh coakka-logger node basic` | Writes one bounded logger record through a public logger package. |

## Runtime Lanes

| Lane | Status | First command | Notes |
| --- | --- | --- | --- |
| Java and Kotlin | Maven Central 3.4.1 | `bash run.sh coakka-runtime java` or `bash run.sh coakka-runtime kotlin` | [First run](../../../coakka-runtime/jvm/registry-basic/README.md). `jvm` defaults to Kotlin. [Explicit candidate commands](../../../coakka-runtime/jvm/README.md#private-candidate-commands) require local JARs. |
| Python | public | `bash run.sh coakka-runtime python basic` | Includes basic, deadletter, and hot-reload samples. |
| Node.js | public | `bash run.sh coakka-runtime node basic` | Includes basic and deadletter samples. |
| Bun | public | `bash run.sh coakka-runtime bun basic` | Uses the published Bun package. |
| Electron | public | `bash run.sh coakka-runtime electron basic` | Renderer sends intent through preload/IPC; Electron main owns runtime execution. |
| Tauri | crates.io | [Tauri 3.4.2 command](../../../coakka-runtime/tauri/registry-basic/README.md) | The Rust host owns the dispatcher and command permissions. |
| Go | Go module v3.4.1 | `bash run.sh coakka-runtime go` | [Public first run](../../../coakka-runtime/go/registry-basic/README.md). Explicit `go basic` and `go deadletter` require a private candidate. |
| C# | NuGet 3.4.1 | `bash run.sh coakka-runtime csharp` | [Run the public project](../../../coakka-runtime/csharp/registry-basic/README.md) with the .NET 8 runtime and SDK 8 or later. The separate `csharp basic` command requires a private feed. |
| Rust | crates.io 3.4.2 | `cargo run --locked` in [`coakka-runtime/rust/registry-basic`](../../../coakka-runtime/rust/registry-basic/README.md) | Cargo selects the matching Core 3.4 library. |
| Rust (legacy) | source archive 3.3.2 | `bash run.sh coakka-runtime rust basic` | This example uses the Core 3.3 library in its pinned archive. |
| Swift | public | `bash run.sh coakka-runtime swift basic` | The SwiftPM tag contains all five native payloads; Swift execution is verified on macOS ARM64. |
| Mojo | source sample | `bash run.sh coakka-runtime mojo basic` | Source connector package over the public native runtime. |
| Zig | source sample | `bash run.sh coakka-runtime zig basic` | Source connector package over the public native runtime. |
| Native C/C++ | public | `bash run.sh coakka-runtime native basic` | Uses the public C ABI archive. |

## Logger Lanes

| Lane | Status | First command | Notes |
| --- | --- | --- | --- |
| Java and Kotlin | Maven Central 1.2.2 | `bash run.sh coakka-logger java` or `bash run.sh coakka-logger kotlin` | Append `pressure` to check eight writes against a two-record queue. |
| Python | public | `bash run.sh coakka-logger python basic` | Includes basic and pressure samples. |
| Node.js | public | `bash run.sh coakka-logger node basic` | Includes basic and pressure samples. |
| Bun | public | `bash run.sh coakka-logger bun basic` | Uses the published Bun logger package. |
| Electron | public | `bash run.sh coakka-logger electron basic` | Renderer sends log intent through preload/IPC; Electron main owns logging. |
| Tauri | public source sample | `bash run.sh coakka-logger tauri basic` | Proves the Rust command boundary used by a Tauri app. |
| Go | Go module v1.2.6 | `bash run.sh coakka-logger go` | Append `pressure` to check a full queue and an oversized record separately. |
| C# | public | `bash run.sh coakka-logger csharp basic` | Uses the public .NET logger package. |
| Rust | public | `bash run.sh coakka-logger rust basic` | Uses the public Rust logger package shape. |
| Swift | public | `bash run.sh coakka-logger swift basic` | Uses the public SwiftPM tag for macOS ARM64. |
| Mojo | source sample | `bash run.sh coakka-logger mojo basic` | Source connector package over the public logger native package. |
| Zig | source sample | `bash run.sh coakka-logger zig basic` | Source connector package over the public logger native package. |
| Native C/C++ | public | `bash run.sh coakka-logger native basic` | Uses the public native logger archive. |

## Tool Lanes

| Lane | Status | First command | Notes |
| --- | --- | --- | --- |
| Runtime client | public | `bash run.sh coakka-runtime client` | Native CLI diagnostics and request/reply command surface. |
| Runtime client Docker bundle | public | `bash run.sh coakka-runtime client docker-bundle` | Runs the published Docker Linux bundle path. |
| Runtime client Docker Hub image | public sample image | `bash run.sh coakka-runtime client dockerhub-demo` | Pulls the prebuilt public sample image. |
| Runtime inspect | public | `bash run.sh coakka-runtime inspect check` | Verifies the published inspect archive path for the host. |
| Runtime inspect Docker wrapper | public sample wrapper | `bash run.sh coakka-runtime inspect docker-smoke` | Runs the inspect sample wrapper path. |

## Scenario Lanes

| Lane | Status | First command | Notes |
| --- | --- | --- | --- |
| [Go Stock API](../../../coakka-runtime/scenarios/stock-api-go/README.md) | Go modules and HTTP SDK 2.5.0 | `bash coakka-runtime/scenarios/stock-api-go/run.sh` | Set `COAKKA_HTTP_SDK` first. Add `--failures` to check rejection and recovery. |
| JVM Stock API | Maven Central | `bash coakka-runtime/scenarios/stock-api-java/run.sh` | Use [Java](../../../coakka-runtime/scenarios/stock-api-java/README.md) or [Kotlin](../../../coakka-runtime/scenarios/stock-api-kotlin/README.md) with JDK 17 and Maven. Add `--failures` to check rejection and recovery. |
| Node.js -> Python container | public Docker Hub images | `bash run.sh coakka-runtime containers node-python` | Browser-visible cross-process runtime sample. |
| Customer CRUD scenarios | public | `bash run.sh scenarios check` | Framework and desktop-local workflow shapes. |
| Two-machine Linux | manual docs | `docs/coakka-runtime/guides/two-machine-linux.md` | Manual setup path; live two-host capture is still pending. |
| Benchmark smoke | manual workflow | `python3 coakka-runtime/bench/run_smoke_load.py --profile runtime-native-pressure` | Regression evidence, not the primary product claim. |

## HTTP Runtime examples

For [Go](../../../coakka-http-runtime/protocol-listeners/README.md#go),
use Go 1.23+, a C11 compiler and HTTP SDK 2.5.0. Set `COAKKA_HTTP_SDK`
and start `bash run.sh coakka-http-runtime go` for `/v2@v2.5.1`.
The explicit `go smoke` command selects an archived 1.0.0 example.

For [Java and Kotlin](../../../coakka-http-runtime/protocol-listeners/README.md#java-and-kotlin),
use JDK 17 and Maven. Run `bash run.sh coakka-http-runtime java` or
`bash run.sh coakka-http-runtime kotlin`. Request `/hello` on port 8080,
then press Ctrl+C. Maven selects the native ZIP for its JVM.

For [Rust on crates.io](../../../coakka-http-runtime/rust/registry-basic/README.md),
Cargo selects the native library from HTTP SDK 2.5.0.
Run `cargo run --locked` from `coakka-http-runtime/rust/registry-basic`.
The example returns `hello` over HTTP/1.1 and closes.

### Archive-backed examples

CoAkka HTTP Runtime is the independent HTTP server/client product. Use its
[sample guide](../../../coakka-http-runtime/README.md) for C/C++, Go, Kotlin/JVM,
Python and TypeScript on Node.js/Bun. For example, after setting the warehouse
and build-directory variables from that guide:

```sh
bash coakka-http-runtime/run.sh go smoke
```

These samples consume pinned archives from an explicit `coakka-publish`
checkout. They do not use Runtime's npm, PyPI, Maven or Go coordinates, and
their resolver does not silently download a substitute when the checkout is
absent. Feature coverage and Pi 5 HTTP benchmarks live within that product's
sample directory, not the Runtime message benchmark lane.

## Artifact Rule

Public samples consume current public distribution surfaces. JavaScript
coakka-runtime/logger samples install registry-verified npm coordinates. Archive-backed samples use files from
[`coakka-publish`](https://github.com/phuong-tran/coakka-publish); the runner
uses a sibling `coakka-publish` checkout when available, then falls back to the
public raw GitHub artifact URL.

Runtime/Logger archive-backed sample inputs are checked against
`coakka-publish/artifacts/public-artifacts.tsv` before the sample unpacks or
installs it.

The npm package-manager lane is current for Node.js, Bun, and Electron
coakka-runtime/logger packages, so those JavaScript samples install registry
coordinates. Public Go launchers use `github.com/phuong-tran/coakka-runtime-go/v3@v3.4.1`,
`github.com/phuong-tran/coakka-http-runtime-go/v2@v2.5.1` and
`github.com/phuong-tran/coakka-logger-go@v1.2.6`. The legacy Swift Runtime sample pins
`github.com/phuong-tran/coakka-runtime-swift@2.5.2`, which carries all five
runtime native payloads and has Swift execution evidence on macOS ARM64. The
logger package `github.com/phuong-tran/coakka-logger-swift@1.2.2` remains a
macOS ARM64 package. The [current first runs](../../common/current-packages.md)
use Runtime Go `/v3@v3.4.1` and SwiftPM `3.4.1`. The legacy runners keep
their original pins.

Rust applications can install [Runtime 3.4.2](../releases/2026-12-27-crates-io-coakka-runtime-rust-3.4.2.md#first-run)
and [HTTP Runtime 2.5.2](../../coakka-http-runtime/releases/2026-12-27-crates-io-coakka-http-runtime-rust-2.5.2.md#first-run)
from crates.io. The older Rust `run.sh` example retains its pinned source
archive. The apt/deb channel remains planned.

## Boundary Rule

Samples should show the public boundary a user owns:

- app code sends work to a runtime target or logger surface
- desktop frontend code sends intent to the native host boundary
- the host process owns runtime execution, logging, and replies
- deployment policy, public HTTP/gRPC edges, auth, and service discovery stay
  outside these samples unless the sample is specifically about that concern

Do not make a sample depend on a private implementation checkout. If a sample
needs unpublished behavior, keep it out of the public lane until the matching
artifact exists in `coakka-publish`.

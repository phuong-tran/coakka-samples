# Public Sample Lanes

Run these Bash commands from the Samples root. Check the linked guide
for each language’s prerequisites. Use `bash run.sh list` to browse projects
or `bash run.sh coakka-runtime help` for the available Runtime commands.

## First Runs

| Goal | Command | What it proves |
| --- | --- | --- |
| Verify the published CLI lane | `bash run.sh coakka-runtime client` | Resolves the public `coakka-client` archive, checks its SHA256, and runs the CLI diagnostics. |
| Run a browser-visible container path | `bash run.sh coakka-runtime containers node-python` | Starts a Node.js web surface and Python store through the runtime path. |
| Ask a local JVM handler | `bash run.sh coakka-runtime java` or `bash run.sh coakka-runtime kotlin` | Check the reply and shutdown with JDK 17 and the Gradle wrapper. |
| Run a Bun runtime path | `bash run.sh coakka-runtime bun` | Uses the published Bun package with its matching Core library. |
| Serve a Rust HTTP request | `bash run.sh coakka-http-runtime rust` | Request `/hello` on port 8080 from another terminal. |
| Run a local Rust request | `bash run.sh coakka-runtime rust` | Check the JSON reply from the local handler. |
| Run a Tauri command without a window | `bash run.sh coakka-runtime tauri` | Send JSON through the Rust command and check its reply. |
| Check a Logger queue | `bash run.sh coakka-logger swift pressure` | Read two accepted records and verify six queue-full refusals. |

## Runtime Lanes

| Lane | Status | First command | Notes |
| --- | --- | --- | --- |
| Java and Kotlin | Maven Central 3.4.1 | `bash run.sh coakka-runtime java` or `bash run.sh coakka-runtime kotlin` | [First run](../../../coakka-runtime/jvm/registry-basic/README.md). `jvm` defaults to Kotlin. [Explicit candidate commands](../../../coakka-runtime/jvm/README.md#private-candidate-commands) require local JARs. |
| Swift | SwiftPM 3.4.1 | `bash run.sh coakka-runtime swift` | [Check the reply](../../../coakka-runtime/swift/registry-basic/README.md). The explicit `swift basic` command requires a private package. |
| Python | PyPI 3.4.1 | `bash run.sh coakka-runtime python` | The [first run](../../../coakka-runtime/python/registry-basic/README.md) uses a temporary virtual environment. |
| Node.js | npm 3.4.1 | `bash run.sh coakka-runtime node` | [Run a local handler](../../../coakka-runtime/node/registry-basic/README.md). Both `node basic` and `node deadletter` require private packages. |
| Bun | npm 3.4.1 | `bash run.sh coakka-runtime bun` | [Run with Bun](../../../coakka-runtime/bun/registry-basic/README.md). The `bun basic` command requires a private package. |
| Electron | npm 3.4.1 | `bash run.sh coakka-runtime electron` | The [desktop example](../../../coakka-runtime/electron/registry-basic/README.md) needs a graphical session. The main process owns Runtime. The `electron basic` and `electron desktop-intent` commands require private packages. |
| Tauri | crates.io 3.4.2 | `bash run.sh coakka-runtime tauri` | The [Rust host](../../../coakka-runtime/tauri/registry-basic/README.md) owns the command. Use `tauri intent-command` or `tauri desktop-intent` only for the [3.3.2 archive](../../../coakka-runtime/tauri/README.md#legacy-archive-examples). |
| Go | Go module v3.4.1 | `bash run.sh coakka-runtime go` | [Public first run](../../../coakka-runtime/go/registry-basic/README.md). Explicit `go basic` and `go deadletter` require a private candidate. |
| C# | NuGet 3.4.1 | `bash run.sh coakka-runtime csharp` | [Run the public project](../../../coakka-runtime/csharp/registry-basic/README.md) with the .NET 8 runtime and SDK 8 or later. The separate `csharp basic` command requires a private feed. |
| Rust | crates.io 3.4.2 | `bash run.sh coakka-runtime rust` | [Cargo selects Core 3.4](../../../coakka-runtime/rust/registry-basic/README.md). The explicit `rust basic` command uses the [3.3.2 archive](../../../coakka-runtime/rust/README.md#legacy-archive-example). |
| Mojo preview | Source archive 3.3.1 | `bash run.sh coakka-runtime mojo` | [Prepare the archive and toolchain](../../../coakka-runtime/mojo/basic/README.md). |
| Zig | Source archive 3.3.1 | `bash run.sh coakka-runtime zig` | [Prepare the archive and toolchain](../../../coakka-runtime/zig/basic/README.md). |
| Native C/C++ | Core SDK 3.4 | `bash run.sh coakka-runtime native` | [Run both languages](../../../coakka-runtime/native/README.md). `native pressure` runs C only. |

## Logger Lanes

Each language defaults to `basic`. Append `pressure` for a full queue,
except for Electron, Tauri, Mojo and Zig, which offer only the basic
example. See the [Logger language guides](../../../coakka-logger/README.md#language-guides)
for prerequisites and sources.

| Lane | Package | First command | Notes |
| --- | --- | --- | --- |
| Swift | SwiftPM 1.2.2 | `bash run.sh coakka-logger swift` | [Check filtering, oversized messages and queue pressure](../../../coakka-logger/swift/pressure/README.md) on macOS ARM64. |
| Java and Kotlin | Maven Central 1.2.2 | `bash run.sh coakka-logger java` or `bash run.sh coakka-logger kotlin` | `jvm` defaults to Kotlin. |
| Python | PyPI 1.2.2 | `bash run.sh coakka-logger python` | Uses the `coakka-logger` wheel. |
| Node.js | npm 1.2.7 | `bash run.sh coakka-logger node` | Uses `coakka-logger-node`. |
| Bun | npm 1.2.7 | `bash run.sh coakka-logger bun` | Uses `coakka-logger-bun`. |
| Electron | npm 1.2.7 | `bash run.sh coakka-logger electron` | The main process owns Logger. |
| Tauri | Source archive 1.2.2 | `bash run.sh coakka-logger tauri` | Runs the Rust command from the Tauri Intents package. |
| Go | Go module v1.2.6 | `bash run.sh coakka-logger go` | Append `pressure` to check a full queue and an oversized record separately. |
| C# | NuGet 1.2.3 | `bash run.sh coakka-logger csharp` | Uses `CoAkka.Logger`. |
| Rust | Source archive 1.2.1 | `bash run.sh coakka-logger rust` | Builds against the published `coakka-logger-rs` source. |
| Mojo | Native archive 1.2.1 | `bash run.sh coakka-logger mojo` | Uses the public C API. |
| Zig | Native archive 1.2.1 | `bash run.sh coakka-logger zig` | Uses the public C API. |
| Native C/C++ | Native archive 1.2.1 | `bash run.sh coakka-logger native` | Use `c` or `cpp` in place of `native` to run just one language. |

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

Start with `bash run.sh coakka-http-runtime swift`. Replace `swift`
with `node`, `bun`, `python`, `csharp`, `go`, `java`, `kotlin`, `c` or
`cpp` to use the same [listener exercise](../../../coakka-http-runtime/protocol-listeners/README.md#run-from-the-samples-root)
in another language. Go, C and C++ require `COAKKA_HTTP_SDK` pointing at
the extracted [SDK 2.5.0](../../../coakka-http-runtime/protocol-listeners/README.md#go).
Prepare curl before starting C, C++ or C# because each allows 15 seconds
per request. In a second terminal, run

```sh
curl --noproxy '*' --http1.1 --fail --max-time 5 http://127.0.0.1:8080/hello
```

Expect `hello`. Swift and C# drain and exit. Press Enter for C and C++
or Ctrl+C for the other listeners. For `http2`, `http3` or `multi`,
[prepare certificates](../../../coakka-http-runtime/protocol-listeners/README.md#try-https)
and pass the mode and certificate directory.

Use `bash run.sh coakka-http-runtime rust` for the separate
[Rust 2.5.2 example](../../../coakka-http-runtime/rust/registry-basic/README.md).
Send one HTTP/1.1 request within ten seconds. The server replies and exits.

### Archive-backed examples

The [archived 1.0.0 examples](../../../coakka-http-runtime/README.md#languages)
require `COAKKA_PUBLISH_ROOT` and `COAKKA_HTTP_SAMPLE_WORK_ROOT`. Select
an archive command explicitly, for example `bash run.sh coakka-http-runtime go smoke`.
The `typescript` launcher runs archived examples only. Use `node` or `bun`
for the current JavaScript listeners. `bash run.sh coakka-http-runtime verify`
checks the archived examples.

## Artifact Rule

Check the [current packages](../../common/current-packages.md) for the
coordinate and Core version of each language package. Public SwiftPM
commands use Runtime 3.4.1, HTTP Runtime 2.5.1 and Logger 1.2.2. Public
Go commands use `github.com/phuong-tran/coakka-runtime-go/v3@v3.4.1`,
`github.com/phuong-tran/coakka-http-runtime-go/v2@v2.5.1` and
`github.com/phuong-tran/coakka-logger-go@v1.2.6`.

Runtime and Logger samples using the [archive resolver](../../../scripts/resolve-artifact.sh)
look for an archive in [coakka-publish](https://github.com/phuong-tran/coakka-publish)
or download its public copy. They verify SHA-256 against the sample’s
pin or the public artifacts manifest before extraction. Where a guide
requires a specific local archive, prepare that file before running its
command. Private candidates and historical replays retain their own
setup instructions and versions.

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

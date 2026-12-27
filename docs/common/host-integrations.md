# Choose the application host

Start in the [Samples repository](https://github.com/phuong-tran/coakka-samples).
Run each command from its root unless a step names another directory.
Choose the example that owns your window, application lifecycle or HTTP
listener. See [current packages](current-packages.md) for the release pins.

## Electron

Use Node.js 22.12 or newer, npm and a desktop session. Run the two examples
separately.

```sh
bash run.sh coakka-runtime electron
bash run.sh coakka-logger electron basic
```

The [Electron 42 example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/electron/registry-basic/main.mjs)
uses `coakka-runtime-electron@3.4.1`. The renderer sends a request through
preload. The main process checks the calling frame, dispatches the request
and waits for accepted calls before closing. The window shows a reply and
exits. The [Logger example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/electron/basic/main.mjs)
uses `coakka-logger-electron@1.2.7`. Expect one record and
`emitted=1 delivered=1 dropped=0`.

## Tauri

Use Rust 1.77.2 or newer, Cargo and a linker. Keep port 19411 available.

```sh
bash run.sh coakka-runtime tauri
bash run.sh coakka-logger tauri basic
```

The [Rust command](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/tauri/registry-basic/src/main.rs)
pairs `coakka-runtime-tauri` and `coakka-runtime-rust` at 3.4.2. Expect
`CoAkka installed intent ok`. The [Logger runner](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-logger/tauri/basic/run.sh)
uses the separate [1.2.2 source archive](https://github.com/phuong-tran/coakka-publish/tree/main/logger/tauri/releases/1.2.1%2Bf50756ebff0d-7718ce6).
Expect `accepted=true sequence=1`. From the extracted archive root use
`cargo run --locked --manifest-path examples/log-command/Cargo.toml`.
Use a fresh Cargo target directory if the extraction path changes.

Both commands run without a window. In a desktop application,
[authorize WebView requests in Rust](https://github.com/phuong-tran/coakka-runtime-tauri/blob/v3.4.2/README.md#webview-commands).
If the host also serves HTTP, use the [Node.js](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-node/README.md)
or [Rust](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-rust/README.md)
HTTP integration in the host process. Neither desktop example starts a listener.

## Reading desktop logs

In both Logger bridges, `awaitDrainMs` (Rust field `await_drain_ms`)
requests a queue read **after an accepted write**. Compare the returned record's sequence with the write's
sequence. A second write can receive record 1. If two writes fill a
two-record queue without reads, a third write with `awaitDrainMs: 1000`
is refused and leaves both records queued. Retrying that intent cannot
free a slot.

For independent reads, let the Electron main process or Rust host own a
Logger instance with a [dedicated consumer](../coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).
Stop producers, finish the reads and check output errors before closing.
A read confirms removal from the queue. Durable output needs its own check.

## Android preview

Use the [3.3.1 preview AAR](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-runtime/releases/2026-12-03-android-runtime-3.3.1-preview.md)
with Core 3.3, Android API 24+ and compile SDK 36.1+. Verify the checksum,
put the AAR in `app/libs` and follow the [Gradle and worker setup](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/android/README.md).
From your Android project, run `./gradlew :app:installDebug` with a device
or emulator attached, then launch the app.

Keep blocking calls off the UI thread. Use one request reader and a separate
caller. Check a reply, a deadletter for a missing target and a fresh reply.
Stop admission, signal workers, close Runtime to wake blocked calls and join
the workers. Embedded operation needs no listener. Outbound and network-node
modes require the app's `INTERNET` permission.

## Spring Boot and Quarkus

Use JDK 17 and the [registry build](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/customer-crud/framework-registry/README.md).
The framework owns HTTP and shutdown. Runtime delivers named calls to
application handlers. The Maven Central adapters are
`io.github.phuong-tran.coakka:spring-boot-starter:3.4.1` and
`io.github.phuong-tran.coakka:quarkus-extension:3.4.1`.

Choose one command. With Spring Boot 3.5.16 open `http://localhost:8082`.
With Quarkus 3.35.2 open `http://localhost:8083`. Create, edit and delete
a customer, check the in-memory list, then stop the app with Ctrl+C.

```sh
./gradlew -p coakka-runtime/scenarios/customer-crud/framework-registry :runtime:scenarios:customer-crud:spring-boot-starter-local:customer-app:bootRun
./gradlew -p coakka-runtime/scenarios/customer-crud/framework-registry :runtime:scenarios:customer-crud:quarkus-local:customer-app:quarkusDev
```

## Zig and Mojo

Download the matching [3.3.1 source archive](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-runtime/releases/2026-12-02-tauri-mojo-zig-runtime-3.3.1-source.md)
to `$HOME/Downloads`. Use Python 3.11+, a C compiler and a fresh work
path for each Runtime run. The scripts check the archive hash before
using Core 3.3. The separate Logger examples call native Logger 1.2.1
through its C API. Neither example serves HTTP. On Apple silicon, the bundled Logger
library requires macOS 26.0 or newer.

For [Zig 0.16.0](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/zig/basic/main.zig),
look for `rawRoundTrip=ok routeMissDeadletter=ok`.

```sh
export COAKKA_ZIG_ARCHIVE="$HOME/Downloads/coakka-runtime-zig-3.3.1-source.tar.gz"
export COAKKA_ZIG_GLOBAL_CACHE_ROOT="$HOME/coakka-zig-cache"
mkdir -p "$COAKKA_ZIG_GLOBAL_CACHE_ROOT"
COAKKA_SAMPLE_WORK_ROOT="$HOME/zig-basic-new" bash run.sh coakka-runtime zig basic
bash run.sh coakka-logger zig basic
```

For the [Mojo preview](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/mojo/basic/main.mojo),
use Mojo `1.0.0b2.dev2026052115` on Apple silicon or Linux ARM64. Look for
`coakka_runtime_mojo_basic done` and a successful exit.

```sh
if [ "$(uname -s)" = Darwin ]; then
  export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
  export MACOSX_DEPLOYMENT_TARGET=13.0
fi
export COAKKA_MOJO_ARCHIVE="$HOME/Downloads/coakka-runtime-mojo-3.3.1-source.tar.gz"
COAKKA_SAMPLE_WORK_ROOT="$HOME/mojo-basic-new" bash run.sh coakka-runtime mojo basic
bash run.sh coakka-logger mojo basic
```

## TypeScript on Node.js and Bun

Choose the [Node.js](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-node/package.json)
or [Bun](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-bun/package.json)
connector for the process that runs your code. Keep their type declarations
in separate projects. These combinations passed strict TypeScript 5.9.3
checks.

| Host | Development dependencies |
| --- | --- |
| Node.js | `@types/node@22.20.8` |
| Bun | `@types/bun@1.3.14` with `@types/node@25.9.13` |

With these Bun types, Node declarations from the 22 and 24 lines produced
errors in `bun-types`. Check the resolved declaration versions in the
lockfile before changing application code.

# Tauri Desktop Intent

For a new project, start with the [Tauri 3.4.2 command on crates.io](../registry-basic/README.md).
This example preserves the 3.3.2 source distribution.

Download the archive and SHA-256 from the [3.3.2 release record](../../../docs/coakka-runtime/releases/2026-12-04-tauri-runtime-3.3.2-source.md).

Foreground desktop sample for the Tauri Intents 3.3.2 aggregate with Core 3.3.
The WebView evidence for this version covers macOS ARM64 with Tauri 2.11.5.
The five bundled Core images describe the aggregate payload.

The local WebView sends an intent. Rust projects it through the intent adapter
to one local Core route and returns the typed result. The UI displays a cold
Core-issued configuration snapshot, not guessed defaults or live health.
It does not choose an engine, probe the OS, or own native handles.

## Prepare and launch on Mac

Use macOS ARM64, Xcode command-line tools, Python 3.11 or later and stable
Rust 1.92 or later with Clippy. With rustup, install Clippy for the selected
toolchain using `rustup component add clippy`.

Choose a work directory outside the checkout. Follow the
[3.3.2 release guide](../../../docs/coakka-runtime/releases/2026-12-04-tauri-runtime-3.3.2-source.md)
there to download, verify and extract the archive. Keep the archive and its
extracted directory together.

Run from the `coakka-samples` root. Set `tauri_work_dir` to the absolute
path of that work directory. The initial fetch uses the desktop sample's
`Cargo.lock` to fill the cache with its Tauri and Rust dependencies. The
launcher builds offline and uses the Core image from the archive.

```sh
tauri_work_dir=/absolute/path/to/tauri-desktop-work
tauri_source_dir="$tauri_work_dir/coakka-runtime-tauri-intents-3.3.2-source"
fetch_root="$tauri_work_dir/cargo-prefetch"

cargo_path="$(rustup which cargo 2>/dev/null || command -v cargo)"
COAKKA_RUST_CARGO="$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve(strict=True))' "$cargo_path")"
export COAKKA_RUST_CARGO
export COAKKA_TAURI_ARCHIVE="$tauri_work_dir/coakka-runtime-tauri-intents-3.3.2-source.tar.gz"
export COAKKA_SAMPLE_WORK_ROOT="$tauri_work_dir/desktop-build"
export COAKKA_RUST_CARGO_HOME="$tauri_work_dir/cargo-cache"
export COAKKA_RUST_TARGET_CACHE="$tauri_work_dir/target-cache"
export COAKKA_RUST_TARGET=macos-aarch64
export COAKKA_TAURI_BROWSER_DATA_DIR="$tauri_work_dir/webview-data"

mkdir -p "$COAKKA_RUST_CARGO_HOME" "$COAKKA_RUST_TARGET_CACHE" "$fetch_root/app"
cp -R coakka-runtime/tauri/desktop-intent/src-tauri "$fetch_root/app/"
ln -s "$tauri_source_dir" "$fetch_root/RuntimeCandidate"
PATH="$(dirname "$COAKKA_RUST_CARGO"):$PATH" \
  CARGO_HOME="$COAKKA_RUST_CARGO_HOME" \
  "$COAKKA_RUST_CARGO" fetch --locked --target aarch64-apple-darwin \
    --manifest-path "$fetch_root/app/src-tauri/Cargo.toml"

bash run.sh coakka-runtime tauri desktop-intent
```

When the window opens, click **Send Intent**. The result area displays
a `desktop-intent-…` ID and an echo of `hello-tauri-desktop` for the default
message. Close the window with its close button or choose
**Window → Close Window**. The launcher returns to the terminal after
the app shuts down.

To build again, set `COAKKA_SAMPLE_WORK_ROOT` to an unused directory and
run the launcher again using the same caches.

This sample's reference build is macOS ARM64. See the
[release record](../../../docs/coakka-runtime/releases/2026-12-04-tauri-runtime-3.3.2-source.md#qualification)
for the adapter and WebView checks on Linux and Windows.

The producer builds release code, runs strict Clippy and library tests, and
installs only the app, native resources and legal material. Move the complete
`installed/` tree. Mac has `CoAkka Tauri Intent.app`, declaring macOS 13.0 or
later to match its bundled runtime image. The image is under
`Contents/Frameworks/`; original component metadata and all legal texts are
under `Contents/Resources/`. Its local signature is for running the sample. The archive records publisher
signing as absent. No Python/Cargo/build tree or
separate Core dependency installation is needed to run the app. Normal OS GUI
services remain platform prerequisites. A candidate signing warning must not
be bypassed by disabling protection.

The app normally uses its OS application cache for browser data. For controlled
storage, pass `--browser-data-dir /absolute/app-data` or set
`COAKKA_TAURI_BROWSER_DATA_DIR` when using `run.sh`. This app-only choice never
changes Core/native selection. Invalid/extra/relative arguments refuse; browser
initialization errors retire the Core owner and produce a nonzero app result.

## Boundary and lifetime

Only the local `main` window is granted the two declared application commands.
The app admits the exact local entrypoint, denies remote/other navigation and
new windows, and uses local-only CSP assets. No browser security-disable flag
or hidden/background scheduling override is added.

Asks execute off the UI thread with at most eight app-owned leases. Busy/closed
admission is an application refusal, not a Core queue/capability outcome. A
departed UI promise does not cancel accepted native work. Core alone owns
AUTO/MULTIPLEX, accepted effective settings and causal results; the sample
omits queue, CPU, connection and monitor tuning. Intent headers in this adapter
generation are reserved application metadata, not propagated context.

Closing seals admission, joins all accepted operations, drops the final
dispatcher and then completes application shutdown. The Windows browser event
subscription is a framework-specific UI resource: matching normal browser
retirement and Core-owner retirement must both be observed before normal exit.
It is not shared Core transport policy. There is no process polling or killing
inside the application/connector.

Functional and resource controls use real renderers. They do not establish
whole-browser/VM leak freedom, default background progress or native-equivalent
throughput. Keep this sample separate from the terminal intent example and
from an application-specific deployment/signing audit.

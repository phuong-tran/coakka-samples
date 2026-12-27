# Tauri Intent Command

For a new project, start with the [Tauri 3.4.2 command on crates.io](../registry-basic/README.md).
This example preserves the 3.3.2 source distribution.

This terminal sample sends an intent through Tauri Intents 3.3.2 and
Runtime Core 3.3.

## Prepare the archive

Use macOS ARM64 with Python 3.11 or later, Rust and Cargo 1.77.2 or later,
and the Xcode command-line tools.

Create a work directory outside the checkout. In that directory, follow the
[Tauri 3.3.2 release guide](../../../docs/coakka-runtime/releases/2026-12-04-tauri-runtime-3.3.2-source.md)
to download the archive, check its SHA-256, extract it and verify the
manifests. Keep the archive and its extracted directory together.

## Build and run

Return to the `coakka-samples` root. Set `tauri_work_dir` to the
absolute path used above. The first Cargo fetch needs network access and
populates the cache from the locked dependencies in the archive. The
sample launcher uses that cache for its offline build.

```sh
tauri_work_dir=/absolute/path/to/tauri-work
tauri_source_dir="$tauri_work_dir/coakka-runtime-tauri-intents-3.3.2-source"

cargo_path="$(rustup which cargo 2>/dev/null || command -v cargo)"
COAKKA_RUST_CARGO="$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve(strict=True))' "$cargo_path")"
export COAKKA_RUST_CARGO
export COAKKA_TAURI_ARCHIVE="$tauri_work_dir/coakka-runtime-tauri-intents-3.3.2-source.tar.gz"
export COAKKA_SAMPLE_WORK_ROOT="$tauri_work_dir/intent-build"
export COAKKA_RUST_CARGO_HOME="$tauri_work_dir/cargo-cache"
export COAKKA_RUST_TARGET=macos-aarch64

mkdir -p "$COAKKA_RUST_CARGO_HOME"
PATH="$(dirname "$COAKKA_RUST_CARGO"):$PATH" \
  CARGO_HOME="$COAKKA_RUST_CARGO_HOME" \
  "$COAKKA_RUST_CARGO" fetch --locked --target aarch64-apple-darwin \
    --manifest-path "$tauri_source_dir/tauri-intents/Cargo.toml"

bash run.sh coakka-runtime tauri intent-command
```

Choose a new path for `COAKKA_SAMPLE_WORK_ROOT` when building again. The
launcher creates it and places the runnable app in `installed/`. A
successful run prints `coakka_tauri_intent_result` with
`hello-tauri-intent` and ends with `CoAkka Tauri command sample ok`.

One handler echoes `hello-tauri-intent`; the app checks correlation and the
typed route-miss cause for `samples.tauri.intent.missing`. Both asks keep their
two-second deadline. It prints the result and causal error JSON, then actual
Core identity/effective facts: AUTO0/MULTIPLEX3, monitorfalse, delivery2/2 and
pending0. These facts are not reconstructed from submitted preferences.

There is no incidental queue, fixed listener port or native override. RAII
retires the last dispatcher clone on return/error/unwind, without `process::exit`
or fabricated serialization fallback. Move the installed directory as a whole;
it needs no Python/Cargo/source or separate native dependency installation.

The [desktop example](../desktop-intent/README.md) shows app-owned window
permissions, bounded blocking work and joined shutdown.

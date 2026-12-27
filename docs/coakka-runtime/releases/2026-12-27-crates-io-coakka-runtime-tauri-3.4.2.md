# CoAkka Runtime for Tauri 3.4.2

[crates.io](https://crates.io/crates/coakka-runtime-tauri/3.4.2) · [GitHub Release](https://github.com/phuong-tran/coakka-runtime-tauri/releases/tag/v3.4.2) · [Source at `98812785be4a`](https://github.com/phuong-tran/coakka-runtime-tauri/tree/98812785be4a7bc5ba7a1ffcf67cc4bd5b2ee236) · [Release history](README.md)

27 December 2026 · Rust 1.77.2 or newer · Core 3.4 · C ABI 1

## First run

Run the [command example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/tauri/registry-basic/README.md) from a checkout of CoAkka Samples.

```sh
cd coakka-runtime/tauri/registry-basic
cargo run --locked
```

The Rust command checks a JSON reply and exits. It runs without a window.
In a Tauri 2 application, the Rust host authorizes the caller and controls
which operations the WebView can request. See the [desktop integration guide](https://github.com/phuong-tran/coakka-runtime-tauri/blob/v3.4.2/README.md#webview-commands).

## Upgrade

This is the first crates.io release of the Tauri adapter. `3.4.2` means
Core `3.4` and adapter revision `2`. When migrating from the
[3.4.1 checkout](https://github.com/phuong-tran/coakka-runtime-tauri/tree/781a10752734d51f318043ee39529c727a48009d),
replace both path dependencies together and update `Cargo.lock`.

```toml
[dependencies]
coakka-runtime-tauri = "=3.4.2"
coakka_runtime = { package = "coakka-runtime-rust", version = "=3.4.2" }
```

Keep the Rust imports `coakka_tauri_intents` and `coakka_runtime`.
[Runtime for Rust 3.4.2](2026-12-27-crates-io-coakka-runtime-rust-3.4.2.md)
brings Core `2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` through Cargo.
The application provides Tauri, its permissions and its WebView. Check
the [platform requirements and desktop deployment steps](https://github.com/phuong-tran/coakka-runtime-tauri/blob/v3.4.2/README.md#deployment)
when assembling an installer.

## Artifact and checks

`coakka-runtime-tauri-3.4.2.crate` has SHA-256
`1789ca52a5e46778ca03d60d0b4b3b11fff8b23b8a2c01060ba4c5a5dc719e00`. The [Rust release record](2026-12-27-crates-io-coakka-runtime-rust-3.4.2.md)
lists the checksums for its five native packages.

Command and WebView checks cover Raspberry Pi 5, WSL2 x86-64, native Windows
x64 and Apple silicon. Windows ARM64 checks cover command correctness and
the loaded DLL under emulation. Native x64 covers shared Windows behavior.

# Send a Tauri command from Rust

[The command](src/main.rs) registers a local echo handler, dispatches a JSON
request and checks the intent ID, reply and message type. It exercises the
Rust side of a Tauri command without opening a window.

## Read the version

[Cargo.toml](Cargo.toml) pins [coakka-runtime-tauri 3.4.2](https://crates.io/crates/coakka-runtime-tauri/3.4.2)
and [coakka-runtime-rust 3.4.2](https://crates.io/crates/coakka-runtime-rust/3.4.2).
`3.4` identifies the Core generation and `2` the adapter revision. The
[lockfile](Cargo.lock) records their registry checksums. Cargo selects
the Core 3.4 library for your target. Its C ABI is 1.

## Run from the Samples checkout

From the repository root, run `bash run.sh coakka-runtime tauri`.
To run the same example directly with Cargo, use the commands below.

Use Rust 1.77.2 or newer and a [supported target](https://github.com/phuong-tran/coakka-runtime-tauri/blob/v3.4.2/README.md#compatibility-and-versions).
Keep local TCP port `19411` available.

```sh
cd coakka-runtime/tauri/registry-basic
cargo run --locked
```

Expect `CoAkka installed intent ok` followed by the Core revision and ABI.
The dispatcher drops at the end of `main` and the process exits.
For a desktop app, use the [WebView command guide](https://github.com/phuong-tran/coakka-runtime-tauri/blob/v3.4.2/README.md#webview-commands)
to authorize the caller in Rust and [package the native library](https://github.com/phuong-tran/coakka-runtime-tauri/blob/v3.4.2/README.md#deployment)
with your installer.

[CoAkka Portal](https://coakka.io) · [GitHub Sponsors](https://github.com/sponsors/phuong-tran) · [Ko-fi](https://ko-fi.com/phuongnamtran)

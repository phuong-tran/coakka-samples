# Send a local request with Rust

[`src/main.rs`](src/main.rs) registers a `greeting` handler, sends it a
JSON request and prints its reply. The caller and handler share one host.
[Cargo.toml](Cargo.toml) pins [coakka-runtime-rust 3.4.2](https://crates.io/crates/coakka-runtime-rust/3.4.2).
[Cargo.lock](Cargo.lock) records the registry checksum.

## Read the version

`3.4.2` pairs Core `3.4` (ABI 1) with Rust connector revision `2`.
Use Rust 1.77.2 or newer and the standard linker for your target. Cargo
selects the matching native library. See the [supported platforms](https://github.com/phuong-tran/coakka-runtime-rust#compatibility-and-versions).

## Run from the Samples checkout

From the repository root, run `bash run.sh coakka-runtime rust`.
To run the same example directly with Cargo, use the commands below.

```sh
cd coakka-runtime/rust/registry-basic
cargo run --locked
```

Expect one reply and a successful exit.

```json
{"message":"hello"}
```

The route, handler and caller all use `greeting`. The caller requires local
delivery and waits up to two seconds. The handler preserves the request
identity so Core can match the reply. Dropping the last host on the main
thread waits for its reader to finish.

[More Runtime examples](../../README.md) · [Legacy 3.3.2 archive example](../basic/README.md)

[CoAkka Portal](https://coakka.io) · [GitHub Sponsors](https://github.com/sponsors/phuong-tran) · [Ko-fi](https://ko-fi.com/phuongnamtran)

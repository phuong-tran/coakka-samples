# Serve one HTTP request with Rust

[`src/main.rs`](src/main.rs) serves `GET /hello` on the loopback interface.
A request receives `hello` and the service drains and closes.
[Cargo.toml](Cargo.toml) pins [coakka-http-runtime-rust 2.5.2](https://crates.io/crates/coakka-http-runtime-rust/2.5.2).
[Cargo.lock](Cargo.lock) records the registry checksum.

## Read the version

`2.5.2` pairs Core `2.5` (ABI 10) with Rust connector revision `2`.
Use Rust 1.77.2 or newer and the standard linker for your target. Cargo
selects the matching native library. See the [supported platforms](https://github.com/phuong-tran/coakka-http-runtime-rust#compatibility-and-versions).

## Run from the Samples checkout

From the repository root, run `bash run.sh coakka-http-runtime rust`.
To run the same example directly with Cargo, use the commands below.

```sh
cd coakka-http-runtime/rust/registry-basic
cargo run --locked
```

When the server prints `GET http://127.0.0.1:8080/hello`, run this
command in a second terminal within ten seconds.

```sh
curl --http1.1 -i http://127.0.0.1:8080/hello
```

Check for HTTP 200 and the body `hello`. The handler uses
`get_without_request` because it returns the same text for every caller.
The service starts draining when Core accepts the response and continues
to handle events until completion, cancellation or idle timeout.
The server prints `closed` on exit, including after an idle timeout.
Check the client output to confirm delivery.

[Release and checksum](../../../docs/coakka-http-runtime/releases/2026-12-27-crates-io-coakka-http-runtime-rust-2.5.2.md) · [More HTTP examples](../../README.md)

[CoAkka Portal](https://coakka.io) · [GitHub Sponsors](https://github.com/sponsors/phuong-tran) · [Ko-fi](https://ko-fi.com/phuongnamtran)

# CoAkka HTTP Runtime for Rust 2.5.1

[crates.io](https://crates.io/crates/coakka-http-runtime-rust/2.5.1) · [Source at `778d1152d37f`](https://github.com/phuong-tran/coakka-http-runtime-rust/tree/778d1152d37f0f304c09da8f9008e62e7dbd083b) · [Release history](README.md)

27 December 2026 · Rust 1.77.2 or newer · Core 2.5 · C ABI 10

## First run

Download [HTTP SDK 2.5.0 for your target](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1)
and verify the archive against `SHA256SUMS`. The Go release hosts the
shared SDK. Rust builds need the headers and library, Python 3.11 or
newer as `python3`, a linker, libclang and `bindgen`. The tested
`bindgen-cli` version is 0.71.1.

Set `COAKKA_HTTP_SDK` to the extracted SDK root. Put the SDK library
directory on your loader path. In a new Cargo project, run

```sh
cargo add coakka-http-runtime-rust@=2.5.1
```

Follow the [Rust server example](https://github.com/phuong-tran/coakka-http-runtime-rust/blob/778d1152d37f0f304c09da8f9008e62e7dbd083b/README.md#install-and-quickstart).
Import `coakka_http_runtime` and run `cargo run`. From a second shell,
run `curl http://127.0.0.1:8080/hello` within ten seconds of startup.
Expect `hello` in the client and `closed` on the server.

When migrating from a path dependency, replace it with
`coakka-http-runtime-rust = "=2.5.1"` in `Cargo.toml`. Keep the matching SDK
available during the build and deploy the selected library with your app.

Run `cargo check` and commit the updated `Cargo.lock`.

## Package verification

- `coakka-http-runtime-rust-2.5.1.crate` has SHA-256
  `72b064276603d1e1c9ba88ad498671d4d81ad569e433fcd3ca7965a8d0fd5321`.
- The [native lock](https://github.com/phuong-tran/coakka-http-runtime-rust/blob/778d1152d37f0f304c09da8f9008e62e7dbd083b/pins/RUNTIME_SDK.lock.json)
  lists the required image for each target. Its SHA-256 is
  `d4a488f509a02309230f105e881dc895c412b2306ce8b8e81c9e4f97d548b7ab`.

A fresh crates.io installation on macOS ARM64 with Rust 1.77.2 loaded
the matching library and returned HTTP 200 with `hello`, then printed `closed`.

Before publication, the same example ran with the matching native library on Raspberry Pi 5
(Linux ARM64), WSL2 (Linux x86-64), Apple silicon and native Windows
x64. A separate Windows ARM64 check under emulation on Windows x64
covered startup, a request, shutdown and the loaded DLL. Shared Windows
behavior was checked on native x64.

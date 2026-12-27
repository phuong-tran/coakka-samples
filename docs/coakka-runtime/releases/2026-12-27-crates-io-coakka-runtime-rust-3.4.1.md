# CoAkka Runtime for Rust 3.4.1

[crates.io](https://crates.io/crates/coakka-runtime-rust/3.4.1) · [Source at `3fee4091c088`](https://github.com/phuong-tran/coakka-runtime-rust/tree/3fee4091c088b780b2896af13a693502521d35ca) · [Release history](README.md)

27 December 2026 · Rust 1.77.2 or newer · Core 3.4 · C ABI 1

## First run

Download [Runtime SDK 3.4](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/native/releases/3.4%2B2af7d7bbff82400ef7a4193ea74e764c67c8e5e8).
The native archive `coakka-runtime-native-v2-3.4.tar.gz` has SHA-256
`79e06520d250fb234ee3d8dc6413b65d10649dddf54840b55e13045a15395d0a`.
Verify the archive, extract it and set `COAKKA_RUNTIME_LIB` to the absolute
path of the matching library under `native/<target>/`. In a new Cargo
project, run

```sh
cargo add coakka-runtime-rust@=3.4.1
```

Follow the [Rust request and reply example](https://github.com/phuong-tran/coakka-runtime-rust/blob/3fee4091c088b780b2896af13a693502521d35ca/README.md#install-and-quickstart).
It registers the local `greeting` handler and asks for a reply. Run
`cargo run`. Expect `{"message":"hello"}` before the host shuts down.

To migrate a standalone application from the [3.3.2 source archive](2026-12-03-rust-runtime-3.3.2-source.md),
replace the `coakka-runtime-rs` path dependency with
`coakka-runtime-rust = "=3.4.1"` in `Cargo.toml`. Keep the Rust import
`coakka_runtime`. Cargo builds the Rust code without the SDK. Install the
matching native library separately before startup.

Run `cargo check` and commit the updated `Cargo.lock`.

## Package verification

- `coakka-runtime-rust-3.4.1.crate` has SHA-256
  `f1401a77b12c50c6bb9a3a89858c2c09446ee44064afc5cda406cfddca6d739d`.
- The [native lock](https://github.com/phuong-tran/coakka-runtime-rust/blob/3fee4091c088b780b2896af13a693502521d35ca/native-lock.json)
  lists the required image for each target. Its SHA-256 is
  `81214d1dde6d9851d38cd048c2dfb911bb0511150322051eb5968c06ce7f4f2e`.

A fresh crates.io installation on macOS ARM64 with Rust 1.77.2 loaded
the matching library and printed `{"message":"hello"}` and exited successfully.

Before publication, the same example ran with the matching native library on Raspberry Pi 5
(Linux ARM64), WSL2 (Linux x86-64), Apple silicon and native Windows
x64. A separate Windows ARM64 check under emulation on Windows x64
covered startup, a request, shutdown and the loaded DLL. Shared Windows
behavior was checked on native x64.

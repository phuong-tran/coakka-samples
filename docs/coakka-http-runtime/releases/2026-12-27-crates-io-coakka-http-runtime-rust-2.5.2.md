# CoAkka HTTP Runtime for Rust 2.5.2

[crates.io](https://crates.io/crates/coakka-http-runtime-rust/2.5.2) · [GitHub Release](https://github.com/phuong-tran/coakka-http-runtime-rust/releases/tag/v2.5.2) · [Source at `ab32a31e8c47`](https://github.com/phuong-tran/coakka-http-runtime-rust/tree/ab32a31e8c473b299c342b34a536aff8ea13b782) · [Release history](README.md)

27 December 2026 · Rust 1.77.2 or newer · Core 2.5 · C ABI 10

## First run

On a [supported target](https://github.com/phuong-tran/coakka-http-runtime-rust/blob/ab32a31e8c473b299c342b34a536aff8ea13b782/README.md#compatibility-and-versions),
install the connector in a Cargo project. Cargo supplies the matching native library.

```sh
cargo add coakka-http-runtime-rust@=2.5.2
```

Follow the [quickstart](https://github.com/phuong-tran/coakka-http-runtime-rust/blob/ab32a31e8c473b299c342b34a536aff8ea13b782/README.md#install-and-quickstart)
or use the [checked-in project](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-http-runtime/rust/registry-basic).
Send `curl http://127.0.0.1:8080/hello` within ten seconds. Expect HTTP 200, the body `hello` and a clean shutdown.

## Upgrade

The first two version numbers identify Core 2.5. The final number marks
Rust connector revision 2. The locked Core and ABI are unchanged.
Change an exact `=2.5.1` pin to `=2.5.2` and run `cargo check`.
Commit the updated `Cargo.lock`. Unset `COAKKA_HTTP_SDK` and any earlier library search path override to use the bundled files.
A lockfile that already selects 2.5.1 still works after the yank.
See [deployment](https://github.com/phuong-tran/coakka-http-runtime-rust/blob/ab32a31e8c473b299c342b34a536aff8ea13b782/README.md#deployment) for standalone applications.

## Archive checksums

| Cargo package | SHA-256 |
| --- | --- |
| [`coakka-http-runtime-rust`](https://crates.io/crates/coakka-http-runtime-rust/2.5.2) | `6f621c6d9805f911dc4b24b62d4c092a308de9aab7d3f3b455181707e2d77578` |
| [`coakka-http-runtime-rust-native-linux-aarch64`](https://crates.io/crates/coakka-http-runtime-rust-native-linux-aarch64/2.5.2) | `c6c42ad38cc358251b5f5c21307ff3c40b5d6ccc7375d89f070e778bdd1e2992` |
| [`coakka-http-runtime-rust-native-linux-x86_64`](https://crates.io/crates/coakka-http-runtime-rust-native-linux-x86_64/2.5.2) | `05b8c40e47892d1c5aa1ecce30adefdd0847b8e8cf294af14fecab83680262ff` |
| [`coakka-http-runtime-rust-native-macos-aarch64`](https://crates.io/crates/coakka-http-runtime-rust-native-macos-aarch64/2.5.2) | `d0cb0660210cccd87f981fd614462256aa422ab1a536ab1d6531215a5745a7fe` |
| [`coakka-http-runtime-rust-native-windows-aarch64`](https://crates.io/crates/coakka-http-runtime-rust-native-windows-aarch64/2.5.2) | `fc0f072b7219bdc42a8dcefa5a0c80cea995d995ebf284066eac0e3aec6c63ae` |
| [`coakka-http-runtime-rust-native-windows-x86_64`](https://crates.io/crates/coakka-http-runtime-rust-native-windows-x86_64/2.5.2) | `2a8c2b1ec8da093eda9ab9b87703bfb1e03850f0d34a97074819fb3125856b74` |

The installed applications ran on Raspberry Pi 5, WSL2 x86-64, native Windows
x64 and Apple silicon. The focused Windows ARM64 check used emulation to
confirm behavior and the actual DLL. The native x64 tests cover shared
Windows behavior. These are installation and correctness checks.

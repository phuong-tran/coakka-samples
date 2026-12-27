# CoAkka Runtime for Rust 3.4.2

[crates.io](https://crates.io/crates/coakka-runtime-rust/3.4.2) · [GitHub Release](https://github.com/phuong-tran/coakka-runtime-rust/releases/tag/v3.4.2) · [Source at `16b40b9c9218`](https://github.com/phuong-tran/coakka-runtime-rust/tree/16b40b9c9218c80a5890b974e9ab0325e48ad204) · [Release history](README.md)

27 December 2026 · Rust 1.77.2 or newer · Core 3.4 · C ABI 1

## First run

On a [supported target](https://github.com/phuong-tran/coakka-runtime-rust/blob/16b40b9c9218c80a5890b974e9ab0325e48ad204/README.md#compatibility-and-versions),
install the connector in a Cargo project. Cargo supplies the matching native library.

```sh
cargo add coakka-runtime-rust@=3.4.2
```

Follow the [quickstart](https://github.com/phuong-tran/coakka-runtime-rust/blob/16b40b9c9218c80a5890b974e9ab0325e48ad204/README.md#install-and-quickstart)
or use the [checked-in project](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/rust/registry-basic).
The caller receives `{"message":"hello"}` from the local handler and the process exits.

## Upgrade

The first two version numbers identify Core 3.4. The final number marks
Rust connector revision 2. The locked Core and ABI are unchanged.
Change an exact `=3.4.1` pin to `=3.4.2` and run `cargo check`.
Commit the updated `Cargo.lock`. Remove `COAKKA_RUNTIME_LIB` and any older app-local image to use the Cargo default.
A lockfile that already selects 3.4.1 still works after the yank.
See [deployment](https://github.com/phuong-tran/coakka-runtime-rust/blob/16b40b9c9218c80a5890b974e9ab0325e48ad204/README.md#deployment) for standalone applications.

## Archive checksums

| Cargo package | SHA-256 |
| --- | --- |
| [`coakka-runtime-rust`](https://crates.io/crates/coakka-runtime-rust/3.4.2) | `2fa677762dc8c65d81a1c46a12617cbb0bd691786c9791f0738a3df2af58693d` |
| [`coakka-runtime-rust-native-linux-aarch64`](https://crates.io/crates/coakka-runtime-rust-native-linux-aarch64/3.4.2) | `22003cfce97dae25a3f76ff2aec1e3b86f171ecd8c1f32b9bd969d71b24f8a00` |
| [`coakka-runtime-rust-native-linux-x86_64`](https://crates.io/crates/coakka-runtime-rust-native-linux-x86_64/3.4.2) | `81f2aefefe4f8a790c9f551ca973f43b3ebb38774b4d2e5d9a1574c8b6f844c0` |
| [`coakka-runtime-rust-native-macos-aarch64`](https://crates.io/crates/coakka-runtime-rust-native-macos-aarch64/3.4.2) | `314e04931c2c9e86e15255be2b810344d924c7eb61b844d6a2f9447d43794390` |
| [`coakka-runtime-rust-native-windows-aarch64`](https://crates.io/crates/coakka-runtime-rust-native-windows-aarch64/3.4.2) | `ac8461f50d90a0a1906fdcde0896723b920096f464ac2ffdc6b7364267d39179` |
| [`coakka-runtime-rust-native-windows-x86_64`](https://crates.io/crates/coakka-runtime-rust-native-windows-x86_64/3.4.2) | `377c7aa6ddd5bb8fd8d52c13c0c67ad18cc18c5e9e3a57c4535a50277424fed2` |

The installed applications ran on Raspberry Pi 5, WSL2 x86-64, native Windows
x64 and Apple silicon. The focused Windows ARM64 check used emulation to
confirm behavior and the actual DLL. The native x64 tests cover shared
Windows behavior. These are installation and correctness checks.

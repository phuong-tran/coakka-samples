# Rust Runtime 3.3.1 source archive

Published on 2026-12-02 through the CoAkka archive catalog. In `3.3.1`,
`3.3` is the Runtime Core generation and `1` is the first Rust connector
revision on that Core. The archive contains Core build
`16bdd692faf918d1a959c073ad20318392659f4b` with ABI 1.

Download [coakka-runtime-rs-3.3.1.tar.gz](https://raw.githubusercontent.com/phuong-tran/coakka-publish/600367eede80808e5e2f7c6cf9b2c5ae7fd298e8/coakka-runtime/rust/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-rs-3.3.1.tar.gz)
and [SHA256SUMS](https://raw.githubusercontent.com/phuong-tran/coakka-publish/600367eede80808e5e2f7c6cf9b2c5ae7fd298e8/coakka-runtime/rust/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/SHA256SUMS) into the same directory. The archive contains
15,856,679 bytes. Its SHA-256 is
`8cffca44fa25c4f5966846e0b3fab275e5cfb68d3b385e2a4d2f6d5ae152fdf6`.
The [release manifest](https://raw.githubusercontent.com/phuong-tran/coakka-publish/600367eede80808e5e2f7c6cf9b2c5ae7fd298e8/coakka-runtime/rust/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/manifest.json) lists the five native image hashes.

```sh
shasum -a 256 -c SHA256SUMS
tar -xzf coakka-runtime-rs-3.3.1.tar.gz
```

Follow the included `CONSUMING.md` to add a Cargo path dependency and place
the native library next to your application. The minimum compiler is Rust
1.77.2. The archive carries the Core SDK license and attribution files.

## Verification

The anonymous public download matched the sealed archive and the checksums
of all five native images. The package metadata reports the same Core build
listed in the release manifest. On macOS ARM64, a clean Rust 1.77.2 consumer
loaded the bundled Core, exchanged a TCP request and reply, and passed 31
installed unit tests.

Qualification of the same executable inputs covered Raspberry Pi 5
(Linux ARM64), Linux x86-64 on WSL2, macOS ARM64 and native Windows x64.
Windows ARM64 received focused installed correctness checks in UTM.
The four deeper host profiles exercised TLS/mTLS, credential reload,
File Lane and Stream Lane.

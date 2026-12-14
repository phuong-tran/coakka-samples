# Rust Runtime 3.3.2 source archive

`3.3.2` is the second Rust connector revision for Runtime Core `3.3`.
The archive contains Core `16bdd692faf918d1a959c073ad20318392659f4b` with C ABI 1.

Download the archive and checksum file into the same directory. The
archive is 15,858,004 bytes and has SHA-256
`aa0be816a4876887b386c329f4659dbc60e1e8f4e689fa2b19f36e56eeb5f1e0`.
[Archive](https://raw.githubusercontent.com/phuong-tran/coakka-publish/2698310797bc1b95e3820382ea17e446ed1f7310/coakka-runtime/rust/releases/3.3.2%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-rs-3.3.2.tar.gz) · [Checksums](https://raw.githubusercontent.com/phuong-tran/coakka-publish/2698310797bc1b95e3820382ea17e446ed1f7310/coakka-runtime/rust/releases/3.3.2%2B16bdd692faf918d1a959c073ad20318392659f4b/SHA256SUMS) · [Five native image hashes](https://raw.githubusercontent.com/phuong-tran/coakka-publish/2698310797bc1b95e3820382ea17e446ed1f7310/coakka-runtime/rust/releases/3.3.2%2B16bdd692faf918d1a959c073ad20318392659f4b/manifest.json)

```sh
shasum -a 256 -c SHA256SUMS
tar -xzf coakka-runtime-rs-3.3.2.tar.gz
```

Use the included `CONSUMING.md` to add the Cargo path dependency and deploy
the native library. The minimum compiler is Rust 1.77.2.

## Changes

The client decodes a reply from the Core-owned frame and releases the frame
once decoding completes. The application receives owned Rust values. Reply
and deadletter validation and ticket handling use the same public contract.

## Pi 5 benchmark

Both Rust releases use the same Core 3.3 build. In the 32 B Native C →
Rust replay, revision 2 increased median throughput by 21.85% at C8 and
28.54% at C64, with lower p99 at both levels.
[C8/C64 comparison and individual runs](https://github.com/phuong-tran/coakka-publish/blob/199bf71c6601f766bf79d8464dbbd3e600701a7a/coakka-runtime/benchmark/README.md#connector-332-comparison).

## Qualification

Installed checks exercised Linux ARM64 on a Pi 5, Linux x86-64 on WSL2,
macOS ARM64 and native Windows x64. Those profiles covered TLS/mTLS, credential
reload, File Lane and Stream Lane. Windows ARM64 passed focused installed
checks and executed a consumer built with Rust 1.77.2. The qualification used
separate ASan/LSan/UBSan and TSan runs, codec fuzzing and host soak.

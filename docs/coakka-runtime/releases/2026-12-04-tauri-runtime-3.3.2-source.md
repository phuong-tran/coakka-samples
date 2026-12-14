# Tauri Intents Runtime 3.3.2 source archive

`3.3.2` is the second Tauri Intents connector revision on Runtime Core
`3.3`. The aggregate includes the exact Rust 3.3.2 package and Core
`16bdd692faf918d1a959c073ad20318392659f4b` with C ABI 1. The trusted host exposes one command per intent to the WebView.

Download the 15,899,218-byte archive and checksum file into the same directory.
Its SHA-256 is `ffe3a7621b2f3522b0a175063e4141f9e8369dd26a11d4c562be8fbee472f29d`.
[Archive](https://raw.githubusercontent.com/phuong-tran/coakka-publish/cedac82c4346b1a219cb5428474984fb2afaeb88/coakka-runtime/tauri/releases/3.3.2%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-tauri-intents-3.3.2-source.tar.gz) · [Checksums](https://raw.githubusercontent.com/phuong-tran/coakka-publish/cedac82c4346b1a219cb5428474984fb2afaeb88/coakka-runtime/tauri/releases/3.3.2%2B16bdd692faf918d1a959c073ad20318392659f4b/SHA256SUMS) · [Release manifest](https://raw.githubusercontent.com/phuong-tran/coakka-publish/cedac82c4346b1a219cb5428474984fb2afaeb88/coakka-runtime/tauri/releases/3.3.2%2B16bdd692faf918d1a959c073ad20318392659f4b/manifest.json)

```sh
shasum -a 256 -c SHA256SUMS
tar -xzf coakka-runtime-tauri-intents-3.3.2-source.tar.gz
cd coakka-runtime-tauri-intents-3.3.2-source
```

## Manifest locations

The **Release manifest** linked above is `manifest.json` alongside the archive
on GitHub. It records the archive SHA-256, the Tauri and Rust revisions, and the
Core commit, ABI and hashes for the five bundled native images.

From the extracted directory, use these paths:

| File | What to verify |
| --- | --- |
| `package-manifest.json` | Tauri aggregate version, Core commit and hashes for the files in the archive. |
| `rust/package-manifest.json` | Bundled Rust package version and hashes for its files. |
| `rust/native-manifest.json` | Core version, source commit, ABI and the path components and SHA-256 for each native image under `rust/native/`. |

With Python 3.11 or later, verify the extracted files from this directory
against the aggregate and Rust package manifests.

```sh
python3 -B rust/tools/package_tools.py verify .
python3 -B rust/tools/package_tools.py verify rust
```

The `coakka-runtime-tauri-package.json` filename in the bundled
`CONSUMING.md` refers to the 3.3.1 layout. Use the paths above for 3.3.2.

The adapter library supports Rust 1.77.2 or later. The locked desktop fixture
uses Rust 1.92.0 with Tauri 2.11.5. Follow the included `CONSUMING.md` for
path dependencies, deployment and trusted-host configuration.

## Pi 5 benchmark

The Tauri revision updates the bundled Rust connector to 3.3.2 and uses
the same Core 3.3 build as Tauri 3.3.1. The 32 B Native C → Tauri intent
replay saw throughput within 0.4% at C8 and 2.3% lower at C64.
[C8/C64 comparison and individual runs](https://github.com/phuong-tran/coakka-publish/blob/199bf71c6601f766bf79d8464dbbd3e600701a7a/coakka-runtime/benchmark/README.md#connector-332-comparison).

## Qualification

The installed archive passed adapter and GUI checks on Raspberry Pi 5,
WSL2, macOS ARM64 and Windows x64. Platform floors covered glibc 2.36,
macOS 13.0 and Windows 10 build 19044. Focused Windows ARM64 checks exercised
the native DLL, TLS/mTLS, File Lane, Stream Lane and WebView2. Resource gates
included browser shutdown and a Windows x64 idle interval after sustained
load. ASan/LSan/UBSan, TSan and JSON fuzzing ran separately.

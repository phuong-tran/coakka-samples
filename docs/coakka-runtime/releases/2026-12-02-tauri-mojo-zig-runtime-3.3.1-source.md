# Tauri Intents, Mojo and Zig Runtime 3.3.1 source archives

Published on 2026-12-02 through the CoAkka archive catalog. In `3.3.1`,
`3.3` identifies the Runtime Core generation and `1` is the connector's
first revision on that Core. All three archives embed Core commit
`16bdd692faf918d1a959c073ad20318392659f4b` with ABI 1.

| Source archive | Bytes | SHA-256 | Verification files |
| --- | ---: | --- | --- |
| [Tauri Intents 3.3.1](https://raw.githubusercontent.com/phuong-tran/coakka-publish/6fe1f73be0c790142045089a70766759b120ff64/coakka-runtime/tauri/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-tauri-intents-3.3.1-source.tar.gz) | 15,898,078 | `1395cbecf0a9fb616032fb2f15368fd1baa5407de56c5914cd29eb491531e73a` | [Checksum](https://raw.githubusercontent.com/phuong-tran/coakka-publish/6fe1f73be0c790142045089a70766759b120ff64/coakka-runtime/tauri/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/SHA256SUMS) · [Manifest](https://raw.githubusercontent.com/phuong-tran/coakka-publish/6fe1f73be0c790142045089a70766759b120ff64/coakka-runtime/tauri/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/manifest.json) |
| [Mojo 3.3.1](https://raw.githubusercontent.com/phuong-tran/coakka-publish/22d885f240dd9c458249fe93854a8a7ec8ba0b4a/coakka-runtime/mojo/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-mojo-3.3.1-source.tar.gz) | 15,886,642 | `a9b1a9cc78086d92d81294f7c1efa7e42c510f81df115d3830545bf5f143e5c1` | [Checksum](https://raw.githubusercontent.com/phuong-tran/coakka-publish/22d885f240dd9c458249fe93854a8a7ec8ba0b4a/coakka-runtime/mojo/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/SHA256SUMS) · [Manifest](https://raw.githubusercontent.com/phuong-tran/coakka-publish/22d885f240dd9c458249fe93854a8a7ec8ba0b4a/coakka-runtime/mojo/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/manifest.json) |
| [Zig 3.3.1](https://raw.githubusercontent.com/phuong-tran/coakka-publish/3a675e2fffde08c5509f05b1524b77b6d4384583/coakka-runtime/zig/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-zig-3.3.1-source.tar.gz) | 15,849,615 | `260eeaff7797d112e595001904a53436aab197a9812a23137fad4100d5c226d6` | [Checksum](https://raw.githubusercontent.com/phuong-tran/coakka-publish/3a675e2fffde08c5509f05b1524b77b6d4384583/coakka-runtime/zig/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/SHA256SUMS) · [Manifest](https://raw.githubusercontent.com/phuong-tran/coakka-publish/3a675e2fffde08c5509f05b1524b77b6d4384583/coakka-runtime/zig/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/manifest.json) |

Download one archive and its `SHA256SUMS` into the same directory. Run
`shasum -a 256 -c SHA256SUMS` before extracting it. Follow the archive's
`CONSUMING.md` to install and run a consumer.

## Verification and platform scope

Each anonymous download from the catalog matched the sealed archive,
embedded Core metadata and all five native image hashes.

- **Tauri Intents** uses a Cargo path dependency. The adapter floor is
  Rust 1.77.2. A Tauri application supplies its own framework and WebView
  environment. The final archive passed an installed command on macOS
  ARM64 and embeds the same Rust package as the Rust 3.3.1 download.
- **Mojo** uses the pinned Mojo `1.0.0b2.dev2026052115` toolchain.
  Installed Mojo apps passed on Raspberry Pi Linux ARM64, WSL2 Linux
  x86-64 and macOS ARM64. Native Windows is unsupported by the Mojo
  connector. On Windows x64 use the Linux package path in WSL2.
  The bundled Windows DLLs are Core payloads.
- **Zig** uses Zig 0.16.0. Installed apps passed on Pi Linux ARM64,
  WSL2 Linux x86-64, macOS ARM64 and native Windows x64. Windows ARM64
  received focused installed correctness checks in UTM. The final
  archive passed macOS smoke checks for TCP, TLS/mTLS and both lanes.

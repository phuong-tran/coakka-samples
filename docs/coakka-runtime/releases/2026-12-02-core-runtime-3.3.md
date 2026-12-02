# CoAkka Runtime Core 3.3 Native SDK

Use the standalone SDK to build C and C++ applications through the public
CoAkka Runtime C ABI 1. This SDK contains the same five Core library builds
used by the Runtime 3.3.1 connector release.

| Download | Verification |
| --- | --- |
| [Core 3.3 SDK](https://raw.githubusercontent.com/phuong-tran/coakka-publish/main/coakka-runtime/native/releases/3.3%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-native-v2-3.3.tar.gz) | [SHA-256 checksums](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/native/releases/3.3%2B16bdd692faf918d1a959c073ad20318392659f4b/SHA256SUMS) |

The archive contains public C headers, CMake package files and native
libraries for Linux x86-64, Linux ARM64, macOS ARM64, Windows x86-64 and
Windows ARM64. It includes the Windows import libraries. Verify the
unsigned archive's SHA-256 before extraction.

Core source revision is `16bdd692faf918d1a959c073ad20318392659f4b`.
The archive SHA-256 is
`5d0f27c564ab92f09ef2c3ffb551fb4295f4ed74771fec1cced29bf5e524f504`.
Core includes TLS and mutual TLS, File Lane, Stream Lane and optional
Linux I/O. Bootstrap defaults include native multiplexing and monitoring
off. Set the options for features you plan to use in your application.

[Build against the Native SDK](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/native/releases/3.3%2B16bdd692faf918d1a959c073ad20318392659f4b/CONSUMING.md) ·
[C and C++ samples](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/native)

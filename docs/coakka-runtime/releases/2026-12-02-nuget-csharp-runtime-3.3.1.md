# C# Runtime 3.3.1 on NuGet

Released on 2026-12-02. Version `3.3.1` is the first C# connector on
Core generation `3.3`, build `16bdd692faf918d1a959c073ad20318392659f4b`,
ABI 1. The package includes the native Core libraries for macOS ARM64,
Linux ARM64 and x86-64, and Windows ARM64 and x64.

## Install

In a .NET 8 or compatible newer application, add or upgrade the package
using the same NuGet name and C# namespace.

```sh
dotnet add package CoAkka.Runtime --version 3.3.1
```

The package targets `net8.0`. Use macOS 13 or later on ARM64, glibc 2.36
or later on Linux, or a native x64 or ARM64 Windows runtime. Core supports
TCP plaintext, TLS and mutual TLS. Plaintext is the default.
The [C# first run](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/csharp/registry-basic)
pins 3.3.1.
For 2.x applications, follow the [3.0 migration guide](../CHANGELOG.md#breaking-changes-and-migration).

## Registry verification

NuGet added its repository signature. The signed download is 15,951,664
bytes. All 21 original package files match the qualified upload, and
`dotnet nuget verify --all` passed. The Gallery serves the original README
and 512 × 512 package icon. Its six rendered code examples match the
packaged README.

On macOS ARM64, a clean NuGet.org-only restore installed the signed archive.
The C# sample loaded Core 3.3, ABI 1, and returned `accepted-hello`.

| Package | SHA-256 |
| --- | --- |
| Qualified upload | `fcabd64f7ad405da5d54d37061f91b5ef227ebba30c4f0d7558efc11386d9587` |
| NuGet repository-signed archive | `b3eb1a6e0be9ea231e27a8f2dac527d7828ad88d92a192dcfa4c996c287fdbeb` |

The qualified upload completed installed request/reply checks on macOS
ARM64, physical Raspberry Pi 5, native Windows x64, WSL2 x64 and Windows
ARM64 in a UTM guest. Floor checks used .NET 8.0.0, including macOS 13.0
and glibc 2.36 on both Linux architectures.

[CoAkka.Runtime 3.3.1 on NuGet](https://www.nuget.org/packages/CoAkka.Runtime/3.3.1) ·
[Current packages](../../common/current-packages.md)

# CoAkka Runtime Client and Inspect 3.3.1

Client and Inspect 3.3.1 bundle Core 3.3 build
`16bdd692faf918d1a959c073ad20318392659f4b`, ABI 1. Each tool ships five
archives for Linux ARM64/x86-64, macOS ARM64 and Windows ARM64/x86-64.

- [Client archives, manifest and checksums](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/tools/coakka-client/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b)
- [Runtime Inspect archives, manifest and checksums](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/tools/coakka-runtime-inspect/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b)

Verify the checksum, extract the archive and run the tool from its `bin/`
directory. The Client executable is `coakka-client`. Use `version` or
`doctor` to inspect the loaded Core. The [client guide](../operations/coakka-runtime-client.md)
and [inspect guide](../operations/coakka-runtime-inspect.md) describe connected
operation and the runtime facts each tool reports.

Installed checks exercised the macOS ARM64, Pi Linux ARM64, WSL2 Linux
x86-64, and native Windows x86-64 packages. Windows ARM64 ran focused
correctness in UTM. Each bundled Core image matches the native SDK.

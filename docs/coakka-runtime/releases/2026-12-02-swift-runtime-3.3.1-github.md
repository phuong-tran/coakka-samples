# Swift Runtime 3.3.1 on GitHub

Swift Runtime 3.3.1 is the first Swift connector revision on Core 3.3,
build `16bdd692faf918d1a959c073ad20318392659f4b` (ABI 1). The package contains five native images.
Each includes TLS/mTLS, File Lane and Stream Lane.
[GitHub Release v3.3.1](https://github.com/phuong-tran/coakka-runtime-swift/releases/tag/v3.3.1).

## Install or upgrade

```swift
.package(url: "https://github.com/phuong-tran/coakka-runtime-swift.git", exact: "3.3.1")
```

Use the `CoAkkaRuntime` product and run `swift package resolve`. In the
[SwiftPM sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/swift/registry-basic),
keep the declared version and run `swift run -c release CoAkkaFirstRun`.
The example prints `accepted-hello`.

## Verified artifacts

| Artifact | Identity |
| --- | --- |
| Tagged commit | `25274e03986f52cea1232b3954943b2ee5cd5a83` |
| Source archive | `coakka-runtime-swift-3.3.1.tar.gz` |
| Archive SHA-256 | `df380900a6c414b5d479f72757d568f9f1a849e4e9738081edb1b5bba43c6e91` |

Both release downloads matched their sealed checksums. On macOS ARM64,
SwiftPM resolved a fresh installation and upgraded an existing v3.2.1
application using the public Git URL. In both cases the checkout matched
all 64 sealed files, the process loaded the expected bundled Core, and the
application received `accepted-hello`. Windows ARM64 remains a preview
with focused correctness coverage on Windows 11 ARM64.
[Tagged package guide](https://github.com/phuong-tran/coakka-runtime-swift/blob/v3.3.1/README.md).

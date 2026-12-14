# Go and Swift Runtime 3.4.1 on GitHub

CoAkka Runtime Go and Swift 3.4.1 bundle Core 3.4, ABI 1. Core preserves
the original request deadline across eligible failover. A late reply on a
multiplexed connection is isolated to the expired stream.

## Go

Install the exact module version.

```bash
go get github.com/phuong-tran/coakka-runtime-go/v3@v3.4.1
```

The module uses the existing `/v3` import path and requires Go 1.22.12 or later.
The public Go module checksum is `h1:32YB8qGRNpI1H+LXosrDNDCycJD588CVhmwRzIipFww=`.
[Go release and downloads](https://github.com/phuong-tran/coakka-runtime-go/releases/tag/v3.4.1) ·
[Go release notes](https://github.com/phuong-tran/coakka-runtime-go/blob/v3.4.1/RELEASE_NOTES.md#341)

## Swift

Declare the exact version in your SwiftPM manifest.

```swift
.package(url: "https://github.com/phuong-tran/coakka-runtime-swift.git", exact: "3.4.1")
```

Use product `CoAkkaRuntime` and Swift 6.0 or later. The source archive
SHA-256 is
`9b63a38d65577b9c92ad50c3780d95fac0cbc31e221a7ca6581422d48e070989`.
SwiftPM resolves the tagged source; GitHub also provides the checked archive
and its checksum.
[Swift release and downloads](https://github.com/phuong-tran/coakka-runtime-swift/releases/tag/v3.4.1) ·
[Swift release notes](https://github.com/phuong-tran/coakka-runtime-swift/blob/v3.4.1/RELEASE_NOTES.md#341)

Both packages were exercised on physical macOS ARM64, Raspberry Pi 5, WSL2
and physical Windows x64. Swift on Windows ARM64 remains a preview qualified
for native DLL selection and joined startup and shutdown.

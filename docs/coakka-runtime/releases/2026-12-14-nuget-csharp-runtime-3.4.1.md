# C# Runtime 3.4.1 on NuGet

Released on 2026-12-14. `CoAkka.Runtime` 3.4.1 is revision 1 on Core 3.4,
build `2af7d7bbff82400ef7a4193ea74e764c67c8e5e8`, with C ABI 1. Use .NET 8 or later on Linux ARM64
or x64, macOS ARM64, or Windows ARM64 or x64.

Core 3.4 keeps the original deadline when a request tries another eligible
endpoint. On multiplexed TCP, a late reply is confined to the stream whose
request expired. The C# namespace and public API stay compatible.

## Install or upgrade

```sh
dotnet add package CoAkka.Runtime --version 3.4.1
```

[CoAkka.Runtime 3.4.1 on NuGet](https://www.nuget.org/packages/CoAkka.Runtime/3.4.1)

## Registry verification

NuGet.org signed the package. The verified public archive has SHA-256
`22f845bfd9eaace4c0d4f7fe7e38bb03486b6ca34d181617336b0ff32ec1483c`. Every original package member matches the qualified input,
including the managed assembly and all five native images.

A fresh NuGet.org restore on macOS ARM64 loaded the expected managed
assembly and Core image. It passed 12 feature cases, including
request/reply, TLS/mTLS, File Lane and Stream Lane, plus repeated startup
and shutdown. Qualification used matching Linux, macOS and Windows hosts.
Windows ARM64 covers package selection, exact DLL loading and start/stop
under emulation. Physical Windows x64 supplies the shared behavioral evidence.

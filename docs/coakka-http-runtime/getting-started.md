# Start With CoAkka HTTP Runtime

**Choose your language, start a service and send one request.**

Start with CoAkka HTTP Runtime **2.3.1**. The protocol samples serve
`GET /hello` and return `hello`. Start with plain HTTP/1.1, or select HTTP/2
or HTTP/3 and check the negotiated protocol with curl. The Go, Node.js, Bun,
Python, JVM, C# and Swift samples can also serve all three on one TLS port
with MultiProtocol.

## Choose your language

C, C++ and Go use the [matching Core SDK 2.3.0](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.3.1).
The other language samples use the published connector packages.

| Your application | Run your first request with 2.3.1 |
| --- | --- |
| Node.js or Bun / TypeScript | [Install the package and run the JavaScript sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#nodejs-or-bun) |
| Python | [Create a virtual environment and run the Python sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#python) |
| Java or Kotlin | [Run with the JVM package and native classifier](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#java-and-kotlin) |
| Go | [Build with the Go module and matching native SDK](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#go) |
| C# | [Run with the NuGet package](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#c) |
| Swift | [Run the SwiftPM example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#swift) |
| C or C++ | [Build with the native SDK](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#c-and-c) |

[All protocol samples](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md) ·
[HTTP Runtime 2.3.1 release notes](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/release-2.3.1.md)

## After your first response

- [Explore HTTP features](guides/README.md) such as files, uploads and streaming.
- [Read the application model](explanation/introduction.md).
- [Observe and operate a service](operations/README.md).
- [Check package/platform scope](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/README.md).

## First-request examples for 2.0.1

The [archived registry samples](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/registry-basic/README.md)
pin 2.0.1 and print `HTTP 200 hello`. Use their original dependencies and the
[matching native SDK](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/native/releases/2.0.1)
to reproduce those examples.

## Examples for HTTP Runtime 1.0.0

The [archived feature examples](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/README.md#languages)
include their original installation instructions and checksums. Use the
matching archive when reproducing one of those examples.

[HTTP Runtime documentation](README.md) · [All products](../README.md).

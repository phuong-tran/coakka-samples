# Start With CoAkka HTTP Runtime

**Choose your language, start a service and send one request.**

Start with **2.5.1** for Go, C#, Java, Kotlin, Node.js, Bun, Python and Swift.
Use SDK **2.3.0** for the C and C++ examples.
The protocol samples serve
`GET /hello` and return `hello`. Start with plain HTTP/1.1, or select HTTP/2
or HTTP/3 and check the negotiated protocol with curl. The Go, Node.js, Bun,
Python, JVM, C# and Swift samples can also serve all three on one TLS port
with MultiProtocol.

## Choose your language

Start app-host samples with the exact published connector from the language’s
registry or package manager.
Go uses the [SDK 2.5.0 release assets](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1). C and C++ use
[Core SDK 2.3.0 downloads, checksums and build instructions](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/native/README.md).

| Your application | Install and run a first request | Protocol exercise |
| --- | --- | --- |
| Node.js or Bun / TypeScript | [JavaScript guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/javascript/README.md) | [Node.js or Bun](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#nodejs-or-bun) |
| Python | [Python guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/python/README.md) | [Python](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#python) |
| Java or Kotlin | [JVM guide and native classifier](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/jvm/README.md) | [Java and Kotlin](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#java-and-kotlin) |
| Go | [Go guide and SDK setup](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/go/README.md) | [Go](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#go) |
| C# | [NuGet guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/csharp/README.md) | [C#](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#c) |
| Swift | [SwiftPM guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/swift/README.md) | [Swift](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#swift) |
| C or C++ | [Native SDK guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/native/README.md) | [C and C++](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#c-and-c) |

Read the [shared exercise setup](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#prepare-the-samples)
before running a sample from the table.
[HTTP Runtime 2.5.1 release notes](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/release-2.5.1.md)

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

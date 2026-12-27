# Start With CoAkka HTTP Runtime

**Choose your language, start a service and send one request.**

Start with [HTTP/1.1](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/guides/http-versions/http1.md) on loopback.
Send `GET /hello` with curl and look for `200` and `hello`. Then try
[HTTP/2](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/guides/http-versions/http2.md)
or [HTTP/3](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/guides/http-versions/http3.md)
with local certificates and check which version curl negotiated.

Ready to build an API? [Customer CRUD](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/customer-crud/README.md)
uses the same JSON requests and response checks across all ten hosts. Test in memory,
then reopen a SQLite file to check that writes survive a restart.

## Choose your language

For Rust, start with the [HTTP/1.1 server example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/rust/registry-basic/README.md).
It pins [`coakka-http-runtime-rust` 2.5.2](releases/2026-12-27-crates-io-coakka-http-runtime-rust-2.5.2.md).
Use Rust 1.77.2 or newer. Cargo selects the native library for your target.
Run `cargo run --locked` in `coakka-http-runtime/rust/registry-basic`.
Within ten seconds of startup, run `curl http://127.0.0.1:8080/hello` in
another terminal. Expect `hello` in the client and `closed` on the server.

### Protocol exercises

The Go, C#, Java, Kotlin, Node.js, Bun, Python and Swift exercises use
connector **2.5.1** with SDK **2.5.0**. Go requires a [separate SDK download](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1).
These exercises also offer [MultiProtocol](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/guides/http-versions/multi.md)
for buffered requests and replies on one TLS port.

The C and C++ examples use [SDK **2.5.0**](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1)
and offer the same four modes. For more checks,
see the [installed C and C++ tests](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/coakka-http-runtime-test.md).

| Your application | Install and run a first request | Protocol exercise |
| --- | --- | --- |
| Node.js or Bun | [JavaScript guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/javascript/README.md) | [Shared JavaScript listener](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#nodejs-or-bun) |
| Python | [Python guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/python/README.md) | [Python](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#python) |
| Java or Kotlin | [JVM guide and native classifier](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/jvm/README.md) | [Java and Kotlin](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#java-and-kotlin) |
| Go | [Go guide and SDK setup](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/go/README.md) | [Go](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#go) |
| C# | [NuGet guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/csharp/README.md) | [C#](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#c) |
| Swift | [SwiftPM guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/swift/README.md) | [Swift](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#swift) |
| C or C++ | [SDK 2.5.0 downloads](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1) | [C and C++](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#c-and-c) |

Follow the [shared exercise setup](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#prepare-the-samples)
before running a sample. For the first HTTP/1.1 request, C# and Swift
exit automatically. Press Enter for C and C++ or Ctrl+C for the other hosts.
[HTTP Runtime 2.5.1 release notes](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/release-2.5.1.md)

## After your first response

- [Try Inspect 2.5.0](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/inspect/README.md) with a Node.js 2.5.1 service and export OpenAPI.
- [Run the optional Order Quote checkout API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products) to send a cart through Node.js to a Python pricing service.
- [Build the Raspberry Pi camera example from source](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/demos/rpi-camera/README.md#build-from-public-source) for a local video preview and WebSocket controls with HTTP SDK 2.5.0.
- [Explore HTTP features](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/reference/FEATURES.md) such as files, uploads and streaming.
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

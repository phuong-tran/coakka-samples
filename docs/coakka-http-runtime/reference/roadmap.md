# CoAkka HTTP Runtime roadmap

Choose the connector version listed for your language in the package catalog.
This page records what shipped and outlines ongoing work.

## Contents

- [Package distribution](#package-distribution)
- [Certificate lifecycle](#certificate-lifecycle)
- [Language connectors and planned ports](#language-connectors-and-planned-ports)
- [Current guides](#current-guides)
- [Inspect integration](#inspect-integration)

## Package distribution

Version 2.5.1 is available for Go, C#, Java and Kotlin, Python, Node.js
and Bun. Swift 2.5.1 is available through SwiftPM. Go uses the matching
native SDK 2.5.0 from its GitHub release. See the
[package catalog](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/README.md)
and [first-request guide](../getting-started.md).

## Certificate lifecycle

HTTP Runtime supports explicit TLS and mTLS credential reload
for secure standalone listeners. Operators submit a new credential set with the expected
effective generation. A rejected update preserves the current generation.
New handshakes use the accepted credentials, while existing sessions follow
the listener's retirement policy. Monitoring remains off by default.

For MultiProtocol or a package without explicit reload, rotate credentials
with a replacement service. See the [certificate operations guide](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/operations/tls-and-mtls.md#credential-operations).

<a id="more-language-connectors"></a>

## Language connectors and planned ports

**C#/.NET 2.5.1** and **Swift 2.5.1** support all three HTTP versions. The
[first-request guide](../getting-started.md) links to standalone and
shared-port server examples. The [outbound guide](../explanation/introduction.md#outbound-http)
links to the client API for each connector.

**Mojo, Android and Zig** are proposed HTTP Runtime ports. CoAkka Runtime
already has [Mojo](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/mojo),
[Android](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/android)
and [Zig](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/zig)
packages. HTTP Runtime has no public package or release date for these ports yet.
Each port needs its own API, platform coverage and qualification.

## Inspect integration

Core already supports route API metadata, including parameters, request bodies,
responses and schemas. Inspect already consumes that metadata and projects
OpenAPI 3.0.3; its standalone application has its own qualified packages.

The [Inspect 2.3.0 walkthrough](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/inspect/README.md)
uses a Node.js 2.3.2 service to show route requests and OpenAPI export.
See [metadata and OpenAPI](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/inspect/metadata-and-openapi.md)
for package integration and the distinction between route snapshots and schema
publication.

## Current guides

- [Install and explore the language samples](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/README.md).
- [Certificate rotation procedure](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/operations/tls-and-mtls.md#credential-operations).
- [Native baseline and language costs](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/explanation/introduction.md#native-baseline-and-language-costs).

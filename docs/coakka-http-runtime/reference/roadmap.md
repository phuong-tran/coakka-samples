# CoAkka HTTP Runtime roadmap

HTTP Runtime connectors at 2.3.1 are available through public package channels.
This page records what shipped and outlines ongoing work.

## Contents

- [Package distribution](#package-distribution)
- [Certificate lifecycle](#certificate-lifecycle)
- [More language connectors](#more-language-connectors)
- [Current guides](#current-guides)
- [Inspect integration](#inspect-integration)

## Package distribution

Version 2.3.1 ships Node.js and Bun packages on npm, Python wheels on PyPI,
JVM artifacts for Java and Kotlin on Maven Central, C# on NuGet, and tagged
Go and Swift packages. The native SDK 2.3.0 is available as checksum-pinned
archives. See the
[package catalog](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/README.md)
and [first-request guide](../getting-started.md).

## Certificate lifecycle

HTTP Runtime supports explicit TLS and mTLS credential reload
for secure listeners. Operators submit a new credential set with the expected
effective generation. A rejected update preserves the current generation.
New handshakes use the accepted credentials, while existing sessions follow
the listener's retirement policy. Monitoring remains off by default.

For packages without explicit reload, rotate with a replacement service. See the certificate
operations guide for both procedures.

## More language connectors

**C#/.NET** and **Swift** are available in 2.3.1. Both have standalone and
shared-port protocol examples in the
[first-request guide](../getting-started.md). Future HTTP Runtime connector
work follows its own support and verification requirements.

## Inspect integration

Core already supports route API metadata, including parameters, request bodies,
responses and schemas. Inspect already consumes that metadata and projects
OpenAPI 3.0.3; its standalone application has its own qualified packages.

The [Inspect 2.3.0 walkthrough](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/inspect/README.md)
uses a Node.js 2.3.1 service to show route requests and OpenAPI export.
See [metadata and OpenAPI](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/inspect/metadata-and-openapi.md)
for package integration and the distinction between route snapshots and schema
publication.

## Current guides

- [Install and explore the language samples](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/README.md).
- [Certificate rotation procedure](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/operations/tls-and-mtls.md#credential-operations).
- [Native baseline and language costs](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/explanation/introduction.md#native-baseline-and-language-costs).

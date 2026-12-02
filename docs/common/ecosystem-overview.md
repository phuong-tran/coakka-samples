# CoAkka Ecosystem Overview

**Shared native cores. Familiar APIs across languages.**

CoAkka is a **polyglot, cross-platform ecosystem** of **native-backed runtimes**.
Polyglot means multi-language: application components can use the programming
languages that fit their work. Multi-platform support follows each product's
published language, operating-system and CPU compatibility matrix.

Each product has its own native core. Its language connectors share that core's
implementation and expose familiar APIs; each application owns its runtime
instances. This gives the ecosystem a common design approach while products
keep their own contracts, packages and versions.

Its central product, **CoAkka Runtime**, is a **polyglot, cross-platform
distributed runtime for application-owned work**. For example, a Node.js
checkout can ask Python to calculate a price. Stable target names connect
that work across processes, languages, containers and hosts. The application
keeps business behavior; Runtime provides bounded admission, request/reply,
deadletters and delivery diagnostics.

## Products And Boundaries

| Product | Owns | Start here |
| --- | --- | --- |
| CoAkka Runtime | Distributed target-based delivery, replies, deadletters, File Lane and Stream Lane. | [Runtime integration](../coakka-runtime/guides/runtime-integration-guide.md), [published packages](current-packages.md) |
| CoAkka Logger | Bounded logging with explicit admission, delivery and pressure outcomes. | [Logger documentation](../coakka-logger/README.md) |
| Runtime Addons | Optional integration capabilities composed with Runtime, such as acquiring a file before File Lane delivery. | [Runtime addons](../coakka-runtime/guides/runtime-addons.md) |
| CoAkka HTTP Runtime | Independent HTTP server/client: routing, static files, streaming, SSE, WebSocket, TLS/mTLS, monitoring and graceful shutdown. | [HTTP samples](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-http-runtime), [package catalog](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime) |

HTTP Runtime is not a new name for CoAkka Runtime or a required layer around
it. An HTTP handler can call a Runtime target, but each product keeps its own
lifecycle, configuration, package identity and release cadence. Applications
may retain their existing HTTP framework and adopt only Runtime.

[Run a first HTTP request](../coakka-http-runtime/getting-started.md) or
[find the HTTP package for your language](current-packages.md#coakka-http-runtime).

## Distribution

Runtime and Logger have published package-manager lanes and exact native or
source archives, depending on the language. Use [Current Packages](current-packages.md)
for the actual coordinate; matching version numbers across products are not
required.

Choose the HTTP Runtime package for your language in the
[HTTP Runtime catalog](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime).
Python users can install [CoAkka HTTP Runtime from PyPI](https://pypi.org/project/coakka-http-runtime-python/).
Each product can be installed independently.

## Repository Boundaries

| Surface | Responsibility |
| --- | --- |
| `coakka-samples` | Runnable consumer examples, integration workflows and documentation. |
| `coakka-publish` | Versioned packages and archives, checksums, manifests, compatibility and release evidence. |
| Language package repositories | Product-specific Go/Swift package coordinates and consumption guides. |
| Product implementation repositories | Build and qualify the product; not prerequisites for running published samples. |

Use the [samples repository](https://github.com/phuong-tran/coakka-samples)
to run an integration and the [publish repository](https://github.com/phuong-tran/coakka-publish)
when exact artifact identity matters. Neither is an aggregate ecosystem
release; see [Repository Boundaries](repository-boundaries.md).

## Language And Platform Scope

The ecosystem includes native C/C++, JVM and framework adapters, Node.js/Bun,
Python, Go, C#, Rust, Swift and additional source or desktop/device lanes.
That inventory does not mean every product supports every host. Check the
selected product's exact version, OS, CPU, package contents and matching-host
execution evidence. A packaged binary alone does not prove connector execution.

Kubernetes is a first-class deployment lane, not a prerequisite. Runtime also
operates on standalone services, containers, VMs, bare-metal hosts and supported
edge devices. See [Runtime package and platform evidence](../coakka-runtime/reference/runtime-package-platform-evidence.md)
for product-specific limits; Android support is never inferred from Linux.

## Shared Design Principles

- Explicit lifecycle ownership and bounded resources.
- Idiomatic connectors that expose the owning product's effective configuration,
  capabilities and failures rather than guessing them.
- Core owns each product's shared datapath, runtime policy and authoritative facts.
  Connectors keep the thinnest practical responsibility boundary and an idiomatic
  app-host API. Language-specific native adapters may reduce measured copies,
  allocations, FFI, GIL/GC and completion costs while preserving ownership,
  correlation and Core communication semantics. They do not duplicate transport,
  routing, matching or timeout engines.
- Business routing policy, authorization and retry decisions remain application-owned.
- Product-specific contracts stay distinct: Runtime targets/envelopes are not
  HTTP routes/requests, and Runtime File/Stream Lane grants are not HTTP streams.
- Availability and performance claims follow exact artifact and workload evidence.

Start with [New to CoAkka](new-to-coakka.md), then the
[Runtime learning path](../coakka-runtime/guides/integration-path.md). For an HTTP-only task, go
directly to the HTTP sample guide above. Operational help is in
[Troubleshooting](../coakka-runtime/operations/troubleshooting.md) and [Contact and Support](contact-and-support.md).

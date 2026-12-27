# Introducing CoAkka HTTP Runtime

**Polyglot applications should not require polyglot HTTP infrastructure.**

One shared native HTTP runtime, with idiomatic application APIs across languages.

CoAkka HTTP Runtime is the HTTP server and client product in the CoAkka
ecosystem. It gives C, C++, Go, Java, Kotlin, Python, Node.js, Bun, C#,
Swift and Rust applications language-native APIs backed by the same HTTP transport,
routing, bounded admission and lifecycle.

It is independent of **CoAkka Runtime**, the distributed target/message runtime.
HTTP Runtime handles HTTP requests; Runtime routes application-owned work to
targets. An application can use either alone or compose them at its handler.

## Contents

- [Outbound HTTP](#outbound-http)
- [Why It Exists](#why-it-exists)
- [What A Shared Runtime Gives You](#what-a-shared-runtime-gives-you)
- [How Application Code Fits](#how-application-code-fits)
- [Native Baseline And Language Costs](#native-baseline-and-language-costs)
- [Monitoring Across Languages](#monitoring-across-languages)
- [Supported Capabilities](#supported-capabilities)
- [What It Does Not Promise](#what-it-does-not-promise)
- [When To Use It](#when-to-use-it)
- [Try It And Read Further](#try-it-and-read-further)

<a id="outbound-http-and-the-planned-http-client"></a>

## Outbound HTTP

HTTP Runtime includes an HTTP/1.1 client. Configure a logical upstream target
with an endpoint and a security mode (plaintext, TLS or mTLS). Core bounds
outbound work, enforces the deadline and produces a terminal result. Applications
submit calls through their connector, consume the result and can request
cancellation. The outbound protocol is independent of the inbound listener,
which can serve HTTP/1.1, HTTP/2 or HTTP/3.

- [C#/.NET API](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/csharp/README.md#build-on-the-example) uses `OutboundOptions`, `SubmitOutbound`, `TakeOutbound` and `CancelOutbound`.
- [Swift API and runnable upstream example](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/swift/README.md#call-an-upstream-http-service) shows target configuration, result ownership and cancellation.
- [Other language guides](../getting-started.md#choose-your-language) cover their respective APIs and supported platforms.

The roadmap's separate CoAkka HTTP Client product is a distinct project. The
APIs above are available in HTTP Runtime today.

## Why It Exists

In a polyglot system, HTTP behavior can become fragmented by language. A Go
service, a Python service and a JavaScript service may each have different
conventions for admission, timeouts, cancellation, streaming, observability and
graceful shutdown. Teams then implement, tune and diagnose similar transport
mechanics several times.

CoAkka HTTP Runtime puts those shared mechanics in one native implementation.
Language connectors expose that implementation through familiar functions,
values and lifecycle APIs. The goal is consistent HTTP behavior across
languages without forcing every application to adopt the same programming style.

This is more than giving unrelated HTTP servers similar method names. The
server's transport and protocol work belongs to the shared runtime; the
connector does not build a second HTTP server around a language's native server.

## What A Shared Runtime Gives You

| Benefit | What it means for an application team |
| --- | --- |
| Less cross-language fragmentation | Limits, effective configuration, failure outcomes, monitoring and shutdown follow a shared contract instead of unrelated per-language policies. |
| Shared fixes and optimizations | A correction or optimization in the common HTTP implementation can benefit every connector that ships that updated runtime. Teams do not need to port the same transport fix to every language. |
| Familiar application code | Go handlers remain Go functions; JVM APIs are Kotlin-idiomatic and Java-friendly; Python and JavaScript keep their own values and async/resource-lifetime rules. |
| One source of operational truth | Runtime information reports accepted settings and observed capabilities. Connectors expose those facts instead of guessing defaults, CPU use or backend activation. |
| Explicit resource and failure behavior | Bounded connections, requests, buffers and retained state make overload visible. Cancellation, deadlines and graceful close are part of the service contract. |
| Reusable operational knowledge | Teams can carry the same understanding of pressure, route changes and lifecycle across services, even when their application languages differ. |

“One runtime” means a shared implementation used by each application's runtime
instance, not one central server process through which all applications must
send traffic. Each service still owns its own listener, configuration and
lifecycle. It also does not mean already-installed packages update themselves:
consumers must adopt a verified package containing the updated native runtime.

## How Application Code Fits

```text
HTTP client <-> shared native HTTP runtime <-> language connector <-> handler
```

| Layer | Responsibility |
| --- | --- |
| HTTP runtime | Transport and protocol state, parsing, route matching, bounded resources, effective configuration, deadlines, terminal outcomes and shutdown. |
| Language connector | Idiomatic API, projection of request/response values, language scheduling and safe lifetimes at the native boundary. |
| Application handler | Business behavior, authentication/authorization policy, data access, serialization choices and application retries. |

Handlers use the **host-inlined** application surface: ordinary application
handlers run in their language host and return through the connector to the
runtime. Users do not need to build a separate queue/pipe consumer or select
an internal execution mode. Business code is not moved into native code.

The native runtime may use multiple CPUs for its own work. That does not make
a single JavaScript event loop parallel, remove Python interpreter constraints,
or eliminate connector conversion costs. Language scheduling and application
work still matter.

## Native Baseline And Language Costs

We treat native C/C++ measurements as a **baseline**, not a throughput promise
for every language. They measure the shared HTTP path with a native handler
under the recorded configuration; they are not a universal hardware ceiling.
An application host adds its own cost, sometimes called a language “tax”.

| Host | Costs to account for when measuring the application |
| --- | --- |
| C/C++ | Handler work, ownership and allocation; the baseline still includes HTTP parsing, scheduling, bounds and lifecycle. |
| Go | Native-boundary crossings, request/response projection, goroutine scheduling and garbage collection. |
| JVM: Java and Kotlin | Native-boundary crossings, managed objects and byte/string conversion, dispatcher scheduling, JIT warm-up and garbage collection. Both languages use the same connector. |
| Python | Native-boundary crossings, Python objects/reference management, interpreter execution and scheduling; GIL constraints apply to the tested conventional CPython configuration. |
| Node.js | Native-boundary crossings, JavaScript value conversion, event-loop scheduling, allocation and garbage collection. |
| Bun | Native-boundary crossings, JavaScript value conversion, event-loop scheduling, allocation and garbage collection; its costs must be measured separately from Node.js. |
| C#/.NET | Native interop, managed allocation and buffer projection, task scheduling, JIT warm-up and garbage collection. |
| Swift | C interop, buffer and value projection, reference counting and task scheduling where used. |

These are cost categories, not measured percentages. They overlap and depend on
payload, handler work, concurrency, versions, CPU budget and enabled features.
Do not subtract two requests-per-second figures and call the difference a
constant per-request tax, or transfer a ratio between unmatched benchmarks.

The benefit is a more predictable **measured capacity envelope for each host**:
keep the HTTP implementation and operational contract common, then characterize
the host-specific part with the same workload and recorded effective settings.
Use throughput at acceptable p95/p99 latency, CPU, RSS and overload behavior to
choose replica counts and leave headroom. Revalidate with real business work
and dependencies; a microbenchmark alone cannot predict production capacity
or guarantee linear scaling. Shared mechanics reduce the number of independent
HTTP stacks a team has to understand when making those decisions.

## Monitoring Across Languages

Monitoring is built in, optional and disabled by default. Core owns effective
policy, resource reservations, generations, aggregates and bounded recent
events; connectors expose those observations in their language. Applications
do not need to invent a different HTTP-monitoring model for every host.

Health and fresh-progress liveness are distinct from traffic statistics.
Event notifications are coalesced wakeups, not a reliable event log: readers
pull bounded pages and account for missed history. Exporter I/O, credentials,
queues and retries remain application-owned, outside the HTTP event loop.
Monitoring is not request-body capture or a built-in Prometheus endpoint.

Start with the [monitoring recipe and language examples](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/operations/monitoring.md),
then read the [monitor contract](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/operations/observability-and-monitoring.md).

## Supported Capabilities

| Area | Capabilities |
| --- | --- |
| HTTP server and routing | HTTP/1.1 and available HTTP/2/HTTP/3 support; method/path routes, captures, query values and ordered headers. |
| Request and response bodies | Buffered and streamed bodies, response trailers, bounded upload/download handling and compression. |
| Realtime connections | Server-Sent Events and WebSocket sessions. |
| Frontend and file delivery | Static mounts, index files, SPA fallback, confined application-file responses, validators and byte ranges. |
| Outbound HTTP | Service-owned HTTP client requests with bounded capacity, deadlines, cancellation and TLS/mTLS. |
| Transport security | TLS and mutual TLS, trust and identity configuration, with the selected package's capability checks. |
| Live route changes | Handler replacement, complete route publication and coherent route snapshots with stale-update refusal. |
| Operations | Health, liveness, runtime information, bounded monitoring/events and explicit overload or failure outcomes. |
| Lifecycle and tuning | Graceful shutdown, timeout policies, CPU intent and batch settings; the runtime reports effective values. |
| Optional inspection | A separate local development inspection application; it is not required to serve HTTP. |

Use the [capability matrix](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/reference/capabilities.md)
for exact contracts and the [feature/sample index](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/reference/FEATURES.md)
for runnable examples, tested profiles and remaining coverage gaps. A feature
name here is not a claim that every host/package implements every optional
protocol or that every failure combination has been tested.

## What It Does Not Promise

- Identical throughput across languages, or superiority to every HTTP server.
  Common implementation improvements still pass through each host's scheduling,
  allocation, conversion and business-code costs.
- A native-code implementation of application handlers. Handlers remain in the
  host language; an HTTP-runtime CPU budget is not a process-wide CPU quota.
- A mandatory replacement for an existing framework, or automatic porting of
  its middleware/plugins. Framework conventions and business policy remain above
  the HTTP runtime.
- A single global version or compatibility matrix for every CoAkka product.
  Runtime, HTTP Runtime, Logger and addons are independently versioned.

## When To Use It

Use it when consistent HTTP mechanics and operations across several languages
are valuable, or when an application wants the bounded HTTP server/client
contract without adopting a complete application framework.

Keep an existing server when its API and middleware already fit the application
and a shared cross-language HTTP runtime would not solve a concrete problem.
For distributed application-owned target/request/reply work rather than HTTP,
start with [CoAkka Runtime](../../common/new-to-coakka.md).

## Try It And Read Further

Go, C#, Java and Kotlin, Node.js, Bun, Python and Swift use connector 2.5.1.
[Rust 2.5.2](https://crates.io/crates/coakka-http-runtime-rust/2.5.2) uses Cargo to select the matching native library.
For Go, C and C++, install SDK 2.5.0 from the matching GitHub release.
[Package catalog](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/README.md) · [Native SDK](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1)

1. Choose a language and [run your first HTTP request](../getting-started.md).
2. Try a [protocol exercise](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-http-runtime/protocol-listeners) with the version listed for your language.
3. Explore the feature index above, then [operations](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/operations/operations.md).
4. Read [Pi 5 benchmark results](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/benchmark/README.md)
   for native SDK 2.5.0, Rust 2.5.2 and the other connectors at 2.5.1.
   The report identifies the payload, CPU configuration, machine and measurement conditions.

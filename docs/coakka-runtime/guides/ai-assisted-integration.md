# AI-Assisted Integration

**Current Runtime packages.** For a new project, check the
[package catalog](../../common/current-packages.md#coakka-runtime) and
the sample manifest together. For Core 3.4, the registry packages use
3.4.1 (including Go and Python), with two exceptions. The [Rust](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/rust/registry-basic/README.md)
and [Tauri](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/tauri/registry-basic/README.md)
examples use the 3.4.2 crates. For an existing application, start with
its installed version. Use [compatibility notes](#historical-compatibility)
only when maintaining an older package.

This guide is for backend developers and coding agents that need to install or
integrate CoAkka from the public repositories. It defines how to select source
material before generating code. It does not replace the connector README or
the runnable sample for a language.

This guide covers **CoAkka Runtime** for named handlers, messages, File
Lane and Stream Lane. For a listener, an outbound HTTP call, SSE or
WebSocket, follow [AI-assisted HTTP integration](../../coakka-http-runtime/guides/ai-assisted-integration.md).
For a Go failure check, run [stock-check](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-check/README.md)
in `coakka-runtime/scenarios/stock-check/go` with
`go run -mod=readonly . miss`. Inspect `*DeadletterError` using `errors.As`.
Expect `ROUTE_MISS` and `PASS miss`. A successful worker reply containing
`unknown` does not count as a delivery failure. Keep the host open while
HTTP handlers can still issue requests. Return cleanup errors to the caller.

In a JVM application, keep one Runtime owner per process. A framework
adapter may already own startup. The Java and Kotlin first runs use
JDK 17 and the Gradle wrapper. The Stock API projects use Maven.
Both resolve `io.github.phuong-tran.coakka:runtime:3.4.1`.

If an HTTP handler calls a named worker, use the [Stock API and Checkout walkthroughs](../../common/ai-assistants.md#combine-products-when-the-application-needs-both)
to trace HTTP completion, the worker reply and the log outcome separately.

## Go calls a Python worker

The [Python inference sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/python-inference/README.md)
uses a Go caller and a Python worker on separate TCP loopback peers.
Go calls `ai.classify`. Python owns the classifier and returns a reply.
The sample uses a deterministic rule so the delivery path can be tested
before loading a model. Try both the stopped worker and the slow worker.

A business refusal can arrive in a valid reply. A Deadletter reports a
delivery outcome such as `ROUTE_MISS`. A deadline after dispatch can
leave the business outcome unknown. The application decides whether
retrying is safe. It owns payload semantics and supplies the topology
itself or through a control plane. Core applies the published routes
without discovering peers. Connectors pass the payload as bytes.

## Contents

- [Go calls a Python worker](#go-calls-a-python-worker)
- [Start With An Exact Surface](#start-with-an-exact-surface)
- [Read By Task](#read-by-task)
- [Evidence Levels](#evidence-levels)
- [Current Feature Gates](#current-feature-gates)
- [Language And Host Boundaries](#language-and-host-boundaries)
- [Historical compatibility](#historical-compatibility)
- [Generated Answer Checklist](#generated-answer-checklist)
- [Prompt Template](#prompt-template)

## Start With An Exact Surface

Answer these questions before writing code:

1. Which host language and application boundary owns the runtime lifecycle?
2. Which operating system and CPU architecture will run the process?
3. Which exact package version or release archive will the application use?
4. Is the requested capability present in that exact package?
5. Is there matching-host execution evidence, or only packaged-file evidence?

Use [Current Packages](../../common/current-packages.md) for public coordinates and
[Runtime Package And Platform Evidence](../reference/runtime-package-platform-evidence.md)
for package contents and execution claims. Package versions are independent
across languages; matching version numbers are not required.

## Read By Task

| Question | Read first | Required implementation evidence |
| --- | --- | --- |
| What does CoAkka do? | [New To CoAkka](../../common/new-to-coakka.md) and [How It Works](../explanation/how-it-works.md) | No code generation yet. |
| How do I install and start it? | The selected language README, [Current Packages](../../common/current-packages.md), and its [published first-run example](../getting-started.md) | Use the exact package coordinate and lifecycle shown by the runnable sample. |
| How do services connect? | [Connection Strategies](../reference/connection-strategies.md) and [Runtime Integration Guide](runtime-integration-guide.md) | Preserve runtime defaults unless the exact connector exposes and the deployment requires another mode. |
| How do I configure TLS or mTLS? | [TLS And mTLS](../reference/tls-and-mtls.md) | Keep credential loading and reload on application control flow; verify capability and structured apply results. |
| How do I transfer a large immutable file? | [Runtime File Transfer](runtime-file-transfer.md) | Use a package containing File Lane, preserve both peers' terminal checks, and keep authorization in the application control plane. |
| How do I carry live bounded frames? | [Runtime Streaming](runtime-streaming.md) | Use only an exact Stream Lane source or package generation; preserve callbacks, pressure observation, terminal state, and close ordering. |
| How do I target one or all service replicas? | [Runtime Lane Owner Grants](../reference/runtime-lane-owner-grants.md) | Use typed connector owner grants, enumerate exact owners for `ALL`, and keep one independent transfer/session outcome per owner. |
| How do I expose a stream through WebSocket? | [WebSocket Integration With CoAkka](runtime-websocket-integration.md) | Prefer CoAkka HTTP Runtime for a new CoAkka-native edge, or keep an existing reviewed framework. The app-host still owns schema and stream policy; copy borrowed frames into bounded app-owned queues and do not claim Stream Lane fan-out or browser protocol support. |
| What works on my OS and CPU? | [Runtime Package And Platform Evidence](../reference/runtime-package-platform-evidence.md) | Distinguish a packaged native file from matching-host connector execution. |

## Evidence Levels

Use the strongest available level and state it in generated instructions:

1. **Runnable language sample:** exact package, imports, names, lifecycle, and
   command are present in `coakka-samples`. Code may be adapted while
   preserving the demonstrated contract.
2. **Published connector contract:** the exact package README and public API
   declarations provide the requested feature, but `coakka-samples` has no
   runnable language recipe for it. Inspect that package before using exact
   identifiers. Do not translate identifiers from another language by analogy.
3. **Language-neutral workflow:** a guide explains ownership and lifecycle but
   does not prove the selected language API. Generate architecture or
   pseudocode only, and identify the missing connector evidence.
4. **Source candidate:** the feature is not in the current public package
   train. Do not attach candidate APIs to a published package coordinate.

A generated answer must not silently promote evidence from one level to a
stronger level.

## Current Feature Gates

### Runtime Messages

The published runtime samples collectively demonstrate start, route, handler,
request/reply, deadletter or failure observation, and close. Start with the
[published first-run index](../getting-started.md) and use the selected sample as the
identifier source; use a deadletter sample only where that lane lists one.

### Connection Strategy And TLS/mTLS

Full runtime connectors expose startup connection and security configuration.
The canonical guides contain Kotlin/JVM and native examples because those
examples show the shared lifecycle without pretending every language uses the
same names. For another language, inspect the exact connector package API and
its transport configuration document before generating compilable code.

Do not invent a post-start mode switch. Connection strategy is selected during
startup. TLS/mTLS credential reload must retain the same security mode, use a
newer credential generation, and check the structured apply result.

### File Lane

Use the [File Lane guide](runtime-file-transfer.md) and the API of the
selected package. The C and Kotlin examples illustrate the contract.
Use the selected language's own types and method names.

Generated File Lane code must include:

- one long-lived lane owned by each app host;
- an application-authorized, short-lived transfer grant;
- receiver preparation before sender submission;
- bounded waits outside latency-sensitive request handlers;
- independent `COMPLETED + OK` checks on sender and receiver;
- `forget` only after the terminal result has been recorded;
- lane close only after concurrent calls have returned.

Select the API profile deliberately. Generate Simple for a single stable
receiver or application-pinned endpoint. For owner-aware transfers, check
that the selected connector exposes typed grants and the loaded Core reports
`COAKKA_V2_RUNTIME_FEATURE_LANE_OWNER_GRANTS`. Check both before using them.

For replica File Lane code, an agent must preserve all of these rules:

- `ONE`: use the exact owner endpoint returned by the one accepted prepare;
- `ALL`: enumerate exact owner incarnations, then call each owner's control
  endpoint once; never call a load-balancing Service N times and assume each
  replica was selected;
- require each returned owner identity to match the requested owner and never
  replace the grant host/port with a Service address;
- create one fresh transfer ID/token and one prepared record per owner;
- reconstruct the connector grant from the authenticated control-plane DTO,
  then derive the send spec through the grant helper;
- reuse one size/SHA-256 only when the source file stays immutable;
- observe sender and receiver terminal results independently for every owner;
- report partial success and retry only the failed owner under application
  policy.

### Stream Lane

For a new integration, select the exact Runtime package from
[Current Packages](../../common/current-packages.md#coakka-runtime). Verify
the available API and grant support against that package and the
[Stream Lane guide](runtime-streaming.md).

For `ALL`, generate one fresh publisher grant and one bounded source cursor,
journal, or tee branch per exact owner. Never reuse a
Stream grant after its first valid `OPEN` or hide per-owner pressure and
terminal outcomes.

## Language And Host Boundaries

| Host lane | First runnable path | Boundary to preserve |
| --- | --- | --- |
| Java | [Maven Central first run](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/jvm/registry-basic/README.md#java) and [Stock API](../../common/ai-assistants.md#java-stock-api) | Run `bash run.sh coakka-runtime java`. In Stock, check the future's cause and await `getJava().shutdown()`. |
| Kotlin | [Maven Central first run](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/jvm/registry-basic/README.md#kotlin) and [Stock API](../../common/ai-assistants.md#kotlin-stock-api) | Run `bash run.sh coakka-runtime kotlin`. In Stock, use the orchestrator's suspending `kotlin.shutdown()` after HTTP stops. |
| Python | [Runtime first run](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/python/registry-basic/README.md) and [Stock API](../../common/ai-assistants.md#one-process-with-python) | Import `coakka_v2_connector` from the PyPI installation. Close subscriptions before the host. Keep the host available until HTTP drains. |
| Node.js | `coakka-runtime/node/registry-basic` | The Node process owns runtime lifecycle; do not move blocking control work onto request callbacks. |
| Bun | [Bun first run](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/bun/registry-basic/README.md) and [Stock API](../../common/ai-assistants.md#bun-stock-api) | Use the Bun package and its exported surface; do not substitute Node-only loader assumptions. |
| Go | [Public first run](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/go/registry-basic/README.md) and [Stock API](../../common/ai-assistants.md#go-stock-api) | Use `bash run.sh coakka-runtime go` for `/v3@v3.4.1`. Register `inventory.lookup` with `RegisterPayloadHandler`. Check `AskPayload`, `ClientStats` and `Stats` before closing the host. |
| C# | [NuGet first run](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/csharp/registry-basic/README.md) and [Stock API](../../common/ai-assistants.md#csharp-stock-api) | Run `bash run.sh coakka-runtime csharp`. In the Stock API, `AskPayload` sends bytes to the named handler. Check `Stats()` and `ClientStats()` for a route miss and its matched deadletter. Dispose the host after HTTP drains. |
| Rust | [`coakka-runtime/rust/registry-basic`](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/rust/registry-basic/README.md) and [Stock API](../../common/ai-assistants.md#rust-stock-api) | Use `coakka-runtime-rust` 3.4.2, the `coakka_runtime` import and the bundled Core 3.4 library. Handle the reply or error before dropping the host. |
| Swift | [Swift first run](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/swift/registry-basic/README.md) and [Stock API](../../common/ai-assistants.md#swift-stock-api) | Use the exact SwiftPM tag and check the platform evidence separately. |
| Zig | `coakka-runtime/zig/basic` | Follow the source package smoke and explicit lifecycle. |
| Mojo | `coakka-runtime/mojo/basic` | Follow the source package smoke; do not invent a higher-level wrapper surface. |
| Native C/C++ | [C and C++ sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/native/basic/README.md) and [Core 3.4 installed regression tests](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md#core-34-installed-regression-tests) | In the [Stock API](../../common/ai-assistants.md#native-stock-api), inspect each completed ticket before releasing it. Stop HTTP before closing Runtime. |
| Android | [Android preview](../../common/host-integrations.md#android-preview) | Use the preview AAR with its own Core pin. Keep blocking operations off the UI thread. |
| Electron | `coakka-runtime/electron/registry-basic` | Renderer sends intent; Electron main owns the runtime and native resources. |
| Tauri | [Tauri 3.4.2 command example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/tauri/registry-basic/README.md) | Use the paired `3.4.2` crates. The Rust host authorizes and dispatches WebView requests. |

For [desktop, mobile and framework projects](../../common/host-integrations.md),
check which component owns the event loop and which process may call Runtime.
The [Stock API comparison](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md#compare-all-eleven-hosts)
checks the same HTTP results and correlated records across eleven hosts.

For a Rust HTTP service, start with the separate
[HTTP/1.1 server](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/rust/registry-basic/README.md)
and [HTTP package list](../../common/current-packages.md#coakka-http-runtime).

## Historical compatibility

These version numbers describe earlier **CoAkka Runtime** releases.
Use them only to reproduce an existing installation. HTTP Runtime has
a separate release history.

- File Lane appeared in Runtime 2.1.0 and Stream Lane in the 2.2 source
  line. Native `2.5.0+4b65d0b2` retained the Simple API.
- For Runtime 2.5.x, typed owner-aware methods required the corrective
  2.5.2 connector or later, the documented connector API and the loaded
  Core's owner-grant feature. A 2.5.0 native payload alone did not
  establish support for typed methods.
- The older `coakka-runtime/rust/basic` and
  `coakka-runtime/tauri/intent-command` runners use 3.3.2 archives.
  Keep them with their matching archives. Use the registry examples
  linked above for a new project.

## Generated Answer Checklist

Before presenting code, verify that the answer:

- names the exact package coordinate and runtime generation;
- names the OS and CPU evidence being relied on;
- imports only identifiers present in the selected connector surface;
- includes start, route or lane preparation, operation, terminal/failure
  observation, and close;
- preserves bounded queue, timeout, and wait behavior;
- keeps business authorization and source/sink adaptation in the app host;
- does not infer File Lane or Stream Lane from ordinary message payloads;
- never implements replica `ALL` by repeatedly calling a load-balancing
  Service;
- carries one owner-pinned grant, token, record, and outcome per lane owner;
- states when only workflow guidance, rather than compilable language evidence,
  is available.

## Prompt Template

Use a request shaped like this when asking a coding agent for integration code:

```text
Integrate CoAkka Runtime into a <language/framework> service on <OS/CPU>.
Use the exact public package listed in docs/common/current-packages.md.
Read docs/coakka-runtime/guides/ai-assisted-integration.md, the selected language README,
and the feature guide before generating code. Preserve the demonstrated full
lifecycle and report any missing language-specific evidence instead of
inventing API names. The requested capability is
<messages/connection/TLS/mTLS/file/stream/replica-file/replica-stream>.
```

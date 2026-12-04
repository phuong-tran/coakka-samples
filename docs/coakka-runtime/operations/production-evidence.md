# Production Evidence

For current installation, use the [package ledger](../../common/current-packages.md),
[Runtime changelog](../CHANGELOG.md) and [language-first examples](../getting-started.md).
The campaign rows below retain their named versions and scope; an older row
does not describe the latest package or prove a newer sample ran.

This page is the **CoAkka Runtime and Logger** evidence ledger for the public
sample repository. HTTP server/client evidence is recorded separately in the
[HTTP Runtime sample scope](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/README.md#verify-a-change)
and [HTTP benchmark results](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/benchmark/README.md).

The
samples show that the published artifact surface is runnable and that the
runtime vocabulary stays consistent across languages. Capacity, SLO, and
operator-acceptance claims are attached to the target environment where the
runtime path will operate.

## Current Evidence

| Area | Public evidence today | How to run |
| --- | --- | --- |
| Container runtime path | Historical Node.js 1.x to Python 1.x container sample with browser-visible state. | [Versioned container walkthrough](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/containers/node-python/README.md) |
| Local request/reply | First-run connector examples send one request and receive one reply through the installed 3.3.1 package. | [Choose a released language example](../getting-started.md#choose-your-language) |
| Route miss and deadletter | The C and C++ sample applies a route snapshot, then verifies a route miss and a deadletter for a missing target. | [Core 3.3 native sample](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/native/README.md) |
| Route reload | The C11 harness replaces full route snapshots during concurrent traffic, observes accepted generations and rejects stale or invalid snapshots. | [Run the concurrency executable in hot-reload mode](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md#configure-and-build) |
| Queue pressure | Native C pressure sample verifies bounded queue rejection and deadletter counters. | `bash run.sh coakka-runtime native pressure` |
| Native public-ABI evidence | Core 3.3 prebuilt runners report the Core identity and verify request/reply and rejection accounting through the public C ABI. | [Download a runner and run smoke](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md#download-and-run-core-33) |
| Native connection-strategy contract | Public C source checks all four modes against effective capabilities, structured atomic apply/rejection, invalid-apply rollback, complete startup lifecycle, and post-start immutability. Its JSON explicitly excludes active TLS/mTLS certificate exercise. | [CoAkka Runtime Test](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/coakka-runtime-test). |
| Native concurrency contract | Public C11 source checks one reply or explicit queue-pressure deadletter per admitted request and exercises submit-versus-stop and independent lifecycle. | [Run the concurrency executable in race mode](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md#configure-and-build) |
| Native file-transfer contract | The prebuilt Core 3.3 File Lane executable checks a multi-quantum transfer, SHA-256, completion, progress and counters through the public ABI. Source-candidate owner-aware controls have their own scope. | [Choose a prebuilt or source build](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md#download-and-run-core-33) |
| Artifact-source addons | Eleven native addons at `1.1.0+d1032f6d` and SFTP replacement `1.2.0+88b9a047` expose exact reviewed 11-symbol C ABIs. The released implementations carry bounded lifecycle, cancellation, timeout, integrity/no-clobber, fault, resource-recovery, and platform evidence. Public samples independently consume the archives and require publisher/sender plus receiver `COMPLETED + OK`. Deterministic fixtures are not live provider certification. | `bash run.sh coakka-runtime addons all published` |
| Native streaming contract | The prebuilt Core 3.3 Stream Lane executable transfers 97 ordered variable-size frames and verifies metadata, drops, pressure, waits, counters, terminal state, forget and stop. Source-candidate owner-aware controls have their own scope. | [Choose a prebuilt or source build](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md#download-and-run-core-33) |
| Sanitizers | Consumer-only ASan/UBSan and TSan controls are available from the public harness. A Core sanitizer claim requires the exact recorded runtime source generation and harness to be instrumented in one build; ordinary production binaries are never described as implicitly instrumented. Hosted CI does not run these expensive profiles. | See [the Runtime test guide](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/coakka-runtime-test); run sanitizer profiles explicitly on a controlled local or evaluator host. |
| Logger pressure | JVM, Java, Python, Node.js, Go, C#, Rust, and native logger pressure samples verify bounded logging rejection and dropped counters. | `bash run.sh coakka-logger <language> pressure` |
| Artifact pins | Public samples resolve pinned public artifacts and validate SHA256 rows. | `bash scripts/check-artifact-pins.sh` |
| Runtime tools | Client and Inspect 3.3.1 bundle Core 3.3. Installed checks cover macOS ARM64, Pi 5, WSL2 x86-64 and native Windows x86-64. Windows ARM64 ran focused correctness in UTM. | [Runtime tools 3.3.1](../releases/2026-12-03-runtime-tools-3.3.1.md) · [Historical 3.2.1 record](../releases/2026-11-05-runtime-tools-3.2.1.md) |
| Current package execution | The package ledger tracks the current connector revision on each registry. JVM Runtime, Spring Boot and Quarkus 3.3.2 use Core 3.3. Each release record names the exact package, Core build, host and workload. | [Current Packages](../../common/current-packages.md) · [Maven 3.3.2 release record](../releases/2026-12-04-jvm-spring-quarkus-runtime-3.3.2-maven-central.md) |
| Android preview | Android 3.3.1 AAR passed installed app checks in x86-64 emulators at API 24 and API 37. The other three packaged ABIs passed native inspection. | [Android 3.3.1 evidence](../releases/2026-12-03-android-runtime-3.3.1-preview.md) · [Historical 3.2.1 record](../releases/2026-11-05-android-runtime-3.2.1-preview.md) |
| Historical package execution | The earlier Runtime 2.5.3 registry packages, Go v1.8.3 and SwiftPM v2.5.3 used Core 2.5.1. Their results apply to those exact packages. | [Runtime 2.5.3 release evidence](../releases/2026-08-21-runtime-registries-2.5.3.md) |
| CI smoke | GitHub Actions checks entrypoints, artifact pins, quickstart, selected logger samples, and selected runtime samples. | `.github/workflows/sample-smoke.yml` |
| Manual smoke-load | Workflow-dispatched benchmark smoke emits validated JSON for selected profiles. | `.github/workflows/bench-smoke.yml` |

## Visual Evidence

This historical Node.js 1.x to Python 1.x container sample was verified with
its published multi-architecture images:

```sh
bash run.sh coakka-runtime containers node-python up -d
bash run.sh coakka-runtime containers node-python smoke
```

Screenshots:

![Node.js web UI showing accepted runtime create command and counters](../assets/container-node-python-create-web.png)

![Python store UI showing customer state changed by runtime messages](../assets/container-node-python-create-store.png)

The web screenshot shows an accepted create command and runtime counters. The
store screenshot shows the same customer state changed by runtime messages from
the web process.

## Deployment Evidence To Collect Per Environment

Collect these areas per deployment profile:

- sustained cross-process load under realistic Linux memory and CPU limits
- peer restart and reconnect behavior across long-running workloads
- route reload under concurrent cross-process traffic
- latency envelopes across operating systems, CPU classes, and container
  runtimes
- durable memory profile under multi-hour or multi-day service operation
- operator dashboards, alerts, and incident runbooks
- package-manager lanes for Mojo and Zig

## Evidence Checklist For A Deployment

When a service standardizes on this runtime path, collect evidence in the
target environment:

| Check | Required observation |
| --- | --- |
| Linux/container baseline | Same sample or service path runs under the target container runtime and resource limits. |
| Load and queue pressure | Queue depth, rejection, deadletter, timeout, and matched-reply counters stay explainable under burst traffic. |
| Restart | A participant restart fails closed, recovers cleanly, and does not duplicate business ownership. |
| Reconnect | Peer or transport interruption produces visible runtime outcomes and then resumes on a healthy route. |
| Route reload | Newer route generations apply; stale generations are rejected; invalid snapshots do not replace the active table. |
| Memory | Resident memory and queue sizes stay within the service budget under steady load. |
| Retry policy | User retries remain application policy and do not amplify runtime pressure blindly. |
| Artifact loading | Native libraries load from the same package layout used in deployment. |
| Observability | Logs/metrics include target, source, generation, node identity, route miss, timeout, deadletter, and queue pressure counters. |

## Benchmark Policy

Benchmarks are useful only when the metadata travels with the number. Public
sample benchmark artifacts must record:

- repository commit
- public artifact generation
- OS and CPU
- container or host runtime and exact API/workload/payload shape
- Core-reported effective CPU policy/count and connection strategy; a requested
  preference is not proof of its application
- queue capacity and `strictNoDrop`
- warmup and measured repetitions
- aggregation rule and both throughput and tail latency
- thermal start threshold and actual start temperature, throttling and governor
  observations where relevant; RPi performance windows start below 50°C
- steady/peak RSS, allocation churn, thread/fd growth, wakeups/syscalls and
  cancellation/stop behavior appropriate to the changed boundary
- whether the result is only a smoke-load reference

Benchmark artifacts are supporting evidence, not the main product positioning.
CoAkka Runtime's primary claim is the runtime capability boundary: target ownership,
route snapshots, bounded delivery, replies, deadletters, and diagnostics for
application-owned work.

Benchmark comparisons should stay at the transport-backed runtime delivery boundary. CoAkka
Runtime is not an L7 HTTP/gRPC framework benchmark; do not frame its numbers as HTTP/gRPC
replacement claims. Compare route lookup, bounded admission, framing, delivery
outcome, reply matching, deadletter behavior, and queue pressure under the same
payload and transport profile.
If no same-class runtime comparator exists, use benchmark artifacts for CoAkka
release regression and deployment-profile capacity evidence.

The current `bench-smoke` workflow is a shape check. Treat its JSON output as
public CI evidence, not as a substitute for target-environment capacity work.

## Current Reading Order

1. [Run one published example in your language](../getting-started.md).
2. [Choose a business use case](../guides/examples-and-use-cases.md).
3. Read the [integration guide](../guides/runtime-integration-guide.md) when moving it into your application.
4. Add failure/pressure observations using the exact selected package's API.
5. Use this page for deployment evidence; older container demonstrations keep their original versions.

# Runtime Message And Routing Model

This document is the public mental model for CoAkka runtime samples. It explains
what a connector installs, what a runtime start spec declares, how routes are
applied, what an envelope carries, and how deadletters, timeouts, and retries
fit together.

CoAkka does not assume every participant lives inside one actor runtime such as
BEAM or a JVM actor system. The boundary is an app-host plus connector boundary:
JVM, Python, Node.js, Go, C#, Rust, Mojo and Zig source samples, and native
hosts submit the same runtime shape through language-specific connector APIs.

## Table Of Contents

- [Runtime Shape](#runtime-shape)
- [Install Connector vs Start Runtime](#install-connector-vs-start-runtime)
- [Business Request Shape](#business-request-shape)
- [Core Vocabulary](#core-vocabulary)
- [RuntimeStartSpec](#runtimestartspec)
- [Delivered Request Lane](#delivered-request-lane)
- [Route Snapshot](#route-snapshot)
- [Envelope](#envelope)
- [Ask, Reply, And Event](#ask-reply-and-event)
- [Deadletter](#deadletter)
- [Business Timeout And Retry Shape](#business-timeout-and-retry-shape)
- [Timeout Is A Wait Budget](#timeout-is-a-wait-budget)
- [Retry Is Caller Policy](#retry-is-caller-policy)
- [Cluster Routing](#cluster-routing)
- [Tuning Parameters](#tuning-parameters)
- [Reading A Sample](#reading-a-sample)

## Runtime Shape

```mermaid
flowchart TD
    env[Container env/config<br/>optional input]
    app[App host<br/>controller, job, CLI]
    connector[Language connector]
    spec[RuntimeStartSpec]
    routes[Active route snapshot]
    envelope[Envelope]
    queue[Bounded runtime queue]
    handler[Local or peer target handler]
    reply[Reply envelope]
    deadletter[Deadletter]
    stats[Stats and diagnostics]

    env --> app
    app --> connector
    connector --> spec
    spec --> routes
    app -->|ask or event| envelope
    envelope --> connector
    connector --> routes
    routes -->|target found| queue
    routes -->|missing or unavailable| deadletter
    queue -->|admitted| handler
    queue -->|pressure| deadletter
    handler -->|reply| reply
    reply --> connector
    deadletter --> connector
    connector --> app
    connector --> stats
```

The connector is the host-language face. The runtime owns the delivery
vocabulary: target resolution, active route generation, queue pressure,
request/reply matching, deadletters, and stats.

Containerized deployment does not change this model. The image is still a
normal application image, and operators still provide environment variables,
config files, service DNS, or pod identity the way they would for any app. The
app or connector reads that configuration at startup and maps it into
`RuntimeStartSpec` plus route snapshots.

The same route contract works with Kubernetes Service DNS, Docker Compose
service names, on-prem VM or bare-metal hostnames, static LAN addresses, edge
gateways, and IoT deployment registries as long as the connector maps the
environment into endpoint `host` and `port`.

```mermaid
flowchart LR
    platform[Docker / Kubernetes<br/>env, config, DNS, pod metadata]
    appConfig[App or framework config]
    connectorConfig[Connector mapping]
    spec[RuntimeStartSpec]
    runtime[CoAkka runtime]

    platform --> appConfig
    appConfig --> connectorConfig
    connectorConfig --> spec
    spec --> runtime
```

For container details, read
[Containerized Runtime Notes](../operations/containerized-runtime.md).

## Install Connector vs Start Runtime

Installing a connector and starting a runtime are different steps.

| Step | Plain meaning | Example |
| --- | --- | --- |
| install connector | Add the host-language package that knows how to talk to the native runtime contract. | JVM jar, Python wheel, Node package, Go source package, C# NuGet package. |
| build start spec | Declare this process identity, queue policy, and initial route snapshot. | `RuntimeStartSpec(systemName, nodeId, generation, routes, queueCapacity)`. |
| start runtime host | Create one runtime participant for this process. | `RuntimeHost.start(...)`, `RuntimeHost.Start(...)`, or language equivalent. |
| register handler | Attach code for targets this process owns locally. | `samples.customer.store` handler. |
| send ask/event | Submit an envelope to a target through the connector. | `askJson(...)`, `AskJSON(...)`, `askBlocking(...)`. |

The package install does not decide routing. Routing begins when the process
starts with a `RuntimeStartSpec` and applies a route snapshot.

One practical rule: start one runtime host per process. The app framework still
owns HTTP, UI, jobs, lifecycle hooks, authentication, authorization, and
business validation. CoAkka starts after app code decides there is application work
to deliver.

## Business Request Shape

Start from a user-facing request, not from the runtime. A frontend may call a
REST endpoint such as `POST /checkout`. The app still validates the HTTP
request, checks auth, reads the body, and decides which business work must run.
CoAkka begins when that app code needs to call a runtime target.

Most business logic has one of two shapes.

### Business Logic = One Request

One app request may need one runtime target:

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant API as customer-api
    participant C as CoAkka connector/runtime
    participant S as customer-service

    FE->>API: GET /customer/123
    API->>API: auth, validation, response policy
    API->>C: ask customer.profile
    C->>S: deliver customer.profile envelope
    S-->>C: reply or deadletter
    C-->>API: complete ask with reply/deadletter/timeout
    API-->>FE: HTTP response
```

Without CoAkka, the app or framework code usually chooses a concrete endpoint,
sends a request, tracks timeout/correlation, maps transport failures, and
decides how the result becomes an HTTP response. With CoAkka, the app still
owns the business decision, but the service-to-service call uses target,
envelope, ask completion, deadletter, timeout, and diagnostics through the
connector/runtime.

### Business Logic = Many Requests

Many app requests need several runtime targets before the business decision is
known. Checkout is a typical shape:

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant O as order-api
    participant C as CoAkka connector/runtime
    participant Cust as customer-service
    participant Inv as inventory-service
    participant Bill as billing-service
    participant Pay as payment-service

    FE->>O: POST /checkout
    O->>O: auth, validation, idempotency policy
    O->>C: ask customer.profile
    O->>C: ask inventory.reserve
    O->>C: ask billing.charge
    C->>Cust: deliver customer.profile
    C->>Inv: deliver inventory.reserve
    C->>Bill: deliver billing.charge
    Cust-->>C: reply or deadletter
    Inv-->>C: reply or deadletter
    Bill-->>C: reply or deadletter
    C-->>O: complete each ask with reply/deadletter/timeout
    O->>O: combine results and choose outcome
    O->>C: ask payment.capture if needed
    C->>Pay: deliver payment.capture
    Pay-->>C: reply or deadletter
    C-->>O: complete payment ask with reply/deadletter/timeout
    O-->>FE: HTTP response
```

This is still ordinary business orchestration. CoAkka does not decide whether a
checkout succeeds, whether to compensate inventory, or whether to retry a
payment. It standardizes the runtime calls that make up the business flow:
stable targets instead of scattered endpoint strings, envelopes instead of
ad-hoc message wrappers, route snapshots instead of caller-owned topology, and
structured reply/deadletter/timeout completion instead of each integration
inventing its own convention.

Separating incoming handler work from reply/deadletter matching matters in the
many-request shape because a service often plays both roles at once. `billing-service` receives
`billing.charge` from `order-api`, then asks `fraud.check` or `tax.calculate`
before it can reply. The same runtime host is receiving new business work while
also waiting for replies that complete earlier work. Keeping delivered requests
separate from ask completion prevents a burst of new inbound work from delaying
the replies, deadletters, or timeouts needed to finish work already in flight.

## Core Vocabulary

| Term | Short meaning |
| --- | --- |
| connector | Language adapter used by app code to start runtime and send/handle envelopes. |
| runtime host | One process's runtime participant. |
| start spec | Startup declaration for process identity, queue policy, and routes. |
| target | Stable capability address the caller asks for. |
| source | Caller or responder identity used for diagnostics and replies. |
| route snapshot | Versioned target-to-endpoint table. |
| endpoint | One place that can handle a target. |
| `LOCAL` | Endpoint flag saying this process owns the handler. |
| envelope | Runtime wrapper around payload plus routing and matching metadata. |
| payload | Business command, query, reply, or event bytes. |
| payload identity | Message type, schema version, and payload format. |
| deadletter | Structured terminal delivery failure result. |
| timeout | Caller wait budget enforced by Core ask matching. |
| retry | Caller/application decision to submit again. |

## RuntimeStartSpec

`RuntimeStartSpec` answers: "who is this process, how much work can it buffer,
and what route table should it start with?"

| Field | Question it answers | How to choose it |
| --- | --- | --- |
| `systemName` | Which logical service or app role do I belong to? | Stable service role, such as `customer-store` or `billing-worker`. |
| `nodeId` | Which concrete process/replica am I? | Unique process identity from hostname, pod name, env, or platform metadata. |
| `queueCapacity` | How much runtime work can this process buffer? | Normally omit it so Core resolves its bounded default; tune from pressure counters. |
| `strictNoDrop` | Should overload become visible? | Prefer `true` while integrating so rejection is observable. |
| delivered-request separation | Does incoming handler work stay separate from reply/deadletter matching? | Core enables this on the current native construction path; normally omit the older `separateDeliveredRequestLane` option. |
| `network` | Does this process own an inbound runtime listener? | Use `EMBEDDED` for local-only, `OUTBOUND_ONLY` for client-only, or explicit `NETWORK_NODE` bind/advertise settings. |
| `generation` | Which route snapshot version is active at startup? | Start at `1`; keep it stable for a stable Service DNS route, and increment only when the CoAkka route snapshot changes. |
| `routes` | Which targets can this process route? | Map target names to local or peer endpoints. |

Core 3.3 normalizes a positive queue-capacity request to a power of two, with a
minimum effective capacity of two and a bounded production maximum. A request
of `1` therefore has effective capacity `2`. Inspect Core's accepted settings;
connectors must not reconstruct the effective capacity from the input.

Conceptual example shape; use the names supplied by the installed connector:

```text
RuntimeStartSpec
  systemName = customer-store
  nodeId = customer-store-pod-7
  strictNoDrop = true
  network = EMBEDDED
  generation = 1
  routes:
    target = samples.customer.store
      endpoint host=127.0.0.1 port=0 flags=LOCAL
```

Port `0` is deliberate: the endpoint is local metadata and no TCP listener is
created. The sample values are illustrative, not capacity guidance. In a common Kubernetes deployment,
the peer endpoint can be a stable Service DNS name and `generation = 1` can
remain valid while Kubernetes changes the pod list underneath. Use deployment
config or platform metadata when the CoAkka route snapshot itself must change.

The current native construction path separates incoming handler work from
reply/deadletter matching in Core. Normally omit a manual setting and inspect
Core's accepted configuration. CPU `AUTO`, persistent `MULTIPLEXED` connections
and monitor collection OFF are also Core defaults on that path. See
[Runtime Monitoring](../operations/runtime-monitoring.md) for their purpose and monitor
examples.

## Delivered Request Lane

The diagrams compare separation with the shared-lane shape exposed by older
APIs through `separateDeliveredRequestLane`. They explain the behavior; they
are not instructions to enable an extra option on the current native path.

This separation is easiest to understand with a concrete billing host.
Assume `billing-1` owns the local target `billing.charge`. `order-api`
sends requests to that target. While handling a charge, `billing-1` may also ask
`fraud.check` and wait for a reply or deadletter.

Without CoAkka, the app or framework code usually has to own the pending ask
map, timer policy, reply callbacks, and queue/executor split:

```mermaid
flowchart LR
    order[order-api]
    fraud[fraud-service]

    subgraph app[Billing app without CoAkka]
        inbound[Inbound handler queue<br/>billing.charge work]
        handler[Billing handler]
        pending[App-owned pending ask map]
        timers[App timers<br/>timeout handling]
        replies[Reply callback or consumer]
    end

    order -->|request billing.charge| inbound
    inbound --> handler
    handler -->|send fraud.check| fraud
    handler -->|record correlation id| pending
    timers -->|expire wait budget| pending
    fraud -->|reply or failure signal| replies
    replies -->|match correlation id| pending
    pending -->|complete caller result| handler
```

With CoAkka, Core owns ask admission, pending matching, monotonic timeout
completion and matched deadletter completion. The connector projects Core
tickets and terminal facts into language-specific await/callback values and
manages their host lifetime. App code owns the handler and the business
decision after a result arrives.

With `separateDeliveredRequestLane = true`, inbound requests and ask completion
use separate runtime lanes:

```mermaid
flowchart LR
    order[order-api]
    fraud[fraud-service]

    subgraph host[billing-1 runtime host]
        connector[Connector API]
        inboundLane[Delivered request lane<br/>new billing.charge work]
        completionLane[Ask completion lane<br/>reply, deadletter, timeout]
        pending[Core pending asks]
        timeout[Core timeout]
        handler[Billing handler]
    end

    order -->|ask billing.charge| connector
    connector --> inboundLane
    inboundLane --> handler
    handler -->|ask fraud.check| connector
    connector --> pending
    connector --> fraud
    fraud -->|reply or deadletter| connector
    connector --> completionLane
    timeout --> completionLane
    completionLane --> pending
    pending -->|complete fraud.check ask| handler
```

With `separateDeliveredRequestLane = false`, both flows share one runtime lane:

```mermaid
flowchart LR
    order[order-api]
    fraud[fraud-service]

    subgraph host[billing-1 runtime host]
        connector[Connector API]
        sharedLane[Shared runtime lane<br/>delivered requests plus ask completion]
        pending[Core pending asks]
        timeout[Core timeout]
        handler[Billing handler]
    end

    order -->|ask billing.charge| connector
    connector --> sharedLane
    sharedLane --> handler
    handler -->|ask fraud.check| connector
    connector --> pending
    connector --> fraud
    fraud -->|reply or deadletter| connector
    connector --> sharedLane
    timeout --> sharedLane
    sharedLane --> pending
    pending -->|complete fraud.check ask| handler
```

The practical difference is queue interference. With separation, a burst of inbound
`billing.charge` work is less likely to delay reply/deadletter matching for the
asks `billing-1` already sent. With `false`, the same burst shares the lane with
ask completion. That can be acceptable for a tiny one-way host, but it is not
the shape chosen by the current native construction path.

## Route Snapshot

A route snapshot is a versioned table. It lets app code ask for a stable target
without hard-coding whether the handler is same-process, same-host, or in a
peer runtime.

The simplest Kubernetes peer route can be one Service DNS endpoint:

```text
generation = 1
target = samples.customer.store
endpoint = customer-store.default.svc.cluster.local:19301
```

In that shape, CoAkka sees one endpoint and Kubernetes distributes to backing
pods. Expanded endpoint lists and route strategies are optional advanced
shapes, used when CoAkka should choose among endpoints itself.

```mermaid
flowchart LR
    ask[Envelope target<br/>samples.customer.store]
    snapshot[Active route snapshot<br/>generation 1]
    local[LOCAL endpoint<br/>this process owns handler]
    peer[Peer endpoint<br/>another runtime host]
    unavailable[UNAVAILABLE endpoint<br/>not eligible]
    miss[Deadletter<br/>route miss]

    ask --> snapshot
    snapshot -->|matching LOCAL endpoint| local
    snapshot -->|matching peer endpoint| peer
    snapshot -->|only unavailable endpoints| unavailable
    snapshot -->|no target row| miss
```

| Route concept | Meaning |
| --- | --- |
| `RuntimeRouteSpec` | One target row in the route table. |
| `RuntimeEndpointSpec` | One eligible or visible endpoint for that target. |
| `RuntimeEndpointFlags.LOCAL` | This process owns the handler and must register it. |
| `RuntimeEndpointFlags.NONE` | Zero flag. In caller-side route snapshots, read it as `PEER`: a normal eligible endpoint from this process's view. |
| `RuntimeEndpointFlags.UNAVAILABLE` | Endpoint stays visible but should not receive new work. |
| generation | Monotonic version. Start with `1`; stale generations should not replace newer active routes. |

If `target`, route table, and handler registration do not match, the runtime
does not guess. The caller should see a route-miss deadletter.

## Envelope

In actor systems, "message" often means the domain object sent to an actor or
process. In CoAkka samples, `payload` is that business message. `Envelope` is
the runtime wrapper around it.

| Envelope part | Meaning | Put this here |
| --- | --- | --- |
| `kind` / `one_way` | Delivery shape and whether a response is expected. | reply-capable `REQUEST`; one-way `REQUEST` or `EVENT`; non-one-way `RESPONSE` |
| `message_id` / `correlation_id` | Per-message identity and request/reply matching identity. | Connector-generated or caller-supplied stable IDs. |
| `target` | Capability address to route to. | `samples.customer.store` |
| `source` | Sender or responder identity for diagnostics. | `customer-web` |
| `reply_to` / `delivery_hint` | Reply path and local/remote route preference. | Reply-capable requests only; `REQUIRE_LOCAL`, `REQUIRE_REMOTE`, or router default. |
| payload identity | Message type, schema version, payload format. | `samples.customer.create.request.v1`, version `1`, JSON |
| `payload` | Business body bytes. | `{ "id": "cust-001", "name": "Ada" }` |
| headers / metadata / extra params | Small request context. | tenant, request id, trace id, idempotency key |
| operation | Human-readable operation label. | `create_customer` |
| timeout | Ask wait budget enforced by Core matching. | `timeoutMs = 5000` |
| `status` / business error fields | Domain outcome on a response. | `OK`, or `ERROR` with stable business code/message. |

Use this split:

```text
target  = where this work should go
payload = business data
headers = small request context
timeout = how long this caller is willing to wait
```

Do not use headers as a second payload schema. If a value changes the business
meaning of a command or query, put it in the payload and version it through
payload identity. Use headers for context that should travel next to the
envelope: tenant, request id, trace id, idempotency key, or diagnostics tags.

Read [Envelope And Deadletter Map](../reference/envelope-deadletter-map.md) for all 17 wire
fields, valid combinations, delivery hints, and the complete stable deadletter
reason table.

## Ask, Reply, And Event

```mermaid
sequenceDiagram
    participant C as Caller
    participant RC as Runtime/connector
    participant H as Handler

    C->>RC: ask envelope target + payload + timeout
    RC-->>RC: track pending ask
    alt delivered and handled
        RC->>H: delivered request envelope
        H-->>RC: reply envelope
        RC-->>C: matched reply
    else delivery failure
        RC-->>C: matched deadletter
    else wait budget expires
        RC-->>C: timeout
    end

    C->>RC: event envelope target + payload
    RC->>H: delivered event envelope
```

| Shape | Runtime behavior | Caller expectation |
| --- | --- | --- |
| ask | Core matches reply, matched deadletter, or timeout back to the pending caller. | Caller waits up to timeout. |
| reply | Handler sends a response envelope with payload identity and payload. | Completes the ask when matched. |
| one-way request | `kind=REQUEST`, `one_way=true`; no pending ask or business response. | Handle synchronous admission failure and observe later deadletters/stats separately. |
| event | Normally `kind=EVENT`, `one_way=true`. | No reply wait; delivery failures remain observable through deadletter/diagnostic surfaces. |

Timeout belongs to asks because Core is tracking a pending
reply/deadletter match for that caller. `one_way` means no response is expected;
it does not mean silent failure or guaranteed delivery. One-way traffic should
use explicit deadletter/stats handling rather than pretending there is a reply
path.

## Deadletter

A deadletter is not a vague timeout. It is terminal runtime evidence for an
envelope that was admitted but later failed delivery or result completion.
Pre-admission failure is reported synchronously and does not create an automatic
deadletter. A handler's business error is a response, not a deadletter.

| Case | Typical evidence | Usual response |
| --- | --- | --- |
| target missing | route-miss deadletter with target and generation | fix target name or route config |
| endpoint unavailable | no eligible endpoint evidence | wait for route update or fail fast |
| queue pressure | queue-rejected deadletter and counters | back off, shed load, or tune capacity after measurement |
| stale route update | stale generation rejected | publish a newer generation |
| invalid route update | invalid snapshot rejected | fix route snapshot |
| remote TLS/mTLS failure | `REMOTE_TRANSPORT_SECURITY_FAILED` plus redacted `transport-failure/1` facts | fix trust, identity, certificate validity, host clock, or local profile |
| handler/application failure | response envelope with business error fields | fix payload, handler validation, or app logic |

Deadletters are terminal for the submitted envelope. A caller may choose to
submit a new envelope later, but that is retry policy, not automatic runtime
behavior.

Read [Envelope And Deadletter Map](../reference/envelope-deadletter-map.md) for the complete
reason vocabulary, `one_way` rules, transport metadata, and the special inbound
TLS handshake case where no envelope identity exists yet.

## Business Timeout And Retry Shape

Timeout and retry are easiest to reason about from the business request, not
from the transport. A user-facing request has a budget: how long the caller is
willing to wait before choosing another outcome. Each runtime ask consumes
part of that budget.

For `Business Logic = One Request`, the shape is direct:

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant API as customer-api
    participant C as CoAkka connector/runtime
    participant S as customer-service

    FE->>API: GET /customer/123
    API->>C: ask customer.profile timeout=2s
    C->>S: deliver customer.profile
    alt reply or deadletter before 2s
        S-->>C: reply or deadletter
        C-->>API: complete ask
        API-->>FE: business response
    else no matched outcome before 2s
        C-->>API: timeout
        API-->>FE: fallback, error, or caller-owned retry decision
    end
```

For `Business Logic = Many Requests`, the app may carry a larger business
budget and split it across several asks:

```mermaid
flowchart TD
    req[POST /checkout<br/>business budget 15s]
    profile[ask customer.profile<br/>budget 2s]
    inventory[ask inventory.reserve<br/>budget 3s]
    billing[ask billing.charge<br/>budget 8s]
    payment[ask payment.capture<br/>remaining budget]
    decision[App combines outcomes<br/>success, fallback, compensation, or error]

    req --> profile
    req --> inventory
    req --> billing
    profile --> decision
    inventory --> decision
    billing --> decision
    decision -->|only if needed| payment
    payment --> decision
```

CoAkka standardizes how each ask completes: reply, matched deadletter, or
timeout. It does not decide the business policy after that. A route-miss
deadletter may mean "fix configuration", queue pressure may mean "back off",
and timeout may mean "the caller's wait budget expired before a matched outcome
arrived." These outcomes should not all collapse into a vague failure.

Retry is a business decision because the caller must know whether trying again
is safe. Retrying `customer.profile` is usually safer than retrying
`payment.capture`. Retrying `billing.charge` may be safe only with an
idempotency key and a bounded retry budget. CoAkka can carry that context in
headers and can surface the outcome, but the app owns the choice to retry,
fallback, compensate, or return an error.

## Timeout Is A Wait Budget

| Concept | Core responsibility | Not this |
| --- | --- | --- |
| timeout | Track a pending ask and return timeout to the caller when no reply or matched deadletter arrives before the wait budget. | Automatic retry. |
| deadletter | Produce terminal delivery failure evidence and match it to the pending ask when possible. | Generic timeout. |
| retry | Expose the outcome so caller/app policy can decide whether to submit another envelope. | Runtime default behavior. |

The app-host does not implement pending-ask matching itself. Core tracks the
ask, matches a reply or matched deadletter, and issues a timeout when the wait
budget expires. The connector presents that terminal outcome through the host
language API. The app-host owns what to do after that outcome.

A timeout answers one narrow question: "did Core match a reply or
matched deadletter for this caller before the wait budget expired?"

It does not prove the handler never ran. A request may have reached a handler
and still timed out at the caller because the handler was slow, the reply was
delayed, or the caller's budget was too short. That is why retry-after-timeout
requires idempotency or application-level reconciliation.

Route miss and queue rejection can produce deadletters quickly without waiting
for the full timeout, because the runtime already has terminal failure
evidence.

## Retry Is Caller Policy

CoAkka samples do not make business retry decisions inside the runtime.
Core handles timeout and deadletter mechanics. Retry policy
belongs to the caller or application layer unless a specific sample explicitly
documents a retry behavior.

```mermaid
sequenceDiagram
    participant C as Caller
    participant RC as Runtime/connector
    participant H as Handler

    C->>RC: ask envelope timeout=5000 idempotency-key=abc
    RC-->>RC: track pending ask until reply, deadletter, or timeout
    alt route or queue failure
        RC-->>C: matched deadletter
    else delivered and handled
        RC->>H: request envelope
        H-->>RC: reply envelope
        RC-->>C: matched reply
    else no terminal outcome before timeout
        RC-->>C: timeout
    end
    C-->>C: decide retry only if operation is safe/idempotent
```

Before retrying, answer:

| Question | Why it matters |
| --- | --- |
| Is the operation idempotent? | Retrying `create` can duplicate work without an idempotency key. |
| Was the result a deadletter or timeout? | Runtime/connector surfaces both, but route miss, queue pressure, and timeout need different responses. |
| Could the first attempt still complete? | Timeout does not prove the handler did nothing. |
| Is there a bounded retry budget? | Unbounded retries can create queue pressure. |
| Does retry preserve context? | Tenant, trace, and idempotency context must survive each attempt. |

Practical default:

| Work type | Retry stance |
| --- | --- |
| read/query | Retry can be reasonable with a short bounded budget. |
| idempotent command | Retry only with an idempotency key or natural business key. |
| non-idempotent command | Do not auto-retry after timeout without reconciliation. |
| route miss | Fix config or target name; blind retry is usually wrong. |
| queue pressure | Back off or shed load before increasing queue size. |

## Cluster Routing

Cluster-style routing keeps the same timeout and retry vocabulary. Runtime may
try another eligible endpoint inside the same request lifecycle only when it
has delivery evidence that the previous endpoint did not accept ownership. A
user retry is different: the app submits a new request after a terminal result.

Read [Runtime Cluster Routing](../guides/runtime-cluster-routing.md) for the route
snapshot examples, Mermaid diagrams, failover evidence rules, and transport
compatibility rule.

## Tuning Parameters

Start with visible, conservative behavior. Tune from stats and failure evidence.

| Parameter | Start with | Increase when | Decrease when |
| --- | --- | --- | --- |
| `timeoutMs` / `timeout_ms` | Caller-specific wait budget enforced by Core pending-ask matching. | Normal handler latency exceeds budget and retry would be worse. | Caller needs fast fallback or overload protection. |
| `queueCapacity` | Core's bounded default; inspect accepted settings. | Legitimate bursts are rejected and memory budget allows more buffering. | Latency grows, memory is tight, or pressure should surface earlier. |
| `strictNoDrop` | `true` while integrating. | Usually keep true. | Only for a measured fire-and-forget path that can drop safely. |
| delivered-request separation | Core enables it on the current native path. | Follow the installed connector's contract; normally no manual option is needed. | Older APIs may expose an override; this guide does not recommend changing it. |
| route `generation` | Start at `1`; keep it stable for a stable Service DNS route. | Applying a newer CoAkka route snapshot. | Never reuse old generations for new topology. |
| endpoint flags | `LOCAL` only where this process owns the handler; `NONE` as `PEER` for ordinary eligible peer endpoints. | This process begins owning a target. | Endpoint is draining or temporarily unavailable. |
| headers / metadata | Minimal request context. | Diagnostics need tenant, request id, trace id, or idempotency key. | Data is actually business payload. |

## Reading A Sample

When a sample feels abstract, find these pieces in order:

1. dependency: which connector package is installed
2. runtime host: where the process starts one runtime participant
3. start spec: `systemName`, `nodeId`, queue policy, route generation
4. route table: which `target` points to which endpoint
5. handler registration: which target this process owns locally
6. ask/event call: target, source, payload identity, payload, timeout, operation
7. failure branch: deadletter/timeout handling and stats output

The surrounding HTTP controller, desktop UI, CLI, or job is just the app-host
deciding when to submit work. The runtime boundary begins when the connector
submits an envelope to a target.

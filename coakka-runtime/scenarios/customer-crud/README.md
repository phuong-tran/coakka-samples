# Runtime Customer CRUD Scenarios

Create, list, edit and delete customers in a browser. The framework handles
HTTP, CoAkka Runtime routes each request to an application handler, and the
handler updates an in-memory store. Closing the app clears the customer data.

## Start with a released package

With JDK 17 and a [Samples checkout](../../../docs/coakka-runtime/getting-started.md#get-the-examples),
choose a command in the [framework registry guide](framework-registry/README.md).
The `framework-registry` build uses Runtime and framework adapters **3.4.1**
from Maven Central. Run one app at a time.

| Run | Open | Where the request goes |
| --- | --- | --- |
| [Spring Boot](framework-registry/README.md#spring-boot) | `http://localhost:8082` | A separate local handler for each operation |
| [Quarkus](framework-registry/README.md#quarkus) | `http://localhost:8083` | One local handler for `samples.customer.store` |

Create a customer and check the list. Stop the app with Ctrl+C in the
terminal that launched it. If the HTTP port is occupied, leave the existing
process running and try the other example or wait until the port is free.

The registry build reuses the code in `spring-boot-starter-local` and
`quarkus-local`. The `run.sh` files in those two folders invoke the
**private 3.0.0 candidate** build in `framework-candidate`. They require
local packages and are unnecessary for the registry examples. The older
desktop and multi-process examples below retain their own versions.

## Contents

- [User Experience Contract](#user-experience-contract)
- [Shared Domain Contract](#shared-domain-contract)
- [Topologies](#topologies)
- [Browser Walkthrough](#browser-walkthrough)
- [Headless Smoke Shape](#headless-smoke-shape)
- [Implementation Order](#implementation-order)

## User Experience Contract

Every customer scenario should provide the same surface:

| Surface | Requirement |
| --- | --- |
| UI | one customer form/table page with clear success/error state |
| HTTP API | curlable browser-facing create, update, delete, and list endpoints when the topology has a web service |
| Runtime panel | ABI/version/git, routes, delivered count, deadletters |
| Process panel | service name, language, runtime endpoint/target |
| Logs | one line per accepted runtime operation with correlation id |
| Smoke path | a script or documented curl flow that verifies the scenario without a browser |
| Shutdown path | documented ports and cleanup commands |

The first screen should show the actual customer workflow, not a landing page.
Runtime diagnostics stay visible but secondary.

## Shared Domain Contract

The examples share customer fields and operations. The Spring Boot starter
uses `samples.customer.create`, `samples.customer.update`,
`samples.customer.delete` and `samples.customer.list` as separate targets.
The following table describes the single-store examples.

| Target | Owner |
| --- | --- |
| `samples.customer.frontend` | web-facing service |
| `samples.customer.store` | customer state owner |
| `samples.customer.audit` | optional audit/event observer |

Operations:

| Operation | Request identity | Response identity |
| --- | --- | --- |
| create | `samples.customer.create.request.v1` | `samples.customer.mutation.response.v1` |
| update | `samples.customer.update.request.v1` | `samples.customer.mutation.response.v1` |
| delete | `samples.customer.delete.request.v1` | `samples.customer.mutation.response.v1` |
| list | `samples.customer.list.request.v1` | `samples.customer.list.response.v1` |

Customer JSON:

```json
{
  "id": "cust-001",
  "name": "Ada Lovelace",
  "email": "ada@example.com",
  "tier": "gold",
  "notes": "first cross-language customer"
}
```

Mutation response JSON:

```json
{
  "status": "ACCEPTED",
  "operation": "create",
  "customerId": "cust-001",
  "revision": 1
}
```

List response JSON:

```json
{
  "customers": [
    {
      "id": "cust-001",
      "name": "Ada Lovelace",
      "email": "ada@example.com",
      "tier": "gold",
      "notes": "first cross-language customer",
      "revision": 1
    }
  ]
}
```

## Topologies

The customer scenarios keep web-to-store business traffic on the runtime path;
there is no store REST fallback. Same-process sample flows keep runtime work inside
one app or one desktop process for a compact happy path. Cross-process sample flows run
separate services and require a runtime artifact with cross-process delivery enabled. If remote
delivery fails, the samples surface an explicit runtime delivery error instead
of hiding the failure behind HTTP fallback behavior.

This is the boundary rule the scenarios are trying to make obvious: REST is
valuable at real edges, but a backend HTTP endpoint created only to call
same-process or deployment-owned work spreads application routing and failure
semantics across a web stack. CoAkka keeps the runtime path as a typed
runtime target with request/reply, one-way events, and deadletters. The samples
therefore compare application shape and failure semantics, not just raw
transport speed.

### Spring Boot Single Process

The [single-process example](spring-boot-single-process/README.md) uses JVM
Runtime 2.5.2. For the current starter, use the
[Spring Boot registry build](framework-registry/README.md#spring-boot).

| Surface | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `customer-app` web/API | JVM / Spring Boot | web UI and HTTP API | `8081` | source-only |
| `customer-app` store handler | JVM / Spring Boot | in-process customer table | none | `127.0.0.1:19142` |

Flow:

1. Browser posts `create/update/delete/list` to `customer-app`.
2. The controller sends typed `ask(...)` to `samples.customer.store`.
3. The same-process store handler mutates or reads the table and replies.
4. Browser shows the updated table, runtime counters, and route-miss diagnostics.

This scenario does not exercise remote cross-process transport.

### Spring Boot Starter Same-Process

The [Spring Boot registry build](framework-registry/README.md#spring-boot)
uses the [starter application](spring-boot-starter-local/README.md).

| Surface | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `customer-app` web/API | JVM / Spring Boot | web UI and HTTP API | `8082` | source-only |
| `@CoAkkaHandler` methods | JVM / Spring Boot | same-process customer capabilities | none | local handlers, no TCP listener |

Flow:

1. Browser posts `create/update/delete/list` to `customer-app`.
2. The controller calls `CoAkkaRuntimeClient`.
3. The starter routes to same-process `@CoAkkaHandler` capability methods.
4. Runtime diagnostics show generation, route count, request/reply
   counters, and an intentional route-miss deadletter.

This scenario does not configure remote endpoints, bind/advertise ports for
Kubernetes, service discovery, or business retry policy. Those belong after the
same-process starter API shape is stable.

### Quarkus Same-Process

The [Quarkus registry build](framework-registry/README.md#quarkus) uses the
[Kotlin application](quarkus-local/README.md) and the Maven Central
`io.github.phuong-tran.coakka:quarkus-extension:3.4.1` adapter.

| Surface | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `customer-app` web/API | JVM / Quarkus Kotlin | web UI and HTTP API | `8083` | source-only |
| `customer-app` store handler | JVM / Quarkus Kotlin | in-process customer table | none | local handler, no TCP listener |

Flow:

1. Browser posts `create/update/delete/list` to the Quarkus resource.
2. The resource sends typed `askBlocking(...)` calls through the Quarkus
   adapter.
3. The same-process `@CoAkkaHandler` CDI bean mutates or reads the table and replies.
4. Runtime diagnostics show generation, route count, request/reply
   counters, and an intentional route-miss deadletter.

This scenario uses the Quarkus adapter for lifecycle and process-owned handler
registration. Remote/Kubernetes mode remains out of scope for this same-process
slice.

### Kotlin Desktop In-App

This is scaffolded under `kotlin-desktop-local/` as the smallest visual happy
path for the same customer contract.

| Surface | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `customer-desktop` UI | JVM / Kotlin Swing | desktop UI and frontend runtime | none | `127.0.0.1:19151` |
| `customer-desktop` store handler | JVM / Kotlin | in-process customer table on store runtime | none | `127.0.0.1:19152` |

Flow:

1. The desktop button sends a typed `ask(...)` from `samples.customer.frontend`.
2. The route snapshot resolves `samples.customer.store`.
3. The store runtime handler mutates or reads the table and replies.
4. The desktop UI shows the customer table, route generations, runtime
   version/git for both handles, counters, and one intentional
   route-miss diagnostic.

This scenario has no HTTP API at all. It exists so the in-app runtime message
path is visible without the extra browser-to-web-service layer.

### Python Desktop In-App

This is scaffolded under `python-desktop-local/` as the same in-app visual happy
path through the Python connector, with one `RuntimeHost` inside one Python
process.

| Surface | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `app.py` UI | Python / Tk | desktop UI and ask source | none | source-only |
| `app.py` store handler | Python | in-process customer table on RuntimeHost | none | `127.0.0.1:19162` |

Flow:

1. The desktop button sends a typed `ask_json(...)` from
   `samples.customer.frontend`.
2. The single in-process `RuntimeHost` resolves `samples.customer.store`.
3. The registered store handler mutates or reads the table and replies.
4. The desktop UI shows the customer table, route generation, runtime
   version/git, counters, and one intentional route-miss diagnostic.

This scenario has no HTTP API at all. It covers the same target and
payload vocabulary from Python without introducing a web layer.

### Spring Boot to Spring Boot

The [two-process Spring Boot example](spring-boot-spring-boot/README.md)
uses JVM Runtime 2.5.2 in both processes.

| Service | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `customer-web` | JVM / Spring Boot | web UI and HTTP API | `8081` | `127.0.0.1:19101` |
| `customer-store` | JVM / Spring Boot | headless in-memory customer table | none | `127.0.0.1:19102` |

The Spring Boot store is configured with `spring.main.web-application-type:
none`, so it does not start Tomcat or bind an HTTP port.

Flow:

1. Browser posts `create/update/delete/list` to `customer-web`.
2. `customer-web` sends typed `ask(...)` to `samples.customer.store`.
3. `customer-store` mutates or reads the table and replies.
4. Browser shows the result and both services expose runtime panels.

### Spring Boot to Node.js

The [Node.js store example](spring-boot-node/README.md) keeps the Spring Boot
web service and moves the customer table into Node.js.

| Service | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `customer-web` | JVM / Spring Boot | web UI and HTTP API | `8081` | `127.0.0.1:19111` |
| `customer-store-node` | Node.js | headless in-memory customer table | none | `127.0.0.1:19112` |

### Spring Boot to Go

The [Go store example](spring-boot-go/README.md) keeps the Spring Boot web
service and moves the customer table into Go.

| Service | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `customer-web` | JVM / Spring Boot | web UI and HTTP API | `8081` | `127.0.0.1:19121` |
| `customer-store-go` | Go | headless in-memory customer table | none | `127.0.0.1:19122` |

### Spring Boot to C#

The [C# store example](spring-boot-csharp/README.md) keeps the Spring Boot
web service and moves the customer table into a .NET process.

| Service | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `customer-web` | JVM / Spring Boot | web UI and HTTP API | `8081` | `127.0.0.1:19141` |
| `customer-store-csharp` | C# / .NET | headless in-memory customer table | none | `127.0.0.1:19142` |

This scenario proves the published `CoAkka.Runtime` NuGet package can
participate in the same Spring Boot web-to-store runtime path as Node.js and
Go, without adding a C# store REST API.

### Spring Boot to Multiple Node.js Services

The [Node.js store and audit example](spring-boot-nodes/README.md) connects
the Spring Boot web service to a store that sends events to an audit receiver.

| Service | Language | Role | HTTP | Runtime endpoint |
| --- | --- | --- | --- | --- |
| `customer-web` | JVM / Spring Boot | web UI and HTTP API | `8081` | `127.0.0.1:19131` |
| `customer-store-node` | Node.js | headless authoritative customer table | none | `127.0.0.1:19132` |
| `customer-audit-node` | Node.js | headless mutation event receiver | none | `127.0.0.1:19134` |

Flow:

1. `customer-web` sends create/update/delete to `customer-store-node`.
2. `customer-store-node` replies to the original request.
3. `customer-store-node` also emits a typed audit event to
   `samples.customer.audit`.
4. Store and audit logs show the headless services receiving runtime work.

## Browser Walkthrough

The browser story should be identical across topologies:

1. Open the web service page.
2. Read the process strip: Browser HTTP reaches only the web-facing service;
   store traffic is CoAkka message/reply.
3. Create a customer named `Ada Lovelace`.
4. Edit the tier from `silver` to `gold`.
5. Delete the customer.
6. Watch the customer table and runtime counters update on the single UI.
7. Trigger one missing-route action and verify the deadletter diagnostic.

## Headless Smoke Shape

Run these commands in a second terminal after starting the Spring Boot
registry app. For Quarkus, change the port to 8083. The older Spring Boot
launchers use 8081. Confirm the app you started is listening before sending
customer data.

```sh
customers=http://127.0.0.1:8082/api/customers
curl -sS -X POST "$customers" \
  -H 'Content-Type: application/json' \
  -d '{"id":"cust-001","name":"Ada Lovelace","email":"ada@example.com","tier":"silver","notes":"smoke"}'

curl -sS -X PUT "$customers/cust-001" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Ada Lovelace","email":"ada@example.com","tier":"gold","notes":"updated"}'

curl -sS "$customers"

curl -sS -X DELETE "$customers/cust-001"
```

Each mutation returns `ACCEPTED`. The list shows the updated tier `gold`
before deletion. Check the browser diagnostics separately for delivery
counters and the intentional route miss.

## Implementation Order

1. Spring Boot single-process customer CRUD.
2. Spring Boot starter same-process customer CRUD.
3. Quarkus same-process customer CRUD.
4. Kotlin desktop in-app customer CRUD.
5. Python desktop in-app customer CRUD.
6. Spring Boot to Spring Boot customer CRUD.
7. Spring Boot to Node.js customer store.
8. Spring Boot to Go customer store.
9. Spring Boot to multiple Node.js services with audit fan-out.

The single-process scenario owns the happy-path UI and HTTP contract. Later
scenarios should reuse that contract and change only the store
implementation/topology.

# Using an AI assistant with CoAkka

Start with what crosses the boundary. “Send a request in Python” could
mean calling a URL or asking a named worker to do something. If the
destination is unclear, ask for an example request and its intended reply
before choosing a package.

| What the application needs | Where to start | What to verify |
| --- | --- | --- |
| Serve an API or files, call a URL, stream an HTTP response or handle a WebSocket | [CoAkka HTTP Runtime](../coakka-http-runtime/guides/ai-assisted-integration.md) | Method, URL, negotiated protocol, status and body or frames at the client |
| Call a named handler, publish an event or transfer data between Runtime peers | [CoAkka Runtime](../coakka-runtime/guides/ai-assisted-integration.md) | Target, handler, reply or delivery failure, and the selected lane's completion rules |
| Record an application event and observe logging pressure | [CoAkka Logger](../coakka-logger/guides/ai-assisted-integration.md) | Accepted and refused writes, queue reads, sink results and close |
| Expose an HTTP endpoint backed by a named worker | [Python](#one-process-with-python), [Node.js](#one-process-with-nodejs) or [Checkout](#nodejs-with-a-python-worker) | HTTP response, worker outcome and the application's mapping between them |

Each product works independently. A web handler can call ordinary local
application code. Add Runtime when the application actually needs a named
worker or another Runtime capability.

## Before generating code

1. Pick the product, language, OS and CPU. Find the exact install command in
   [current packages](current-packages.md). Use the package's own release
   notes for its Core version and platform evidence.
2. Open the linked sample in [coakka-samples](https://github.com/phuong-tran/coakka-samples).
   Check its manifest, lockfile where present, imports and shutdown path.
   [coakka-publish](https://github.com/phuong-tran/coakka-publish) owns the
   published packages, SDK downloads and checksums. Keep archived examples
   with the versions they actually use.
3. Match the requested feature to the selected language and version. Use
   a runnable example or a documented API in that exact package. If only a
   design or another language's implementation is available, give pseudocode
   and identify the missing evidence.
4. Show the working directory, prerequisites, command, expected result,
   one failure case and cleanup. State which steps you ran. A package
   containing a native library establishes packaging, while a platform
   execution claim needs a run on that platform.

## Two different requests in Rust

From the root of a [Samples checkout](https://github.com/phuong-tran/coakka-samples),
choose the command that matches the caller.

| Caller | Command | Observable result |
| --- | --- | --- |
| A browser or curl calls `GET /hello` | `bash run.sh coakka-http-runtime rust` | [Send an HTTP request](../coakka-http-runtime/guides/ai-assisted-integration.md#verify-one-request) and check for HTTP 200 and `hello`. |
| The program calls its local `greeting` handler | `bash run.sh coakka-runtime rust` | The [Runtime example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/rust/registry-basic/README.md) prints `{"message":"hello"}` and exits. |

## Combine products when the application needs both

### CSharp Stock API

The [C# Stock API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-csharp/README.md)
is in preparation. Start with the [C# NuGet example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/csharp/registry-basic/README.md)
for a local request and reply. See [current packages](current-packages.md)
for the HTTP Runtime, Runtime and Logger coordinates.

### One process with Python

Use the [Python Stock API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md)
to run all three products without Node.js. Choose standard CPython 3.11
or later. The distribution names differ from the Python imports.

| Install from PyPI | Import from | Calls used here |
| --- | --- | --- |
| `coakka-http-runtime-python==2.5.1` | `coakka_http` | `Builder.post`, `Response.text` |
| `coakka-runtime-python==3.4.1` | `coakka_v2_connector` | `RuntimeHost.start`, `register_payload_handler`, `ask_payload` |
| `coakka-logger==1.2.2` | `coakka_logger` | `Logger.start`, `info`, `poll`, `stats` |

From the Samples root on macOS or Linux, run

```sh
cd coakka-runtime/scenarios/stock-api-python
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python stock.py
.venv/bin/python test_stock.py
```

See the [PowerShell commands](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md#run-and-check-the-result)
for Windows. The Python and Node.js examples both return 200, 404, 200
and 200. Match the records to requests 1, 2 and 4. Only
`CoakkaLoggerStatus.QUEUE_FULL` counts as a full queue. After HTTP
drains, read the remaining records and counters, close Runtime, then close
Logger. The [optional comparison](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md#compare-with-nodejs)
checks both programs in order, including correlation IDs.

For a [missing route](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/python/deadletter/README.md),
use `bash run.sh coakka-runtime python deadletter` from the Samples root.
Look for `ROUTE_MISS` and one matched deadletter. An unknown SKU in the
Stock API gets a normal worker reply.

### One process with Node.js

Start with the [Stock API](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-node/README.md)
for all three products in one terminal. From the Samples root with Node.js
22 or later and npm, run

```sh
cd coakka-runtime/scenarios/stock-api-node
npm ci
npm start
npm test
```

HTTP Runtime receives `POST /stock`. Runtime calls the local
`inventory.lookup` worker. Logger accepts three of four records.
Match the `LOG` IDs to replies 1, 2 and 4. The third request succeeds
while the queue is full. The program exits on its own.

### Node.js with a Python worker

In [Checkout](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products),
Node.js accepts `POST /api/quote` through HTTP Runtime. Its handler makes one
Runtime call to `samples.order.quote`. Python owns pricing. Node.js chooses
the HTTP status and records the request ID through Logger.

Follow the sample's setup and start Python pricing. In a separate terminal
in the Checkout directory, run `node coakka-edge.mjs`. The supplied cart
returns 200, an unknown SKU returns 422, and a missing or slow worker
returns 503. These mappings belong to this application.

Press Ctrl+C in Node first. Checkout drains HTTP handlers, reads up to
128 log records and the counters, closes its Runtime caller, closes Logger
and prints the report. Stop Python, then run `npm run test:checkout-api`.
For a service that stays up, [choose a continuous log consumer](../coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).

## Prompt for a code review

```text
Review <operation> on <language, OS and CPU>. Start at docs/common/ai-assistants.md.
Name the products and exact packages in use. Trace one successful request
and one failure from the caller to the observed result and cleanup.
Show where the application owns the decision. Cite the relevant sample,
release record and API. Separate what you ran from what you inferred.
```

Choose the checklist for each part of the application.

- [Runtime architecture and delivery](../coakka-runtime/guides/ai-reviewer-onboarding.md)
- [HTTP services and outbound requests](../coakka-http-runtime/guides/ai-assisted-integration.md#review-an-http-service)
- [Logger admission, output and shutdown](../coakka-logger/guides/ai-assisted-integration.md#review-a-logger-integration)

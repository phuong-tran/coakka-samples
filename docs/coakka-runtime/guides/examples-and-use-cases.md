# Runtime Examples And Use Cases

**Choose what you want to build, then open its runnable code.**

Start with a local handler or [connect two processes](#work-across-processes-and-languages).
The [shared scenario coverage](https://github.com/phuong-tran/coakka-samples/blob/main/SCENARIOS.md)
shows which examples you can run across languages and products.

## Start in your language

[First-run examples](../getting-started.md) cover Node.js, Bun, Electron,
Python, C#, Kotlin, Java, Go and Swift. Each README names the pinned package,
prerequisites, run command, expected result and close behavior. See the
[current package ledger](../../common/current-packages.md) for release versions.

## Try a business operation

| Build or learn | Language | Package path | Open |
| --- | --- | --- | --- |
| Create a customer through a local handler | Node.js | Runtime 3.4.1 from npm | [Run without cloning Samples](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-runtime/guides/first-npm-smoke.md) |
| Create, list, update and delete customers in a browser | Kotlin on Spring Boot or Quarkus | Runtime and framework adapter 3.4.1 from Maven Central | [Framework first run](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/scenarios/customer-crud/framework-registry) |
| Send work from a desktop window to the main process | Electron | Runtime 3.4.1 from npm | [Desktop first run and source](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/electron/registry-basic) |

The customer stores are in-memory teaching examples. The application owns its
data, validation and HTTP response. Add your own persistence and business rules
when integrating the pattern.

## Work across processes and languages

These examples use published Runtime 3.4.1 connectors over TCP loopback on
one computer. Start the Python worker in one terminal and the caller in
another. No containers or private packages are needed.

| Example | What to run | What to check |
| --- | --- | --- |
| [Stock lookup across ten hosts](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-check/README.md) | Start locally, then choose a caller and worker. Swap languages without changing the request. | Check a known item and an unknown item. Compare a missing route, a stopped worker and a delayed reply. |
| [Node.js checkout to Python pricing](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/order-quote-node-python/README.md) | Start the pricing service and run `npm run web` for the browser or `npm run quote` for one CLI request. | Python returns a USD 48.00 quote for the sample basket. Change quantities to see when shipping becomes free. |
| Stock API in [Swift](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-swift/README.md), [Bun](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-bun/README.md), [Rust](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-rust/README.md), [C and C++](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-native/README.md), [Go](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-go/README.md), [Java](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-java/README.md), [Kotlin](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-kotlin/README.md), [C#](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-csharp/README.md), [Python](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md) or [Node.js](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-node/README.md) | Install the pinned packages for one language or [compare all eleven hosts](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/stock-api-python/README.md#compare-all-eleven-hosts). | The worker answers all four requests. Match log IDs 1, 2 and 4. Run `--failures` for 413, 503 and recovery to 200. |
| [Checkout API with HTTP Runtime, Runtime and Logger](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products) | Keep Python running. Stop the browser server before starting `node coakka-edge.mjs` on the same port. Send `POST /api/quote` through HTTP Runtime 2.5.1. | A quote returns HTTP 200, an unknown product returns 422 and a stopped worker results in 503. Match the response's `x-correlation-id` to the Node.js record from Logger 1.2.7 on shutdown. |
| [Python inference from Go or Kotlin/JVM](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/scenarios/python-inference/README.md) | Start the classification worker and choose either caller. The worker uses a deterministic rule, so no model download is required. | The default request to `ai.classify` returns `billing`. Try a stopped worker and a short deadline to see how a request can fail while work is still in progress. |

![Node–Python web demo: edit the basket on the left and read Python's quote on the right.](../assets/node-python-order-quote-web.png)

## Explore other deployments and older packages

- The [customer scenario catalog](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/scenarios/customer-crud)
  separates the published 3.4.1 framework build from older desktop and
  cross-process examples. The private `framework-candidate` build requires
  local 3.0.0 artifacts.
- [Node.js web to Python store](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/containers/node-python)
  uses historical 1.x images with Docker or Podman.
- The [two-machine Linux walkthrough](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-runtime/guides/two-machine-linux.md)
  describes a web process and store on separate hosts. Follow its package
  and network requirements.

## Add a capability when you need it

| Need | Guide and code | Scope |
| --- | --- | --- |
| Transfer a file | [File transfer](runtime-file-transfer.md) | Choose the exact package/example version named by the guide. |
| Send a sequence of data | [Streaming](runtime-streaming.md) | Read the example's lifetime and close requirements. |
| Deliver a file to several owners | [Go file fanout](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/go/replica-file-fanout) | Private candidate. Requires the exact local Go module listed in the sample. |
| Raspberry Pi camera or Android integration | [Edge and device examples](../previews/edge-iot-android.md) | Device-specific prerequisites; Android remains preview. |
| Build an HTTP endpoint | [HTTP Runtime](../../coakka-http-runtime/getting-started.md) | Separate product and version; choose its language guide. |
| Record application logs | [Logger](../../coakka-logger/README.md) | Separate product and version; choose its language guide. |

## Move from sample to application

Use the [integration guide](runtime-integration-guide.md) to map the pattern to
your host language. Then read [defaults and monitoring](../operations/runtime-monitoring.md)
and [production readiness](../operations/production-readiness.md) for operation.

[First run](../getting-started.md) · [Runtime documentation](../README.md).

# CoAkka Runtime Samples

[Choose your language](#first-run-choose-your-language) · [Use cases](#choose-a-use-case) · [Shared scenario coverage](../SCENARIOS.md) · [Addons](#runtime-addons) · [Documentation](../docs/coakka-runtime/README.md) · [Packages](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/README.md) · [All products](../README.md)

**Application-owned work across languages and processes.**

CoAkka Runtime delivers requests and events to named targets and matches
replies to their callers.
In the [order quote example](scenarios/order-quote-node-python/README.md),
Node.js sends a basket to `samples.order.quote`. Python calculates the price
and Runtime returns the reply. Start with one local example in your language,
then try a two-process application.

Read [the CoAkka story](../docs/coakka-runtime/explanation/coakka-story.md) for
why the work belongs to the application. The normal connector package includes
its matching native Runtime; no separate Core installation is needed.

## Languages, frameworks and desktop apps

Runtime integrations include **JavaScript and TypeScript (Node.js / Bun),
Python, Java, Kotlin, C#, Go, Swift and Rust**. Framework adapters support
**Spring Boot** and **Quarkus**. Desktop apps can use **Electron** or
**Tauri**. The language table below
leads to the current first runs.

Cargo installs Core 3.4 with the Rust connector and Tauri adapter.
C/C++ and Zig have version-specific source or SDK guides. Android and Mojo remain previews.

## First run: choose your language

[Get the Samples checkout](../docs/coakka-runtime/getting-started.md#get-the-examples)
and run one command from its root. The example sends a request to a local
handler, checks its reply and closes Runtime. The linked guides give
prerequisites, source and expected output. Rust and Tauri use **3.4.2** and
the other first runs use **3.4.1**. Each includes **Core 3.4**.

| Application and guide | Command from the Samples root |
| --- | --- |
| [Swift](swift/registry-basic/README.md) | `bash run.sh coakka-runtime swift` |
| [Node.js](node/registry-basic/README.md) | `bash run.sh coakka-runtime node` |
| [Bun](bun/registry-basic/README.md) | `bash run.sh coakka-runtime bun` |
| [Electron desktop app](electron/registry-basic/README.md) | `bash run.sh coakka-runtime electron` |
| [Python](python/registry-basic/README.md) | `bash run.sh coakka-runtime python` |
| [C#](csharp/registry-basic/README.md) | `bash run.sh coakka-runtime csharp` |
| [Kotlin](jvm/registry-basic/README.md#kotlin) | `bash run.sh coakka-runtime kotlin` |
| [Java](jvm/registry-basic/README.md#java) | `bash run.sh coakka-runtime java` |
| [Go](go/registry-basic/README.md) | `bash run.sh coakka-runtime go` |
| [Rust](rust/registry-basic/README.md) | `bash run.sh coakka-runtime rust` |
| [Tauri command without a window](tauri/registry-basic/README.md) | `bash run.sh coakka-runtime tauri` |

These commands select `registry-basic`. For example, the Swift project
prints `accepted-hello`. Only add `basic` for a separate example.
For Swift, Node.js, Bun, Electron, Go and C# it selects a **private
candidate**. For Rust, `rust basic` selects the older source archive. Run
`bash run.sh coakka-runtime help` to see the explicit commands.

For Spring Boot or Quarkus, start with the
[framework customer application](scenarios/customer-crud/framework-registry/README.md).

## Choose a use case

These examples use the published Runtime 3.4.1 packages. For either pricing
example, start Python first, then choose the Node.js command in a second
terminal. The browser and API servers both default to port 8080.

| Example | What to try |
| --- | --- |
| [Warehouse operations](scenarios/operations/README.md) | Send a stock notification, route to two replicas, replace a route, verify a file and cancel a stream. The guide identifies which programs need a peer to change routes. |
| [Stock check in any two languages](scenarios/stock-check/README.md) | Check two items locally, switch to TCP, swap caller and worker, then try a route miss, a stopped worker and a delayed reply. |
| [Order quote from Node.js to Python](scenarios/order-quote-node-python/README.md) | Edit a browser basket with `npm run web` or use `npm run quote` for one request. The sample cart totals USD 48.00. |
| Stock API in [Swift](scenarios/stock-api-swift/README.md), [Bun](scenarios/stock-api-bun/README.md), [Rust](scenarios/stock-api-rust/README.md), [C and C++](scenarios/stock-api-native/README.md), [Go](scenarios/stock-api-go/README.md), [Java](scenarios/stock-api-java/README.md), [Kotlin](scenarios/stock-api-kotlin/README.md), [C#](scenarios/stock-api-csharp/README.md), [Python](scenarios/stock-api-python/README.md) or [Node.js](scenarios/stock-api-node/README.md) | Send four HTTP requests to a local inventory worker. Match the three accepted records to responses and check which log write the full queue refused. |
| [Checkout API with all three products](scenarios/order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products) | Start Python pricing and run `node coakka-edge.mjs`. HTTP Runtime 2.5.1 accepts `POST /api/quote`, Runtime calls Python and Logger 1.2.7 records the outcome. Match the response ID to the Node.js log on shutdown. |
| [Rust Checkout to Python Billing](scenarios/rust-python-billing-quote/README.md) | Call `billing.quote` directly or through the [Rust HTTP edge](scenarios/rust-python-billing-quote/README.md#rust-http-edge). Restart Python and check a late reply. |
| [Python inference from Go or Kotlin/JVM](scenarios/python-inference/README.md) | Ask `ai.classify` about an invoice. A simple rule returns `billing` without a model download. Then try a stopped worker or a short deadline. |
| [Spring Boot or Quarkus customer app](scenarios/customer-crud/framework-registry/README.md) | Create, update, list and delete customers through local handlers using Maven Central packages. |
| [Node.js customer operation](../docs/coakka-runtime/guides/first-npm-smoke.md) | Create a customer in one process without cloning this repository. |
| [Electron desktop app](electron/registry-basic/README.md) | Send work from a window through the main process. |

See [examples and use cases](../docs/coakka-runtime/guides/examples-and-use-cases.md)
for file transfers, streams, devices and older demonstrations. Launchers
marked **private candidate** require specific local packages. You can run
every example in the table using public packages.

## Other languages and evaluations

Use the [standalone Core 3.4 SDK](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/native/README.md) from `coakka-publish` for C/C++
or direct C ABI work. Verify the archive checksum before building.
`bash run.sh coakka-runtime native` runs both the C and C++ examples.
For Zig or Mojo, follow the source archive setup in the guide before running
`bash run.sh coakka-runtime zig` or `bash run.sh coakka-runtime mojo`.

| Application | Current first run |
| --- | --- |
| C or C++ | [Core 3.4 native SDK example](native/README.md) |
| Rust (legacy) | [3.3.2 source archive example](rust/README.md) |
| Tauri (legacy) | [3.3.2 source archive examples](tauri/README.md#legacy-archive-examples) |
| Zig | [3.3.1 source archive example](zig/README.md) |
| Android preview | [3.3.1 AAR integration recipe](android/README.md) |
| Mojo preview | [3.3.1 source archive example](mojo/README.md) |

The [archived Samples snapshot](https://github.com/phuong-tran/coakka-samples/tree/d401e4a62359dcf245ffda093f2cbea21fe5f39a/runtime)
and [historical evaluation guides](../docs/coakka-runtime/previews/README.md)
preserve older sample and package pairings.

The [Node-to-Python container demo](containers/node-python/README.md) uses
historical 1.x images. It demonstrates two processes but is not the current
registry installation path. [RPi camera](demos/rpi-camera/README.md) and other device
examples have their own hardware and package requirements.

## Runtime addons

**Runtime addons** add optional capabilities around CoAkka Runtime. The released
**Artifact Source Addons** obtain and verify files from external sources before
Runtime transfers those files between application peers.

For example, acquire an exact model file from **S3/MinIO** or **Hugging Face Hub**,
verify it, then deliver it to the worker that needs it. Other provider guides
cover HTTPS, SFTP, cloud storage and local files.

Current addon packages expose a **native C interface**. Each addon has its own
version, supported platforms and Runtime compatibility; high-level language
addon bindings are not currently released. Add only the capability you need.

[Understand the workflow](../docs/coakka-runtime/guides/runtime-addons.md) ·
[Choose a provider example](addons/README.md) ·
[Package and compatibility catalog](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/addons/README.md).

## Runtime companion tools

- [CoAkka Runtime Client](../docs/coakka-runtime/operations/coakka-runtime-client.md)
  — published command `coakka-client`: try requests from a terminal or script.
- [CoAkka Runtime Inspect](../docs/coakka-runtime/operations/coakka-runtime-inspect.md)
  — published command `coakka-runtime-inspect`: explore Runtime facts and try
  a request in a browser.

The tool guides keep their own release and inspection scope. Their version is
independent of the connector package selected for your application.

## Put the pattern in your application

- [Integration guide](../docs/coakka-runtime/guides/runtime-integration-guide.md).
- [Defaults and monitoring](../docs/coakka-runtime/operations/runtime-monitoring.md).
- [Runtime changelog and migration](../docs/coakka-runtime/CHANGELOG.md).
- [Current packages](../docs/common/current-packages.md) and [platform requirements](../docs/coakka-runtime/reference/runtime-package-platform-evidence.md).

[Runtime documentation](../docs/coakka-runtime/README.md) · [All products](../README.md).

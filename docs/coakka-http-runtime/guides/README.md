# CoAkka HTTP Runtime guides

[AI-assisted HTTP integration and review](ai-assisted-integration.md)

[Choose your language and send a first request](../getting-started.md).
The [protocol exercises](http-versions/README.md) show HTTP/1.1, HTTP/2
and HTTP/3. The connector examples use **2.5.1** and include
[MultiProtocol](http-versions/multi.md). The [C and C++ listeners](../../../coakka-http-runtime/protocol-listeners/README.md#c-and-c)
use **SDK 2.5.0** and support the same four modes.

## Build an application

- [Customer CRUD](../../../coakka-http-runtime/customer-crud/README.md) shows JSON validation, storage and shutdown on all ten hosts.
- [C#](../../../coakka-http-runtime/protocol-listeners/README.md#c) and [Swift](../../../coakka-http-runtime/protocol-listeners/README.md#swift) show how to receive a request, send a response and drain a listener.
- [HTTP Runtime Inspect](../../../coakka-http-runtime/inspect/README.md) lets you try a Node.js route and export OpenAPI.
- [Order Quote](../../../coakka-runtime/scenarios/order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products) uses the optional `checkout-api` command to connect a Node.js HTTP handler to Python pricing.
- [Raspberry Pi camera](../../../coakka-runtime/demos/rpi-camera/README.md#build-from-public-source) uses HTTP SDK 2.5.0 for the local preview and WebSocket controls in the 1.1.3 source build.
- [File delivery](file-delivery.md) covers downloads and uploads.

## Archived feature applications

These language guides include recipes for the **1.0.0** archives. Use the
package and imports listed for each recipe.

[C11](../c/integration.md) · [C++20](../cpp/integration.md) ·
[Go](../go/integration.md) · [Kotlin and Java](../kotlin/integration.md) ·
[Python](../python/integration.md) · [TypeScript on Node.js and Bun](../typescript/integration.md)

[HTTP documentation](../README.md) · [Sample index](../../../coakka-http-runtime/README.md)

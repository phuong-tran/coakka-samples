# Sample coverage by language

Start with [HTTP Runtime](coakka-http-runtime/README.md) or [Runtime](coakka-runtime/README.md).
Each row describes one exercise. **Source** opens its entry point. A named role
or feature covers only that part of the exercise. A dash means the catalog has
no current example for the full exercise. It says nothing about API support.
This is a source inventory. A link does not certify execution on any platform.

## HTTP Runtime 2.5.1 · SDK 2.5.0

| ID | Exercise | C | C++ | Go | Java | Kotlin | Python | Node.js | Bun | C# | Swift |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H01 | HTTP/1.1, HTTP/2, HTTP/3 and MultiProtocol | [Source](coakka-http-runtime/protocol-listeners/server.c) | [Source](coakka-http-runtime/protocol-listeners/server.cpp) | [Source](coakka-http-runtime/protocol-listeners/go/main.go) | [Source](coakka-http-runtime/protocol-listeners/Server.java) | [Source](coakka-http-runtime/protocol-listeners/Server.kt) | [Source](coakka-http-runtime/protocol-listeners/server.py) | [Source](coakka-http-runtime/protocol-listeners/server.mjs) | [Source](coakka-http-runtime/protocol-listeners/server.mjs) | [Source](coakka-http-runtime/protocol-listeners/csharp/Program.cs) | [Source](coakka-http-runtime/protocol-listeners/swift/Sources/Server/main.swift) |
| H02 | Customer JSON API and validation | [Source](coakka-http-runtime/customer-crud/native/server.c) | [Source](coakka-http-runtime/customer-crud/native/server.cpp) | [Source](coakka-http-runtime/customer-crud/go/main.go) | [Source](coakka-http-runtime/customer-crud/java/src/main/java/CustomerApi.java) | [Source](coakka-http-runtime/customer-crud/kotlin/src/main/kotlin/CustomerApi.kt) | [Source](coakka-http-runtime/customer-crud/python/server.py) | [Source](coakka-http-runtime/customer-crud/node/server.mjs) | [Source](coakka-http-runtime/customer-crud/node/server.mjs) | [Source](coakka-http-runtime/customer-crud/csharp/Program.cs) | [Source](coakka-http-runtime/customer-crud/swift/Sources/CustomerApi/main.swift) |
| H03 | SQLite persistence across restart | [Source](coakka-http-runtime/customer-crud/native/server.c) | [Source](coakka-http-runtime/customer-crud/native/server.cpp) | [Source](coakka-http-runtime/customer-crud/go/main.go) | [Source](coakka-http-runtime/customer-crud/java/src/main/java/CustomerApi.java) | [Source](coakka-http-runtime/customer-crud/kotlin/src/main/kotlin/CustomerApi.kt) | [Source](coakka-http-runtime/customer-crud/python/server.py) | [Source](coakka-http-runtime/customer-crud/node/server.mjs) | [Source](coakka-http-runtime/customer-crud/node/server.mjs) | [Source](coakka-http-runtime/customer-crud/csharp/Program.cs) | [Source](coakka-http-runtime/customer-crud/swift/Sources/CustomerApi/main.swift) |
| H04 | Static frontend and API | — | [Camera](coakka-runtime/demos/rpi-camera/src/stream_lane_camera_web_gateway.cc) | — | — | — | — | — | — | — | — |
| H05 | Upload and download | — | — | — | — | — | — | — | — | — | — |
| H06 | SSE, WebSocket and disconnect | — | [Camera](coakka-runtime/demos/rpi-camera/src/stream_lane_camera_web_gateway.cc) | — | — | — | — | — | — | — | — |
| H07 | Outbound HTTP and upstream failure | — | — | — | — | — | — | — | — | — | — |
| H08 | TLS, client certificates and rotation | [TLS](coakka-http-runtime/protocol-listeners/server.c) | [TLS](coakka-http-runtime/protocol-listeners/server.cpp) | [TLS](coakka-http-runtime/protocol-listeners/go/main.go) | [TLS](coakka-http-runtime/protocol-listeners/Server.java) | [TLS](coakka-http-runtime/protocol-listeners/Server.kt) | [TLS](coakka-http-runtime/protocol-listeners/server.py) | [TLS](coakka-http-runtime/protocol-listeners/server.mjs) | [TLS](coakka-http-runtime/protocol-listeners/server.mjs) | [TLS](coakka-http-runtime/protocol-listeners/csharp/Program.cs) | [TLS](coakka-http-runtime/protocol-listeners/swift/Sources/Server/main.swift) |
| H09 | Health, monitoring and Inspect | — | — | — | — | — | — | [Inspect](coakka-http-runtime/inspect/inspect-demo.mjs) | — | — | — |
| H10 | Live route updates | — | — | — | — | — | — | — | — | — | — |
| H11 | Overload and graceful shutdown | [Body limit](coakka-http-runtime/customer-crud/native/server.c) | [Body limit](coakka-http-runtime/customer-crud/native/server.cpp) | [Body limit](coakka-http-runtime/customer-crud/go/main.go) | [Body limit](coakka-http-runtime/customer-crud/java/src/main/java/CustomerApi.java) | [Body limit](coakka-http-runtime/customer-crud/kotlin/src/main/kotlin/CustomerApi.kt) | [Body limit](coakka-http-runtime/customer-crud/python/server.py) | [Body limit](coakka-http-runtime/customer-crud/node/server.mjs) | [Body limit](coakka-http-runtime/customer-crud/node/server.mjs) | [Body limit](coakka-http-runtime/customer-crud/csharp/Program.cs) | [Body limit](coakka-http-runtime/customer-crud/swift/Sources/CustomerApi/main.swift) |

## Runtime 3.4.1 · Core 3.4

| ID | Exercise | C | C++ | Go | Java | Kotlin | Python | Node.js | Bun | C# | Swift |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | Local request and reply | [Source](coakka-runtime/scenarios/stock-check/native/main.c) | [Source](coakka-runtime/scenarios/stock-check/native/main.cpp) | [Source](coakka-runtime/scenarios/stock-check/go/main.go) | [Source](coakka-runtime/scenarios/stock-check/java/src/main/java/StockCheck.java) | [Source](coakka-runtime/scenarios/stock-check/kotlin/src/main/kotlin/StockCheck.kt) | [Source](coakka-runtime/scenarios/stock-check/python/stock.py) | [Source](coakka-runtime/scenarios/stock-check/javascript/stock.mjs) | [Source](coakka-runtime/scenarios/stock-check/javascript/stock.mjs) | [Source](coakka-runtime/scenarios/stock-check/csharp/Program.cs) | [Source](coakka-runtime/scenarios/stock-check/swift/Sources/StockCheck/StockCheck.swift) |
| R02 | Two processes over TCP | [Source](coakka-runtime/scenarios/stock-check/native/main.c) | [Source](coakka-runtime/scenarios/stock-check/native/main.cpp) | [Source](coakka-runtime/scenarios/stock-check/go/main.go) | [Source](coakka-runtime/scenarios/stock-check/java/src/main/java/StockCheck.java) | [Source](coakka-runtime/scenarios/stock-check/kotlin/src/main/kotlin/StockCheck.kt) | [Source](coakka-runtime/scenarios/stock-check/python/stock.py) | [Source](coakka-runtime/scenarios/stock-check/javascript/stock.mjs) | [Source](coakka-runtime/scenarios/stock-check/javascript/stock.mjs) | [Source](coakka-runtime/scenarios/stock-check/csharp/Program.cs) | [Source](coakka-runtime/scenarios/stock-check/swift/Sources/StockCheck/StockCheck.swift) |
| R03 | Caller and worker in different languages | [Source](coakka-runtime/scenarios/stock-check/native/main.c) | [Source](coakka-runtime/scenarios/stock-check/native/main.cpp) | [Source](coakka-runtime/scenarios/stock-check/go/main.go) | [Source](coakka-runtime/scenarios/stock-check/java/src/main/java/StockCheck.java) | [Source](coakka-runtime/scenarios/stock-check/kotlin/src/main/kotlin/StockCheck.kt) | [Source](coakka-runtime/scenarios/stock-check/python/stock.py) | [Source](coakka-runtime/scenarios/stock-check/javascript/stock.mjs) | [Source](coakka-runtime/scenarios/stock-check/javascript/stock.mjs) | [Source](coakka-runtime/scenarios/stock-check/csharp/Program.cs) | [Source](coakka-runtime/scenarios/stock-check/swift/Sources/StockCheck/StockCheck.swift) |
| R04 | Publishing and receiving events | — | — | — | — | — | — | — | — | — | — |
| R05 | Route miss, stopped peer and deadline | [Source](coakka-runtime/scenarios/stock-check/native/main.c) | [Source](coakka-runtime/scenarios/stock-check/native/main.cpp) | [Source](coakka-runtime/scenarios/stock-check/go/main.go) | [Source](coakka-runtime/scenarios/stock-check/java/src/main/java/StockCheck.java) | [Source](coakka-runtime/scenarios/stock-check/kotlin/src/main/kotlin/StockCheck.kt) | [Source](coakka-runtime/scenarios/stock-check/python/stock.py) | [Source](coakka-runtime/scenarios/stock-check/javascript/stock.mjs) | [Source](coakka-runtime/scenarios/stock-check/javascript/stock.mjs) | [Source](coakka-runtime/scenarios/stock-check/csharp/Program.cs) | [Source](coakka-runtime/scenarios/stock-check/swift/Sources/StockCheck/StockCheck.swift) |
| R06 | Routing and replicas | — | — | — | — | — | — | — | — | — | — |
| R07 | Replacing a route snapshot | — | — | — | — | — | — | — | — | — | — |
| R08 | File transfer and integrity | — | — | — | — | — | — | — | — | — | — |
| R09 | Stream delivery and cancellation | — | [Camera](coakka-runtime/demos/rpi-camera/src/stream_lane_camera_web_demo.cc) | — | — | — | — | — | — | — | — |
| R10 | Pressure and shutdown diagnostics | [Pressure](coakka-runtime/native/pressure/main.c) | — | — | — | — | — | — | — | — | — |
| R11 | Multi-host deployment | — | — | — | — | — | — | — | — | — | — |

## Run a complete application

- [Customer CRUD](coakka-http-runtime/customer-crud/README.md) uses the same HTTP checks in memory and after a SQLite restart.
- [Stock check](coakka-runtime/scenarios/stock-check/README.md) lets any host act as the caller or worker. Check both directions and failure outcomes.
- [Checkout](coakka-runtime/scenarios/order-quote-node-python/README.md) connects Node.js and Python. Choose the checkout API to add HTTP Runtime and Logger.
- [Classification](coakka-runtime/scenarios/python-inference/README.md) includes a Go or Kotlin caller, a Python worker and a deadline test.
- [Camera](coakka-runtime/demos/rpi-camera/README.md) combines native streaming with a browser UI and needs Raspberry Pi hardware.

## Scope and checks

Node.js and Bun are separate hosts even when they share JavaScript or TypeScript source.
The [desktop, framework and version-specific examples](coakka-runtime/README.md) have
their own requirements. Historical exercises and private package checks stay
outside these tables. Only the public API of each released package applies.

With Python 3.11+, run `bash run.sh coverage --check` from the repository root to validate the index.
Use `bash run.sh coverage --require H01 H02 H03 R01 R02 R03 R05` to report every missing host in
those exercises. This stricter check also rejects partial entries.
Run `python3 matrix.py` inside customer-crud or stock-check after building all ten apps.

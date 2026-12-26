# Check stock from any of ten hosts

A store asks `inventory.stock` whether a product is available. Start with a
local handler, then run the store and inventory service in separate processes.
Change the caller or the service language without changing the request.

The connectors use Runtime **3.4.1**. C and C++ use the **Core 3.4** SDK.
All ten programs implement both roles. This exercise uses plain loopback TCP
for two processes on the same machine. It needs no broker or external store.

## Try Python and Node.js

Open two terminals in `coakka-runtime/scenarios/stock-check`. These commands
use macOS or Linux. Install CPython 3.11+ and Node.js 22+ with npm.

In terminal one, install the package, try local delivery and start a worker.

```sh
python3 -m venv python/.venv
python/.venv/bin/python -m pip install --only-binary=:all: -r python/requirements.txt
python/.venv/bin/python python/stock.py local
python/.venv/bin/python python/stock.py worker 19370
```

Wait for `READY 127.0.0.1:19370`. In terminal two, ask the Python worker
for two products.

```sh
npm ci --prefix javascript
node javascript/stock.mjs client 19370
```

The store checks both replies before printing `PASS stock`.

| Request bytes (UTF-8) | Reply bytes | Application result |
| --- | --- | --- |
| `sku:tea` | `available:7` | Seven units available |
| `sku:ink` | `unknown-sku` | A valid reply for an unknown item |

Press Enter in terminal one and wait for `STOPPED`. To reverse the roles,
run `node javascript/stock.mjs worker 19370` in terminal two and
`python/.venv/bin/python python/stock.py client 19370` in terminal one.

## Try the failure cases

Use the same commands with any program below. The sample owns stock
lookup. Core owns routing, delivery and request matching. The caller checks
the reply bytes or the reported failure and closes its host before success.

| Mode | Action and expected result |
| --- | --- |
| `local` | Register the handler in the calling process. Check both products and print `PASS stock`. |
| `worker PORT` | Serve requests until Enter or end of input. |
| `client PORT` | Route both requests to the worker and print `PASS stock`. |
| `miss` | Ask for the unconfigured target `inventory.missing`. Expect a route miss (reason 2) and `PASS miss`. |
| `unavailable PORT` | Stop the worker first. Observe a failed delivery or an expired wait and `PASS unavailable`. |
| `slow-worker PORT` | Print `HANDLING` and spend 1,200 ms in the handler to demonstrate a late reply. |
| `deadline PORT` | Ask the slow worker with a 350 ms request deadline. Expect a remote reply timeout or a caller timeout and `PASS deadline`. |

Regular calls allow 3 seconds. Some hosts wait longer than the request
deadline to receive the Core timeout reason. The worker can still be
processing when the caller's wait ends. A timeout alone cannot tell the
store whether an operation with side effects took place.

## Build the other programs

Start each block from the stock-check directory. Replace `local` with any
mode above. Use a free port between 1 and 65535.

### C and C++

Install the [native SDK 3.4](../../native/README.md), CMake 3.20+ and C11
and C++20 compilers. Set `sdk` to the absolute extracted SDK root.
The [C](native/main.c) and [C++](native/main.cpp) entry points share
[stock lookup and message checks](native/stock.c).

```sh
cmake -S native -B build -DCMAKE_PREFIX_PATH="$sdk"
cmake --build build
./build/stock-c local
./build/stock-cpp local
```

### Go

Use Go 1.22.12+ and a C compiler for the [Go program](go/main.go).

```sh
(cd go && go build -mod=readonly -o stock-go .)
./go/stock-go local
```

### Java and Kotlin

Use JDK 17 and Maven for [Java](java/src/main/java/StockCheck.java) and
[Kotlin](kotlin/src/main/kotlin/StockCheck.kt). Each project resolves
`io.github.phuong-tran.coakka:runtime:3.4.1`.

```sh
mvn -f java/pom.xml package
java -cp 'java/target/classes:java/target/dependency/*' StockCheck local
mvn -f kotlin/pom.xml package
java -cp 'kotlin/target/classes:kotlin/target/dependency/*' StockCheckKt local
```

### Bun

Use Bun 1.3.14+ and npm. Install once for both JavaScript hosts.
[The entry point](javascript/stock.mjs) selects the package for the running host.

```sh
npm ci --prefix javascript
bun javascript/stock.mjs local
```

### C#

Use the .NET 8 SDK and runtime with the [C# program](csharp/Program.cs).

```sh
dotnet build csharp -c Release
dotnet csharp/bin/Release/net8.0/StockCheck.dll local
```

### Swift

Follow the [Swift prerequisites](../../swift/registry-basic/README.md).
Build the [executable](swift/Sources/StockCheck/StockCheck.swift) with SwiftPM.

```sh
swift build --package-path swift -c release
swift/.build/release/StockCheck local
```

## Check the same behavior across languages

Use Python 3.11+ on macOS or Linux. [The runner](smoke.py) chooses a
loopback port, waits for readiness, verifies both replies, stops the
worker and checks a stopped peer. It also requires a slow worker to
report exactly one request in progress. Pass one command or two commands
separated by `--peer` to include both directions.

```sh
python3 smoke.py ./go/stock-go
python3 smoke.py python/.venv/bin/python python/stock.py --peer node javascript/stock.mjs
```

After building **all ten** programs as shown, run `python3 matrix.py`.
The [matrix](matrix.py) checks every caller against every worker, including
ten same-host pairs and 90 cross-host pairs. It also checks local delivery,
route miss, a stopped peer, a delayed reply and worker shutdown for each host.
A failed command stops the run.

# Check stock with three CoAkka products in one Python process

Send four local HTTP/1.1 requests, ask a named inventory worker for stock
and match the log records to their HTTP responses. Watch the third request
succeed while the logger is full, then see logging resume after one read.

## What you need

Use standard CPython 3.11 or later with `venv` and pip on a
[supported platform](../../../docs/common/current-packages.md). The
[requirements](requirements.txt) select three PyPI packages. Their wheels
supply the native libraries. The Python run needs one terminal.

| PyPI distribution | Module to import | Role |
| --- | --- | --- |
| `coakka-http-runtime-python==2.5.1` | `coakka_http` | Serve `POST /stock` on a loopback port chosen at startup. |
| `coakka-runtime-python==3.4.1` | `coakka_v2_connector` | Deliver a request to the local `inventory.lookup` handler and match its reply. |
| `coakka-logger==1.2.2` | `coakka_logger` | Accept or refuse a record and let the application read it. |

[stock.py](stock.py) starts all three products. Its client sends a SKU as
plain text with a 64-byte body limit. The HTTP handler makes one Runtime
call with a 1,000 ms deadline. The worker returns a quantity or `unknown`.
The handler maps these replies to HTTP 200 or 404 and maps a deadletter
or timeout to 503. Each log entry uses the response's `x-correlation-id`
as its `requestId`.

## Run and check the result

Start at the root of [coakka-samples](../../../README.md). On macOS or Linux, run

```sh
cd coakka-runtime/scenarios/stock-api-python
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python stock.py
.venv/bin/python test_stock.py
```

In Windows PowerShell, run

```powershell
cd coakka-runtime/scenarios/stock-api-python
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.venv\Scripts\python.exe stock.py
.venv\Scripts\python.exe test_stock.py
```

The queue holds two records. The example controls when the reader runs.

| Call | HTTP status and body | What happens to the record |
| --- | --- | --- |
| 1. tea | 200, `7` | Logger accepts the first record. |
| 2. ink | 404, `unknown` | The worker answered. The second record fills the queue. |
| 3. tea | 200, `7` | Logger reports `QUEUE_FULL`. The reader then takes record 1. |
| 4. tea | 200, `7` | Logger accepts the fourth record in the freed slot. |

The three `LOG` lines must match calls 1, 2 and 4. The program prints

```text
Logger emitted=3 delivered=3 dropped=1
```

A different Logger error propagates. [test_stock.py](test_stock.py) checks
the response bodies and status codes, unique IDs, log order, final counts
and a clean process exit.

## Rejection and recovery

Run the second scenario from the same example directory.

```sh
.venv/bin/python stock.py --failures
```

On Windows use `.venv\Scripts\python.exe stock.py --failures`.

A 65-byte body exceeds the 64-byte limit. Expect 413 before the handler
assigns an ID. The test route `/stock/missing` sends `tea` to an absent
Runtime target and returns 503 with `unavailable`. A final `/stock` call
returns 200 with `7`. The program checks one matched deadletter, one
matched reply and no pending requests. The final counters should read
`Logger emitted=2 delivered=2 dropped=0`.

[Compare C#, Python and Node.js](../stock-api-csharp/README.md#compare-all-three-languages)
to verify both scenarios and the IDs of the accepted records.

## Compare with Node.js

This optional check also requires Node.js 22 or later and npm. From the
Python example directory, install the [Node.js example](../stock-api-node/README.md)
and run both programs.

```sh
npm ci --prefix ../stock-api-node
.venv/bin/python test_stock.py --compare-node
```

On Windows, use `.venv\Scripts\python.exe` for the second command.
The check replaces each UUID with its request number before comparing
events. A record associated with the wrong response fails the check.

## Compare all six languages

Run this optional check with CPython 3.11+ and pip, Node.js 22+ and npm,
the .NET 8 runtime and an SDK of version 8 or later, JDK 17, Maven, Go 1.23+ and a C11 compiler for cgo.
Use Go 1.25.5+ on native Windows ARM64.
Use the same JDK for Maven and `java`. From the root of `coakka-samples`,
prepare [Java](../stock-api-java/README.md), [Kotlin](../stock-api-kotlin/README.md),
[C#](../stock-api-csharp/README.md), [Node.js](../stock-api-node/README.md),
[Go](../stock-api-go/README.md) and Python. Use Bash for the commands below.
If you already have HTTP SDK 2.5.0, skip installation and export its path.
If you built the Go bundle already, skip its packaging step.

```sh
bash scripts/install-go-http-sdk.sh "$HOME/coakka-http-sdk-2.5.0"
export COAKKA_HTTP_SDK="$HOME/coakka-http-sdk-2.5.0"
cd coakka-runtime/scenarios
bash stock-api-go/package.sh
mvn -f stock-api-java/pom.xml compile
mvn -f stock-api-kotlin/pom.xml compile
dotnet restore stock-api-csharp --locked-mode
dotnet build stock-api-csharp -c Release --no-restore
npm ci --prefix stock-api-node
cd stock-api-python
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python test_stock.py --compare-six
```

On Windows, use `py -3.11` to create the environment and
`.venv\Scripts\python.exe` in place of `.venv/bin/python`.
Use `--compare-java`, `--compare-kotlin` or `--compare-go` instead of
`--compare-six` to compare just that example with Python. Build only
the selected projects. For a relocated bundle, pass the executable path
after `--compare-go`.

Expect two `PASS` lines. [The check](test_stock.py) runs each program
twice, allowing 15 seconds per process. It maps each unique UUID to a
request number, then checks status codes, bodies, log order and IDs,
counters, empty standard error and a clean exit against the same expectations.

## Compare all eleven hosts

Start with the [six-host setup](#compare-all-six-languages). The full set
also needs [Swift](../stock-api-swift/README.md), [Bun](../stock-api-bun/README.md),
[Rust](../stock-api-rust/README.md) and [C and C++](../stock-api-native/README.md).
The common target is Apple silicon with macOS 26+ because of the native
Logger archive. Use Swift 6, Bun 1.3.14+, Cargo with Rust 1.77.2+,
CMake 3.24+, C11 and C++20. See each guide for tools and package sources.

From `coakka-runtime/scenarios` with the same Python environment, run the
additional setup once. Keep the verified HTTP SDK exported for the native
build, or let its build script download it.

```sh
swift build --package-path stock-api-swift --force-resolved-versions -c release
(cd stock-api-bun && bun install --frozen-lockfile)
bash stock-api-rust/prepare.sh
bash stock-api-native/build.sh
stock-api-python/.venv/bin/python stock-api-python/test_stock.py --compare-eleven
```

Expect one PASS for pressure and one for rejection and recovery. Each
child must exit within 15 seconds without writing to stderr. Resolve and
build dependencies before running the comparison. For a focused check,
use `--compare-swift`, `--compare-bun`, `--compare-rust` or
`--compare-native` (both C and C++). These options also work alongside
`--compare-six` on hosts where the selected examples are supported.
The original `--compare-all` remains an alias for `--compare-six`.

## Compare all five languages

To repeat the original Python, Node.js, C#, Java and Kotlin comparison,
follow the steps above without the Go SDK and packaging steps. From
`stock-api-python`, select those four peers explicitly.

```sh
.venv/bin/python test_stock.py --compare-node --compare-java --compare-kotlin --compare-csharp ../stock-api-csharp/bin/Release/net8.0/StockApi.dll
```

## Shutdown and next steps

The HTTP context drains handlers first. The program reads the remaining
records and counters, closes Runtime, then closes Logger. Remove `.venv`
and the optional `../stock-api-node/node_modules` to clean up.

For a long-running service, [plan a continuous log consumer](../../../docs/coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).
To see a missing route, run the [Python deadletter example](../../python/deadletter/README.md).
To move work to another process, try [Checkout](../order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products).

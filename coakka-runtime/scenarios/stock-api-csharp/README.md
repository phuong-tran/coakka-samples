# Check stock with three CoAkka products in one C# process

Run a local HTTP/1.1 client and listener in a single console application.
A named worker answers each stock question. Match the HTTP replies to
the accepted log records and see why the third request still succeeds
when the two slots in the log queue are full.

## What you need

Install the .NET 8 runtime and a .NET 8 or newer SDK on a
[supported host](../../../docs/common/current-packages.md). Check
`dotnet --list-sdks` and look for `Microsoft.NETCore.App 8.0.x` in
`dotnet --list-runtimes`. This project targets `net8.0`. A newer runtime
alone does not satisfy that target under the default roll-forward rules.

[StockApi.csproj](StockApi.csproj) pins the packages and
[packages.lock.json](packages.lock.json) records their content hashes.
NuGet supplies the native libraries for the host.

| NuGet package | Namespace | Job |
| --- | --- | --- |
| `CoAkka.Http.Runtime` 2.5.1 | `CoAkka.Http` | Receive a buffered `POST /stock` and send the HTTP response. |
| `CoAkka.Runtime` 3.4.1 | `CoAkka.Runtime` | Ask the local `inventory.lookup` worker and match the reply. |
| `CoAkka.Logger` 1.2.3 | `CoAkka.Logger` | Admit or refuse one record and let the application read it. |

## Run and check the result

From the [Samples root](../../../README.md), run these commands in a
shell or PowerShell. One terminal is enough.

```sh
cd coakka-runtime/scenarios/stock-api-csharp
dotnet restore --locked-mode
dotnet build -c Release --no-restore
dotnet bin/Release/net8.0/StockApi.dll
dotnet bin/Release/net8.0/StockApi.dll --failures
```

[Program.cs](Program.cs) registers the worker, opens a loopback listener
on an available port and drives one request at a time. The client posts
a plain-text SKU. [StockApi.cs](StockApi.cs) passes the buffered bytes
to `AskPayload` with a 1,000 ms deadline. The worker returns a quantity
or `unknown`. The HTTP handler chooses the status and uses the same UUID
in the `x-correlation-id` header and the record's `requestId` field.

| Call | Client receives | What happens to the log record |
| --- | --- | --- |
| 1. tea | 200, `7` | The first record enters the queue. |
| 2. ink | 404, `unknown` | The worker answered. This record fills the queue. |
| 3. tea | 200, `7` | `TryInfo` returns `false`. The reader then takes record 1. |
| 4. tea | 200, `7` | The fourth record takes the freed slot. |

Match the three `LOG` lines to replies 1, 2 and 4. Expect
`Logger emitted=3 delivered=3 dropped=1`. A different Logger error
propagates. A read establishes queue delivery, not durable storage.

## Rejection and recovery

The second run adds `POST /stock/missing` only for this check.

1. A 65-byte body exceeds the 64-byte limit. HTTP returns 413 before
   the handler assigns an ID, calls the worker or writes a log record.
2. The test route asks for `inventory.missing`. The application returns
   503 with `unavailable`. Runtime must report one route miss and one
   matched deadletter. A timeout alone cannot satisfy this check.
3. The next `tea` lookup returns 200 with `7`. Expect one matched reply,
   zero pending requests, two log IDs and `Logger emitted=2 delivered=2 dropped=0`.

## Compare all three languages

This optional test also needs standard CPython 3.11 or later with pip
and venv, plus Node.js 22 or later with npm. After the C# build, run
from the `stock-api-csharp` directory.

```sh
npm ci --prefix ../stock-api-node
cd ../stock-api-python
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python test_stock.py --compare-node --compare-csharp ../stock-api-csharp/bin/Release/net8.0/StockApi.dll
```

On Windows, use `py -3.11` to create the environment and
`.venv\Scripts\python.exe` in place of `.venv/bin/python`.
The [comparison](../stock-api-python/test_stock.py) runs both scenarios
for each language. It replaces each new UUID with its request number and
checks the order, bodies, status codes, log IDs, counters and clean exit.
Expect two `PASS` lines. Omit `--compare-node` to compare just C# and Python.

To include Go, Java and Kotlin, [compare all six languages](../stock-api-python/README.md#compare-all-six-languages).

## Shutdown and cleanup

The client allows four seconds per request. The application handles
requests inline, drains HTTP for up to five seconds, stops the listener
and reads the remaining records before disposing Runtime and then Logger.
Both runs exit on their own. See the [Logger guide](../../../docs/coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service)
for continuous consumption in a long-running service.

Remove the sample's `bin` and `obj` directories to clean up. If you ran
the comparison, remove the generated [Python](../stock-api-python/README.md)
`.venv` and [Node.js](../stock-api-node/README.md) `node_modules` directories.

[Compare all eleven hosts](../stock-api-python/README.md#compare-all-eleven-hosts)
to check the same HTTP responses, UUIDs, log order and recovery.

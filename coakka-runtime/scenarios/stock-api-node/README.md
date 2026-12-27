# Check stock with three CoAkka products in one Node.js process

Run a local HTTP/1.1 client and server, call a named inventory worker and
match each accepted log record to an HTTP response. Four calls show what
happens when the logger fills up and when a reader makes space again.

## What you need

Use Node.js 22 or later with npm on a [supported host](../../../docs/common/current-packages.md).
The [manifest](package.json) and [lockfile](package-lock.json) select
`coakka-http-runtime-node@2.5.1`, `coakka-runtime-node@3.4.1` and
`coakka-logger-node@1.2.7`. All three packages include their native libraries.
One terminal is enough.

[stock.mjs](stock.mjs) passes the Node modules to the [application](application.mjs)
shared with [Bun](../stock-api-bun/README.md). It registers `inventory.lookup` locally, opens a loopback
listener on an available port and sends four `POST /stock` requests. The
request body is a plain-text SKU with a 64-byte limit. The handler asks
Runtime once with a 1,000 ms deadline. The worker returns a quantity or
`unknown`. The handler chooses HTTP 200 or 404, or 503 on a Runtime
deadletter. It uses the same ID for the response header `x-correlation-id`
and the log field `requestId`.

## Run and check the result

From the root of [coakka-samples](../../../README.md), run

```sh
cd coakka-runtime/scenarios/stock-api-node
npm ci
npm start
npm test
```

Look for four `HTTP` lines. Each has a different ID. The queue has two
slots and the example controls exactly when its single reader runs.

| Call | HTTP status and body | What happens to the record |
| --- | --- | --- |
| 1. tea | 200, `7` | Accepted into the first slot. |
| 2. ink | 404, `unknown` | Accepted into the second slot. The worker answered. |
| 3. tea | 200, `7` | The queue is full. Logger refuses this record. The reader then takes record 1. |
| 4. tea | 200, `7` | Accepted into the freed slot. |

The three `LOG` lines carry the IDs from calls 1, 2 and 4. Expect the final line

```text
Logger emitted=3 delivered=3 dropped=1
```

[stock.test.mjs](stock.test.mjs) runs the program as a child process and
checks the four replies, the three matching IDs, the counters and a clean
exit. If the third ID appears in the log, check whether a reader ran early.

## Rejection and recovery

Run the second scenario from the same example directory.

```sh
node stock.mjs --failures
```

A 65-byte body exceeds the 64-byte limit. Expect 413 before the handler
assigns an ID. The test route `/stock/missing` sends `tea` to an absent
Runtime target and returns 503 with `unavailable`. A final `/stock` call
returns 200 with `7`. The program checks one matched deadletter, one
matched reply and no pending requests. The final counters should read
`Logger emitted=2 delivered=2 dropped=0`.

[Compare C#, Python and Node.js](../stock-api-csharp/README.md#compare-all-three-languages)
to verify both scenarios and the IDs of the accepted records.

## Compare with Python

The [Python Stock API](../stock-api-python/README.md#compare-with-nodejs)
runs the same four requests. After installing both examples, use
`test_stock.py --compare-node` with the Python example's interpreter to
check the event order and the response associated with each log record.

To include Go, Java and Kotlin, [compare all six languages](../stock-api-python/README.md#compare-all-six-languages).

## Shutdown and next steps

The program exits automatically. It drains HTTP handlers, reads the
remaining records and counters, closes Runtime and closes Logger. To clean up, remove the
example's `node_modules` directory. Run `npm ci` to reinstall.

For a long-running service, [plan a log consumer and shutdown](../../../docs/coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).
For a worker in another process, try the
[Node.js and Python Checkout API](../order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products).

[Compare all eleven hosts](../stock-api-python/README.md#compare-all-eleven-hosts)
to check the same HTTP responses, UUIDs, log order and recovery.

When HTTP explicitly retains ownership after startup or close fails,
the application retries cleanup once and reports the original error.
Keep Runtime and Logger available if the retry still leaves HTTP open.

For a timeout, run `node stock.mjs --trace-ready` separately. The
diagnostic on stderr shows the process uptime and bound port immediately
after HTTP starts, before the first request. Compare it with the first
response and the process exit. A timeout alone does not identify the cause.

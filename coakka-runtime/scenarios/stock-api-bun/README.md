# Stock API in Bun

Run a Bun client, an HTTP/1.1 server, a named inventory worker and Logger
in one process. Use Bun 1.3.14 or later on a [supported host](../../../docs/common/current-packages.md).
For native Windows ARM64 use Bun 1.4.0 or later.

From the Samples root, run both scenarios.

```sh
cd coakka-runtime/scenarios/stock-api-bun
bun install --frozen-lockfile
bun stock.mjs
bun stock.mjs --failures
bun run test
```

[stock.mjs](stock.mjs) imports `coakka-http-runtime-bun` 2.5.1,
`coakka-runtime-bun` 3.4.1 and `coakka-logger-bun` 1.2.7. They supply
HTTP SDK 2.5.0 (ABI 10), Runtime 3.4 (ABI 1) and Logger 1.2.1 (ABI 10).
Keep the [shared application](../stock-api-node/application.mjs) in its
sibling folder. It receives all three modules from the entry point.
Only Bun and the packages in [bun.lock](bun.lock) are needed.

The worker returns a quantity for tea and `unknown` for ink. Four POSTs
return 200, 404, 200 and 200. The first two records fill Logger. The next
write is refused. Reading one record lets request 4 log again. Match the
response UUIDs to records 1, 2 and 4 and expect
`Logger emitted=3 delivered=3 dropped=1`.

With `--failures` a 65-byte body gets 413 at the 64-byte limit, without
an application ID. A call to `inventory.missing` gets a deadletter, which
the application maps to 503. A later request succeeds with 200. Check one
route miss, one matched deadletter, one matched response and no pending calls.
Expect `Logger emitted=2 delivered=2 dropped=0`.

HTTP closes first. If the HTTP service retains its runtime after a failed
close, its dependencies must stay alive. Otherwise the app reads the remaining
records and closes Runtime and Logger. The counters describe a manual read,
not a durable sink.

[Compare all eleven hosts](../stock-api-python/README.md#compare-all-eleven-hosts)
or read the [TypeScript setup notes](../../../docs/common/host-integrations.md#typescript-on-nodejs-and-bun).

When HTTP explicitly retains ownership after startup or close fails,
the application retries cleanup once and reports the original error.
Keep Runtime and Logger available if the retry still leaves HTTP open.

For a timeout, run `bun stock.mjs --trace-ready` separately. The
diagnostic on stderr shows the process uptime and bound port immediately
after HTTP starts, before the first request. Compare it with the first
response and the process exit. A timeout alone does not identify the cause.

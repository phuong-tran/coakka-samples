# Check stock with three CoAkka products in one Rust process

Send `POST /stock` to a loopback HTTP/1.1 listener, ask a local inventory
worker for a quantity and match each accepted log record to a response.
Watch the third lookup succeed even when the log queue is full.

## What you need

Use a [Samples checkout](../../../README.md), Rust 1.77.2 or newer, Cargo,
a native linker, Bash, curl, tar and either shasum or sha256sum. The
[manifest](Cargo.toml) and [lockfile](Cargo.lock) select the Rust crates.
Use a shell without SDK or library overrides.
On Apple silicon the Logger library in this archive declares macOS 26.0
as its minimum, even though the Runtime crates support earlier systems.

| Product | Rust dependency | Native library |
| --- | --- | --- |
| HTTP Runtime | [`coakka-http-runtime-rust` 2.5.2](../../../docs/coakka-http-runtime/releases/2026-12-27-crates-io-coakka-http-runtime-rust-2.5.2.md) | Cargo selects SDK 2.5.0, ABI 10. |
| Runtime | [`coakka-runtime-rust` 3.4.2](../../../docs/coakka-runtime/releases/2026-12-27-crates-io-coakka-runtime-rust-3.4.2.md) | Cargo selects Core 3.4, ABI 1. |
| Logger | [`coakka-logger-rs` 1.2.1 archive](https://github.com/phuong-tran/coakka-publish/tree/main/logger/rust/releases/1.2.1%2Bf50756ebff0d) | The archive includes Logger 1.2.1, ABI 10. |

[prepare.sh](prepare.sh) verifies the Logger archive's SHA-256 before
extracting it to `build/coakka-logger-rs` and building with `cargo build --locked`.
[run.sh](run.sh) uses the prepared files and Cargo's library search path.
[main.rs](src/main.rs) imports `coakka_http_runtime`, `coakka_runtime`
and `coakka_logger_rs` and owns startup, the handlers and shutdown.
[checks.rs](src/checks.rs) sends one request at a time and checks the
actual HTTP version, status, body, correlation ID and log outcome.

## Run both scenarios

From the Samples root, run

```sh
cd coakka-runtime/scenarios/stock-api-rust
bash prepare.sh
bash run.sh
bash run.sh --failures
```

The service listens on an available port on `127.0.0.1`. The application
reads the buffered request, encodes the plain-text SKU as a JSON string
and calls `inventory.lookup` with a one-second deadline. The worker returns
a quantity or `unknown`. The HTTP handler chooses the status and puts the
same UUID in the `x-correlation-id` header and the log's `requestId`.

| Call | Client receives | Logger outcome |
| --- | --- | --- |
| 1. tea | 200, `7` | Logger accepts the first record. |
| 2. ink | 404, `unknown` | The worker replied. The second record fills the queue. |
| 3. tea | 200, `7` | `try_info` returns `Ok(None)`. The reader then takes record 1. |
| 4. tea | 200, `7` | Logger accepts the fourth record in the freed slot. |

Match the three `LOG` lines to calls 1, 2 and 4. Expect
`Logger emitted=3 delivered=3 dropped=1`. Other write errors fail the sample.

## Rejection and recovery

In the `--failures` run, HTTP rejects a 65-byte body with 413 before
the handler assigns an ID, calls the worker or writes a record. The
application sets `Configuration.limits.max_request_body_bytes` to 64
and checks the effective limit.

The test route `/stock/missing` asks for `inventory.missing`. A route
miss returns 503 with `unavailable`. The next `tea` lookup returns 200
with `7`. A timeout would also return 503, so the sample checks the
deadletter reason and target, one matched deadletter, one matched reply
and zero pending requests. Expect `Logger emitted=2 delivered=2 dropped=0`.

## Shutdown and cleanup

The main thread checks each exchange's terminal event, drains HTTP,
checks `DrainState::Complete` and closes the listener. It reads the
remaining records and counters before dropping the Runtime host and
then Logger. Delivery here counts queue reads. A service that stays up
needs [a plan for log output](../../../docs/coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).

Keep the extracted Logger tree in place while running. Its loader uses
the path recorded at build time. After moving the checkout, rebuild with
a fresh Cargo target directory. Both runs exit automatically. Remove
this sample's `build/` directory when finished.

See the [shared Stock API comparison](../stock-api-python/README.md)
for checks across languages.

[Compare all eleven hosts](../stock-api-python/README.md#compare-all-eleven-hosts)
to check the same HTTP responses, UUIDs, log order and recovery.

# Rust Checkout calls Python Billing

How much do three items cost? Checkout sends the quantity to
`billing.quote`. Python owns the price of $12 per item. Rust receives
`$36.00` without implementing the pricing rule.

```text
Rust Checkout  ── billing.quote  "3" ───▶  Python Billing
outbound only  ◀── reply       "$36.00" ─  127.0.0.1:19326
```

## Run the example

Use Linux x86_64 or WSL2 with a C linker, Rust 1.77.2 or later, Cargo and
CPython 3.11 or later with venv and pip. The smoke test uses Linux process
mappings. Leave TCP port 19326 free. From the root of `coakka-samples`, run

```sh
cd coakka-runtime/scenarios/rust-python-billing-quote
unset COAKKA_RUNTIME_LIB
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
cargo build --locked
.venv/bin/python smoke.py
```

[smoke.py](smoke.py) starts and stops its own processes. The first reply
should be `billing.quote quantity=3 reply=$36.00`. The last line should be
`PASS: route miss, worker restart, late reply and clean shutdown`.
Use Cargo's default target directory or export `CARGO_TARGET_DIR`.

## Send a request by hand

After the smoke test exits, open two terminals in the example directory.
In the first, start [worker.py](worker.py).

```sh
.venv/bin/python worker.py
```

Wait for `Python billing ready on 127.0.0.1:19326`. In the second, run
[the Rust caller](src/main.rs).

```sh
cargo run --locked -- 3
```

Change the quantity to `5` and expect `$60.00`. For a missing route, try
`cargo run --locked -- miss`. A one-shot call returns exit code 1 on error.
Stop Python with Ctrl+C when finished.

## See what happens when a worker stops

Run `cargo run --locked -- --session` in the second terminal. Enter one
value per line. Keep Rust running while you stop and restart Python.

| Worker state | Input | Expected outcome on loopback |
| --- | --- | --- |
| Ready | `3` | `$36.00` |
| Ready | `miss` | `billing.missing` has no route. `DEADLETTER_REASON_ROUTE_MISS`, zero endpoint attempts. |
| Stopped and fully exited | `3` | The route still exists. `DEADLETTER_REASON_REMOTE_TRANSPORT_FAILED`, one endpoint attempt. |
| Restarted and ready | `4` | The same Rust host receives `$48.00` for a new request. |

Press Ctrl+D to close the Rust session. Python closes its host on Ctrl+C or
SIGTERM. Wait for both processes to exit before running the automated check.

The test also holds a Python reply until Rust reports its two-second
timeout. Python has already received the request. Releasing that reply and
sending `5` must produce `$60.00` for the new request. A timeout alone
cannot tell Checkout whether Billing ran. The application never retries
automatically.

## Read the contract

- [Cargo.toml](Cargo.toml) pins `coakka-runtime-rust` 3.4.2, imported as
  `coakka_runtime`. [Cargo.lock](Cargo.lock) records the dependency graph.
  [requirements.txt](requirements.txt) installs `coakka-runtime-python`
  3.4.1. Its Python import is `coakka_v2_connector`. Both use Core 3.4,
  C ABI 1. The Linux test compares the SHA-256 of the libraries mapped
  into the two processes for these exact builds.
- Rust selects a single remote endpoint and calls `RuntimeHost::ask`.
  The application sends a decimal quantity as UTF-8 bytes with
  `PayloadFormat::PlainText`, message type `billing.quote` and schema
  version 1. Python's `register_payload_handler` receives the bytes and
  returns UTF-8 dollar text. This bytes handler does not validate or echo
  the request's type and schema metadata.
- Core routes the request and matches replies. Rust checks the response
  kind, correlation ID, source, destination and status before decoding
  the price. The [Rust TCP lesson](https://coakka.io/en/runtime-rust.html#tap-6)
  uses a JSON SKU and a price in cents. Changing its port alone would
  leave both payloads incompatible.

Use this exercise on trusted loopback with valid unsigned quantities.
It omits authentication and production input controls. See the
[Portal lesson](https://coakka.io/en/runtime-polyglot.html#rust-python)
and the [package catalog](../../../docs/common/current-packages.md#coakka-runtime).
For a browser-facing example, follow the separate
[Node.js HTTP edge and Python pricing worker](../order-quote-node-python/README.md#checkout-api-with-all-three-coakka-products).
That example accepts a JSON cart and calls `samples.order.quote`.

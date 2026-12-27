# Stock API in Swift

Run an HTTP/1.1 client, an inventory handler and a manual log reader in a
single process. The third lookup succeeds even when the Logger queue is full.

## What you need

Use Apple silicon and macOS 14 or later for the three packages together.
Use Swift 6 with the macOS SDK. The example was exercised with Apple Swift
6.2 on macOS 27.2. [Package.swift](Package.swift) selects the products
below and [Package.resolved](Package.resolved) locks the revisions.

| Product | Package and tag | Native version |
| --- | --- | --- |
| CoAkkaHttp | [coakka-http-runtime-swift 2.5.1](https://github.com/phuong-tran/coakka-http-runtime-swift/tree/v2.5.1) | SDK 2.5.0, ABI 10 |
| CoAkkaRuntime | [coakka-runtime-swift 3.4.1](https://github.com/phuong-tran/coakka-runtime-swift/tree/v3.4.1) | Core 3.4, ABI 1 |
| CoAkkaLogger | [coakka-logger-swift 1.2.2](https://github.com/phuong-tran/coakka-logger-swift/tree/v1.2.2) | Logger 1.2.1, ABI 10 |

## Run both scenarios

Start at the Samples root. SwiftPM supplies the native libraries.

```sh
cd coakka-runtime/scenarios/stock-api-swift
swift build --force-resolved-versions -c release
.build/release/Stock
.build/release/Stock --failures
```

[Stock.swift](Sources/Stock/Stock.swift) binds an ephemeral loopback port.
It takes buffered POST requests, calls `inventory.lookup` once with a
1,000 ms deadline and maps the worker reply to a response. The caller in
[Checks.swift](Sources/Stock/Checks.swift) uses URLSession. Only the result
of each HTTP call crosses back to the event loop. The lock protects that
handoff. It is never held while waiting for a worker or reading a log.

| Request | HTTP result | Record |
| --- | --- | --- |
| 1. tea | 200 and `7` | Accepted, read after request 3 |
| 2. ink | 404 and `unknown` | Accepted |
| 3. tea | 200 and `7` | Refused because the queue is full |
| 4. tea | 200 and `7` | Accepted after the reader freed a slot |

Match `x-correlation-id` to `requestId` for calls 1, 2 and 4. Expect
`Logger emitted=3 delivered=3 dropped=1`. A nil sequence can also mean
filtering. Check the [separate pressure example](../../../coakka-logger/swift/pressure/README.md)
before treating nil as a dropped write.

With `--failures`, the 65-byte POST exceeds the 64-byte limit. HTTP returns
413 before the application assigns an ID. The next request goes to
`/stock/missing`. Its handler asks for an absent target and maps a matching
`route_miss` deadletter to 503. A new request to `/stock` succeeds with 200.
Expect `Logger emitted=2 delivered=2 dropped=0`. Check one matched reply
and one matched deadletter. Swift 3.4.1 exposes those counts without a
pending-request gauge.

HTTP drains and stops before the worker and Logger close. Keep the executable,
the three sibling dylibs and both resource bundles together when moving this
build. Verify the build on your destination system.

[Compare all eleven hosts](../stock-api-python/README.md#compare-all-eleven-hosts)
or [use Swift and Python in separate processes](../stock-check/README.md).

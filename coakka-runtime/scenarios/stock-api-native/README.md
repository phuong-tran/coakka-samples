# Check stock with CoAkka in C and C++

Send a product code to `POST /stock` over HTTP/1.1. The server asks the local
`inventory.lookup` worker for a quantity and logs the result. Watch a request
succeed while the log queue is full, then try an oversized body and a missing
worker. Each executable runs all three CoAkka products in one process.

## What you need

Use a full [Samples checkout](../../../README.md) on Linux ARM64 or x86-64,
or on an Apple silicon Mac running macOS 26 or newer. The native Logger
library determines the minimum macOS version for this example. Install CMake 3.24 or newer, C11 and C++20
compilers, Bash, curl, tar, `shasum` or `sha256sum`, and Python 3.10 or
newer. On macOS, select the active Xcode tools. On Linux, install the
libuuid development headers and library, such as `uuid-dev` on Debian.

| Public SDK | How the sample uses it |
| --- | --- |
| [HTTP Runtime 2.5.0, ABI 10](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1) | `CoAkkaHttp::host` serves a loopback endpoint with a 64-byte request limit. The release also serves Go consumers. You can build these examples without Go. |
| [Runtime Core 3.4, ABI 1](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/native/README.md) | `CoAkkaRuntimeNativeV2::runtime_v2` delivers a request to a named local worker and matches its reply or deadletter. |
| [Logger 1.2.1, ABI 10](https://github.com/phuong-tran/coakka-publish/tree/main/logger/native/releases/1.2.1%2Bf50756ebff0d) | `CoAkkaLoggerNative::core` and `CoAkkaLoggerNative::native_cpp_connector` expose a queue with room for two records in this example. |

## Files and entry points

- [main.c](main.c) checks C status codes and closes each owner explicitly.
- [main.cpp](main.cpp) scopes the service lifetime and uses the C++ Logger
  wrapper. Both programs handle only the typed queue-full refusal as a
  skipped write.
- [stock.c](stock.c) and [stock.h](stock.h) share the HTTP and Runtime C
  APIs. One application thread handles each lookup and releases the HTTP
  event before waiting for a worker. It gives each request a UUID, sets a
  1,000 ms Runtime deadline and checks the correlation on the reply.
- [run.py](run.py) starts the selected executable, sends requests from a
  separate Python standard-library client and checks the replies and logs.

## Build and run

From the Samples root, run these commands in one terminal.

```sh
cd coakka-runtime/scenarios/stock-api-native
bash build.sh
python3 run.py c
python3 run.py cpp
```

[build.sh](build.sh) verifies each downloaded archive against its pinned
SHA-256 before extraction. It also checks local Runtime and Logger archives
when a sibling `coakka-publish` checkout or `COAKKA_PUBLISH_ROOT` supplies
them. To reuse a verified HTTP SDK, set `COAKKA_HTTP_SDK` to its extracted
root before building. [CMake](CMakeLists.txt) checks the HTTP and Runtime
SDK versions. Keep the SDKs in place while running either program.

## What to check

| Call | HTTP status and body | Log outcome |
| --- | --- | --- |
| 1. `tea` | 200, `7` | Logger accepts the first record. |
| 2. `ink` | 404, `unknown` | The worker answered successfully. Its record fills the queue. |
| 3. `tea` | 200, `7` | Logger refuses the record. The application then reads record 1. |
| 4. `tea` | 200, `7` | The freed slot accepts the fourth record. |

Match each `LOG` line's `requestId` to the `x-correlation-id` printed for
calls 1, 2 and 4. Both runs end with `Logger emitted=3 delivered=3 dropped=1`.
Here `delivered` counts queue reads. The application prints those records
to its terminal.

## Rejection and recovery

```sh
python3 run.py c --failures
python3 run.py cpp --failures
```

HTTP Runtime rejects 65 bytes with 413 before the handler assigns an ID.
The test route `/stock/missing` asks for `inventory.missing`. The application
checks the deadletter's `ROUTE_MISS` reason, original target and UUID before
returning 503 with `unavailable`. A fresh `tea` lookup succeeds with 200 and
`7`. Expect one matched deadletter, one matched reply and
`Logger emitted=2 delivered=2 dropped=0`. An expired caller wait fails the
check.

## Shutdown and cleanup

The examples wait for the matching HTTP terminal event after each admitted
request. They drain and stop HTTP, read the two remaining log records,
destroy the listener and close Runtime before Logger. A failed check or
a retained listener makes the run fail. Each process exits on its own.

The default `build/` directory contains the executables and unpacked
dependencies. You can remove it after the runs. To use another directory,
set `COAKKA_STOCK_NATIVE_BUILD` to the same dedicated absolute path when
building and running.

For separate examples, see [HTTP listeners](../../../coakka-http-runtime/protocol-listeners/README.md#c-and-c),
[Runtime request and reply](../stock-check/README.md) and
[Logger in C and C++](../../../coakka-logger/native/README.md).

[Compare all eleven hosts](../stock-api-python/README.md#compare-all-eleven-hosts)
to check the same HTTP responses, UUIDs, log order and recovery.

# AI-assisted integration with CoAkka HTTP Runtime

**Current HTTP Runtime packages.** For Core 2.5, use SDK 2.5.0 with C ABI 10.
The [Rust example](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/rust/registry-basic/README.md)
uses connector 2.5.2. The other connector examples use 2.5.1.
C and C++ use the SDK directly. Go also needs the matching SDK.
Check the [HTTP package list](../../common/current-packages.md#coakka-http-runtime)
and the sample manifest before choosing an install command.

Use HTTP Runtime for a listener, an HTTP client call, or both. A request
to a URL can stay entirely in HTTP Runtime. To invoke a named Runtime
handler from an HTTP route, see [how the products fit together](../../common/ai-assistants.md#combine-products-when-the-application-needs-both).

In Python, the [Stock API](../../common/ai-assistants.md#one-process-with-python)
uses a buffered `POST` handler. Read `request.body`, ask the named worker
and map the outcome to a status before returning `Response.text`.

In the [C# Stock API](../../common/ai-assistants.md#csharp-stock-api),
install `CoAkka.Http.Runtime` and import `CoAkka.Http`. Match the request
event from `HttpService.Take` to its binding, then respond once on that
exchange. A 65-byte body exceeds this route's 64-byte `BufferedBodyPolicy`.
Verify 413 without a handler ID. The application maps a valid worker
reply to 200 or 404 and a delivery failure to 503. Check `BeginDrain`,
`WaitDrained` and `Stop` before disposing the worker and logger.

For [Go](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#go),
install Go 1.23+, a C11 compiler and HTTP SDK 2.5.0. Use the `/v2` module
at v2.5.1. Set `COAKKA_HTTP_SDK`, run `bash run.sh coakka-http-runtime go`
and request `http://127.0.0.1:8080/hello` from another terminal. Expect
200 and `hello`. Stop with Ctrl+C. The explicit `go smoke` command runs
an archived example.

The [Go Stock API](../../common/ai-assistants.md#go-stock-api) limits
buffered bodies with `Limits.MaxRequestBodyBytes`. Read `Request.Bytes()`
only for an admitted request. The application returns one `NewResponse`
with the request ID. `Service.Close` drains HTTP. Inspect both its result
and `PollError()`. When `CloseError.RuntimeRetained` is true, keep the
owner and dependencies alive for a retry.

Start a [JVM listener](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md#java-and-kotlin)
with `bash run.sh coakka-http-runtime java` or
`bash run.sh coakka-http-runtime kotlin` from the Samples root.
Use JDK 17 and Maven. Fetch `http://127.0.0.1:8080/hello` from a
second terminal, check for a 200 response and stop the listener with Ctrl+C.

The [Java](../../common/ai-assistants.md#java-stock-api) and
[Kotlin](../../common/ai-assistants.md#kotlin-stock-api) examples use
`ServiceBuilder.route` with a buffered `BodyPolicy`. The 65-byte check
expects a 413 before the handler runs. For admitted requests, read
`request.bytes()` and return one response with the request ID. Keep
the worker and logger alive through `Service.close()`. Check
`drainOutcome()` for `COMPLETE` and `OK` and surface any `pollError()`
before claiming success.

The [Swift](../../common/ai-assistants.md#swift-stock-api),
[Bun](../../common/ai-assistants.md#bun-stock-api),
[Rust](../../common/ai-assistants.md#rust-stock-api) and
[C and C++](../../common/ai-assistants.md#native-stock-api) Stock examples
apply the same 64-byte limit. A missing SKU produces a worker reply and
HTTP 404. A missing worker produces a deadletter that the handler maps to
503. Check the next request still succeeds. A full Logger queue must leave
the business reply intact.

For an independent first run, use `bash run.sh coakka-http-runtime swift`
from Samples. Substitute `node`, `bun`, `python`, `csharp`, `rust`, `go`,
`java`, `kotlin`, `c` or `cpp` for your host. For C and C++, point
`COAKKA_HTTP_SDK` at the extracted SDK. For [desktop and framework applications](../../common/host-integrations.md),
check which component already owns the HTTP listener.

## Choose the package and example

Match the [release record](../releases/README.md) and
[first run for your language](../getting-started.md) to the application's OS and CPU.

| Task | Runnable starting point in Samples | Check |
| --- | --- | --- |
| Serve HTTP/1.1, HTTP/2 or HTTP/3 | [Protocol listeners](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/protocol-listeners/README.md) | Select the listener and verify the protocol actually negotiated. |
| Validate JSON and persist data | [Customer CRUD](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/customer-crud/README.md#run-the-same-checks-against-each-sample) | Check status and body in memory, then reopen the SQLite file. |
| Serve files, limit uploads, send SSE or use WebSocket | [Operations H04–H06](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/operations/README.md#what-each-check-proves) | Check bytes, rejection at the configured limit, stream completion or reconnect. |
| Call another HTTP service | [Operations H07](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/operations/README.md#what-each-check-proves) | The caller prints `FETCH origin` on success and `FETCH failed` when the origin stops. |
| Rotate credentials, inspect a running service or change a handler | [Operations H08–H10](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/operations/README.md#what-each-check-proves) | Check the effective state after success and refusal. The full OpenAPI check requires Inspect. |

Check the hosts listed by each exercise. The Rust example below covers
HTTP/1.1. To generate Rust code for another feature, inspect the exact
[released Rust API](https://github.com/phuong-tran/coakka-http-runtime-rust/tree/ab32a31e8c473b299c342b34a536aff8ea13b782)
before choosing identifiers. Keep the older 2.0.1 registry examples and
1.0.0 archive recipes with their original dependencies.

## Verify one request

From the root of [coakka-samples](https://github.com/phuong-tran/coakka-samples),
use Rust 1.77.2 or newer and a linker for your target. The
[locked Cargo project](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/rust/registry-basic/README.md)
selects the native library for that target.

```sh
bash run.sh coakka-http-runtime rust
```

When the server prints its URL, run this in a second terminal within ten seconds.

```sh
curl --noproxy '*' --http1.1 -i --max-time 5 http://127.0.0.1:8080/hello
```

Expect HTTP 200 and the body `hello`. The
[handler](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/rust/registry-basic/src/main.rs)
returns a fixed response. The service begins draining after Core accepts
the response and continues processing events before it closes. An idle
timeout also prints `closed`, so verify delivery at the client.

## Review an HTTP service

- **Listener.** For [MultiProtocol](https://github.com/phuong-tran/coakka-samples/blob/main/docs/coakka-http-runtime/guides/http-versions/multi.md),
  use server TLS and buffered request/reply routes. HTTP/1.1 and HTTP/2
  use TCP, HTTP/3 uses QUIC over UDP on the same port. Choose a supported
  standalone listener for streaming, WebSocket, mTLS or certificate reload.
- **Ownership.** Core handles protocol state, admission, limits and exchange
  completion. The application owns routes, authorization, validation,
  business rules and the response it chooses. Check that borrowed data
  stays within the lifetime guaranteed by the connector.
- **Pressure and recovery.** In [H11](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-http-runtime/operations/README.md#what-each-check-proves),
  two incomplete requests occupy the configured connections. A third can
  receive 503, disconnect or time out. Finish the first two, verify a fresh
  status request succeeds, then check `STOPPED` and a successful exit.
- **Completion.** Distinguish accepting a response, ending an exchange and
  the client receiving the body. A disconnect can end a queued exchange
  before the handler receives it. Check exchange identities when available
  before attributing a difference in aggregate counts to duplicate events.

## Prompt for an HTTP change

```text
Use CoAkka HTTP Runtime in <language> on <OS and CPU> for <method and URL>.
Start with docs/coakka-http-runtime/guides/ai-assisted-integration.md.
Use the current package and the closest sample for this language.
Show startup, one successful call, one failure and clean shutdown.
For TLS, verify the negotiated HTTP version. For outbound calls, show what
the caller observes if the origin stops. Cite the API for each option.
```

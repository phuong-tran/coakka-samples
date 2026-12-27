# Check stock with three CoAkka products in one Go process

Send `POST /stock` to a loopback service. A local worker answers stock
questions and the application records each decision in Logger. Watch
request 3 succeed when the log queue is full. Read one record and see
the next write succeed.

## What you need

Use a full [Samples checkout](../../../README.md), Bash, Go 1.23 or
newer and a C11 compiler for cgo. On Windows use Git Bash and a matching
compiler. Native Windows ARM64 requires Go 1.25.5 or newer.
The [module](go.mod) and [checksums](go.sum) pin these public releases.

| Product | Module | Native library |
| --- | --- | --- |
| HTTP Runtime | `github.com/phuong-tran/coakka-http-runtime-go/v2@v2.5.1` | Separate SDK 2.5.0, ABI 10 |
| Runtime | `github.com/phuong-tran/coakka-runtime-go/v3@v3.4.1` | The module embeds Core 3.4, ABI 1 |
| Logger | `github.com/phuong-tran/coakka-logger-go@v1.2.6` | The module supplies a separate library for Logger 1.2.1, ABI 10 |

From the Samples root, install the HTTP SDK once into a **new directory**.
The [installer](../../../scripts/install-go-http-sdk.sh) downloads the
[release archive](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1)
for the Go target and checks its [SHA-256](../../../scripts/go-http-sdk.sha256)
before extracting. If you have SDK 2.5.0 already, use the export alone
with the directory containing `include` and `lib`.

```sh
bash scripts/install-go-http-sdk.sh "$HOME/coakka-http-sdk-2.5.0"
export COAKKA_HTTP_SDK="$HOME/coakka-http-sdk-2.5.0"
```

Use a shell without library overrides for this check. Keep the SDK in
place while building or running from source. For macOS compiler selection
and Windows DLL setup see the [Go install guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/go/README.md#install-v251).

## Run both scenarios

In the same shell, start at the Samples root.

```sh
cd coakka-runtime/scenarios/stock-api-go
bash run.sh
bash run.sh --failures
```

[main.go](main.go) registers `inventory.lookup` with `StartRuntimeHost`,
then binds HTTP/1.1 to an available port on `127.0.0.1`. The synchronous
handler passes the plain-text SKU to `AskPayload` with a one-second
deadline. It maps the reply to HTTP and uses the same UUID in the
`x-correlation-id` header and Logger's `requestId` field.
[checks.go](checks.go) sends one request at a time with a four-second
timeout and checks the actual HTTP response.

| Call | Client receives | What happens to the log record |
| --- | --- | --- |
| 1. tea | 200, `7` | Logger accepts the first record. |
| 2. ink | 404, `unknown` | The worker answered. The second record fills the queue. |
| 3. tea | 200, `7` | Logger reports `StatusQueueFull`. The reader then takes record 1. |
| 4. tea | 200, `7` | Logger accepts the fourth record in the freed slot. |

Match the three `LOG` lines to calls 1, 2 and 4. Expect
`Logger emitted=3 delivered=3 dropped=1`. Only a typed full-queue error
lets the handler skip a write. Other write errors propagate.

## Rejection and recovery

The `--failures` run adds the test route `POST /stock/missing`.

1. HTTP rejects a 65-byte body with 413 before the handler assigns an ID,
   calls the worker or logs a record. This service limits buffered bodies to 64 bytes.
2. A request to the test route asks for `inventory.missing`. Expect 503
   with `unavailable`. The check requires one route miss and one matched
   deadletter, so a timeout alone cannot satisfy it.
3. The next `tea` lookup returns 200 with `7`. Expect one matched reply,
   zero pending requests, two log IDs and `Logger emitted=2 delivered=2 dropped=0`.

## Package for another machine

From this sample directory, keep `COAKKA_HTTP_SDK` set and run
[package.sh](package.sh). It builds for the current OS and architecture
with `-trimpath`. Use a new output directory for each build.

```sh
bash package.sh
./build/stock-api-go/stock-api-go
./build/stock-api-go/stock-api-go --failures
```

The Windows executable ends in `.exe`. To choose another output location,
run `bash package.sh "$HOME/stock-demo"`. Copy the **whole directory**
including libraries and license files to a compatible machine with the
same OS and architecture. The packaged program runs without a Go toolchain,
module cache or SDK installation. Runtime needs a writable user cache to
materialize its embedded library.

The HTTP library loads beside the executable. The build records Logger's
filename and `main.go` passes its absolute path beside the executable to
`logger.Start`. This works from another working directory. A regular
`go run` can find Logger in the downloaded module tree. A standalone
`-trimpath` binary cannot rely on that lookup. For your own application
you can also point `COAKKA_LOGGER_LIB` at the deployed library when
calling `logger.Start(spec, "")`.

[Compare all six languages](../stock-api-python/README.md#compare-all-six-languages)
with the packaged Go program.

## Shutdown and cleanup

`Service.Close` drains HTTP with the worker and logger still available.
The sample checks close and handler errors, reads the remaining records
and closes Runtime before Logger. Queue delivery means a reader obtained
the record. A long-running service should [plan its output separately](../../../docs/coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).

Both runs exit automatically. Remove your generated bundle when finished.
Keep the SDK if other examples still use it.

[Compare all eleven hosts](../stock-api-python/README.md#compare-all-eleven-hosts)
to check the same HTTP responses, UUIDs, log order and recovery.

# CoAkka Logger for Go

Write an INFO record, read it back and check how a bounded queue behaves
when its reader falls behind. Both examples use CoAkka Logger on its own.

| Example | What to check |
| --- | --- |
| [Basic](basic/README.md) | Match a record to its sequence, level, category and message. |
| [Pressure](pressure/README.md) | Distinguish an oversized message from six writes refused by a full queue. |

## Run from the Samples root

Use Bash, Go 1.18 or newer and a C compiler for cgo. On macOS, install
the Xcode Command Line Tools. The launchers select the macOS SDK with
`xcrun` when `SDKROOT` is unset. Each launcher creates a temporary Go
module pinned to [`github.com/phuong-tran/coakka-logger-go@v1.2.6`](https://pkg.go.dev/github.com/phuong-tran/coakka-logger-go@v1.2.6)
and removes the temporary module on exit.

```sh
git clone https://github.com/phuong-tran/coakka-samples.git
cd coakka-samples
bash run.sh coakka-logger go basic
bash run.sh coakka-logger go pressure
```

Basic prints `emitted=1 delivered=1 dropped=0`. Pressure checks the
257-byte refusal separately, then prints `emitted=2 delivered=2 dropped=6`
for eight valid writes. Both programs read the accepted records before
closing Logger. Here `delivered` counts queue reads. Confirm file writes
or durable storage separately when your application forwards logs.

## Use the module in your application

From your own Go module, run

```sh
go get github.com/phuong-tran/coakka-logger-go@v1.2.6
```

The [v1.2.6 release](https://github.com/phuong-tran/coakka-logger-go/blob/v1.2.6/RELEASE_NOTES.md)
packages native Logger `1.2.1+f50756ebff0d` (ABI 10) for macOS ARM64,
Linux ARM64 and x86-64, and Windows ARM64 and x86-64. Linux requires
glibc 2.34 or newer and reports `git=unknown` in `ReadInfo`.

The [Go loader](https://github.com/phuong-tran/coakka-logger-go/blob/v1.2.6/native_resolver.go)
uses `runtime.Caller` to find the library under the module's `native/`
directory. The executable alone does not contain the library. For a
`go build -trimpath` build or a machine without the original module
cache, ship the matching library and set `COAKKA_LOGGER_LIB` to its
absolute file path. See [Package for another machine](../../coakka-runtime/scenarios/stock-api-go/README.md#package-for-another-machine).

The [Go Stock API](../../coakka-runtime/scenarios/stock-api-go/README.md)
shows how an HTTP request can succeed even when Logger refuses a write.
For a long-running service, [choose a log consumer](../../docs/coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).

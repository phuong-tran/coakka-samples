# Go Runtime 3.4.1: First Run

Send one request to a Go handler and print its reply.

**You need:** Go 1.22.12 or later, a C compiler and a
[Samples checkout](../../../docs/coakka-runtime/getting-started.md#get-the-examples).
Native Windows ARM64 uses Go 1.25.5 and a matching ARM64 C compiler.

## Run

From the Samples root, use Bash to run the published module.

~~~sh
bash run.sh coakka-runtime go
~~~

The launcher selects `registry-basic`, enables cgo and uses the selected
Xcode SDK on macOS when `SDKROOT` is unset. To run the Go command
directly instead, start at the Samples root.

~~~sh
cd coakka-runtime/go/registry-basic
go run -mod=readonly .
~~~

Expected output:

~~~text
accepted-hello
~~~

Go resolves the exact public /v3 module declared in [go.mod](go.mod).
No separate Core installation is needed. The `go basic` and `go deadletter`
commands require a private candidate. For a public failure case, use the
[stock check](../../scenarios/stock-check/README.md). Run
`go run -mod=readonly . miss` in `coakka-runtime/scenarios/stock-check/go`
and expect `PASS miss`. The [Go Stock API](../../scenarios/stock-api-go/README.md)
adds an HTTP listener and a bounded Logger queue.

### Windows x64

Use a C compiler that cgo supports, such as [LLVM-MinGW](https://github.com/mstorsjo/llvm-mingw)
for x86-64 Windows. In PowerShell, set `CC` to the compiler's executable and
enable cgo before running the sample. Replace the path with your installation.

~~~powershell
$env:CC = 'C:\toolchains\llvm-mingw\bin\clang.exe'
$env:CGO_ENABLED = '1'
go run -mod=readonly .
~~~

### macOS toolchain selection

If macOS reports a malformed system library or an unknown architecture while
linking, select the SDK from the active Xcode installation and retry.

```sh
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
```

## Read the code

Open [main.go](main.go). It starts a local host, registers a handler, submits
a request and checks its reply. Deferred close preserves cleanup errors
alongside any operation error.

This is a one-process example. [Choose a use case](../../../docs/coakka-runtime/guides/examples-and-use-cases.md)
or [integrate the same steps into your application](../../../docs/coakka-runtime/guides/runtime-integration-guide.md).

[Platform and build requirements](../../../docs/coakka-runtime/reference/runtime-package-platform-evidence.md) ·
[Local-module evaluation](../../../docs/coakka-runtime/previews/README.md).

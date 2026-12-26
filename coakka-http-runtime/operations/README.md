# Operate a local HTTP file service

Serve a [web page](public/index.html), upload one small file and change a
running service without restarting it. The ten programs use HTTP/1.1 on
`127.0.0.1`. The app owns the last upload. CoAkka HTTP Runtime handles
delivery, body limits, outbound calls and live configuration.

All connectors are pinned to **2.5.1** on Core **2.5**. C and C++ use the
**2.5.0** native SDK directly. Go links the same SDK through its connector.
For other HTTP versions, see [Protocol listeners](../protocol-listeners/README.md).

## Run one program

Run these commands from `coakka-http-runtime/operations` in a macOS or
Linux shell. The [driver](smoke.py) needs CPython 3.11+, Bash, OpenSSL
with `-addext` and [websockets 17.4](requirements-smoke.txt). Keep Python
assertions enabled. Create the environment once for all checks.

```sh
python3 -m venv python/.venv
py="$PWD/python/.venv/bin/python"
"$py" -m pip install -r requirements-smoke.txt
```

For the full H09 check, [install and verify HTTP Runtime Inspect 2.5.0](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/inspect/README.md#install)
on macOS ARM64 or Linux ARM64. Set the path to its executable.

```sh
export COAKKA_INSPECT=/absolute/path/to/http-inspect/bin/coakka-http-runtime-inspect
"$COAKKA_INSPECT" --version
```

With `COAKKA_INSPECT` unset, H09 covers health, monitoring and the
authenticated endpoint. The full check also launches Inspect,
connects to the service and verifies that its OpenAPI document lists
`/api/status`.

Start with [Python](python/operations.py) and `coakka-http-runtime-python`
or choose another host below.

```sh
"$py" -m pip install --only-binary=:all: -r python/requirements.txt
"$py" smoke.py "$py" python/operations.py
```

The driver supplies the arguments, starts a local origin and creates a
private directory with a copy of `public/`, an Inspect token and two sets
of [test identities](../scripts/generate-test-certificates.sh). It stops
both listeners in turn and removes the directory on exit. To place it
elsewhere, set `COAKKA_SAMPLE_WORK_ROOT` to an existing writable directory.
A complete run prints eight `PASS` lines including
`PASS H09 including Inspect OpenAPI`. The separate mTLS check runs last.

## What each check proves

| Check | Try it | Expected behavior |
| --- | --- | --- |
| H04 · Static files and API | Open `/app/index.html` | The page matches the mounted HTML file. It reads `online` from `GET /api/status`. |
| H05 · Binary upload | `PUT /upload`, then `GET /download` | Before the first upload, download returns 404. Empty files and files up to 4,096 bytes return 204 on upload and round-trip exactly. A 4,097-byte upload returns 413 and leaves the previous bytes intact. |
| H06 · Streaming | `GET /events` and WebSocket `/socket` | A finite server-sent event carries `ready`. The socket echoes `hello`. The test drops one connection, reconnects, closes normally and checks service health. |
| H07 · Outbound HTTP | Type `fetch` | The named loopback origin returns `origin` from `GET /source`. Expect `FETCH origin`. The driver stops the origin and repeats the call for a diagnostic and `FETCH failed`. |
| H08 · Mutual TLS | Type `rotate` in secure mode | Client A succeeds and a missing certificate fails. After `ROTATED`, new connections use server B and its trust roots. Client B succeeds. With the new server trusted, a missing or retired certificate fails. |
| H09 · Monitoring and Inspect | Type `stats` | A monitoring snapshot and `STATS ready` confirm collection and readiness. `GET /__coakka/inspect/v1/capabilities` returns 404 for a missing or wrong token and 200 with the correct token. Inspect adds the OpenAPI check. |
| H10 · Handler change | Read `/version`, then type `switch` twice | The first command prints `SWITCHED` and changes `v1` to `v2`. Core rejects the old binding revision on replay. Expect `STALE` and still `v2`. |
| H11 · Connection pressure | Run the driver | Two incomplete requests hold both connections. A third request gets 503, disconnects or times out. The first two finish, a fresh status request succeeds, then the driver sends `stop` and checks `STOPPED` and exit code zero. |

## Build and check the other hosts

Keep the same working directory and `py` variable. Each command after
`smoke.py` is the program the driver launches.

### C, C++ and Go

Verify and extract the [SDK 2.5.0 archive for your platform](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1).
Set `sdk` to the absolute directory containing `include` and `lib`. Use
CMake 3.24+, C11 and C++20 for the native pair. Compare [explicit cleanup](native/main.c)
and [C++ scope ownership](native/main.cpp) around the [shared handlers](native/handlers.c).

```sh
sdk=/absolute/path/to/extracted-sdk
cmake -S native -B build/native -DCMAKE_PREFIX_PATH="$sdk"
cmake --build build/native
"$py" smoke.py ./build/native/operations-c
"$py" smoke.py ./build/native/operations-cpp
```

[Go](go/main.go) needs Go 1.23+, a C compiler and the same `sdk` path.
[go.mod](go/go.mod) selects `github.com/phuong-tran/coakka-http-runtime-go/v2`.

```sh
CGO_ENABLED=1 CGO_CFLAGS="-I$sdk/include" \
  CGO_LDFLAGS="-L$sdk/lib -Wl,-rpath,$sdk/lib" go -C go build -o operations .
"$py" smoke.py ./go/operations
```

### Java and Kotlin

Use JDK 17 and Maven. Both projects resolve
`io.github.phuong-tran.coakka:coakka-http-runtime-jvm` and unpack the
native ZIP. Choose `macos-aarch64`, `linux-aarch64` or `linux-x86_64`
to match the JVM. The [Kotlin project](kotlin/pom.xml) pins Kotlin 2.3.10.

```sh
classifier=macos-aarch64
mvn -f java/pom.xml -Dnative.classifier="$classifier" package
"$py" smoke.py java -Djava.library.path=java/target/coakka/native \
  -cp 'java/target/classes:java/target/dependency/*' Operations
mvn -f kotlin/pom.xml -Dnative.classifier="$classifier" package
"$py" smoke.py java -Djava.library.path=kotlin/target/coakka/native \
  -cp 'kotlin/target/classes:kotlin/target/dependency/*' OperationsKt
```

### Node.js and Bun

Use Node.js 22.13+ with npm and Bun 1.2.22+. The [shared program](javascript/operations.mjs)
loads `coakka-http-runtime-node` or `coakka-http-runtime-bun` for the active runtime.

```sh
npm --prefix javascript ci
"$py" smoke.py node javascript/operations.mjs
"$py" smoke.py bun javascript/operations.mjs
```

### C# and Swift

Use the .NET 8 SDK for the [C# project](csharp/Operations.csproj) with
`CoAkka.Http.Runtime`.

```sh
dotnet restore csharp/Operations.csproj --locked-mode
dotnet build csharp/Operations.csproj -c Release --no-restore
"$py" smoke.py dotnet csharp/bin/Release/net8.0/Operations.dll
```

Use Swift 6.0+ on macOS 14+ with Apple silicon. [SwiftPM](swift/Package.swift)
resolves `coakka-http-runtime-swift`. On Linux, add `-Xswiftc -use-ld=lld`
to the build and [copy both matching libraries](../protocol-listeners/README.md#swift)
into `swift/.build/release/` before the check.

```sh
swift build --package-path swift -c release
"$py" smoke.py swift/.build/release/Operations
```

After preparing all ten programs and setting `COAKKA_INSPECT`, run
`"$py" matrix.py`. The [matrix](matrix.py) uses the paths above, reuses
one set of fixtures and prints `PASS host` for each successful program.

## Try the controls by hand

The two commands are `PROGRAM serve ROOT UPSTREAM_PORT` and
`PROGRAM secure ROOT`. This helper opens a disposable root and an HTTP/1.1
origin on a free port. It leaves the keyboard connected to each program.
Use `stop` or close standard input to end each session.
Replace the last two arguments with another host command if desired.

```sh
"$py" -c '
from smoke import fixtures, upstream
import subprocess, sys

with fixtures() as root:
    print("Test directory", root, flush=True)
    with upstream() as origin:
        subprocess.run([*sys.argv[1:], "serve", root, str(origin.server_port)], check=True)
    subprocess.run([*sys.argv[1:], "secure", root], check=True)
' "$py" python/operations.py
```

1. Copy the URL from `READY http://127.0.0.1:PORT` and append
   `/app/index.html` in a browser. Upload and download a small test file.
   In the first terminal, enter `fetch`, `stats`, `switch` and `switch` on
   separate lines. Enter `stop`. Expect `STOPPED` and a new HTTPS address.
2. In a second terminal, set `root` to the printed directory and `url`
   to the new HTTPS URL. Run the following command with identity A.

   ```sh
   id=a
   curl --noproxy '*' --fail --max-time 5 --cacert "$root/$id/ca.pem" \
     --cert "$root/$id/client.pem" --key "$root/$id/client.key" "$url/api/status"
   ```

3. Expect `online`. Enter `rotate` in the first terminal, set `id=b` in
   the second, and repeat only the curl command. Expect `online` again.
   Enter `stop` and wait for `STOPPED`. The helper deletes the token,
   local keys and copied files. Keep test credentials private. The
   in-memory upload disappears when the first service closes.

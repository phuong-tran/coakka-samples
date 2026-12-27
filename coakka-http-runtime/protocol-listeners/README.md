# Run the HTTP version samples

Use connector 2.5.1 for Go, C#, Java, Kotlin, Node.js, Bun, Python and Swift.
Go, C and C++ also need the [SDK 2.5.0 for your platform](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1) for these exercises.

Each sample serves `GET /hello` and returns `hello`. Start one mode,
run the matching curl command, then stop the sample before starting a
different mode. Prepare the commands first. C and C++ wait up to 15 seconds
for each request. Send the three `multi` requests in sequence. After curl completes, press Enter to close the C or C++
example.

| Mode | Address | Listener |
| --- | --- | --- |
| [`http1`](../../docs/coakka-http-runtime/guides/http-versions/http1.md) | `http://127.0.0.1:8080/hello` | HTTP/1.1, plain TCP |
| [`http2`](../../docs/coakka-http-runtime/guides/http-versions/http2.md) | `https://127.0.0.1:8443/hello` | HTTP/2, TLS over TCP |
| [`http3`](../../docs/coakka-http-runtime/guides/http-versions/http3.md) | `https://127.0.0.1:8443/hello` | HTTP/3, QUIC over UDP |
| [`multi`](../../docs/coakka-http-runtime/guides/http-versions/multi.md) | `https://127.0.0.1:8443/hello` | One HTTPS port for HTTP/1.1, HTTP/2 and HTTP/3 |

## Prepare the samples

From a shell with Git, clone the samples and enter the checkout. If you
already have a checkout, start at its root.

```sh
git clone https://github.com/phuong-tran/coakka-samples.git
cd coakka-samples
certs="$PWD/http-test-tls"
cd coakka-http-runtime/protocol-listeners
```

Run your language's `http1` command below. From another terminal, make a
plain HTTP/1.1 request after the server prints its address.

```sh
curl --noproxy '*' --http1.1 --fail --max-time 5 http://127.0.0.1:8080/hello
```

Expected body is `hello`. Stop the server with Ctrl+C, or press Enter for
C/C++. The C# and Swift samples exit after serving the request.

### Try HTTPS

Generate short-lived loopback credentials before selecting `http2`, `http3`
or `multi`. The sample reads credentials only in these modes.

```sh
bash ../scripts/generate-test-certificates.sh "$certs"
```

Use the curl command in the mode's linked guide from the root of the Samples
checkout to check the status and negotiated version. All ten examples support `multi`. For C and C++,
send one request in standalone mode or all three in `multi` before pressing Enter.

## Node.js or Bun

Use Node.js 22 or newer, or Bun 1.2.22 or newer, and
[prepare the samples](#prepare-the-samples). Both runtimes use
[the same sample](server.mjs).

```sh
npm install --no-save coakka-http-runtime-node@2.5.1
node server.mjs http1 "$certs"
```

```sh
bun add coakka-http-runtime-bun@2.5.1
bun server.mjs http1 "$certs"
```

## Python

Use CPython 3.11 or newer and [prepare the samples](#prepare-the-samples).
Install the wheel from PyPI.
[Python source](server.py)

```sh
python3 -m venv .venv
.venv/bin/python -m pip install coakka-http-runtime-python==2.5.1
.venv/bin/python server.py http1 "$certs"
```

## Go

Use Go 1.23+, cgo and a C11 compiler. On native Windows ARM64 use Go
1.25.5+ and a matching compiler. The [listener](go/main.go) uses the
[v2.5.1 module](go/go.mod) and the separate HTTP SDK 2.5.0.

From the **Samples root**, run these commands in Bash. If you followed
[Prepare the samples](#prepare-the-samples), return with `cd ../..` first.
Choose a new directory for the SDK. If you already extracted SDK 2.5.0,
skip the installer and point `COAKKA_HTTP_SDK` at its root.

```sh
bash scripts/install-go-http-sdk.sh "$HOME/coakka-http-sdk-2.5.0"
export COAKKA_HTTP_SDK="$HOME/coakka-http-sdk-2.5.0"
bash run.sh coakka-http-runtime go
```

The [installer](../../scripts/install-go-http-sdk.sh) selects the
[release archive](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1)
for `go env GOOS GOARCH` and verifies its [SHA-256](../../scripts/go-http-sdk.sha256)
before extraction. Keep the SDK in place. Use a path without commas,
double quotes or newlines. The [launcher](../../scripts/run-go-http.sh)
configures the include and library paths, including the DLL search path
in Git Bash. It selects the Xcode SDK on macOS if `SDKROOT` is unset.

Wait for `listening on 127.0.0.1:8080`. Make the
[HTTP/1.1 request](#prepare-the-samples) in a second terminal, check
for `hello` and stop with Ctrl+C. After [generating certificates](#try-https),
choose `http2`, `http3` or `multi` on port 8443. From the Samples root run
one mode at a time.

```sh
bash run.sh coakka-http-runtime go http2 "$PWD/http-test-tls"
bash run.sh coakka-http-runtime go multi "$PWD/http-test-tls"
```

To compile manually on macOS or Linux, start at the Samples root with
`COAKKA_HTTP_SDK` set to an absolute path. Use `.` for the unused certificate
directory in HTTP/1.1 mode.

```sh
cd coakka-http-runtime/protocol-listeners/go
CGO_ENABLED=1 CGO_CFLAGS="\"-I$COAKKA_HTTP_SDK/include\"" \
  CGO_LDFLAGS="\"-L$COAKKA_HTTP_SDK/lib\"" \
  go build -mod=readonly -ldflags "-r \"$COAKKA_HTTP_SDK/lib\"" -o server .
./server http1 .
```

Use the [Go installation guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/go/README.md)
for Windows PowerShell or compiler setup. The explicit `go smoke` command
selects the archived 1.0.0 workflow. To run a self-checking service with a
worker and Logger, try the [Go Stock API](../../coakka-runtime/scenarios/stock-api-go/README.md).

## Java and Kotlin

Use JDK 17 and Maven. The [project](pom.xml) compiles [Server.java](Server.java)
and [Server.kt](Server.kt). Its [parent POM](../jvm/pom.xml) resolves
`io.github.phuong-tran.coakka:coakka-http-runtime-jvm:2.5.1`, Kotlin
stdlib 2.3.10 and the native ZIP from Maven Central. Maven chooses the ZIP
for its own JVM. Use the same JDK to run the server. Check `mvn -version`
and `java -version` if the architectures differ.

From the **Samples root**, choose one command. If you followed
[Prepare the samples](#prepare-the-samples), first return with `cd ../..`.

```sh
bash run.sh coakka-http-runtime java
bash run.sh coakka-http-runtime kotlin
```

Both default to `http1`. Wait for `listening on 127.0.0.1:8080`, then send
the [HTTP/1.1 request](#prepare-the-samples) from another terminal.
Check for `hello` and press Ctrl+C to close before switching servers.

For HTTPS, [generate the test certificates](#try-https) first. From the
Samples root pass the mode and certificate directory. Either language
accepts `http2`, `http3` and `multi` on port 8443.

```sh
bash run.sh coakka-http-runtime java http2 "$PWD/http-test-tls"
bash run.sh coakka-http-runtime kotlin multi "$PWD/http-test-tls"
```

The explicit `kotlin smoke` command uses the historical archive workflow.
For a self-checking HTTP endpoint with Runtime and Logger, try the Stock API
in [Java](../../coakka-runtime/scenarios/stock-api-java/README.md) or
[Kotlin](../../coakka-runtime/scenarios/stock-api-kotlin/README.md).

### Run directly with Maven

From `coakka-http-runtime/protocol-listeners`, run the Java server as shown
or substitute `ServerKt` for `Server`. The final argument supplies the
certificate directory and is unused for `http1`.

```sh
mvn compile
java -Djava.library.path=target/coakka/native \
  -cp "target/classes:target/dependency/*" Server http1 .
```

In Windows PowerShell, add the extracted DLL directory to the process
`PATH` before launching. Use `curl.exe` for the request.

```powershell
mvn compile
$env:PATH = "$(Resolve-Path target/coakka/native);$env:PATH"
java "-Djava.library.path=target/coakka/native" -cp "target/classes;target/dependency/*" Server http1 .
```

### Use a manually prepared classpath

Resolve the JVM 2.5.1 JAR and matching platform classifier ZIP from Maven
Central, using either Maven or Gradle. The connector requires Kotlin
stdlib 2.3.10 at runtime. Extract the ZIP and set `native_dir` to the
directory containing both native libraries. Set `connector_jar` and
`kotlin_stdlib` to the absolute paths of the JARs.
[JVM installation guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/jvm/README.md)

The following commands use macOS or Linux shell syntax. On Windows,
prepend the extracted native directory to `PATH` as above and separate
classpath entries with `;`. Set `certs` to the test certificate directory
or `.` for `http1`.

Run the Java server with your own classpath.

```sh
java -Djava.library.path="$native_dir" \
  -cp "$connector_jar:$kotlin_stdlib" Server.java http1 "$certs"
```

With the Kotlin compiler on your PATH, compile and run the Kotlin server.

```sh
kotlinc -jvm-target 17 -cp "$connector_jar:$kotlin_stdlib" Server.kt -d classes
java -Djava.library.path="$native_dir" \
  -cp "classes:$connector_jar:$kotlin_stdlib" ServerKt http1 "$certs"
```

## C and C++

Use CMake 3.24 or newer and [prepare the samples](#prepare-the-samples).
Set `sdk` to the absolute directory of the verified and extracted
[SDK 2.5.0](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1).
Use a C11 and a C++20 compiler. Both programs register the same route.
The C++ example releases the service through a scope owner.
[C source](server.c) · [C++ entry point](server.cpp)

If CMake fails its compiler check on macOS, follow the
[matching macOS toolchain steps](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/native/README.md#choose-a-matching-macos-compiler-and-sdk)
and configure again in a fresh build directory.

```sh
cmake -S . -B build -DCMAKE_PREFIX_PATH="$sdk"
cmake --build build
./build/coakka-http-c http1 "$certs"
# Run the C++ executable separately.
./build/coakka-http-cpp http1 "$certs"
```

### C and C++ on native Windows

Install Visual Studio 2022 with Desktop development with C++. Verify the
Windows x86-64 SDK archive against `SHA256SUMS` in its release directory and
extract it. In PowerShell at the root of the Samples checkout, set `$sdk` to
the directory containing the SDK's `include` and `lib` directories.

```powershell
$sdk = (Resolve-Path .\http-sdk).Path
$certs = Join-Path $PWD 'http-test-tls'
$vsOptions = @()
# $vsOptions = @('-DCMAKE_GENERATOR_INSTANCE=C:\Program Files\Microsoft Visual Studio\2022\Community')
cmake -S coakka-http-runtime/protocol-listeners -B build-http -G "Visual Studio 17 2022" -A x64 "-DCMAKE_PREFIX_PATH=$sdk" @vsOptions
if ($LASTEXITCODE -ne 0) { throw "CMake configuration failed" }
cmake --build build-http --config Release
if ($LASTEXITCODE -ne 0) { throw "Sample build failed" }
.\build-http\Release\coakka-http-c.exe http1 $certs
```

From another PowerShell session, run
`curl.exe --noproxy "*" --http1.1 --fail http://127.0.0.1:8080/hello`.
Expect `hello`. Press Enter to stop the C sample, then repeat with
`.\build-http\Release\coakka-http-cpp.exe http1 $certs`.
This mode accepts a certificate directory argument without reading it.
If CMake chooses the wrong Visual Studio installation, use the optional
`$vsOptions` line and see how to
[select the x64 toolset](../../coakka-runtime/native/README.md#select-a-visual-studio-installation).

## C#

After you [prepare the samples](#prepare-the-samples), run the [C# project](csharp/) with
the .NET 8 runtime and a .NET 8 or newer SDK. The project restores `CoAkka.Http.Runtime` 2.5.1
from NuGet. Use one mode at a time.

```sh
dotnet run --project csharp -- http1
dotnet run --project csharp -- multi "$certs"
```

Use `http2 "$certs"` or `http3 "$certs"` for the corresponding standalone
listener. The example exits after serving one request in a standalone
mode or three requests in `multi` mode, then drains the listener.
Send each `GET /hello` within 15 seconds. On timeout the example reports
the missing request, drains, stops and exits with an error. For a buffered
`POST` that calls a worker, run the [C# Stock API](../../coakka-runtime/scenarios/stock-api-csharp/README.md).

## Swift

After you [prepare the samples](#prepare-the-samples), run the [SwiftPM project](swift/) with Swift 6.0 or later. Its manifest
resolves `coakka-http-runtime-swift` 2.5.1 and imports `CoAkkaHttp`.
On macOS 14 or newer on Apple silicon, run the project from the `protocol-listeners` directory.

```sh
swift run --package-path swift Server http1
swift run --package-path swift Server multi "$certs"
```

On Linux, have LLD on PATH and build with
`swift build --package-path swift -Xswiftc -use-ld=lld`. On Windows, build
with `swift build --package-path swift`. Locate the executable directory
with `swift build --package-path swift --show-bin-path`. From the resolved package checkout under
`swift/.build/checkouts/coakka-http-runtime-swift`, copy the Core and bridge
libraries from the matching directory to the executable directory.

| Host | Package directory | Copy to the executable directory |
| --- | --- | --- |
| Linux ARM64 | `Native/linux-arm64/` | `libcoakka_http_host.so.1`, `libcoakka_http_managed_host.so` |
| Linux x86_64 | `Native/linux-x64/` | `libcoakka_http_host.so.1`, `libcoakka_http_managed_host.so` |
| Windows ARM64 | `Native/win-arm64/` | `coakka_http_host.dll`, `coakka_http_managed_host.dll` |
| Windows x86_64 | `Native/win-x64/` | `coakka_http_host.dll`, `coakka_http_managed_host.dll` |

On Windows keep the SwiftPM-built `CoAkkaHttp.dll` alongside `Server.exe`
and have the Swift runtime on PATH. Run the built `Server` or `Server.exe`
with `http1`, `http2 "$certs"`, `http3 "$certs"` or `multi "$certs"`.
The sample exits after serving one request in a standalone mode or three
in `multi` mode. For local candidate testing, set
`COAKKA_HTTP_SWIFT_PACKAGE` to the absolute path of the unpacked SwiftPM
package and use the native files from that package instead of the checkout.

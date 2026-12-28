# Customer CRUD with CoAkka HTTP Runtime

Build one JSON API in C, C++, Go, Rust, Java, Kotlin, Python, Node.js, Bun, C# or Swift. Each app runs
CoAkka HTTP Runtime in its own process and registers ordinary handlers
through its language connector. Core handles HTTP and route matching. The
app owns input validation, customer records, and storage.

The sample uses [HTTP Runtime 2.5.1](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/release-2.5.1.md)
and Rust 2.5.2 on Core 2.5 with SDK 2.5.0 and C ABI 10.
Run one at a time. The examples listen on `127.0.0.1:8080` by default.

Choose the [API only](#run-a-server) or [add the shared frontend](#run-the-shared-frontend).
The API, storage and command-line flags stay the same.

## Run a server

Clone [coakka-samples](https://github.com/phuong-tran/coakka-samples) and
open `coakka-http-runtime/customer-crud`. The terminal commands below
use macOS or Linux shell syntax.

### C and C++

For C, C++ and Go, extract the [SDK 2.5.0 archive for your host](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1).
Check its digest and set `sdk` to the absolute path containing `include` and
`lib`. Use CMake 3.24+, C11, C++20, pkg-config, libutf8proc and SQLite 3.38+
with JSON enabled. On macOS select a matching compiler and SDK.

```sh
cmake -S native -B build -DCMAKE_PREFIX_PATH="$sdk"
cmake --build build
./build/customer-c
# After stopping the C server
./build/customer-cpp
```

Compare [C](native/server.c) and [C++](native/server.cpp) service ownership.
Both use [the same application](native/customers.c) and one SQLite connection.
The in-memory option uses SQLite's `:memory:` database. The app bounds the
list response and returns 503 if the result is too large.

### Go

Use Go 1.23+ with a C compiler and the [same SDK](#c-and-c). The Go
[handlers](go/main.go) use a single database connection. The SQLite driver
needs cgo even for the in-memory database.

```sh
cd go
CGO_ENABLED=1 CGO_CFLAGS="-I$sdk/include" \
  CGO_LDFLAGS="-L$sdk/lib -Wl,-rpath,$sdk/lib" go build -o customer-go .
./customer-go
```

### Rust

Use a recent stable Rust toolchain, Cargo and a C compiler for SQLite.
The [server](rust/src/main.rs) registers the same buffered routes through
the connector’s public Runtime API. [customers.rs](rust/src/customers.rs)
owns name validation, SQL and JSON. Cargo selects the packaged native
library for the local run.

```sh
cargo run --locked --manifest-path rust/Cargo.toml
```

Use a separator for program arguments, for example
`cargo run --locked --manifest-path rust/Cargo.toml -- --db ./customers.sqlite`.
The in-memory mode uses SQLite’s `:memory:` database.

### C#

With .NET 8, build the [project](csharp/CustomerApi.csproj) and run
the compiled server. [Program.cs](csharp/Program.cs) owns startup and shutdown.

```sh
dotnet build csharp -c Release
dotnet csharp/bin/Release/net8.0/CustomerApi.dll
```

### Swift

Use Swift 6 and the SQLite development headers. On Apple silicon with macOS
14 or later, build and run the [executable](swift/Sources/CustomerApi/main.swift). This Swift exercise targets macOS and Linux.

```sh
swift build --package-path swift -c release
swift/.build/release/CustomerApi
```

On Linux, install LLD, pkg-config and the SQLite development headers.
Use `swift build --package-path swift -c release -Xswiftc -use-ld=lld`.
Copy the two [matching Linux libraries](../protocol-listeners/README.md#swift)
to the directory printed by `swift build --package-path swift -c release --show-bin-path`.

### Node.js or Bun

Use Node.js 22.13+ with `node:sqlite` or Bun 1.2.22+ with `bun:sqlite`.
Use npm to install both pinned packages. Each host loads its own connector.

```sh
cd node
npm ci
node server.mjs
# Or run the same application with Bun after stopping Node.js
bun server.mjs
```

[`server.mjs`](node/server.mjs) groups the routes and shares small JSON
and path helpers. [`repository.mjs`](node/repository.mjs) owns customer storage.
The synchronous SQLite calls run on the JavaScript thread and are intended
for this small local exercise.

### Python

Use CPython 3.11 or newer.

```sh
cd python
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python server.py
```

[`server.py`](python/server.py) registers ordinary functions, much as Flask
users group view functions. [`repository.py`](python/repository.py) uses the
standard library and serializes access to its SQLite connection from host
handler threads.

### Java and Kotlin on JVM

Use JDK 17 and Maven. Pick the native classifier for the operating system
and CPU used by the Java process. Maven Central supplies the 2.5.1 JVM JAR
and the corresponding native ZIP.

| Host | Classifier |
| --- | --- |
| macOS arm64 | `macos-aarch64` |
| Linux x64 | `linux-x86_64` |
| Linux arm64 | `linux-aarch64` |
| Windows x64 | `windows-x86_64` |
| Windows arm64 | `windows-aarch64` |

Build either the [Java API](java/src/main/java/CustomerApi.java) or the Kotlin API.
Run each block from the customer-crud directory.

```sh
cd java
mvn -Dnative.classifier=macos-aarch64 package
java -Djava.library.path=target/coakka/native \
  -cp 'target/classes:target/dependency/*' CustomerApi
```

```sh
cd kotlin
mvn -Dnative.classifier=macos-aarch64 package
java -Djava.library.path=target/coakka/native \
  -cp 'target/classes:target/dependency/*' CustomerApiKt
```

On Windows use `"target/classes;target/dependency/*"` as the classpath.
[`CustomerApi.kt`](kotlin/src/main/kotlin/CustomerApi.kt) wires a
`CustomerController` to a `CustomerService` at startup.
[`CustomerRepository.kt`](kotlin/src/main/kotlin/CustomerRepository.kt)
defines the storage boundary. Route registration takes the place of
`@GetMapping` and `@PostMapping`. Construction and wiring are explicit.

## Run the shared frontend

Start in `coakka-http-runtime/customer-crud` with Python 3.9+ for the static
build. Run the following once, then start **one** of the servers above in
the same shell. Keep the absolute path if you change directories.

```sh
python3 web/build.py
export CUSTOMER_WEB="$PWD/web/dist"
```

For example, with the Python environment installed, run
`python/.venv/bin/python python/server.py`. With Node.js installed and
`npm ci` complete in `node/`, run `node node/server.mjs` instead.
In PowerShell set `$env:CUSTOMER_WEB = (Resolve-Path web/dist).Path`
after the build. Leave the variable unset for the original API-only mode.

Open [Customers](http://127.0.0.1:8080/app/) or
[Khách hàng](http://127.0.0.1:8080/app/?lang=vi). Create Phuong, copy the
address, reload and change the name to Phuong Tran. The footer shows the
last method, path and status. Delete the customer, then revisit the copied address.
The application still opens and reports the missing record.

| URL | Owner | What to check |
| --- | --- | --- |
| `/app/` and `/app/customers/{id}` | HTTP Runtime serves [index.html](web/index.html) for HTML navigation | The document uses `no-cache` so it can be revalidated. |
| `/assets/` | HTTP Runtime serves the files produced by [build.py](web/build.py) | The CSS and JS names include a content hash. A missing file returns 404. |
| `/customers` and `/customers/{id}` | Application handlers | [customers.js](web/customers.js) uses same-origin fetch. A missing UUID returns a JSON 404. DELETE succeeds with an empty 204. |

The build needs no third-party modules. Run it again after editing
[the stylesheet](web/customers.css) or JavaScript and restart the server.
Only the generated `app` and `assets` directories are public. Keep the
SQLite database, secrets and source outside them. This loopback exercise
uses small local datasets and has no sign-in. Use fictional names.

To try another backend, stop the first one with Ctrl+C and start the next
in the same shell. To keep records, give both the same absolute path with
`--db` and run them one at a time. Use `unset CUSTOMER_WEB` to return to
API-only startup.

## Exercise the API

Wait for `READY http://127.0.0.1:8080`. Use a second terminal.

```sh
curl -i http://127.0.0.1:8080/customers
curl -i -X POST http://127.0.0.1:8080/customers \
  -H 'Content-Type: application/json' \
  --data '{"name":"Ada"}'
```

The first request returns `200 []` on a fresh store. Create returns
`201 Created`, a JSON record with `id` and `name`, and a `Location`
header. Copy its path into `CUSTOMER_PATH` below.

```sh
CUSTOMER_PATH=/customers/REPLACE_WITH_RETURNED_ID
curl -i "http://127.0.0.1:8080$CUSTOMER_PATH"
curl -i -X PUT "http://127.0.0.1:8080$CUSTOMER_PATH" \
  -H 'Content-Type: application/json' \
  --data '{"name":"Ada Lovelace"}'
curl -i -X DELETE "http://127.0.0.1:8080$CUSTOMER_PATH"
curl -i "http://127.0.0.1:8080$CUSTOMER_PATH"
```

| Request | Expected result |
| --- | --- |
| `GET /customers` | `200` and a JSON array |
| `POST /customers` with a valid name | `201`, record and `Location` |
| `GET /customers/{id}` | `200` and the record |
| `PUT /customers/{id}` | `200` and the updated record |
| `DELETE /customers/{id}` | `204` with an empty body |
| Read a valid ID after deleting it | `404`, `{"error":"customer_not_found"}` |
| Write malformed JSON or a missing, blank or oversized name | `400`, `{"error":"invalid_name"}` |
| Use an ID outside the sample's UUID format | `400`, `{"error":"invalid_id"}` |
| Send more than 4 KiB to POST or PUT | `413` from Core before the handler |

Use one `name` field with 1–80 UTF-8 bytes after trimming. The app rejects
NUL, isolated UTF-16 surrogates and the replacement character U+FFFD so a
string binding cannot silently shorten or replace a customer name. Press **Ctrl+C** and
wait for `STOPPED`. Shutdown closes the HTTP service before closing
storage so active handlers can finish.

## Advanced: keep the data in SQLite

Append `--db ./customers.sqlite` to the server command. Create a record,
stop the server, start it with the same file, and fetch the same
`Location`. The existing route and handler code serve the persisted record.

The samples use prepared SQL and a single connection. This loopback lesson
assumes a small trusted dataset. For an internet-facing service, choose
authentication, authorization, pagination, and storage concurrency for the
actual workload. A route helper can stay local to the app. A team that
shares business conventions across several apps can extract a library or an
app-owned addon.

Compare throughput, p99, and resource use with the same payload and storage
behavior before and after adding per-request middleware, validation, or ORM
work. The [published HTTP benchmarks](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/benchmark)
describe their own measured workload.

## Run the same checks against each sample

After installing and building each app, return to this directory. The
smoke runner launches the given server on an ephemeral port, checks both
storage modes, and sends a shutdown signal. Run it on macOS or Linux.

```sh
python3 smoke.py ./build/customer-c
python3 smoke.py ./build/customer-cpp
python3 smoke.py ./go/customer-go
python3 smoke.py dotnet csharp/bin/Release/net8.0/CustomerApi.dll
python3 smoke.py swift/.build/release/CustomerApi
python3 smoke.py node node/server.mjs
python3 smoke.py bun node/server.mjs
python3 smoke.py cargo run --locked --manifest-path rust/Cargo.toml --
python3 smoke.py java -Djava.library.path=java/target/coakka/native \
  -cp 'java/target/classes:java/target/dependency/*' CustomerApi
python3 smoke.py python/.venv/bin/python python/server.py
python3 smoke.py java -Djava.library.path=kotlin/target/coakka/native \
  -cp 'kotlin/target/classes:kotlin/target/dependency/*' CustomerApiKt
```

Each run prints `PASS memory` and `PASS SQLite`. The checks cover all
routes, malformed input, 80 and 81 UTF-8 bytes after trimming, and 4,096
and 4,097 request bytes on POST and PUT. Rejected writes must leave the
record unchanged. Creation and deletion must each survive a restart.
Every server must stop cleanly. The runner deletes its temporary database and logs.

After building all 11 programs, run `python3 matrix.py` here. The
[matrix](matrix.py) also hands one SQLite file from each program to the
next. Each reader checks the previous writer’s Unicode name, lists and
deletes the record, and writes a new one. Only one program opens that
file at a time.

Run `python3 web_smoke.py` from this directory after building all hosts.
For one host, try `python3 web_smoke.py Python` or `python3 web_smoke.py Go`.
The [web checks](web_smoke.py) build one frontend, request it through each
listener and verify ETag revalidation, deep links, the API response after
deletion, missing assets and clean shutdown. Use the browser steps above
to check the interactive form.

# Route warehouse requests and move data between hosts

A store asks `warehouse.bin` where an item belongs. Run two workers, change
which bin receives requests, and check what happens when a caller tries to
restore an older route. Three separate exercises transfer a file, consume
frames and recover from a full receive queue.

The examples use CoAkka Runtime **3.4.1** and **Core 3.4**. Start each
command block in `coakka-runtime/scenarios/operations` on macOS or Linux.
For a first request with a single worker, see [Check stock](../stock-check/README.md).

## Run two workers and a caller

Use CPython 3.11+, Node.js 22+ and npm. These commands install
[`coakka-runtime-python`](python/requirements.txt) and both
[JavaScript packages](javascript/package.json), `coakka-runtime-node`
and `coakka-runtime-bun`, pinned to 3.4.1.

```sh
python3 -m venv python/.venv
python/.venv/bin/python -m pip install --only-binary=:all: -r python/requirements.txt
npm ci --prefix javascript
```

In one terminal, start [bin A in Python](python/warehouse.py).

```sh
python/.venv/bin/python python/warehouse.py worker 127.0.0.1 19371 A
```

In another, start [bin B in Node.js](javascript/warehouse.mjs).

```sh
node javascript/warehouse.mjs worker 127.0.0.1 19372 B
```

Wait for `READY 127.0.0.1:19371` and `READY 127.0.0.1:19372`. If a port is
busy, choose a free one and change it in the caller commands too. In a
third terminal, try both addresses and then route by target.

```sh
node javascript/warehouse.mjs client 127.0.0.1 19371
python/.venv/bin/python python/warehouse.py client 127.0.0.1 19372
node javascript/warehouse.mjs publish 127.0.0.1 19371
python/.venv/bin/python python/warehouse.py replicas 19371 19372
python/.venv/bin/python python/warehouse.py reload 19371 19372
```

| Exercise | What to check |
| --- | --- |
| R11 · `client HOST PORT` | The store sends `locate` to the selected worker. Expect `BIN A` and then `BIN B`. |
| R04 · `publish HOST PORT` | A logs `RECEIVED stock.changed:tea:7` and replies `recorded`. The caller checks that receipt before printing `PASS publish`. |
| R06 · `replicas PORT_A PORT_B` | Core selects between two equally weighted endpoints using weighted round robin. Four calls must yield two replies from each bin for `PASS replicas`. |
| R07 · `reload PORT_A PORT_B` | The caller reads A, applies generation 2 with B and reads B. Core refuses generation 1. A final read must still return B for `PASS reload`. |

Each caller starts its own runtime in `warehouse-demo`. Calls from `store`
allow three seconds. R04 uses an application notification over request/reply.
The receipt confirms a log entry. Durable storage, native `EVENT` delivery
and topic subscriptions are outside this exercise. For R07 the JVM package
reports a general exception, so Java and Kotlin also check that Core's
rejection count increased by one and the applied generation stayed at 2.

Press Enter in each worker terminal and wait for `STOPPED`. End of input
also closes the worker. To swap roles, run the same `worker HOST PORT A`
command with a different program and point any caller at that address.

### Try two machines on a trusted network

The automated R11 check covers loopback only. For a manual run, set
`worker_ip` in both terminals to the worker machine's reachable numeric
IPv4 address. Use an isolated, trusted network where the caller may reach
the worker's TCP port. These examples use plaintext TCP.

```sh
# On the worker machine
python/.venv/bin/python python/warehouse.py worker "$worker_ip" 19371 A
```

```sh
# On the caller machine, after READY
node javascript/warehouse.mjs client "$worker_ip" 19371
node javascript/warehouse.mjs publish "$worker_ip" 19371
```

The worker binds and advertises that address. The two-port `replicas` and
`reload` exercises always use loopback.

## Transfer a file, cancel a stream and recover capacity

These [data lane exercises](python/lanes.py) run on loopback without the
warehouse workers. Use a fresh disposable directory for each run. The
following Bash block writes a 65,537-byte binary fixture and removes its
own directory on exit, including any partial transfers and checkpoints.
Set `COAKKA_SAMPLE_WORK_ROOT` to an existing writable directory to choose
where the sample and test drivers create their temporary files.

```bash
(
  set -eu
  work=$(mktemp -d "${COAKKA_SAMPLE_WORK_ROOT:-$PWD}/.warehouse.XXXXXXXX")
  trap 'rm -rf -- "$work"' EXIT
  mkdir "$work/pressure"
  digest=$(python3 - "$work/input.bin" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys

data = bytes(range(256)) * 256 + b"!"
Path(sys.argv[1]).write_bytes(data)
print(sha256(data).hexdigest())
PY
  )
  python/.venv/bin/python python/warehouse.py file "$work" "$digest"
  cmp "$work/input.bin" "$work/output.bin"
  test ! -e "$work/rejected.bin"
  python/.venv/bin/python python/warehouse.py stream
  python/.venv/bin/python python/warehouse.py pressure "$work/pressure"
)
```

- **R08 · `file ROOT SHA256HEX`** checks both File Lane terminals and
  publishes `output.bin`. The program changes the expected digest for a
  second attempt and checks that `rejected.bin` never appears. An incorrect
  initial digest must fail without publishing `output.bin`. Expect `PASS file`
  only after the valid transfer and the intentional rejection.
- **R09 · `stream`** delivers `frame-1`, `frame-2`, `frame-3` in order, checks
  completion, then cancels a separate prepared session. Expect `PASS stream`.
- **R10 · `pressure ROOT`** reserves receive capacity until Core refuses more
  work. The program cancels reservations, releases the records and verifies
  that another reservation succeeds. Look for the capacity diagnostic and
  `PASS pressure`.

## Build the other hosts

Append the mode and arguments shown above to any program below. All ten
hosts support `worker`, `client`, `publish`, `file`, `stream` and `pressure`.
Swift needs a peer caller for `replicas` and `reload`. C# needs one for
`reload`. Both can serve as workers throughout.

### C and C++

Use CMake 3.20+, C11 and C++20 compilers, curl, tar and shasum.
This downloads and verifies the [Core 3.4 SDK](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/native/releases/3.4%2B2af7d7bbff82400ef7a4193ea74e764c67c8e5e8).
The [C](native/main.c) and [C++](native/main.cpp) entry points share
[warehouse routing](native/warehouse.c), [file transfers](native/files.c)
and [streams](native/streams.c).

```sh
(
  set -eu
  mkdir -p build
  archive=coakka-runtime-native-v2-3.4.tar.gz
  release=3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8
  base=https://raw.githubusercontent.com/phuong-tran/coakka-publish/b85879cc9d4010968676218eaac5b84381ff046c
  curl -fsSL "$base/coakka-runtime/native/releases/$release/$archive" -o "build/$archive"
  echo "79e06520d250fb234ee3d8dc6413b65d10649dddf54840b55e13045a15395d0a  build/$archive" | shasum -a 256 -c -
  tar -xzf "build/$archive" -C build
  cmake -S native -B build/native -DCMAKE_PREFIX_PATH="$PWD/build/coakka-runtime-native-v2-3.4"
  cmake --build build/native
)
./build/native/warehouse-c stream
./build/native/warehouse-cpp stream
```

### Go

Use Go 1.22.12+ and a C compiler. The [Go program](go/main.go) uses
`github.com/phuong-tran/coakka-runtime-go/v3` at `v3.4.1`.

```sh
(cd go && go build -mod=readonly -o warehouse .)
./go/warehouse stream
```

### Java and Kotlin

Use JDK 17 and Maven. [Java](java/src/main/java/Warehouse.java) and
[Kotlin](kotlin/src/main/kotlin/Warehouse.kt) both resolve
`io.github.phuong-tran.coakka:runtime:3.4.1`. Each project's `Transfers`
file covers R08 and R10, and `Frames` covers R09.

```sh
mvn -f java/pom.xml package
java -cp 'java/target/classes:java/target/dependency/*' Warehouse stream
mvn -f kotlin/pom.xml package
java -cp 'kotlin/target/classes:kotlin/target/dependency/*' WarehouseKt stream
```

### Bun

Use Bun 1.3.14+ with the same npm install as Node.js. The shared program
loads the matching connector and runs Bun's stream mailbox waits in
[a worker](javascript/stream-worker.mjs).

```sh
npm ci --prefix javascript
bun javascript/warehouse.mjs stream
```

### C#

Use the .NET 8 SDK for the [C# program](csharp/Program.cs). The lockfile
pins `CoAkka.Runtime` 3.4.1.

```sh
dotnet restore csharp --locked-mode
dotnet build csharp -c Release --no-restore
dotnet csharp/bin/Release/net8.0/Operations.dll stream
```

### Swift

Follow the [Swift prerequisites](../../swift/registry-basic/README.md).
The [Swift program](swift/Sources/Operations/Operations.swift) uses the
`coakka-runtime-swift` 3.4.1 tag.

```sh
swift build --package-path swift --force-resolved-versions -c release
swift/.build/release/Operations stream
```

## Check one program or all ten

Use Python 3.11+ from this directory. [The smoke driver](smoke.py)
starts both workers on free loopback ports and checks the seven exercises,
worker shutdown and an incorrect initial digest. A successful run ends
with `PASS warehouse and shutdown`. The peer options below use Go for the
caller modes missing from C# and Swift.

```sh
python3 smoke.py python/.venv/bin/python python/warehouse.py
python3 smoke.py dotnet csharp/bin/Release/net8.0/Operations.dll --reload-peer ./go/warehouse
python3 smoke.py swift/.build/release/Operations --routing-peer ./go/warehouse
```

After building all ten programs, run both [matrix checks](matrix.py)
from the operations directory.

```sh
python3 matrix.py
python3 matrix.py --pairs
```

The first command runs each host's exercises and prints `PASS host` after
shutdown. It labels Go-assisted cases as `peer caller`. The second runs
messaging only, with 100 directed caller/worker combinations including
same-language pairs. Each pair checks both bin addresses and a notification
to A. Nine callers also check replicas and eight check reload, giving
90 replica and 80 reload combinations. After both workers stop, each
`PASS pair` line lists the modes that ran. A failed command stops the run.

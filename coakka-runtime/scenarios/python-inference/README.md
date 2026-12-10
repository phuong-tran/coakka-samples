# Call Python inference from Go or Kotlin/JVM

Run a Python worker that owns the `ai.classify` target. A Go or Kotlin caller
sends UTF-8 text through CoAkka Runtime and receives a classification. Each
process loads its own connector and communicates with the other process
over TCP loopback.

~~~text
Go or Kotlin/JVM caller -> ai.classify -> Python worker -> classification reply
~~~

The worker uses a deterministic rule. Text with “invoice” returns `billing`.
Other valid text returns `general`. Empty, malformed UTF-8 or more than 256 bytes
returns the application reply `invalid_input`. A real worker can load its model
once at startup and replace the rule in [inference_worker.py](worker/inference_worker.py).

## Install

| Role | Prerequisite | Exact package |
| --- | --- | --- |
| Python worker | Standard CPython 3.11 or later | PyPI `coakka-runtime-python==3.3.2` in [requirements.txt](worker/requirements.txt) |
| Go caller | Go 1.22.12 or later and a matching C compiler with cgo enabled | `github.com/phuong-tran/coakka-runtime-go/v3@v3.3.2` in [go.mod](go-client/go.mod) |
| Kotlin/JVM caller | JDK 17 with Maven 3.9 or Gradle 9.2.1 | Maven Central `io.github.phuong-tran.coakka:runtime:3.3.2` in [pom.xml](jvm-client/pom.xml) and [build.gradle.kts](jvm-client/build.gradle.kts) |

The packages use CoAkka Runtime Core 3.3, ABI 1. Check the
[platform and package guide](../../../docs/coakka-runtime/reference/runtime-package-platform-evidence.md)
for the OS and CPU of each process. The commands below assume a POSIX shell
and this example's directory as the starting point.

## Start the Python worker

In terminal A:

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r worker/requirements.txt
.venv/bin/python worker/inference_worker.py
~~~

Wait for `Python worker ready on 127.0.0.1:19328`. On PowerShell, use
`py -m venv .venv` and `.\.venv\Scripts\python.exe` for the matching Python
commands. The worker binds only to loopback for this exercise.

## Call the worker

Choose a caller in terminal B. Go and Kotlin both use one configured
endpoint and one 2,000 ms wait budget by default.

### Go

~~~sh
cd go-client
go run -mod=readonly .
~~~

### Kotlin/JVM with Maven

~~~sh
mvn -q -f jvm-client/pom.xml compile exec:java
~~~

### Kotlin/JVM with Gradle

~~~sh
gradle -q -p jvm-client run
~~~

Each caller prints `Python classified: billing` and closes its Runtime
before exiting. Keep Python running between callers or press Ctrl+C in
terminal A and wait for `Python worker stopped.`

If JVM startup reports `native module cache is full`, give this example a
private cache. In a POSIX shell, run these commands once in terminal B before
repeating the Maven or Gradle command:

~~~sh
mkdir -m 700 .runtime-native
export JAVA_TOOL_OPTIONS="-Dcoakka.runtime.nativeDir=\"$PWD/.runtime-native\""
~~~

## Try the two failure cases

| Case | What to do | What to expect |
| --- | --- | --- |
| Worker stopped | Stop Python and run the same caller again. | The caller exits with a request failure and no classification. Confirm that the expected worker and port are available before sending another request. |
| Caller deadline | Start Python with `--delay-ms 4000`, then use one of the shorter calls below. | Python reports `Classification started.` The caller exits with a request failure while that work is still in progress. Python can finish after the caller stops waiting. |

Run one of these commands to set a 650 ms wait budget:

~~~sh
(cd go-client && go run -mod=readonly . --timeout-ms 650)
mvn -q -f jvm-client/pom.xml compile exec:java -Dexec.args="19328 650"
gradle -q -p jvm-client run --args="19328 650"
~~~

The Go caller accepts `--port`, `--timeout-ms` and `--text`. The JVM caller
accepts positional arguments `[port] [timeout-ms] [text]`. The delay is
simulated in the Python application. When Core supplies a Deadletter, each
caller prints its reason. A failed call can also carry another connector
error, depending on which stage failed. Each invocation sends one request.
For expensive or state-changing work, use an application job ID to reconcile
the outcome before deciding whether to submit again.

## Run the smoke test

The test launches short-lived workers on local ports from a POSIX shell and
uses the installed connectors. It creates and removes its own JVM native
cache. Build Go and choose one JVM build:

~~~sh
(cd go-client && go build -mod=readonly -o inference-client .)
~~~

With Maven:

~~~sh
mvn -q -f jvm-client/pom.xml compile org.apache.maven.plugins:maven-dependency-plugin:3.8.1:copy-dependencies -DincludeScope=runtime
.venv/bin/python tests/smoke.py --go-client go-client/inference-client \
  --jvm-classpath 'jvm-client/target/classes:jvm-client/target/dependency/*'
~~~

With Gradle:

~~~sh
gradle -q -p jvm-client installDist
.venv/bin/python tests/smoke.py --go-client go-client/inference-client \
  --jvm-classpath 'jvm-client/build/install/inference-client/lib/*'
~~~

The smoke checks ordinary and invalid-input replies, a stopped worker, and
expiry while Python is still processing, for both callers. Each worker
closes and releases its port.

## Use the example with a coding assistant

Give the assistant the [Go caller](go-client/main.go), the
[Kotlin caller](jvm-client/src/main/kotlin/InferenceClient.kt) or the
[Python worker](worker/inference_worker.py) for the part being adapted.
Keep the documented connector version and check the
[smoke test](tests/smoke.py) for the failure behavior.
[The Portal walkthrough](https://coakka.io/en/runtime-python-inference.html)
explains where File Lane and Stream Lane fit for larger inputs or incremental
output.

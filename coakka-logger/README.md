# CoAkka Logger Samples

[Choose a Logger package](../docs/common/current-packages.md#coakka-logger)
 · [Run a first example](../docs/coakka-logger/README.md#start-with-one-consumer)
 · [AI-assisted integration](../docs/coakka-logger/guides/ai-assisted-integration.md)
 · [All products](../README.md)

**Native-backed logging across languages.**

CoAkka Logger is a **cross-platform logging library** for **polyglot
applications**. Its language connectors share a native logging core with
bounded storage and explicit acceptance or refusal of records.

Logs help explain what an application is doing, but producing and writing them
also uses the application's resources. A burst of messages or a slow output
destination can turn logging into part of the performance problem.

CoAkka Logger gives applications bounded log storage, explicit acceptance or
refusal and counters for observing pressure across host languages. These
examples show how to submit, read and count records, then test what happens
when producers get ahead of the consumer. Logger can be used independently
of CoAkka Runtime and CoAkka HTTP Runtime.

Try the Stock API in [Swift](../coakka-runtime/scenarios/stock-api-swift/README.md), [Bun](../coakka-runtime/scenarios/stock-api-bun/README.md), [Rust](../coakka-runtime/scenarios/stock-api-rust/README.md), [C and C++](../coakka-runtime/scenarios/stock-api-native/README.md), [Go](../coakka-runtime/scenarios/stock-api-go/README.md), [Java](../coakka-runtime/scenarios/stock-api-java/README.md), [Kotlin](../coakka-runtime/scenarios/stock-api-kotlin/README.md), [C#](../coakka-runtime/scenarios/stock-api-csharp/README.md), [Python](../coakka-runtime/scenarios/stock-api-python/README.md)
or [Node.js](../coakka-runtime/scenarios/stock-api-node/README.md)
to see how queue pressure affects logging during real HTTP requests.

Read the [product documentation](../docs/coakka-logger/README.md) for the full guide.

Choose your [language guide](#language-guides) first. Each has its own package,
prerequisites and basic example. The Node.js commands below are one illustration.

## Start With One Consumer

Run the following commands from the Samples root.

```sh
bash run.sh coakka-logger list
bash run.sh coakka-logger node
bash run.sh coakka-logger node pressure
```

Read the [Node.js guide](node/README.md) for prerequisites. Its basic and pressure
examples install the exact published `coakka-logger-node@1.2.7` package. Choose
another host from the language table below and follow that guide's package and
platform requirements. [Current Packages](../docs/common/current-packages.md) lists
independently versioned coordinates.

The language alone selects `basic`. For example, run
`bash run.sh coakka-logger swift` to read one record or
`bash run.sh coakka-logger swift pressure` to fill the queue.
Use `c` or `cpp` to run only that language, or `native` for both.
`bash run.sh coakka-logger help` lists the available commands.

The basic example starts one logger, emits one record, reads it and inspects
counters, then closes the logger. This is **manual drain**: the sample owns
reading and displaying records. It is not a background file or collector setup.

## How Logging Can Slow An Application

| Work | Possible application cost | What to check |
| --- | --- | --- |
| Message construction, serialization and diagnostic capture | CPU spent before admission, even if a later call is refused. | Avoid constructing expensive disabled messages. |
| Temporary strings, objects and buffers | Memory traffic and, in managed hosts, allocation and garbage-collection work. | Message size and allocation/GC measurements under realistic load. |
| Shared state and synchronization | Contention between producers and the consumer. | Logging-call latency and application tail latency. |
| Console, file or collector output | A slow destination can stall a thread that writes synchronously. | Sink latency, failures and where output runs. |
| Retained asynchronous work | Backlog uses memory; a bounded queue eventually fills if output cannot keep up. | Queue depth, high-water mark and rejected writes. |

A bounded queue makes overload visible; it does not remove these costs or make
an overloaded destination faster. Increasing capacity can absorb a burst, but
retains more records and can delay when operators see them. Keep app-created
messages and downstream sink buffers bounded too.

For an already started Node.js `logger`, check before constructing an expensive
message using the supported level/category probe:

```js
if (logger.isEnabledForCategory("orders", CoakkaLoggerLevel.DEBUG)) {
  logger.debug("orders", JSON.stringify(diagnosticState));
}
```

Here `diagnosticState` is application data. The probe avoids that serialization
when disabled; it does not reserve queue space. Handle the final logging call's
result or error. The application still owns redaction and should avoid putting
credentials or large business payloads in diagnostic messages.

## Observe Pressure Instead Of Hiding It

The [Node pressure example](node/pressure/README.md) deliberately attempts eight
enabled writes with `queueCapacity: 2` before reading any records. It uses
`logger.info(...)`, catches `LoggerStatusError`, reads records with
`logger.poll()` and inspects `logger.stats()`. Its assertions require:

```text
coakka_logger_pressure attempts=8 accepted=2 rejected=6 capacity=2 highWatermark=2
coakka_logger_stats emitted=2 delivered=2 dropped=6
```

This check measures queue admission. It counts six queue-full refusals
and reads the two admitted records before closing the logger. The [Swift](swift/pressure/README.md)
and [C and C++](native/pressure/README.md) pressure examples also check
filtering and an oversized record separately from the eight writes.

Use these Node.js snapshot fields when monitoring a similar integration:

| Field | Read it as |
| --- | --- |
| `queueCapacity` | The configured record-count limit. Category/message size bounds are separate. |
| `queueDepth` | Records currently waiting in the queue. Sustained growth needs investigation. |
| `queueHighWatermark` | Peak queue depth for this logger instance. |
| `emittedCount` | Records admitted into the native queue. |
| `deliveredCount` | Records dequeued by a reader or writer, before managed sink I/O. |
| `droppedCount` | Drops accounted by Logger, including queue-full refusal. |

Native filtering and configured pressure policies can also increase drop
counters. A host connector can skip disabled calls before native admission,
so these are not counters for every attempted application call. Read the
connector's actual result/error and, where its API exposes them, sink-failure
and pressure counters. Do not recursively log every rejection into the same
full queue; choose the application's response to overload deliberately.

## Choose A Consumer And Close It Deliberately

The basic and pressure examples use manual drain. The application owns the
consumer and any onward sink or collector. If that consumer performs blocking
I/O on a request thread, the request can still wait for logging output.

The native Logger also supports file, console and combined sink modes with a
writer worker. These move output work off the emitter, but calls still have
copying and synchronization costs. Sink options differ across packages; use
only what the selected connector exposes rather than assuming every native
mode exists in every language API.

Stop producing records before closing their logger. Drain manual-mode records
that must be consumed before destruction; `close()` does not persist unread
records. Managed-sink shutdown joins its writer, so queued work and a slow sink
can affect shutdown latency. Observe sink failures rather than assuming every
accepted record reached its destination.

Admission, dequeue, successful sink write and durable storage are separate
outcomes. A delivered counter is not a remote collector acknowledgement or a
crash/power-loss guarantee. Use a storage protocol with an explicit durability
contract for mandatory audit records.

Keep an existing framework logger when its filtering, bounds, output,
shutdown and loss reporting already meet the application's needs. CoAkka is
useful when those contracts need to stay explicit across language hosts; it
also adds integration and lifecycle work that should earn its place.

## Language Guides

Use the language name after `bash run.sh coakka-logger`. Where a pressure
example is listed, append `pressure` to the same command.

| Host and guide | Language | Pressure example |
| --- | --- | --- |
| [Swift](swift/basic/README.md) | `swift` | [Swift](swift/pressure/README.md) |
| [Java and Kotlin](jvm/README.md) | `java` or `kotlin` | Both |
| [Python](python/README.md) | `python` | Yes |
| [Node.js](node/README.md) | `node` | Yes |
| [Bun](bun/README.md) | `bun` | Yes |
| [Electron](electron/README.md) | `electron` | Basic only, owned by the main process |
| [Tauri](tauri/README.md) | `tauri` | Basic only, owned by the Rust app host |
| [Go](go/README.md) | `go` | Yes |
| [C#](csharp/README.md) | `csharp` | Yes |
| [Rust](rust/README.md) | `rust` | Yes |
| [Native C and C++](native/README.md) | `c`, `cpp` or `native` | [Both](native/pressure/README.md) |
| [Zig](zig/README.md) | `zig` | Basic only |
| [Mojo](mojo/README.md) | `mojo` | Basic only |

These examples demonstrate their named paths; the table does not expand their
OS/CPU or production-support evidence. See [Product Layout](../docs/common/product-layout.md)
for repository navigation and [Runtime Logging And Observability](../docs/coakka-runtime/operations/runtime-logging-observability.md)
for composing logging with Runtime's separate delivery facts.

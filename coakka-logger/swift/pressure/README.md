# Swift Logger under pressure

Use Swift 5.9 or later on macOS 13 or later on Apple silicon.
From the Samples root, run the published [SwiftPM dependency](../Package.swift).

```sh
bash run.sh coakka-logger swift pressure
```

[main.swift](main.swift) first submits 257 ASCII bytes with a 256-byte
message capacity. Expect `record_too_large`. A DEBUG record below INFO
returns nil. The counters still show no admissions or drops.

Try eight enabled INFO messages without a reader. The first two return
sequences. The other six return nil. The drop counter distinguishes these
refusals from the filtered DEBUG record. Read back the accepted messages in
sequence and compare their level, category and body.

```text
coakka_logger_oversized status=record_too_large
coakka_logger_pressure attempts=8 accepted=2 rejected=6 capacity=2 highWatermark=2
coakka_logger_stats emitted=2 delivered=2 dropped=6
```

[Session.swift](../shared/Session.swift) reports a close failure even if
a check failed earlier. For a working HTTP handler with a full queue, see
[Swift Stock API](../../../coakka-runtime/scenarios/stock-api-swift/README.md).

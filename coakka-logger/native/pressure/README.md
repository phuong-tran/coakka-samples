# Distinguish three Logger outcomes in C and C++

Use the [native Logger 1.2.1 prerequisites](../README.md#what-you-need).
The [C program](main.c) checks status codes. The [C++ program](main.cpp)
checks the same codes through `StatusError::status()` for refused writes.

From the Samples root, choose a language.

```sh
bash run.sh coakka-logger c pressure
bash run.sh coakka-logger cpp pressure
```

Run `bash run.sh coakka-logger native pressure` for both. Expect

```text
coakka_logger_oversized status=record_too_large language=c
coakka_logger_filtered belowLevel=1 language=c
coakka_logger_pressure attempts=8 accepted=2 rejected=6 capacity=2 highWatermark=2 language=c
coakka_logger_stats emitted=2 delivered=2 dropped=6 language=c
coakka_logger_oversized status=record_too_large language=cpp
coakka_logger_filtered belowLevel=1 language=cpp
coakka_logger_pressure attempts=8 accepted=2 rejected=6 capacity=2 highWatermark=2 language=cpp
coakka_logger_stats emitted=2 delivered=2 dropped=6 language=cpp
```

1. **Size refusal.** With a 256-byte message limit and an empty queue,
   sending 257 ASCII bytes returns `RECORD_TOO_LARGE`. Queue depth,
   accepted records and drops stay at zero.
2. **Level filtering.** The minimum level is INFO. The example deliberately
   writes DEBUG after checking that the level is disabled. The native call
   succeeds with sequence zero and increments the below-level drop counter.
   The queue stays empty.
3. **Queue pressure.** The program closes that Logger and starts a fresh one
   so the earlier filtered record stays out of the pressure counts. Eight
   INFO writes precede any read. Two fit and the next six return
   `QUEUE_FULL`. The reader matches both accepted records in order by
   sequence, level, category and message.

The final queue is empty. Both programs check the counters, stop Logger
and exit. Any unexpected status, missing record or failed close fails the
run. For a single successful write, use the [basic example](../basic/README.md).

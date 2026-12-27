# Match one INFO record in C and C++

Use the [native Logger 1.2.1 prerequisites](../README.md#what-you-need).
The [C program](main.c) reads into application-owned buffers and checks
the returned byte lengths. The [C++ program](main.cpp) uses
`LoggerOrchestrator::await` and checks the returned record.

From the Samples root, choose a language.

```sh
bash run.sh coakka-logger c basic
bash run.sh coakka-logger cpp basic
```

Run `bash run.sh coakka-logger native basic` for both. Expect

```text
coakka_logger_info abi=10 version=1.2.1 git=f50756ebff0d language=c
coakka_logger_record sequence=1 level=info category=samples.logger.native.c.basic message={"event":"hello","language":"c"}
coakka_logger_stats emitted=1 delivered=1 dropped=0 language=c
coakka_logger_info abi=10 version=1.2.1 git=f50756ebff0d language=cpp
coakka_logger_record sequence=1 level=info category=samples.logger.native.cpp.basic message={"event":"hello","language":"cpp"}
coakka_logger_stats emitted=1 delivered=1 dropped=0 language=cpp
```

Each program waits up to 1,000 ms for the accepted record. It checks the
sequence, level, category, message, counters and empty queue. A timeout,
mismatch or failed shutdown makes the command fail. The application owns
the console output. Here `delivered` counts reads from the queue.

Next, [fill a queue with two slots](../pressure/README.md).

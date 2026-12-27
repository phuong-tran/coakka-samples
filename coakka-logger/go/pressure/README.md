# Check CoAkka Logger queue pressure in Go

[main.go](main.go) sets a 256-byte message limit and a two-record queue.
While the queue is empty, it submits a 257-byte message and checks for
`logger.StatusRecordTooLarge` (`RECORD_TOO_LARGE`). This separate check
prints no line and leaves the queue depth and drop count at zero.

Next, the program attempts eight valid INFO writes before reading any
records. The first two must succeed. For each remaining write, the program
uses `errors.As` to require a `*logger.StatusError` with
`Status == logger.StatusQueueFull` (`QUEUE_FULL`). A filtered write or
another error fails the run.

## Run

Use Bash, Go 1.18 or newer and a C compiler for cgo on a
[supported platform](../README.md#use-the-module-in-your-application).
[run.sh](run.sh) pins `github.com/phuong-tran/coakka-logger-go@v1.2.6`
in a temporary module. From the Samples root, run

```sh
bash run.sh coakka-logger go pressure
```

From this directory, use `bash run.sh`.

## Expected output

```text
coakka_logger_pressure attempts=8 accepted=2 rejected=6 capacity=2 highWatermark=2
coakka_logger_stats emitted=2 delivered=2 dropped=6
```

The queue reaches its two-record capacity. The program calls `Poll` twice
and matches each sequence, level, category and message in order. It checks
that the queue is empty and the counters agree with both reads and all
six refusals. A concurrent reader could free space during the burst and
change the result. The deferred `Close` runs even after a failed check.
A close error also causes a nonzero exit.

[Read one record](../basic/README.md) · [Go Logger samples](../README.md)

The DEBUG check runs below the INFO threshold before the burst.
No filtered record should appear in the queue.

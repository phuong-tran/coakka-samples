# Python Logger Pressure

This sample fills a small bounded logger queue without draining it first. The
native logger accepts records up to capacity, rejects later writes with
`queue_full`, and reports the rejected writes as dropped.

The example checks `LoggerStatusError.status` against
`CoakkaLoggerStatus.QUEUE_FULL`. Other errors propagate. For example,
an oversized record should never count as pressure. In a Python environment
with `coakka-logger==1.2.2`, run `python test_pressure.py` here to check
that distinction. See [test_pressure.py](test_pressure.py).

Run from this directory:

```sh
bash run.sh
```

Or from the repository root:

```sh
bash run.sh coakka-logger python pressure
```

Expected output shape:

```text
coakka_logger_pressure attempts=8 accepted=2 rejected=6 capacity=2 highWatermark=2
coakka_logger_stats emitted=2 delivered=2 dropped=6
```

Before the burst, check that a 257-byte message exceeds the 256-byte
limit and that DEBUG below INFO leaves the queue empty. Count only full
queue refusals during the eight writes. Read both admitted messages in
order and match their sequences and contents before closing.

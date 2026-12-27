# Check a missing route in Python

Ask for a target that has no route. Inspect the delivery failure and
observe the same event through a subscription with room for one record.

Use standard CPython 3.11 or later. From the Samples root on macOS or
Linux, this command installs `coakka-runtime-python==3.4.1` from PyPI
in a temporary environment and runs [main.py](main.py).

```sh
bash run.sh coakka-runtime python deadletter
```

On Windows or in an existing virtual environment, follow the
[Python installation steps](../registry-basic/README.md#run) and run
`python coakka-runtime/python/deadletter/main.py` with that interpreter.

Expect output like this from the Core 3.4 wheel.

```text
coakka_runtime_deadletter reason=ROUTE_MISS target=samples.runtime.python.deadletter.missing generation=1
coakka_runtime_deadletter_observed matchedPending=true target=samples.runtime.python.deadletter.missing
coakka_runtime_stats routeMisses=1 deadletters=1 matchedDeadletters=1
```

[main.py](main.py) catches `DeadletterError` and checks reason 2
(`ROUTE_MISS`) and the original target. The observer sees the same failure
that completed the request. The counters should show one deadletter,
one match and no pending request. The request waits up to 2,000 ms and
the observation up to 1,000 ms. The subscription closes before the host.

Compare a missing route with a missing SKU in the
[Stock API](../../scenarios/stock-api-python/README.md). The inventory
worker can answer a lookup for an unknown SKU, which the application maps
to HTTP 404.

[More Python examples and older versions](../README.md)

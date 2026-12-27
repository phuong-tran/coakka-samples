# Python Logger Samples

The basic and pressure launchers both install the pinned PyPI distribution
`coakka-logger==1.2.2`. The
[Python Logger archive history](https://github.com/phuong-tran/coakka-publish/tree/main/logger/python/releases)
has its own release identifiers. Use the PyPI version in Python dependency
files.

Import `coakka_logger` in Python. For HTTP requests that call a named
worker, try the [Python Stock API](../../coakka-runtime/scenarios/stock-api-python/README.md).
It matches accepted records to response IDs and checks recovery after a read.

Current samples:

- `basic`: install the PyPI package into a temporary environment, load the
  embedded native logger, emit one record, drain it, and print counters
- `pressure`: install the PyPI package, fill a queue with capacity `2`, observe
  rejected writes, drain the accepted records, and print dropped counters

Run:

```sh
bash coakka-logger/python/basic/run.sh
bash coakka-logger/python/pressure/run.sh
```

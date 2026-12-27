# Run a typed echo in Python

Register a local handler and ask for a JSON reply with a 2,000 ms deadline.

Use standard CPython 3.11 or later. From the Samples root on macOS or
Linux, this command installs `coakka-runtime-python==3.4.1` from PyPI
in a temporary environment and runs [main.py](main.py).

```sh
bash run.sh coakka-runtime python basic
```

On Windows or in an existing virtual environment, follow the
[Python installation steps](../registry-basic/README.md#run) and run
`python coakka-runtime/python/basic/main.py` with that interpreter.

Expect output like this from the Core 3.4 wheel.

```text
coakka_runtime_info abi=1 version=3.4 git=2af7d7bbff82400ef7a4193ea74e764c67c8e5e8
coakka_runtime_startup cpuPolicy=0 connectionMode=3 monitorEnabled=false requestMode=2 responseMode=2
coakka_runtime_response payload={"echo":"hello-runtime-python"}
coakka_runtime_stats generation=1 routes=1 delivered=1 matchedResponses=1
```

Check that the reply echoes the input. One request should reach the handler,
one response should match and no request should remain pending. The startup
line reports the settings accepted by Core. The context manager closes
the host before any background failure propagates.

[More Python examples and older versions](../README.md)

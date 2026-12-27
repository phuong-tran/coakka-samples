# Replace routes in Python

Apply one valid route update and verify what happens when Core refuses
a stale generation and an invalid replacement.

Use standard CPython 3.11 or later. From the Samples root on macOS or
Linux, this command installs `coakka-runtime-python==3.4.1` from PyPI
in a temporary environment and runs [main.py](main.py).

```sh
bash run.sh coakka-runtime python hot-reload
```

On Windows or in an existing virtual environment, follow the
[Python installation steps](../registry-basic/README.md#run) and run
`python coakka-runtime/python/hot-reload/main.py` with that interpreter.

Expect output like this from the Core 3.4 wheel.

```text
coakka_runtime_hot_reload_info version=3.4 git=2af7d7bbff82400ef7a4193ea74e764c67c8e5e8
coakka_runtime_hot_reload_startup monitorEnabled=false
coakka_runtime_hot_reload_before payload={"handledBy":"v1","deliveryMode":"runtime"}
coakka_runtime_hot_reload_initial_miss target=samples.runtime.python.hot_reload.v2 generation=1
coakka_runtime_hot_reload_stale_control_rejected status=-4
coakka_runtime_hot_reload_stale_rejected appliedGeneration=1 controlRejected=1
coakka_runtime_hot_reload_applied generation=2 routes=1
coakka_runtime_hot_reload_after payload={"handledBy":"v2","deliveryMode":"runtime"}
coakka_runtime_hot_reload_old_target_miss target=samples.runtime.python.hot_reload.v1 generation=2
coakka_runtime_hot_reload_invalid_control_rejected status=-1
coakka_runtime_hot_reload_invalid_rejected appliedGeneration=2 controlRejected=2
coakka_runtime_hot_reload_final generation=2 routes=1 routeMisses=3 deadletters=3 matchedDeadletters=3 lastMissingTarget=samples.runtime.python.hot_reload.missing
```

Generation 1 starts with the first target. A stale update leaves it
unchanged. Generation 2 replaces the table, so the old target becomes
a route miss. Core refuses the invalid generation 3 and keeps 2 active.

[main.py](main.py) checks the typed control status, both business replies,
three matched route misses and zero pending requests. The generation
check can finish by inspecting applied state with monitoring off. The
example allows 2,000 ms per request and 1,000 ms for the generation check.
The context manager closes the host on success or failure.

[More Python examples and older versions](../README.md)

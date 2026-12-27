# Python Runtime samples

Use CoAkka Runtime to call a named handler from Python. The examples use
**`coakka-runtime-python==3.4.1`** from PyPI, Core 3.4 and ABI 1. The
distribution installs its exact platform dependency `coakka-v2-connector`.
Import `coakka_v2_connector` in Python. The wheel supplies the native library.

## Run

Start at the [Samples root](../../README.md) with standard CPython 3.11
or later. In a virtual environment, run

```sh
python -m pip install --only-binary=:all: coakka-runtime-python==3.4.1
python coakka-runtime/python/registry-basic/main.py
```

Expect `accepted-hello` and a clean exit. See the [first run](registry-basic/README.md)
for virtual environment commands on macOS, Linux and Windows.

## Choose an example

Use the same environment and run the command from the Samples root.

| Example | Command | Expected result |
| --- | --- | --- |
| [Typed echo](basic/README.md) | `python coakka-runtime/python/basic/main.py` | Core 3.4, one delivery and one matched reply. |
| [Missing route](deadletter/README.md) | `python coakka-runtime/python/deadletter/main.py` | One matched deadletter and its observed event. |
| [Replace routes](hot-reload/README.md) | `python coakka-runtime/python/hot-reload/main.py` | Generation 2 remains active after a refused update. |

On macOS or Linux, these launchers install the same release in a temporary
virtual environment and remove it on exit.

```sh
bash run.sh coakka-runtime python basic
bash run.sh coakka-runtime python deadletter
bash run.sh coakka-runtime python hot-reload
```

To check failure handling with your installed wheel, run
`python coakka-runtime/python/test_samples.py`. A request can fail before
the worker receives it. Inspect `DeadletterError.deadletter.reason` and
the original target when available. Close subscriptions before closing
the host.

## Continue integrating

- [Stock API in Python](../scenarios/stock-api-python/README.md) adds HTTP
  Runtime and Logger in one process. Compare its output with Node.js.
- [Checkout](../scenarios/order-quote-node-python/README.md) moves pricing
  to a Python worker called from Node.js.
- [AI-assisted integration](../../docs/coakka-runtime/guides/ai-assisted-integration.md)
  links the feature guides and [current packages](../../docs/common/current-packages.md).

## Earlier versions

The [3.0.0 local-wheel check](../../docs/coakka-runtime/previews/3.0.0/runtime-python-candidate.md)
is a separate workflow. Setting `COAKKA_PYTHON_CANDIDATE_WHEEL` explicitly
selects it in the three Bash launchers. Unset that variable for PyPI 3.4.1.
A failed local-wheel check stops without installing another package.

The [2.x walkthrough](https://github.com/phuong-tran/coakka-samples/blob/0a10e3782dad69ae9d510aa2466864fea962627d/coakka-runtime/python/README.md#historical-2x-walkthrough)
and [matching source](https://github.com/phuong-tran/coakka-samples/tree/d401e4a62359dcf245ffda093f2cbea21fe5f39a/runtime/python)
cover `coakka-v2-connector==2.5.3`.

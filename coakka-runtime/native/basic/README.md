# Run a local request in C and C++

The [native launcher](../README.md#run-the-c-and-c-examples) verifies the
Core 3.4 archive, then builds and runs one C and one C++ program against
the installed SDK. From the root of the Samples checkout, run

```sh
bash run.sh coakka-runtime native basic
```

Expect output in this form.

```text
coakka_runtime_info abi=1 version=3.4 git=2af7d7bbff82400ef7a4193ea74e764c67c8e5e8 language=c
coakka_runtime_stats generation=1 routes=1 routeMisses=1 deadletters=1 language=c
coakka_runtime_info abi=1 version=3.4 git=2af7d7bbff82400ef7a4193ea74e764c67c8e5e8 language=cpp
coakka_runtime_stats generation=1 routes=1 routeMisses=1 deadletters=1 language=cpp
```

Both programs report the same Core build and ABI 1. Each also exercises
a missing route, which accounts for the route miss and deadletter.
For the full suite, see the [Core 3.4 installed regression tests](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md#core-34-installed-regression-tests).

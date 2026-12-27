# Record and read application logs in C and C++

Use a bounded Logger queue to accept one INFO record, then see what
happens when the application writes faster than it reads. Both examples
use manual reads. The application prints the records it takes.

## What you need

Use a [Samples checkout](../../README.md), CMake 3.20 or newer, C11 and
C++20 compilers, Bash, tar, curl and `shasum` or `sha256sum`. The launchers
select macOS 26+ on Apple silicon, Linux ARM64 or Linux x86-64. They use the
[published Logger SDK 1.2.1](https://github.com/phuong-tran/coakka-publish/tree/main/logger/native/releases/1.2.1%2Bf50756ebff0d)
with C ABI 10. A sibling `coakka-publish` checkout or `COAKKA_PUBLISH_ROOT`
can supply the same archive locally.

The C programs link `CoAkkaLoggerNative::core`. C++ uses
`CoAkkaLoggerNative::native_cpp_connector` and its `LoggerOrchestrator`
owner. The SDK contains both interfaces.

## Run from the Samples root

| Example | C | C++ |
| --- | --- | --- |
| [One INFO record](basic/README.md) | `bash run.sh coakka-logger c basic` | `bash run.sh coakka-logger cpp basic` |
| [Size, filtering and queue pressure](pressure/README.md) | `bash run.sh coakka-logger c pressure` | `bash run.sh coakka-logger cpp pressure` |

To run C and C++ together, use

```sh
bash run.sh coakka-logger native basic
bash run.sh coakka-logger native pressure
```

The first pair reports one accepted and one read record with no drops.
The pressure pair reports two accepted, two read and six rejected writes
for the eight INFO attempts. Each program stops its Logger and exits.
The launcher removes its temporary build and extracted SDK.

For an example that also serves HTTP and calls a named worker, see the
[Stock API in C and C++](../../coakka-runtime/scenarios/stock-api-native/README.md).

# Native C/C++ Runtime v2 Samples

These samples consume the [Core 3.3 Native SDK](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/native).

## Run the C and C++ examples

Install CMake 3.20 or later and C and C++ compilers. From the root of the
Samples checkout, run the Bash launcher on macOS ARM64 or Linux ARM64/x86-64.
It downloads or opens this archive in `coakka-publish` and checks its SHA-256
before extraction.

```text
coakka-runtime/native/releases/3.3+16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-native-v2-3.3.tar.gz
```

The same archive contains the exact five-platform matrix; the sample runner
selects the native payload for the current host and reports its loaded runtime
identity.

It then builds against the archive with CMake target:

```text
CoAkkaRuntimeNativeV2::runtime_v2
```

Run the native runtime sample:

```sh
bash run.sh coakka-runtime native basic
```

If macOS reports a linker or SDK version error, select the tools and SDK from
the same active Xcode installation and rerun the sample:

```sh
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
export CC="$(xcrun --sdk macosx --find clang)"
export CXX="$(xcrun --sdk macosx --find clang++)"
bash run.sh coakka-runtime native basic
```

Watch the Native C/C++ runtime walkthrough:

![CoAkka Runtime Native C/C++ walkthrough](../../docs/coakka-runtime/assets/coakka-runtime-native.gif)

Full recording: [coakka-runtime-native.mp4](../../docs/coakka-runtime/assets/coakka-runtime-native.mp4)

The basic sample uses the public C ABI directly from both C and C++. It starts
a runtime, applies a route snapshot and submits a one-way request to a missing
route. Expect separate C and C++ output with `abi=1`, `version=3.3` and positive
`routeMisses` and `deadletters` counters. Both programs exit successfully
after observing those diagnostics.

To send requests and receive replies through the C ABI, follow
[CoAkka Runtime Test](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/coakka-runtime-test).
Its prebuilt Core 3.3 smoke runs on native Windows x86-64 and ARM64 as well as
macOS and Linux. The Bash examples on this page use POSIX file descriptors.
Windows users can build the portable Runtime Test C sources against the SDK
with CMake and MSVC.

Run the native pressure sample:

```sh
bash run.sh coakka-runtime native pressure
```

The complete Raspberry Pi camera workflow now lives in the top-level
[`coakka-runtime/demos/rpi-camera/`](../demos/rpi-camera/README.md)
lane. `coakka-runtime/native/` remains focused on small Native C/C++ package examples.

The pressure sample uses the public C ABI from C with `queueCapacity=2` and
`strictNoDrop=true`. It submits a burst through the runtime request pipe and
verifies that bounded queue pressure becomes queue-rejected deadletters and
counters instead of silent drops or unbounded growth.

This is the current source of runtime intake-pressure evidence in the public
sample set. Language connector samples should not copy this result by wrapping
the C sample; they need connector-owned pressure hooks so the result proves the
connector boundary as well as the native runtime boundary.

## Continue Integrating

Use this lane's runnable sample as the source for package imports and basic
lifecycle names. Before generating connection strategy, TLS/mTLS, File Lane, or
Stream Lane code, follow [AI-Assisted Integration](../../docs/coakka-runtime/guides/ai-assisted-integration.md).
It links the canonical feature guides, exact package catalog, and platform
evidence, and it defines when only workflow pseudocode is justified.

Core 3.3 includes File Lane and Stream Lane. Use the headers shipped with your
SDK and follow the [File Lane guide](../../docs/coakka-runtime/guides/runtime-file-transfer.md)
and [Stream Lane guide](../../docs/coakka-runtime/guides/runtime-streaming.md)
for lifecycle and example requirements.

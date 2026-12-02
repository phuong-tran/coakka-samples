# Native C/C++ Runtime v2 Samples

These samples consume the [Core 3.3 Native SDK](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/native).

On macOS ARM64 and Linux ARM64/x86-64 the sample runner resolves this
archive in `coakka-publish` and checks its SHA-256 before extraction.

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

Watch the Native C/C++ runtime walkthrough:

![CoAkka Runtime Native C/C++ walkthrough](../../docs/coakka-runtime/assets/coakka-runtime-native.gif)

Full recording: [coakka-runtime-native.mp4](../../docs/coakka-runtime/assets/coakka-runtime-native.mp4)

The basic sample uses the public C ABI directly from both C and C++. It starts
a runtime, applies a route snapshot, submits a one-way request to a missing
route, and verifies route-miss/deadletter diagnostics.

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

The current public package train includes File Lane and Stream Lane. Use the
exact public contract and lifecycle rules shipped by the `2.5.0` archive when
integrating either lane.

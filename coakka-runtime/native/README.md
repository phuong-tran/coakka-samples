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

### Build the basic samples on native Windows

Install Visual Studio 2022 with Desktop development with C++ and CMake 3.20 or
later. Download the Core 3.3 archive and its `SHA256SUMS` from the
[release directory](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/native/releases/3.3%2B16bdd692faf918d1a959c073ad20318392659f4b).
From a PowerShell session at the root of the Samples checkout, set
`$downloadDir` to the directory containing both files.

```powershell
$downloadDir = "$HOME\Downloads"
$archiveName = 'coakka-runtime-native-v2-3.3.tar.gz'
$archive = Join-Path $downloadDir $archiveName
$checksums = Join-Path $downloadDir 'SHA256SUMS'
$entry = @(Get-Content $checksums | Where-Object {
    $_ -match ("^[a-fA-F0-9]{64}\s+\*?" + [regex]::Escape($archiveName) + "$")
})
if ($entry.Count -ne 1) { throw "Expected one SHA-256 for $archiveName" }
$expected = $entry[0].Substring(0, 64)
if ((Get-FileHash -Algorithm SHA256 $archive).Hash -ine $expected) {
    throw "SDK checksum mismatch"
}

New-Item -ItemType Directory -Force .\native-sdk | Out-Null
tar.exe -xzf $archive -C .\native-sdk
if ($LASTEXITCODE -ne 0) { throw "SDK extraction failed" }
$sdk = (Resolve-Path .\native-sdk\coakka-runtime-native-v2-3.3).Path

cmake -S coakka-runtime/native/basic -B build-native -G "Visual Studio 17 2022" -A x64 "-DCMAKE_PREFIX_PATH=$sdk"
if ($LASTEXITCODE -ne 0) { throw "CMake configuration failed" }
cmake --build build-native --config Release
if ($LASTEXITCODE -ne 0) { throw "Sample build failed" }

.\build-native\Release\coakka_runtime_v2_native_c_basic.exe
.\build-native\Release\coakka_runtime_v2_native_cpp_basic.exe
```

CMake copies the matching SDK DLL next to each executable. Both samples report
the Core 3.3 identity, one route miss and one deadletter, and exit successfully.
The build above targets x86-64 Windows.

#### Select a Visual Studio installation

If CMake selects a Visual Studio installation that lacks the x64 toolset, set
`CMAKE_GENERATOR_INSTANCE` to the installation directory that contains the x64
C++ tools. Use a fresh build directory when changing installations. For example,
set both variables in the same PowerShell session before configuring.

```powershell
$env:CMAKE_GENERATOR = 'Visual Studio 17 2022'
$env:CMAKE_GENERATOR_INSTANCE = 'C:\Program Files\Microsoft Visual Studio\2022\Community'
```

To send requests and receive replies through the C ABI, follow
[CoAkka Runtime Test](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/coakka-runtime-test).
Its prebuilt Core 3.3 smoke runs on native Windows x86-64 and ARM64 as well as
macOS and Linux.

### Run the native pressure sample on macOS or Linux

The pressure sample uses POSIX file descriptors. Run it with the Bash launcher.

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

# Runtime Package And Platform Evidence

Rust 3.4.2, Tauri 3.4.2 and the Runtime 3.4.1 connectors use Core build
`2af7d7bbff82400ef7a4193ea74e764c67c8e5e8`, ABI 1. The
[current package ledger](../../common/current-packages.md) lists the exact
connector revisions. See the [changelog](../CHANGELOG.md) for release records.

## Published native SDK and archive evidence

- [Core 3.4 SDK](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/native/README.md) ships public C ABI 1
  and five native builds for macOS ARM64, Linux ARM64/x86-64 and Windows ARM64/x86-64.
- [Runtime Test](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/coakka-runtime-test/README.md) gives the Core 3.4 source checks and the Core 3.3 prebuilt runners.
- [Registry coordinates](#registry-coordinates) and the per-language sections
  list installed-package evidence. [Rust 3.4.2 on crates.io](../releases/2026-12-27-crates-io-coakka-runtime-rust-3.4.2.md)
  brings its matching Core 3.4 library through Cargo. [Tauri 3.4.2](../releases/2026-12-27-crates-io-coakka-runtime-tauri-3.4.2.md)
  uses the same package. The [package ledger](../../common/current-packages.md)
  also lists the legacy Rust 3.3.2 source archive and the separate Tauri
  Intents, Zig, Mojo and Android distributions.
- [Client and Inspect 3.3.1](../releases/2026-12-03-runtime-tools-3.3.1.md)
  record the tools' bundled Core and installed checks.

## Historical 2.5.1 native and connector archives

These archives retain their original version, checksum and execution scope.

```text
native runtime:   2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be
connector source: 0ba485e8ff19f3ce23902345cb445a1f652fe3f3
connector artifacts: 2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e
```

## Evidence Terms

| Term | Exact meaning |
| --- | --- |
| Published artifact | The immutable file is in `coakka-publish` with a release manifest and SHA-256. Older artifacts may be listed in `artifacts/public-artifacts.tsv`. |
| Registry-published | The exact coordinate is available from crates.io, npm, PyPI, NuGet, Maven or a Git tag. |
| Contains | The package includes a native payload for the named OS and CPU. |
| Verified | Binary format, architecture, exports, dependency policy, and digest gates pass. |
| Executed | The exact binary or package completed the named workload on the stated host. |

`Contains` and `Verified` do not imply `Executed`. Windows x86-64 execution on
the Windows 11 ARM64 test VM uses Microsoft x64 emulation and is identified as
such; it is not presented as x86-64 hardware evidence.

## Native 2.5.1 Matrix

| Platform | Library | SHA-256 | Release evidence |
| --- | --- | --- | --- |
| Linux ARM64 | `libcoakka_runtime_v2.so` | `dedacfa666c398b01e0aefa0bd9f649a6a63722645e5b822252d3e505e7fda43` | Debian 12/glibc 2.36 build and matching physical ARM64-host RuntimeInfo and focused execution pass. |
| Linux x86-64 | `libcoakka_runtime_v2.so` | `0ce69740cff0a5f7d5b2f002340ecff645c3c82f4f50d6dfdb9fb8a19e90a38b` | Debian 12/glibc 2.36 build, RuntimeInfo, exports, dependencies, and Docker/QEMU execution pass; matching x86-64 hardware remains open. |
| macOS ARM64 | `libcoakka_runtime_v2.dylib` | `277d9ff36b017f2eef2e630ac82bb9ba68f112879297e8067521fe665f82368a` | Native build, RuntimeInfo, exact 139-export, dependency, archive, and installed-package consumer gates pass. |
| Windows ARM64 | `libcoakka_runtime_v2.dll` | `0ee49c59de50dad40fa403ce2f32b59e0da05ab7677bf3d1ca8a9ccfe2f9b545` | PE architecture, exact 139-export, dependency, archive, and matching ARM64-guest lifecycle/RuntimeInfo gates pass. |
| Windows x86-64 | `libcoakka_runtime_v2.dll` | `a54e8a43089adf68f9275c83d0a4495bf8deb384c25f993cd13ef42233da573b` | PE architecture, exact 139-export, dependency, archive, and Windows-on-ARM x64 compatibility execution pass; matching x86-64 hardware remains open. |

The native archive is
`runtime/native/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be/coakka-runtime-native-v2-2.5.1.tar.gz`
with SHA-256
`da1e5713de30efb841896670dbeb310ac9e91547e9a2a25ecea3315c7d812e93`.
It contains all five libraries, the public headers including
`coakka/v2/file_lane.h` and `coakka/v2/stream_lane.h`, CMake metadata,
manifest, and per-file checksums.

Both Linux payloads fail closed above the glibc 2.36 baseline. The archive and
all five libraries pass architecture, dependency, exact 139-export, public
header, legal-bundle, checksum, and embedded build-identity verification. The
separately versioned public tool train is recorded below. The 2.5.1 evidence below applies to that release train.

## Published Runtime Tool 2.5.1 Matrix

`coakka-client` and `coakka-runtime-inspect` are published for the same five
platforms under native generation
`2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be`. Each archive is immutable
and checksum-pinned in `artifacts/public-artifacts.tsv`. Their Docker Hub
images are also published for Linux amd64/arm64 and passed their live
walkthrough or inspect smoke.

| Tool | Matching-host execution | Additional verified payloads |
| --- | --- | --- |
| `coakka-client` | Command execution passes on macOS ARM64. The exact published Linux amd64/arm64 Docker image digests pass the Client walkthrough. | All five archives pass dependency, architecture, archive, and checksum gates. |
| `coakka-runtime-inspect` | Command and `serve` smokes pass on macOS ARM64; exact published Linux amd64/arm64 Docker image digests pass the Inspect smoke. | All five archives pass dependency, architecture, archive, and checksum gates. |

The image execution and five-archive verification scopes are distinct. This
published receipt does not claim native matching-host execution for every
archive target. Windows ARM64/x86-64 have cross-build, PE architecture, native
dependency, archive and checksum evidence in this published train. See the
[exact 2.5.1 tool receipt](../releases/2026-08-21-runtime-tools-2.5.1.md) for the
immutable paths and image digests; newer private target qualification does not
retroactively broaden this receipt.

## Connector Artifact Records

| Surface | Exact artifact coordinate | Native payloads | Release evidence |
| --- | --- | --- | --- |
| JVM | `io.github.phuong-tran.coakka:runtime:3.4.1` | All five | Maven Central signed publication, native identity gate, Java package checks, and clean consumers pass. |
| Historical connector archives | `runtime/<lane>/releases/2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be-0ba485e/` | All five where supported | Frozen connector packages pass the public artifact-surface verifier against the exact C1 native archive. Registry versions remain independently listed below. |
| Android preview | [Android 3.3.1 AAR](../releases/2026-12-03-android-runtime-3.3.1-preview.md) | `arm64-v8a`, `armeabi-v7a`, `x86`, `x86_64` | Installed x86-64 emulator tests on API 24 and API 37. API 24 tests include TLS and mTLS on File and Stream. |
| Historical Android preview | [Android 3.2.1 AAR](../releases/2026-11-05-android-runtime-3.2.1-preview.md) | `arm64-v8a`, `armeabi-v7a`, `x86`, `x86_64` | Installed app tests passed on API 24 x86-64 and API 36 ARM64 emulators. |
| Historical Android candidate | signed internal `1.2.0` candidate | `arm64-v8a`, `armeabi-v7a`, `x86`, `x86_64` | Exact tagged AAR passed clean build, package/ABI checks, R8 name verification, and the release-minified API 36 ARM64 Runtime/request/File/Stream smoke. |

The frozen desktop archive directories carry a manifest and `SHA256SUMS`.
Their manifests record platform coverage, native and connector source
identities, and artifact names.

Connector source `0ba485e8ff19f3ce23902345cb445a1f652fe3f3` makes the native owner-grant contract usable from
the host-language surfaces. File transfers use transfer-scoped grants with
bounded resume while the exact receiver owner retains the record. Stream
grants admit one valid OPEN. A multi-replica fan-out enumerates owners and
uses one independently observable grant per owner; a load-balancing Service
is not a substitute for owner enumeration.

## Historical Android Candidate Evidence

This historical Android connector `1.2.0` snapshot is frozen at annotated Samples tag
`android-runtime-1.2.0` (`53d39fd9b6dd417374662a25437af106198aff7a`)
over Core `2.5.1+26f7944de4a4e0598845a54e4775f9463a9e33be`. The AAR
SHA-256 is `edadc38b61a47ad70de6e0a52afeec14cdac467b3cac1c7a15c1d6aa9fd4ad29`
and it contains matching coakka-runtime/JNI libraries for all four Android ABIs.

The exact release-minified AAR passed on
`google/sdk_gphone64_arm64/emu64a:16/BE2A.250530.026.D1/13818094:user/release-keys`
(API 36, `arm64-v8a`). R8 evidence checks four exact JNI/callback class names in
the mapping and 34 native plus two callback members in the final APK DEX before
executing Runtime, request/reply, File Lane, and Stream Lane. The signed bundle
is retained as internal reproducibility evidence. Earlier API 37 x86_64
execution belongs to a distinct AAR. See the
[Android 3.2.1 preview record](../releases/2026-11-05-android-runtime-3.2.1-preview.md)
for the published AAR and its installed execution scope.

## Registry Coordinates

Maven Central, npm, PyPI, NuGet, Go modules, SwiftPM and crates.io are
independent publication channels. The table lists verified installations
and the matching native builds.

| Registry | Current verified coordinate | Native generation |
| --- | --- | --- |
| Maven Central | `io.github.phuong-tran.coakka:runtime:3.4.1` | `3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` |
| npm (Node.js and Bun) | `coakka-runtime-{node,bun}@3.4.1` | `3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` |
| npm (Electron) | `coakka-runtime-electron@3.4.1` | `3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` via Node `3.4.1` |
| PyPI | `coakka-runtime-python==3.4.1` requires `coakka-v2-connector==3.4.1` | `3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` |
| NuGet | `CoAkka.Runtime 3.4.1` | `3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` |
| Go modules | `github.com/phuong-tran/coakka-runtime-go/v3@v3.4.1` | `3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` |
| SwiftPM | `github.com/phuong-tran/coakka-runtime-swift@v3.4.1` | `3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` |
| crates.io | `coakka-runtime-rust = "=3.4.2"` | `3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` through the target-specific Cargo package |
| crates.io (Tauri) | `coakka-runtime-tauri = "=3.4.2"` | `3.4+2af7d7bbff82400ef7a4193ea74e764c67c8e5e8` via `coakka-runtime-rust` 3.4.2 |

Maven Runtime `2.5.3`, npm `2.5.3`, PyPI `2.5.3`, NuGet `2.5.3`, Go `v1.8.3`,
and Swift `v2.5.3` expose typed replica-owner File and Stream Lane grants.
Select an exact coordinate whose release receipt records the required native
generation. The signed JVM audit is recorded in
[JVM Runtime Maven Central 2.5.2](../releases/2026-08-20-jvm-runtime-2.5.2-maven-central.md).
The npm, PyPI, and NuGet publication and registry comparison are recorded in
[Runtime registry packages 2.5.3](../releases/2026-08-21-runtime-registries-2.5.3.md).

NuGet Runtime `2.5.3` and Logger `1.2.3` each expose one `lib/net8.0` managed
asset and five native RID assets. The same repository-signed packages execute
their consumer smokes on .NET 8, 9, and 10; `net8.0` is the minimum supported
application target, while newer hosts are compatibility targets rather than
separate packages.

## File-Lane Generation Rule

Generated integrations must preserve the complete workflow:

1. Service B authorizes the operation, chooses the destination, and prepares
   the receiver.
2. Service A receives a transfer-scoped grant, hashes the source, and submits
   the sender job.
3. Both sides wait through the notification API instead of busy-polling.
4. Service B uses the file only after receiver `COMPLETED + OK` and digest
   verification.
5. Both sides handle timeout, cancellation, queue-full, storage, integrity,
   TLS/mTLS, and source-change failures.
6. Terminal records are forgotten after the application records the result.

Direct mode may use Linux/macOS `sendfile` or Windows `TransmitFile`. TLS and
mTLS use encrypted streaming. The file lane does not claim end-to-end zero
copy because the receiver persists data to storage.

For code and ownership details, read [Runtime File Transfer](../guides/runtime-file-transfer.md),
[Envelope And Deadletter Map](envelope-deadletter-map.md), and
[TLS And mTLS](tls-and-mtls.md).

## C# Runtime 3.3.1

The [NuGet release record](../releases/2026-12-02-nuget-csharp-runtime-3.3.1.md) lists the
qualified and repository-signed package digests, native platforms,
minimum runtime and installed consumer verification.

## C# Runtime 3.2.1

NuGet repository signing preserves every qualified package member. A clean
.NET 8 consumer on macOS ARM64 restored the public package and verified
request/reply, a route-miss deadletter and the loaded Core. See the [release record](../releases/2026-11-05-nuget-csharp-runtime-3.2.1.md).

## C# Runtime 3.1.1

NuGet adds its repository signature to the qualified package. Every original
archive member matches byte for byte. A fresh NuGet-only .NET 8 consumer on
macOS ARM64 verified request/reply, a route-miss deadletter and the loaded
Core identity. The managed and five native assets carry their matching-host
qualification. See the [3.1.1 release receipt](../releases/2026-11-04-nuget-csharp-runtime-3.1.1.md).

## C# Runtime 3.0.0

NuGet `CoAkka.Runtime 3.0.0` contains one `lib/net8.0` managed asset and five native RIDs: macOS ARM64, Linux ARM64/x64 and Windows ARM64/x64. All original candidate member bytes match the registry archive; NuGet adds only its repository signature. Full signature verification and a fresh NuGet-only .NET 8/macOS ARM64 consumer pass. Earlier .NET 8/9/10 registry observations above describe 2.5.3 and Logger, not a new 3.0.0 run on every runtime. The exact executable payload retains its prior five-target qualification. See [the release receipt](../releases/2026-10-30-nuget-csharp-runtime-3.0.0.md).

## Python Runtime 3.3.1

Both packages and their six verified downloads are recorded in the
[Python release record](../releases/2026-12-02-pypi-python-runtime-3.3.1.md).

## Python Runtime 3.2.1

All five wheels downloaded from PyPI match the qualified SHA-256 values. A
fresh macOS ARM64 CPython 3.11 install passed request/reply, shutdown, File
and Stream. See the [release record](../releases/2026-11-05-pypi-python-runtime-3.2.1.md).

## Python Runtime 3.0.0

All five PyPI wheels match their qualified archive hashes byte-for-byte. Each
contains the same23 shrunk modules, matching Core3 and Python host adapter;
the installer selects the matching OS/CPU wheel. Final release qualification
retains the exact executable five-target evidence. A new isolated CPython3.11.15
macOS ARM64 install from PyPI only passes the ordinary sample and public
Runtime/File/Stream consumer. This is not a new post-upload run on every OS.
PyPy and free-threaded Python remain outside this qualification.
See [the Python release receipt](../releases/2026-10-30-pypi-python-runtime-3.0.0.md).

## npm Runtime 3.3.2

The six npm tarballs match the release sizes, SHA-256 and SHA-512 integrity.
The [npm 3.3.2 release record](../releases/2026-12-04-npm-node-bun-electron-runtime-3.3.2.md) lists package
coordinates, runtime floors and the known Electron sanitizer limitations.

## npm Runtime 3.3.1

The [npm release record](../releases/2026-12-02-npm-node-bun-electron-runtime-3.3.1.md) gives the
SHA-256 and byte size of the three implementation packages and three forwarding
packages, along with the scope of registry install verification.

## npm Runtime 3.2.1

The three public tarballs match the qualified archives by SHA-256. A clean
install resolved Electron with Node.js 3.2.1. See the [npm release record](../releases/2026-11-05-npm-node-bun-electron-runtime-3.2.1.md).

## npm Runtime 3.1.2

The Node.js and Bun packages matched the verified registry tarballs.
Both `latest` selectors pointed to `3.1.2` at that publication. The release
corrected the package introduction and logo. The native binaries match the
five-target 3.1.1 evidence byte for byte. Fresh anonymous macOS installs passed request/reply.
See the [npm 3.1.2 release record](../releases/2026-11-04-npm-node-bun-runtime-3.1.2.md).

## npm Electron Runtime 3.1.1

The registry tarball matches the qualified archive and a clean npm install
resolves Node 3.1.2 exactly. The macOS ARM64 gate on Electron 42.0.0 covers
the sandboxed renderer, request/reply, File, Stream and shutdown.
See the [Electron release record](../releases/2026-11-04-npm-electron-runtime-3.1.1.md).

## npm Runtime 3.0.0

The October 30 release set `latest` to `3.0.0` for Node.js, Bun and Electron. Registry tarballs match the qualified archives byte for
byte. Every JavaScript, declaration and native member remains unchanged from
the qualified five-target payload. Node/Bun include macOS ARM64, Linux ARM64/x64
and Windows ARM64/x64 images; Electron uses the exact Node 3.0.0 dependency.
A new anonymous npm-only macOS ARM64 installation passes Node 22.0.0 and
Bun 1.3.14 Runtime/values/File/Stream/shutdown checks and Electron 42 sandboxed
renderer/File/Stream/shutdown. Ordinary first-run apps pass for all three.
Earlier exact executable target qualification is retained; this is not a new
post-upload execution on every OS. Bun on Windows ARM64 requires 1.4.0.
See [the npm release receipt](../releases/2026-10-30-npm-node-bun-electron-runtime-3.0.0.md).

## Go Runtime 3.3.1

The module bundles Core 3.3 for macOS ARM64, Linux x64 and ARM64, and
Windows x64 and ARM64. Both a fresh public Go proxy install and an upgrade
from v3.2.1 passed request/reply on macOS ARM64. The macOS 13.0 ARM64 floor application used Go
1.22.12 and cgo to build against the sealed module, loaded the expected
Core image and received `accepted-hello`.
[Release record and module identity](../releases/2026-12-02-go-runtime-3.3.1-github.md).

## Go Runtime 3.2.1

The [GitHub release](https://github.com/phuong-tran/coakka-runtime-go/releases/tag/v3.2.1) and its archive checksum were verified
anonymously. The public Go proxy module matches the tagged source and the five
qualified Core 3.2 images. A clean macOS ARM64 consumer passed request/reply;
GitHub CI ran the Linux x64 application on Go 1.22.12 and stable Go.
See the [release record](../releases/2026-11-05-go-runtime-3.2.1-github.md) for artifact hashes and
matching-host qualification scope.

## Go Runtime 3.0.0

The GitHub Release includes the complete five-target source module and SHA256
sidecar. Fresh Go 1.22.12/macOS ARM64 consumers download through the public Go
proxy with sumdb enabled; all74 module files match the tagged source. Typed/raw
requests, default Core facts, admission refusal and awaited close pass.
GitHub Linux x64 CI passes on Go 1.22.12 and current stable, including actual
default-path execution. All 57 production/header/native members remain exact
from the qualified package; prior matching-host five-target/race/resource
evidence is retained, not claimed as a new post-upload run on every target.
See [the release receipt](../releases/2026-10-30-go-runtime-3.0.0-github.md).

## Swift Runtime 3.3.1

The GitHub tag and both release downloads matched the sealed package. SwiftPM
on macOS ARM64 resolved and ran a fresh consumer and a 3.2.1 upgrade. Both loaded
the expected Core 3.3 image and received the sample's reply. Linux requires
glibc 2.36 or newer. All five images include TCP TLS/mTLS, File Lane and Stream
Lane. Windows ARM64 is a preview with focused correctness coverage.
[Release record](../releases/2026-12-02-swift-runtime-3.3.1-github.md).

## Swift Runtime 3.2.1

The [GitHub release](https://github.com/phuong-tran/coakka-runtime-swift/releases/tag/v3.2.1) source archive, SHA-256 sidecar, and a fresh
SwiftPM checkout match the same tag. On macOS ARM64, the exact version passed
the first-run sample and an installed consumer moved away from its build tree.
The consumer checked the running Core build and exercised request/reply,
deadletters, File, Stream and shutdown. Windows ARM64 remains an evaluation
preview. See the [release record](../releases/2026-11-05-swift-runtime-3.2.1-github.md).

The Swift 3.2.1 CI retry passed 49 tests on [macOS 15 ARM64](https://github.com/phuong-tran/coakka-runtime-swift/actions/runs/41888048785/job/126786477777).

## Swift Runtime 3.0.0

The GitHub Release contains exact source/archive/checksum. Fresh remote SwiftPM
resolution pins 3.0.0 and the reviewed source commit; all 73 downloaded files match.
Apple Swift 6.2/macOS ARM64 compiles with strict warnings and passes a rich consumer
after moving executable/dynamic library/resource bundle away from hidden build
roots. It covers request/reply, deadletter, callback ownership, refusal/retry,
File/Stream and shutdown. Local and GitHub Mac ARM source49 tests pass without
skips. All 46 library/C/header/native members remain unchanged; the manifest only
integrates current regression tests. Earlier matching-target profiles remain
qualified; this is not a new post-upload run on every OS. Windows ARM64 alone is
preview; the Swift package is a release. See [the receipt](../releases/2026-10-30-swift-runtime-3.0.0-github.md).

## Client and Inspect 3.2.1

Client and Inspect archive qualification covers macOS ARM64, Linux ARM64
on Pi 5, Linux x64 on WSL2, physical Windows x64 and Windows ARM64 in UTM.
The connected installed checks cover request/reply and inspection.
The [release record](../releases/2026-11-05-runtime-tools-3.2.1.md) lists all ten anonymously verified archives.

## Android 3.2.1 preview

The Android 3.2.1 preview is a standalone AAR with Core 3.2.
Installed tests and lifecycle soak passed on API 24 x86_64 (613 cycles)
and API 36 ARM64 (477 cycles). API 24 ARM64 stopped before APK installation.
The four ABI payloads passed static checks. See the
[Android preview release and SHA-256](../releases/2026-11-05-android-runtime-3.2.1-preview.md).

## Maven JVM Runtime 3.3.1

The three Maven Central packages passed signature and download verification.
Java 8 consumers ran with the public module and POM metadata. Spring Boot
and Quarkus JVM consumers ran on Java 17. The main JARs retain their
qualified native and managed identities.
[Maven release record](../releases/2026-12-02-jvm-spring-quarkus-runtime-3.3.1-maven-central.md).

## Maven JVM Runtime 3.2.1

The [Maven release record](../releases/2026-11-05-jvm-spring-quarkus-runtime-3.2.1-maven-central.md) covers all three coordinates,
the Core 3.2 identity, and verification of 15 public artifacts and their
detached signatures.

## Maven JVM Runtime 3.0.0

The three Central coordinates are Runtime, spring-boot-starter and quarkus-extension3.0.0. All15 public artifacts,15 detached signatures and60 checksums match the frozen selection. A public-only keyring verifies the new signing fingerprint. Fresh Central-only Java 8 Java/Kotlin and POM-only consumers, plus Java 17 Spring 3.5.16 and Quarkus 3.35.2 applications, pass on Mac ARM64. The five native pairs and all executable entries retain prior qualification; this is not a new post-upload matrix on every OS. See [the release](../releases/2026-10-30-jvm-spring-quarkus-runtime-3.0.0-maven-central.md).

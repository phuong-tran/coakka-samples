# Android Runtime 3.3.1 Preview

Android connector 3.3.1 is the first Android revision on Core 3.3. The
standalone AAR uses Core build `16bdd692faf918d1a959c073ad20318392659f4b`, ABI 1, and bundles both runtime
libraries for each of its four Android ABIs.

- Download [coakka-runtime-android-3.3.1.aar](https://raw.githubusercontent.com/phuong-tran/coakka-publish/main/coakka-runtime/android/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/coakka-runtime-android-3.3.1.aar) (11,951,985 bytes)
- Verify [SHA256SUMS](https://raw.githubusercontent.com/phuong-tran/coakka-publish/main/coakka-runtime/android/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/SHA256SUMS) and inspect the [manifest](https://raw.githubusercontent.com/phuong-tran/coakka-publish/main/coakka-runtime/android/releases/3.3.1%2B16bdd692faf918d1a959c073ad20318392659f4b/manifest.json)

The AAR SHA-256 is `c554e3f3bd46166fefc840e66c3ebcc1e6eb40884d58779c9f12437f4d105f43`. Use Android API 24 or later and compile SDK
36.1 or later. Install the verified AAR as a local Gradle dependency using
the [Android integration recipe](https://github.com/phuong-tran/coakka-samples/blob/main/coakka-runtime/android/README.md).

## Verification scope

This preview packages four ABIs. The exact AAR passed installed-app tests
on Windows x86-64 emulators at API 24 and API 37. The API 24 replay checks
request/reply, lifecycle, and File and Stream delivery in direct, TLS and
mutual TLS modes. The other three ABIs passed native package inspection.

The archive contains `arm64-v8a`, `armeabi-v7a`, `x86` and `x86_64`.
Physical Android devices and Message Lane TLS handshakes are outside this
preview's execution evidence. The [Android 3.2.1 release record](2026-11-05-android-runtime-3.2.1-preview.md)
documents the previous Core generation.

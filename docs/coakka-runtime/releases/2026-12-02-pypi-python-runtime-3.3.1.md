# Python Runtime 3.3.1 on PyPI

Released on 2026-12-02. The recommended install name is `coakka-runtime-python`.
Its metadata-only wheel requires exactly `coakka-v2-connector==3.3.1`, which
owns the Python module, native adapter and Core. Both install names use the
same `coakka_v2_connector` import and Core 3.3 build
`16bdd692faf918d1a959c073ad20318392659f4b`, ABI 1.

## Install or upgrade

In a virtual environment with GIL-enabled CPython 3.11 or later, run:

```sh
python -m pip install --only-binary=:all: coakka-runtime-python==3.3.1
```

Existing projects can keep their dependency on `coakka-v2-connector` and pin it
to `3.3.1`. To adopt the recommended name, replace the old dependency with
`coakka-runtime-python==3.3.1` and refresh the project lock file.

Platform wheels cover macOS 13 or later on ARM64, Linux ARM64 and x86-64 with
glibc 2.36 or later, and Windows ARM64 and x86-64. The Linux ARM64 glibc
floor was 2.35 in connector 3.2.1.

## Registry verification

All six public downloads matched the qualified wheel sizes and SHA-256 digests.

| Wheel | Bytes | SHA-256 |
| --- | ---: | --- |
| `coakka_runtime_python-3.3.1-py3-none-any.whl` | 23590 | `a45fe6fa9b42a362e61cde36578631a9e3f60a839b6cd352ccada92569ddb107` |
| `coakka_v2_connector-3.3.1-cp311-abi3-macosx_13_0_arm64.whl` | 3029967 | `72cedb1da9d3b84111cfbf2097832b307fddfee30ce9e5ceba420725ea4bb4e1` |
| `coakka_v2_connector-3.3.1-cp311-abi3-manylinux_2_36_aarch64.whl` | 3749268 | `1cfe702d8b4f115231200e7beb1cc5e8e4004a1b5a7da471512125c6e2fd436c` |
| `coakka_v2_connector-3.3.1-cp311-abi3-manylinux_2_36_x86_64.whl` | 3082857 | `1ff3468becad7cd5393858e1d002fa5ef921c803a2e8b002c2e8aea8cbb62a46` |
| `coakka_v2_connector-3.3.1-cp311-abi3-win_amd64.whl` | 3134198 | `f96158e067ad1434d906ecccbd4f3483ad91cb31104046017a536cdcb3929b14` |
| `coakka_v2_connector-3.3.1-cp311-abi3-win_arm64.whl` | 3265706 | `0d8491a867271876cb73c347d8f97795cc99d719ccc6a98303f10e8062c268cf` |

On macOS ARM64, clean PyPI installs using each name and upgrades from
`coakka-v2-connector==3.2.1` using each name loaded the same Core build
and completed a request/reply returning `hello world`. A fresh public install
on macOS ARM64 with CPython 3.13.3 also passed a 65,536-byte File Lane
transfer, a 4,096-byte Stream Lane transfer and 16 cancellation/forget cases.
Earlier installed qualification exercised the five platform wheels, using WSL2
for Linux x86-64 and a Windows ARM64 guest for that platform.

[Recommended package on PyPI](https://pypi.org/project/coakka-runtime-python/3.3.1/) ·
[Implementation package on PyPI](https://pypi.org/project/coakka-v2-connector/3.3.1/) ·
[Python first run](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/python/registry-basic)

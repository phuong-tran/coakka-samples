# Python Runtime 3.4.1 on PyPI

Released on 2026-12-14. Python `3.4.1` is revision 1 on Core 3.4,
build `2af7d7bbff82400ef7a4193ea74e764c67c8e5e8`, with C ABI 1. The release supports
GIL-enabled CPython 3.11 and later on Linux ARM64 and x86-64, Windows ARM64
and x86-64, and macOS ARM64.

Core 3.4 keeps the original deadline when a request tries another eligible
endpoint. On multiplexed TCP, an expired request's late reply does not
interrupt other requests. Existing Python calls and imports work with the
new Core.

## Install or upgrade

```sh
python -m pip install --only-binary=:all: coakka-runtime-python==3.4.1
```

Apps using the existing PyPI name can upgrade it directly.

```sh
python -m pip install --upgrade --only-binary=:all: coakka-v2-connector==3.4.1
```

The five `coakka-v2-connector` wheels own the Python module and the native
images. The metadata wheel `coakka-runtime-python==3.4.1` requires exactly
`coakka-v2-connector==3.4.1`. To switch install names, update the direct
dependency, refresh the lockfile and keep importing
`coakka_v2_connector`. [Run the Python example](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/python/registry-basic)

## Registry verification

The five implementation wheels were uploaded and verified before publishing
the metadata wheel. All six files downloaded from PyPI match the release
SHA-256 digests. Fresh installs through each name on macOS ARM64 mapped the
same Core and adapter, returned the expected request/reply payload and
completed shutdown. The File Lane and Stream Lane smokes also passed.

| Wheel | SHA-256 |
| --- | --- |
| `coakka_v2_connector-3.4.1-cp311-abi3-macosx_13_0_arm64.whl` | `17bdddd46f4dc22dc6489126798ed57ac34c77d273bd2536adf4f1dda3d8ca6e` |
| `coakka_v2_connector-3.4.1-cp311-abi3-manylinux_2_36_aarch64.whl` | `3a4b82d2e917624699f1964f9d7e0db2ad781d12fdb7dbeb0b2e8ce8b2264667` |
| `coakka_v2_connector-3.4.1-cp311-abi3-manylinux_2_36_x86_64.whl` | `bd82d4b0c78a318289244cfd67b4291172c80e1ea85ed8cc067d8c6548ee968e` |
| `coakka_v2_connector-3.4.1-cp311-abi3-win_amd64.whl` | `88f195ee5db057b161e96c9368b53d371e6b1fb9a898bc4d0617f19d66c6a32f` |
| `coakka_v2_connector-3.4.1-cp311-abi3-win_arm64.whl` | `386d210a9fdd6de4aa76a17f6714d82d8752e58959e0ae403bf39eee88edfaf3` |
| `coakka_runtime_python-3.4.1-py3-none-any.whl` | `b733c28256d9bcbdbf7b762733f2b6d14e3c68532a0603ef3a439ff2824953e4` |

[Implementation on PyPI](https://pypi.org/project/coakka-v2-connector/3.4.1/) ·
[Recommended install name on PyPI](https://pypi.org/project/coakka-runtime-python/3.4.1/)

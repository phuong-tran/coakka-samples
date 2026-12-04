# Python, C#, Go and Swift 3.3.2

The 2026-12-04 connector revisions update the package README, portal,
support contact and installation guidance. They retain Core 3.3, ABI 1,
build `16bdd692faf918d1a959c073ad20318392659f4b`.

## Install

| Connector | Published package | First run |
| --- | --- | --- |
| Python | [coakka-runtime-python 3.3.2](https://pypi.org/project/coakka-runtime-python/3.3.2/), [coakka-v2-connector 3.3.2](https://pypi.org/project/coakka-v2-connector/3.3.2/) | [Python](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/python/registry-basic) |
| C# | [CoAkka.Runtime 3.3.2](https://www.nuget.org/packages/CoAkka.Runtime/3.3.2) | [C#](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/csharp/registry-basic) |
| Go | [Runtime Go v3.3.2](https://github.com/phuong-tran/coakka-runtime-go/releases/tag/v3.3.2) | [Go](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/go/registry-basic) |
| Swift | [Runtime Swift v3.3.2](https://github.com/phuong-tran/coakka-runtime-swift/releases/tag/v3.3.2) | [Swift](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/swift/registry-basic) |

`coakka-runtime-python==3.3.2` depends on `coakka-v2-connector==3.3.2`.
Users of the original name can upgrade directly and keep their import path.
The [PyPI receipt](https://github.com/phuong-tran/coakka-publish/blob/main/package-manager/pypi/current.json) identifies the six wheels.
The NuGet registry-signed archive and package icon are listed in the
[NuGet receipt](https://github.com/phuong-tran/coakka-publish/blob/main/package-manager/nuget/current.json).

## GitHub archives

| Connector | Tagged commit | Release archive SHA-256 |
| --- | --- | --- |
| Go | `bfa98779abf14876021befe4f08862266aa67460` | `8dd60858941442f6bd37dc857cc31a1a81170e6d987a9596fae192855508aa03` |
| Swift | `7de0d092295a326fbe57ce6fc231a059bfa2e5d3` | `748a23ff2edb9fa9c7cae2c455909e9627c1947da79ec0a6aa12a39f391ae7f1` |

Each GitHub release includes a source archive with five native images and
a SHA-256 sidecar.

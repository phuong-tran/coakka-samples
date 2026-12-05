# CoAkka HTTP Runtime connector release 2.3.2

Connector 2.3.2 is revision 2 on Core generation 2.3. All seven connectors
use the published **native SDK 2.3.0 and C ABI 10**. The release standardizes
each package's installation, feature, deployment and support guidance. New
users can follow the [first-request guide](../getting-started.md) and select
a sample for their language.

| Connector | Install from | Release details |
| --- | --- | --- |
| Node.js | [npm](https://www.npmjs.com/package/coakka-http-runtime-node/v/2.3.2) | [Node.js and Bun guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/javascript/README.md) |
| Bun | [npm](https://www.npmjs.com/package/coakka-http-runtime-bun/v/2.3.2) | [Node.js and Bun guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/javascript/README.md) |
| Python | [PyPI](https://pypi.org/project/coakka-http-runtime-python/2.3.2/) | [Python guide](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/python/README.md) |
| C# | [NuGet](https://www.nuget.org/packages/CoAkka.Http.Runtime/2.3.2) | [C# changelog](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/csharp/CHANGELOG.md) |
| Go | [GitHub v2.3.2](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.3.2) | [Go changelog](https://github.com/phuong-tran/coakka-http-runtime-go/blob/v2.3.2/CHANGELOG.md) |
| Swift | [GitHub v2.3.2](https://github.com/phuong-tran/coakka-http-runtime-swift/releases/tag/v2.3.2) | [Swift changelog](https://github.com/phuong-tran/coakka-http-runtime-swift/blob/v2.3.2/CHANGELOG.md) |
| Java / Kotlin | [Maven Central](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/coakka-http-runtime-jvm/2.3.2) | [JVM changelog](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/jvm/CHANGELOG.md) |

Upgrade the package pin and refresh your lockfile. Java and Kotlin consumers
use the 2.3.2 JAR with the matching 2.3.2 native ZIP classifier. Go and
direct C/C++ consumers can verify the SDK against the
[native download checksums](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/native/releases/2.3.0).

The [published Pi 5 benchmark](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/benchmark/README.md) records measurements from
**connector 2.3.1** with SDK 2.3.0. Revision 2.3.2 carries no new benchmark
figures.

## Checksums and signatures

### npm

| Tarball | SHA-256 |
| --- | --- |
| [`coakka-http-runtime-node-2.3.2.tgz`](https://registry.npmjs.org/coakka-http-runtime-node/-/coakka-http-runtime-node-2.3.2.tgz) | `c84dc616399088b4baea480b09554dcd0d51c689eca96a4d4d6b447b269d244f` |
| [`coakka-http-runtime-bun-2.3.2.tgz`](https://registry.npmjs.org/coakka-http-runtime-bun/-/coakka-http-runtime-bun-2.3.2.tgz) | `434ec6a012ab700a7d8c4383ea26db0c2de0975309185320b5adde5d26814564` |

### PyPI

| Wheel | SHA-256 |
| --- | --- |
| [`coakka_http_runtime_python-2.3.2-cp311-abi3-macosx_11_0_arm64.whl`](https://files.pythonhosted.org/packages/26/39/5fc1c5e1d6c52b08158e9fa8cc01b6e76c38466974bbc191d6415dec2bf8/coakka_http_runtime_python-2.3.2-cp311-abi3-macosx_11_0_arm64.whl) | `d7fcc888a5fc2c8ff9c91e2d9d9ee2a853261a823767141bb08de0926d5f5c1f` |
| [`coakka_http_runtime_python-2.3.2-cp311-abi3-manylinux_2_28_aarch64.whl`](https://files.pythonhosted.org/packages/a5/d8/5d23cfb5037a730c359091568f1deb307bbcfb9df6a29df2188e96485c4a/coakka_http_runtime_python-2.3.2-cp311-abi3-manylinux_2_28_aarch64.whl) | `bb717a3426c32180329668c484e6ceb1b633f0efd75c7cab924894c28d8ddaa6` |
| [`coakka_http_runtime_python-2.3.2-cp311-abi3-manylinux_2_28_x86_64.whl`](https://files.pythonhosted.org/packages/1e/86/00930aa2f58c4a908cb2bb2f40c3f5dec1292eb78e915204d67ab38bf612/coakka_http_runtime_python-2.3.2-cp311-abi3-manylinux_2_28_x86_64.whl) | `bd8059948b7c06e5e54a2f79654b814995251fd98a09931004a028a4eb13bd88` |
| [`coakka_http_runtime_python-2.3.2-cp311-abi3-win_amd64.whl`](https://files.pythonhosted.org/packages/5e/b8/30918086ce5bb6cc85e44d404106a3c69b83a493e72d8f8e75fb58c9a464/coakka_http_runtime_python-2.3.2-cp311-abi3-win_amd64.whl) | `d666476e7a6f361409df447084ec3fe15dd90cf2224f08ac9880d1710c385a56` |
| [`coakka_http_runtime_python-2.3.2-cp311-abi3-win_arm64.whl`](https://files.pythonhosted.org/packages/42/29/7aa6ab139e6109073d20bd692ea823e6011f93d9a717bbe871f5f920457d/coakka_http_runtime_python-2.3.2-cp311-abi3-win_arm64.whl) | `aad4080d4f7ddae8ad623d0127f85b98d9bd8a593547c4bc861d2a473aeb5aba` |

### NuGet

The [registry-signed package](https://api.nuget.org/v3-flatcontainer/coakka.http.runtime/2.3.2/coakka.http.runtime.2.3.2.nupkg) has SHA-256
`2c8ccfa4ca03b7d31b0b7933a15becc813431e278bf7791a21c3057795db8fa4`.

### Go and Swift

The Go tag points to `626f4060d0dae1dae9ca9ab6c955260cefcb2021`.
The Swift tag points to `f74735fb35681f0cb77baec230837ac30b1f5944`.
Both GitHub Releases link to their asset checksums.

### Maven Central

Maven Central publishes a detached signature for each member below. The
signing-key fingerprint is `5E3479B0D8756DBCD08801DA75F2AA7092EFC349`.

| Artifact | SHA-256 |
| --- | --- |
| [`coakka-http-runtime-jvm-2.3.2-javadoc.jar`](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.3.2/coakka-http-runtime-jvm-2.3.2-javadoc.jar) | `9b8c120997dfe45876b9eff45ced4f69299b08972fbe98f2ea843b99d894982f` |
| [`coakka-http-runtime-jvm-2.3.2-linux-aarch64.zip`](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.3.2/coakka-http-runtime-jvm-2.3.2-linux-aarch64.zip) | `a23057ddc53ffcf702ccf79872e86eceb3fe813ecd2887825073a28afa9ca15a` |
| [`coakka-http-runtime-jvm-2.3.2-linux-x86_64.zip`](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.3.2/coakka-http-runtime-jvm-2.3.2-linux-x86_64.zip) | `86fae0c054054f61141c07970c6d109bb3db496ca0056d263cffd063514a5b0d` |
| [`coakka-http-runtime-jvm-2.3.2-macos-aarch64.zip`](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.3.2/coakka-http-runtime-jvm-2.3.2-macos-aarch64.zip) | `b1326f46824be9825cd8fd26c18f270559ca0267292134de4e88200fc0c0160f` |
| [`coakka-http-runtime-jvm-2.3.2-sources.jar`](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.3.2/coakka-http-runtime-jvm-2.3.2-sources.jar) | `cabcee59f1a962e3598368feeb08a8fee2b39bbbb726ab69a4efe351b8b0acc0` |
| [`coakka-http-runtime-jvm-2.3.2-windows-aarch64.zip`](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.3.2/coakka-http-runtime-jvm-2.3.2-windows-aarch64.zip) | `a7c68e712a8e6cb97b56725e6caa87d783d291278a5f56e064d8a64246549c88` |
| [`coakka-http-runtime-jvm-2.3.2-windows-x86_64.zip`](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.3.2/coakka-http-runtime-jvm-2.3.2-windows-x86_64.zip) | `8f531d56706b919c2a5ce694c5459c4cfca3df2935be121586aa168f04005183` |
| [`coakka-http-runtime-jvm-2.3.2.jar`](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.3.2/coakka-http-runtime-jvm-2.3.2.jar) | `3366795990870c3071435dca3b092aa7f896ee2a3943a5a55ad2c506ddd5eaeb` |
| [`coakka-http-runtime-jvm-2.3.2.pom`](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.3.2/coakka-http-runtime-jvm-2.3.2.pom) | `9ceec2e98d511e3575b2f45d39736695138b651b4bc5848c697258a2ff40863b` |

# HTTP Runtime connectors on Core 2.5

The first connector revision on Core 2.5 uses SDK 2.5.0 and C ABI 10.
When a streamed HTTP/1.1 upload fills the request queue, Core can pause
reading. Once the upload ends, Core resumes reads on a reusable connection
so that the next request can proceed.

## Install a connector

| Host | Version and distribution | Guide |
| --- | --- | --- |
| Python | [2.5.1 on PyPI](https://pypi.org/project/coakka-http-runtime-python/2.5.1/) | [Python](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/python/README.md) |
| C# | [CoAkka.Http.Runtime 2.5.1 on NuGet](https://www.nuget.org/packages/CoAkka.Http.Runtime/2.5.1) | [C#](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/csharp/README.md) |
| Node.js | [2.5.1 on npm](https://www.npmjs.com/package/coakka-http-runtime-node/v/2.5.1) | [Node.js and Bun](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/release-2.5.1-node-bun.md) |
| Bun | [2.5.1 on npm](https://www.npmjs.com/package/coakka-http-runtime-bun/v/2.5.1) | [Bun](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/javascript/README.md) |
| Java and Kotlin | [2.5.1 on Maven Central](https://repo.maven.apache.org/maven2/io/github/phuong-tran/coakka/coakka-http-runtime-jvm/2.5.1/) | [JVM](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/jvm/README.md) |
| Go | [v2.5.1 on GitHub](https://github.com/phuong-tran/coakka-http-runtime-go/releases/tag/v2.5.1) | [Go and cgo](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/go/README.md) |

Install the Go module with its /v2 path and use the matching headers and
shared library from the GitHub release. Check SHA256SUMS before extracting.
The [release notes](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/docs/release-2.5.1.md) include installation links and upgrade guidance.

# Try CoAkka HTTP Runtime Inspect

Download the [Inspect 2.3.0 archive and checksum](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/inspect/releases/2.3.0)
for macOS ARM64 or Linux ARM64. Verify it, then extract it into a new
directory and run `./bin/coakka-http-runtime-inspect --version` from there.
Expect `coakka-http-runtime-inspect 2.3.0 assets=3`.

Follow the [connection walkthrough](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/inspect/README.md#connect-to-a-service)
to connect to a local service with inspection explicitly enabled. The
[metadata guide](../../docs/coakka-http-runtime/inspect/metadata-and-openapi.md)
explains how routes appear in OpenAPI. The companion tool for message-based
Runtime is [Runtime Inspect](../../coakka-runtime/tools/coakka-runtime-inspect/README.md).

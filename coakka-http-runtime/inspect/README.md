# Try CoAkka HTTP Runtime Inspect

Run a local HTTP service with Node.js 22 or later and the HTTP Runtime
connector 2.5.1. Use the standalone Inspect 2.5.0 on macOS ARM64 or
Linux ARM64 to view its declared routes and export OpenAPI.
[Download and verify Inspect](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-http-runtime/inspect/README.md#install).

## Start the sample service

From the `coakka-samples` checkout, run the following in a shell with Node.js,
npm and OpenSSL. The [sample](inspect-demo.mjs) serves `GET /hello` and
enables authenticated inspection only on loopback at port 9000.

```sh
cd coakka-http-runtime/inspect
npm install --no-save coakka-http-runtime-node@2.5.1
token_file="$PWD/inspect.token"
(umask 077; openssl rand -hex 32 | tr -d '\n' > "$token_file")
node inspect-demo.mjs "$token_file"
```

Keep the service running. Use your terminal's working directory to find the
absolute path to `inspect.token`. Both processes need the same file. Keep it
private and use it only for this local demo.

## Connect and export

In another terminal, from the directory where you extracted Inspect, run:

```sh
./bin/coakka-http-runtime-inspect serve \
  --bearer-file /absolute/path/to/coakka-samples/coakka-http-runtime/inspect/inspect.token \
  --listen-host 127.0.0.1 --listen-port 9080
```

1. Open `http://127.0.0.1:9080`. Enter target host `127.0.0.1` and port
   `9000`, then choose **Connect**.
2. Select **GET /hello** and click **Send request**. Expect **Target HTTP 200**
   and bytes `68656c6c6f`, the UTF-8 encoding of `hello`.
3. Choose **OpenAPI JSON**. The document reports OpenAPI `3.0.3` and lists
   `/hello` under `paths`. Inspect uses `route_1` as the OpenAPI operation ID
   and preserves the application ID `hello.read` in `x-coakka-operation-id`.

Stop both processes with Ctrl+C and remove `inspect.token` when finished.
For the routing and schema contract, see
[metadata and OpenAPI](https://github.com/phuong-tran/coakka-publish/blob/main/docs/coakka-http-runtime/inspect/metadata-and-openapi.md).
For message-based runtime services, see
[CoAkka Runtime Inspect](../../coakka-runtime/tools/coakka-runtime-inspect/README.md).

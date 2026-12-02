import { resolve } from "node:path";
import {
  ApiSchemaKind,
  Builder,
  Response,
  RouteApiMetadata,
} from "coakka-http-runtime-node";

const bearerFile = process.argv[2];
if (!bearerFile) {
  console.error("Usage: node inspect-demo.mjs /path/to/inspect.token");
  process.exit(2);
}

const helloMetadata = new RouteApiMetadata({
  operationId: "hello.read",
  summary: "Read a greeting",
  responses: [
    {
      status: 200,
      description: "Greeting returned",
      content: [
        { mediaType: "text/plain", schema: { kind: ApiSchemaKind.STRING } },
      ],
    },
  ],
});

const stopped = new Promise((done) => {
  process.once("SIGINT", done);
  process.once("SIGTERM", done);
});

// The local demo serves requests and authenticated inspection on one
// loopback listener. The application declares its route metadata explicitly.
const service = new Builder()
  .listen("127.0.0.1", 9000)
  .inspection({
    runtimeInstanceId: 1n,
    runtimeGeneration: 1n,
    bearerFile: resolve(bearerFile),
    allowPlaintextLoopback: true,
  })
  .get("/hello", () => Response.text("hello"), { apiMetadata: helloMetadata })
  .start();

try {
  console.log(`Service ready at http://127.0.0.1:${service.port}/hello`);
  await stopped;
} finally {
  await service.close();
}

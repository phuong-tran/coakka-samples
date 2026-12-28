import { randomUUID } from "node:crypto";
import { join } from "node:path";
import { parseArgs } from "node:util";
import { openRepository } from "./repository.mjs";

const { Builder, Header, Response } = process.versions.bun
  ? await import("coakka-http-runtime-bun")
  : await import("coakka-http-runtime-node");

const jsonHeaders = [new Header("content-type", "application/json")];
const bodyOptions = {
  bodyPolicy: {
    enabled: true,
    acceptAbsent: true,
    acceptOther: true,
    maxBodyBytes: 4096,
  },
};
const decoder = new TextDecoder("utf-8", { fatal: true });
const encoder = new TextEncoder();
const customerPath = "/customers/{id}";
const idPattern = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/;

function json(status, value, headers = jsonHeaders) {
  return Response.bytes(encoder.encode(JSON.stringify(value)), {
    status,
    headers,
  });
}

function readName(request) {
  try {
    const input = JSON.parse(decoder.decode(request.bytes()));
    if (typeof input?.name === "string") {
      const name = input.name.trim();
      if (
        name.length > 0 &&
        name.isWellFormed() &&
        !/[\u0000\ufffd]/u.test(name) &&
        encoder.encode(name).byteLength <= 80
      ) {
        return name;
      }
    }
  } catch (error) {
    if (!(error instanceof SyntaxError || error instanceof TypeError))
      throw error;
  }
  return null;
}

// This helper registers ordinary CoAkka routes once at startup.
function registerCustomerRoutes(builder, repository) {
  function withCustomerId(handler) {
    return (request) => {
      const capture = request.pathParameters.find(
        (parameter) => parameter.name === "id",
      );
      const id =
        capture && Buffer.from(capture.encodedValue).toString("latin1");
      if (!id || !idPattern.test(id)) return json(400, { error: "invalid_id" });
      return handler(id, request);
    };
  }

  const missing = () => json(404, { error: "customer_not_found" });
  const invalidName = () => json(400, { error: "invalid_name" });

  builder.get("/customers", () => json(200, repository.list()));
  builder.post(
    "/customers",
    (request) => {
      const name = readName(request);
      if (name === null) return invalidName();
      const customer = { id: randomUUID(), name };
      repository.insert(customer);
      return json(201, customer, [
        ...jsonHeaders,
        new Header("location", "/customers/" + customer.id),
      ]);
    },
    bodyOptions,
  );
  builder.get(
    customerPath,
    withCustomerId((id) => {
      const customer = repository.find(id);
      return customer ? json(200, customer) : missing();
    }),
  );
  builder.put(
    customerPath,
    withCustomerId((id, request) => {
      const name = readName(request);
      if (name === null) return invalidName();
      return repository.update(id, name) ? json(200, { id, name }) : missing();
    }),
    bodyOptions,
  );
  builder.delete(
    customerPath,
    withCustomerId((id) =>
      repository.remove(id) ? Response.empty({ status: 204 }) : missing(),
    ),
  );
}

const { values } = parseArgs({
  options: {
    db: { type: "string" },
    port: { type: "string", default: "8080" },
  },
});
const port = Number(values.port);
if (!/^\d{1,5}$/.test(values.port) || port > 65535) {
  throw new Error("--port must be between 0 and 65535");
}

const repository = await openRepository(values.db);
let service;
try {
  const builder = new Builder().listen("127.0.0.1", port);
  const web = process.env.CUSTOMER_WEB;
  if (web) {
    builder
      .staticMount({
        urlPrefix: "/app",
        rootPath: join(web, "app"),
        indexFile: "index.html",
        spaFallbackFile: "index.html",
        cacheControl: "no-cache",
      })
      .staticMount({
        urlPrefix: "/assets",
        rootPath: join(web, "assets"),
        cacheControl: "public, max-age=31536000, immutable",
      });
  }
  registerCustomerRoutes(builder, repository);
  service = builder.start();

  const stopping = new Promise((resolve) => {
    process.once("SIGINT", resolve);
    process.once("SIGTERM", resolve);
  });
  console.log("READY http://127.0.0.1:" + service.port);
  await stopping;
} finally {
  // Close the service first so its handlers can finish using the repository.
  if (service) await service.close();
  repository.close();
}
console.log("STOPPED");

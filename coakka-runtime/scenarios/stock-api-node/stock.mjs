import { randomUUID } from "node:crypto";
import { parseArgs } from "node:util";
import { Builder, Header, Limits, Response, ServiceCloseError } from "coakka-http-runtime-node";
import { CoakkaLoggerLevel, CoakkaLoggerStatus, Logger, LoggerStatusError } from "coakka-logger-node";
import { DeadletterError, localRoute, RuntimeHost } from "coakka-runtime-node";

const lookupTarget = "inventory.lookup";
const capacity = 2;

// The worker answers a business question. Only the HTTP handler chooses a status.
function lookup(bytes) {
  const sku = Buffer.from(bytes).toString("utf8");
  return Buffer.from(sku === "tea" ? "7" : "unknown");
}

function stockHandler(runtime, logger, target) {
  return async (request) => {
    const requestId = randomUUID();
    const sku = Buffer.from(request.bytes());
    let body;
    let status;
    try {
      const reply = await runtime.askPayload("stock-api", target, sku, 1000);
      body = reply.toString("utf8");
      status = body === "unknown" ? 404 : 200;
    } catch (error) {
      if (!(error instanceof DeadletterError)) throw error;
      body = "unavailable";
      status = 503;
    }

    // A full log queue cannot undo a completed lookup. Logger counts the refusal.
    try {
      logger.info("stock.lookup", JSON.stringify({ requestId, status }));
    } catch (error) {
      if (!(error instanceof LoggerStatusError && error.status === CoakkaLoggerStatus.QUEUE_FULL)) {
        throw error;
      }
    }
    return Response.text(body, {
      status,
      headers: [new Header("x-correlation-id", requestId)],
    });
  };
}

async function postStock(url, sku) {
  const response = await fetch(url, {
    method: "POST",
    body: sku,
    signal: AbortSignal.timeout(4000),
  });
  const requestId = response.headers.get("x-correlation-id");
  const body = await response.text();
  return { status: response.status, body, requestId };
}

async function checkStock(url, sku, expectedStatus, expectedBody) {
  const { status, body, requestId } = await postStock(url, sku);
  console.log("HTTP", sku, status, body, requestId);
  if (!requestId || status !== expectedStatus || body !== expectedBody) {
    throw new Error(`Unexpected stock response for ${sku}`);
  }
}

async function checkFailures(url, runtime) {
  // HTTP rejects this body before our handler can assign an ID or log it.
  const { status, body, requestId } = await postStock(url, "x".repeat(65));
  if (status !== 413 || body !== "request body too large\n" || requestId !== null) {
    throw new Error(`Unexpected oversized response: ${status} ${JSON.stringify(body)} ${requestId}`);
  }
  console.log("HTTP oversized", status);

  await checkStock(`${url}/missing`, "tea", 503, "unavailable");
  await checkStock(url, "tea", 200, "7");

  // Verify why the request failed, independently of the HTTP status.
  const client = runtime.clientStats();
  if (
    runtime.stats().routeMissCount !== 1 ||
    client.matchedDeadletters !== 1 ||
    client.matchedResponses !== 1 ||
    client.pendingRequests !== 0
  ) {
    throw new Error("Expected one matched route miss and one worker reply");
  }
}

function readOne(logger) {
  const record = logger.poll();
  if (record) console.log("LOG", record.message);
}

async function main(failures) {
  const logger = Logger.start({
    systemName: "stock-api",
    queueCapacity: capacity,
    minLevel: CoakkaLoggerLevel.INFO,
  });
  let runtime;
  let service;
  try {
    runtime = RuntimeHost.start({
      systemName: "shop",
      nodeId: "local-shop",
      routes: [localRoute(lookupTarget)],
    });
    runtime.registerPayloadHandler(lookupTarget, lookup);
    const builder = new Builder()
      .listen("127.0.0.1", 0)
      .limits(new Limits({ maxRequestBodyBytes: 64 }))
      .post("/stock", stockHandler(runtime, logger, lookupTarget));
    if (failures) {
      // Only the test endpoint asks for a target absent from the route table.
      builder.post("/stock/missing", stockHandler(runtime, logger, "inventory.missing"));
    }
    service = builder.start();

    const url = `http://127.0.0.1:${service.port}/stock`;
    if (failures) {
      await checkFailures(url, runtime);
      return;
    }
    await checkStock(url, "tea", 200, "7");
    await checkStock(url, "ink", 404, "unknown");
    await checkStock(url, "tea", 200, "7"); // The first two records still occupy the queue.
    readOne(logger);
    await checkStock(url, "tea", 200, "7"); // The reader has made space for this record.
  } finally {
    let closeError;
    try {
      await service?.close();
    } catch (error) {
      // An active HTTP handler still needs both dependencies.
      if (error instanceof ServiceCloseError && error.runtimeRetained) throw error;
      closeError = error;
    }
    try {
      for (let i = 0; i < capacity; i++) readOne(logger);
      const stats = logger.stats();
      console.log(
        `Logger emitted=${stats.emittedCount} delivered=${stats.deliveredCount} dropped=${stats.droppedCount}`,
      );
    } finally {
      try {
        await runtime?.close();
      } finally {
        logger.close();
      }
    }
    if (closeError) throw closeError;
  }
}

const { values } = parseArgs({ options: { failures: { type: "boolean" } } });
await main(values.failures);

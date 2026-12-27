import { randomUUID } from "node:crypto";
import { Builder, Header, Limits, Response, ServiceCloseError } from "coakka-http-runtime-node";
import { CoakkaLoggerLevel, CoakkaLoggerStatus, Logger, LoggerStatusError } from "coakka-logger-node";
import { DeadletterError, localRoute, RuntimeHost } from "coakka-runtime-node";

const target = "inventory.lookup";
const capacity = 2;

// The worker answers a business question. Only the HTTP handler chooses a status.
function lookup(bytes) {
  const sku = Buffer.from(bytes).toString("utf8");
  return Buffer.from(sku === "tea" ? "7" : "unknown");
}

function stockHandler(runtime, logger) {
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

async function checkStock(url, sku, expectedStatus, expectedBody) {
  const response = await fetch(url, {
    method: "POST",
    body: sku,
    signal: AbortSignal.timeout(4000),
  });
  const requestId = response.headers.get("x-correlation-id");
  const body = await response.text();
  console.log("HTTP", sku, response.status, body, requestId);
  if (!requestId || response.status !== expectedStatus || body !== expectedBody) {
    throw new Error(`Unexpected stock response for ${sku}`);
  }
}

function readOne(logger) {
  const record = logger.poll();
  if (record) console.log("LOG", record.message);
}

async function main() {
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
      routes: [localRoute(target)],
    });
    runtime.registerPayloadHandler(target, lookup);
    service = new Builder()
      .listen("127.0.0.1", 0)
      .limits(new Limits({ maxRequestBodyBytes: 64 }))
      .post("/stock", stockHandler(runtime, logger))
      .start();

    const url = `http://127.0.0.1:${service.port}/stock`;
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

await main();

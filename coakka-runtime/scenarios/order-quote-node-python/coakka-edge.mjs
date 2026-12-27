import { randomUUID } from "node:crypto";
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";

import { Builder, Header, Limits, Response, ServiceCloseError } from "coakka-http-runtime-node";
import { CoakkaLoggerLevel, CoakkaLoggerStatus, Logger, LoggerStatusError } from "coakka-logger-node";
import { DeadletterError } from "coakka-runtime-node";

import { MAX_BYTES, openQuoteClient } from "./quote-client.mjs";

const HOST = "127.0.0.1";
const LOG_CAPACITY = 128;
const decoder = new TextDecoder("utf-8", { fatal: true });

function json(status, value, requestId) {
  return Response.text(JSON.stringify(value), {
    status,
    headers: [
      new Header("content-type", "application/json; charset=utf-8"),
      new Header("cache-control", "no-store"),
      new Header("x-correlation-id", requestId),
    ],
  });
}

async function closeCheckoutResources(client, logger) {
  const failures = [];
  try {
    await client?.close();
  } catch (error) {
    failures.push(error);
  }

  try {
    logger.close();
  } catch (error) {
    failures.push(error);
  }

  if (failures.length) {
    throw new AggregateError(failures, "Checkout resources did not close cleanly");
  }
}

export async function startCheckoutApi({ port = 8080, pricingPort = 19360, quoteTimeoutMs = 2000 } = {}) {
  if (!Number.isInteger(quoteTimeoutMs) || quoteTimeoutMs < 1 || quoteTimeoutMs > 4000) {
    throw new RangeError("Quote timeout must be between 1 and 4000 ms");
  }
  const logger = Logger.start({
    systemName: "checkout-api",
    queueCapacity: LOG_CAPACITY,
    minLevel: CoakkaLoggerLevel.INFO,
  });
  let client;
  let service;
  let authority;
  let closePromise;
  let logFailures = 0;

  function logOutcome(requestId, outcome, deadletterReason) {
    try {
      logger.info("checkout.quote", JSON.stringify({ requestId, outcome, deadletterReason }));
    } catch (error) {
      // Logger's counters account for queue refusal. Keep other sink failures
      // visible without changing the business or HTTP result.
      if (!(error instanceof LoggerStatusError && error.status === CoakkaLoggerStatus.QUEUE_FULL)) {
        logFailures += 1;
      }
    }
  }

  async function quote(request) {
    const requestId = randomUUID();
    const fail = (status, message) => json(status, { status: "unavailable", message }, requestId);
    const origin = request.headers.get("origin");
    if (request.authority !== authority || (origin && origin !== `http://${authority}`)) {
      return fail(403, "Use the local checkout address.");
    }
    const contentType = request.headers.get("content-type")?.split(";")[0].trim().toLowerCase();
    if (contentType !== "application/json") {
      return fail(415, "Send the cart as JSON.");
    }

    let cart;
    try {
      cart = JSON.parse(decoder.decode(request.bytes()));
    } catch {
      return fail(400, "Send a valid JSON cart.");
    }

    // One application attempt. A business reply and a Runtime delivery failure
    // are separate outcomes even though both must become HTTP responses.
    let reply;
    try {
      reply = await client.quote(cart, quoteTimeoutMs);
    } catch (error) {
      const reason = error instanceof DeadletterError ? error.deadletter.reason : undefined;
      logOutcome(requestId, "unavailable", reason);
      return fail(503, "Quote unavailable. Check the pricing worker and try again.");
    }

    logOutcome(requestId, reply.status);
    return json(reply.status === "quoted" ? 200 : 422, reply, requestId);
  }

  try {
    client = openQuoteClient(pricingPort);
    service = new Builder()
      .listen(HOST, port)
      .limits(new Limits({
        maxRequestBodyBytes: MAX_BYTES,
        requestTimeoutMillis: 5000,
        shutdownTimeoutMillis: 5000,
      }))
      .post("/api/quote", quote)
      .start();
    authority = `${HOST}:${service.port}`;
  } catch (startupError) {
    try {
      await closeCheckoutResources(client, logger);
    } catch (cleanupError) {
      throw new AggregateError([startupError, cleanupError], "Checkout startup and cleanup failed");
    }
    throw startupError;
  }

  async function shutdown() {
    let drainFailure;
    try {
      await service.close();
    } catch (error) {
      if (error instanceof ServiceCloseError && error.runtimeRetained) {
        // A later close still needs both dependencies while a handler lives.
        closePromise = undefined;
        throw error;
      }
      drainFailure = error;
    }

    let report;
    try {
      // HTTP has stopped producing records. The teaching sample reads at
      // most one queue's worth of copied records to report them on exit.
      const records = [];
      for (let index = 0; index < LOG_CAPACITY; index += 1) {
        const record = logger.poll();
        if (record === null) break;
        records.push(record);
      }
      report = { records, stats: logger.stats(), logFailures };
    } catch (error) {
      drainFailure = drainFailure
        ? new AggregateError([drainFailure, error], "HTTP drain and log read failed")
        : error;
    }
    try {
      await closeCheckoutResources(client, logger);
    } catch (error) {
      if (drainFailure) throw new AggregateError([drainFailure, error], "Checkout shutdown failed");
      throw error;
    }
    if (drainFailure) throw drainFailure;
    return report;
  }

  return {
    url: `http://${authority}`,
    close() {
      closePromise ??= shutdown();
      return closePromise;
    },
  };
}

async function main() {
  const { values } = parseArgs({
    options: { port: { type: "string", default: "8080" }, "pricing-port": { type: "string", default: "19360" } },
  });
  const port = Number(values.port);
  const pricingPort = Number(values["pricing-port"]);
  const app = await startCheckoutApi({ port, pricingPort });
  // A terminal and a launcher can both signal the child. Keep the handlers
  // installed until drain and reporting finish. The promise resolves once.
  const { promise: stopped, resolve: stop } = Promise.withResolvers();
  process.on("SIGINT", stop);
  process.on("SIGTERM", stop);
  try {
    console.log(`Checkout API listening at ${app.url}`);
    await stopped;
    const report = await app.close();
    for (const record of report.records) {
      console.log(record.message);
    }
    console.log(`Logger delivered=${report.stats.deliveredCount} dropped=${report.stats.droppedCount} failed=${report.logFailures}`);
  } finally {
    process.off("SIGINT", stop);
    process.off("SIGTERM", stop);
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await main();
}

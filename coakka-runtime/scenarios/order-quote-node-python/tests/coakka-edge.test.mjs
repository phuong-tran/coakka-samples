import assert from "node:assert/strict";
import { test } from "node:test";
import { setTimeout as delay } from "node:timers/promises";

import { startCheckoutApi } from "../coakka-edge.mjs";
import { child, line, service, stop } from "./process-fixture.mjs";

const cart = {
  cartId: "checkout-api-1",
  items: [{ sku: "tea", quantity: 2 }, { sku: "coffee", quantity: 1 }],
};
const options = { timeout: 20000 };

function post(app, value = cart, extra = {}) {
  return fetch(`${app.url}/api/quote`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Connection: "close" },
    body: JSON.stringify(value),
    ...extra,
  });
}

async function start(t, worker, overrides = {}) {
  const app = await startCheckoutApi({ port: 0, pricingPort: worker.port, ...overrides });
  t.after(() => app.close());
  return app;
}

test("HTTP quote and business rejection retain distinct results and correlate with log records", options, async t => {
  const worker = await service(t);
  const app = await start(t, worker);
  const success = await post(app);
  assert.equal(success.status, 200);
  const successId = success.headers.get("x-correlation-id");
  assert.ok(successId);
  const quote = await success.json();
  assert.equal(quote.cartId, cart.cartId);
  assert.equal(quote.totalCents, 4800);

  const rejected = await post(app, { ...cart, items: [{ sku: "missing", quantity: 1 }] });
  assert.equal(rejected.status, 422);
  const rejectedId = rejected.headers.get("x-correlation-id");
  assert.ok(rejectedId && rejectedId !== successId);
  assert.equal((await rejected.json()).code, "INVALID_CART");

  const report = await app.close();
  assert.deepEqual(report.records.map(record => JSON.parse(record.message)), [
    { requestId: successId, outcome: "quoted" },
    { requestId: rejectedId, outcome: "rejected" },
  ]);
  assert.equal(report.stats.deliveredCount, 2);
  assert.equal(report.stats.droppedCount, 0);
  assert.equal(report.logFailures, 0);
});

test("the listener and handler reject oversized or invalid HTTP requests before pricing", options, async t => {
  const worker = await service(t);
  const app = await start(t, worker);
  for (const [status, extra] of [
    [403, { headers: { "Content-Type": "application/json", Origin: "https://example.com" } }],
    [415, { headers: { "Content-Type": "text/plain" } }],
    [400, { body: "{" }],
    [413, { body: " ".repeat(16 * 1024 + 1) }],
  ]) {
    const response = await post(app, cart, extra);
    assert.equal(response.status, status);
    await response.text();
  }
  assert.deepEqual((await app.close()).records, []);
});

test("a stopped worker yields HTTP 503 and a correlated runtime failure record", options, async t => {
  const worker = await service(t);
  const app = await start(t, worker);
  await stop(worker.child);
  const unavailable = await post(app);
  assert.equal(unavailable.status, 503);
  assert.equal((await unavailable.json()).status, "unavailable");
  const [record] = (await app.close()).records.map(entry => JSON.parse(entry.message));
  assert.equal(record.requestId, unavailable.headers.get("x-correlation-id"));
  assert.equal(record.outcome, "unavailable");
  assert.equal(typeof record.deadletterReason, "number");
});

test("a timed-out pricing call returns unavailable without resubmitting", options, async t => {
  const worker = await service(t, "delayed");
  const app = await start(t, worker, { quoteTimeoutMs: 120 });
  const pending = post(app);
  await line(worker.child, "Handler entered.");
  const response = await pending;
  assert.equal(response.status, 503);
  const requestId = response.headers.get("x-correlation-id");
  assert.ok(requestId);
  assert.equal((await response.json()).status, "unavailable");
  await line(worker.child, "Handler returning.");
  const report = await app.close();
  await stop(worker.child);
  assert.equal(report.records.length, 1);
  const failure = JSON.parse(report.records[0].message);
  assert.equal(failure.requestId, requestId);
  assert.equal(failure.outcome, "unavailable");
  assert.equal(worker.child.output.match(/Handler entered\./g)?.length, 1);
});

test("a full log queue drops the next record without changing the quote", options, async t => {
  const worker = await service(t);
  const app = await start(t, worker);
  const ids = [];
  for (let i = 0; i < 129; i++) {
    const response = await post(app);
    assert.equal(response.status, 200);
    assert.equal((await response.json()).totalCents, 4800);
    const id = response.headers.get("x-correlation-id");
    assert.ok(id);
    ids.push(id);
  }
  const report = await app.close();
  assert.equal(new Set(ids).size, 129);
  assert.deepEqual(report.records.map(record => JSON.parse(record.message).requestId), ids.slice(0, 128));
  assert.equal(report.stats.deliveredCount, 128);
  assert.equal(report.stats.droppedCount, 1);
  assert.equal(report.logFailures, 0);
});

test("repeated SIGINT during a quote produces one final CLI report", {
  ...options,
  skip: process.platform === "win32" && "Requires POSIX signal delivery",
}, async t => {
  const worker = await service(t, "delayed");
  const api = child(process.execPath, [
    "coakka-edge.mjs", "--port", "0", "--pricing-port", String(worker.port),
  ]);
  t.after(() => stop(api, true));
  await line(api, "Checkout API listening at ");
  const [, url] = api.output.match(/listening at (http:\/\/127\.0\.0\.1:\d+)/);

  const pending = post({ url }).then(response => ({ response }), error => ({ error }));
  await line(worker.child, "Handler entered.");
  api.proc.kill("SIGINT");
  // Space out identical signals so the OS can deliver both during the delayed quote.
  await delay(40);
  api.proc.kill("SIGINT");

  const { response, error } = await pending;
  if (error) throw error;
  assert.equal(response.status, 200);
  assert.equal((await response.json()).totalCents, 4800);
  const requestId = response.headers.get("x-correlation-id");
  assert.ok(requestId);
  assert.deepEqual(await api.exited, { code: 0, signal: null });
  const lines = api.output.trim().split(/\r?\n/);
  assert.deepEqual(lines.slice(1), [
    JSON.stringify({ requestId, outcome: "quoted" }),
    "Logger delivered=1 dropped=0 failed=0",
  ]);
});

test("drain returns the active quote before closing the caller and reusing the port", options, async t => {
  const worker = await service(t, "delayed");
  const app = await start(t, worker);
  const pending = post(app);
  await line(worker.child, "Handler entered.");
  const shuttingDown = app.close();
  assert.equal(app.close(), shuttingDown);

  const response = await pending.catch(error => {
    throw new Error("The active request failed during drain", { cause: error });
  });
  assert.equal(response.status, 200);
  assert.equal((await response.json()).totalCents, 4800);
  assert.equal((await shuttingDown).records.length, 1);

  const reopened = await start(t, worker, { port: Number(new URL(app.url).port) });
  const next = await post(reopened).catch(error => {
    throw new Error("The request on the reopened port failed", { cause: error });
  });
  assert.equal(next.status, 200);
  await next.json();
});

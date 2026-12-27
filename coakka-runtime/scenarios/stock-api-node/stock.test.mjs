import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

// Use the test runner's executable and the matching host's own dependencies.
const entryPoint = process.versions.bun ? "../stock-api-bun/stock.mjs" : "stock.mjs";
const script = fileURLToPath(new URL(entryPoint, import.meta.url));
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

async function transcript(...args) {
  const { stdout, stderr } = await promisify(execFile)(process.execPath, [script, ...args], { timeout: 15000 });
  assert.equal(stderr, "");
  const lines = stdout.split(/\r?\n/);
  assert.equal(lines.pop(), "");

  // Number only requests that reached the handler. The 413 has no UUID.
  const requests = new Map();
  return lines.map((line) => {
    if (line === "HTTP oversized 413") return line;
    if (line.startsWith("HTTP ")) {
      const fields = line.split(" ");
      assert.equal(fields.length, 5);
      const requestId = fields.pop();
      assert.match(requestId, uuid);
      assert.ok(!requests.has(requestId), "Every request needs a fresh ID");
      requests.set(requestId, requests.size + 1);
      return fields.join(" ");
    }
    if (line.startsWith("LOG ")) {
      const record = JSON.parse(line.slice(4));
      assert.ok(requests.has(record.requestId), "A log must match an earlier response");
      return { ...record, requestId: requests.get(record.requestId) };
    }
    return line;
  });
}

test("a full log queue preserves the HTTP result and the next read restores capacity", async () => {
  assert.deepEqual(await transcript(), [
    "HTTP tea 200 7",
    "HTTP ink 404 unknown",
    "HTTP tea 200 7",
    { requestId: 1, status: 200 },
    "HTTP tea 200 7",
    { requestId: 2, status: 404 },
    { requestId: 4, status: 200 },
    "Logger emitted=3 delivered=3 dropped=1",
  ]);
});

test("the body limit rejects before logging and a route miss leaves the next lookup usable", async () => {
  assert.deepEqual(await transcript("--failures"), [
    "HTTP oversized 413",
    "HTTP tea 503 unavailable",
    "HTTP tea 200 7",
    { requestId: 1, status: 503 },
    { requestId: 2, status: 200 },
    "Logger emitted=2 delivered=2 dropped=0",
  ]);
});

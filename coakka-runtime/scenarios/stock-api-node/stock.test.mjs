import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

test("a full log queue preserves the HTTP result and the next read restores capacity", async () => {
  const script = fileURLToPath(new URL("stock.mjs", import.meta.url));
  const { stdout, stderr } = await promisify(execFile)(process.execPath, [script], { timeout: 15000 });
  assert.equal(stderr, "");
  const lines = stdout.trim().split(/\r?\n/);
  const replies = lines.filter((line) => line.startsWith("HTTP ")).map((line) => line.split(" "));
  assert.deepEqual(
    replies.map((fields) => fields.slice(1, 4)),
    [
      ["tea", "200", "7"],
      ["ink", "404", "unknown"],
      ["tea", "200", "7"],
      ["tea", "200", "7"],
    ],
  );
  const ids = replies.map((fields) => fields[4]);
  assert.ok(ids.every((id) => id && id !== "null"));
  assert.equal(new Set(ids).size, 4);

  const records = lines.filter((line) => line.startsWith("LOG ")).map((line) => JSON.parse(line.slice(4)));
  assert.deepEqual(records, [
    { requestId: ids[0], status: 200 },
    { requestId: ids[1], status: 404 },
    { requestId: ids[3], status: 200 },
  ]);
  assert.equal(lines.at(-1), "Logger emitted=3 delivered=3 dropped=1");
});

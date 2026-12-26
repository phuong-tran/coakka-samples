import { Buffer } from "node:buffer";
import { isIPv4 } from "node:net";
import { createInterface } from "node:readline";
import { Worker } from "node:worker_threads";
import { once } from "node:events";
import { fileTransfer, pressure, stream } from "./lanes.mjs";

const rt = process.versions.bun
  ? await import("coakka-runtime-bun")
  : await import("coakka-runtime-node");
const target = "warehouse.bin";
const notice = Buffer.from("stock.changed:tea:7");
const locate = Buffer.from("locate");

async function worker(host, port, label) {
  const service = rt.RuntimeHost.start({
    systemName: "warehouse-demo",
    nodeId: "bin-" + label,
    routes: [rt.localRoute(target)],
    network: rt.networkNode(host, port, host),
  });
  const input = createInterface({ input: process.stdin });
  try {
    service.registerPayloadHandler(target, (payload) => {
      if (locate.equals(payload)) return Buffer.from(label);
      if (notice.equals(payload)) {
        console.log("RECEIVED", notice.toString());
        return Buffer.from("recorded");
      }
      return Buffer.from("unknown");
    });
    const bound = service.runtimeNetworkConfig();
    console.log(`READY ${bound.bindHost}:${bound.bindPort}`);
    for await (const line of input) {
      if (line.length === 0) break;
    }
  } finally {
    input.close();
    await service.close();
  }
  console.log("STOPPED");
}

function routes(host, ...ports) {
  return [
    {
      target,
      endpoints: ports.map((port) => ({ host, port, weight: 1 })),
      strategy:
        ports.length > 1
          ? rt.RouteStrategy.WEIGHTED_ROUND_ROBIN
          : rt.RouteStrategy.SINGLE_OWNER,
    },
  ];
}

async function call(mode, host, port, other) {
  const initial =
    mode === "replicas" ? routes(host, port, other) : routes(host, port);
  const client = rt.RuntimeHost.start({
    systemName: "warehouse-demo",
    nodeId: "store-client",
    routes: initial,
    network: rt.outboundOnlyNetwork(),
  });
  async function bin(expected) {
    const value = (
      await client.askPayload("store", target, locate, 3000)
    ).toString();
    if (!["A", "B"].includes(value) || (expected && value !== expected))
      throw new Error("Unexpected bin " + value);
    console.log("BIN", value);
    return value;
  }
  try {
    if (mode === "publish") {
      // This application notification uses request/reply to confirm receipt.
      const receipt = await client.askPayload("store", target, notice, 3000);
      if (receipt.toString() !== "recorded") throw new Error("Missing receipt");
    } else if (mode === "client") {
      await bin();
    } else if (mode === "replicas") {
      const replies = [];
      for (let i = 0; i < 4; i++) replies.push(await bin());
      if (replies.sort().join("") !== "AABB")
        throw new Error("Expected two replies per replica");
    } else {
      await bin("A");
      client.applySnapshot(2, routes(host, other), "store", 2);
      await bin("B");
      try {
        client.applySnapshot(1, initial, "store", 3);
        throw new Error("Stale route snapshot accepted");
      } catch (error) {
        if (
          !(error instanceof rt.CoreStatusError) ||
          error.status !== rt.CoakkaStatus.ERR_STALE_GENERATION
        )
          throw error;
        console.log("Old snapshot refused", error.status);
      }
      await bin("B");
    }
  } finally {
    await client.close();
  }
}

function port(value) {
  if (!/^[1-9][0-9]{0,4}$/.test(value) || Number(value) > 65535)
    throw new Error("Invalid port");
  return Number(value);
}

async function run([mode, ...args]) {
  if (
    mode === "worker" &&
    args.length === 3 &&
    isIPv4(args[0]) &&
    ["A", "B"].includes(args[2])
  ) {
    return worker(args[0], port(args[1]), args[2]);
  }
  if (
    ["client", "publish"].includes(mode) &&
    args.length === 2 &&
    isIPv4(args[0])
  ) {
    await call(mode, args[0], port(args[1]));
  } else if (["replicas", "reload"].includes(mode) && args.length === 2) {
    await call(mode, "127.0.0.1", port(args[0]), port(args[1]));
  } else if (mode === "stream" && !args.length) {
    if (process.versions.bun) {
      // Bun mailbox waits are synchronous. Keep their owner off the main thread.
      const task = new Worker(new URL("./stream-worker.mjs", import.meta.url));
      const [code] = await once(task, "exit");
      if (code !== 0) throw new Error("Stream worker failed");
    } else await stream(rt);
  } else if (mode === "file" && args.length === 2) {
    await fileTransfer(rt, ...args);
  } else if (mode === "pressure" && args.length === 1) {
    await pressure(rt, args[0]);
  } else {
    throw new Error(
      "Use worker HOST PORT A|B, client|publish HOST PORT, replicas|reload PORT_A PORT_B, file ROOT SHA256, pressure ROOT or stream",
    );
  }
  console.log("PASS", mode);
}

await run(process.argv.slice(2));

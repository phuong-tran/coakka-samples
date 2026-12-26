import { Buffer } from "node:buffer";
import { setTimeout as delay } from "node:timers/promises";

const {
  CoakkaStatus,
  CoreStatusError,
  DeadletterError,
  RuntimeHost,
  NodeRuntimeClient,
  embeddedNetwork,
  localRoute,
  networkNode,
  outboundOnlyNetwork,
} = process.versions.bun
  ? await import("coakka-runtime-bun")
  : await import("coakka-runtime-node");

const target = "inventory.stock";
const address = "127.0.0.1";
const sku = Buffer.from("sku:tea");
const stock = Buffer.from("available:7");
const unknown = Buffer.from("unknown-sku");

function lookup(payload) {
  return sku.equals(payload) ? stock : unknown;
}

async function slowLookup(payload) {
  console.log("HANDLING");
  await delay(1200);
  return lookup(payload);
}

async function serve(port, slow) {
  const host = RuntimeHost.start({
    systemName: "stock-demo",
    nodeId: "stock-worker",
    routes: [localRoute(target)],
    network: networkNode(address, port, address),
  });
  try {
    host.registerPayloadHandler(target, slow ? slowLookup : lookup);
    const { bindHost, bindPort } = host.runtimeNetworkConfig();
    console.log(`READY ${bindHost}:${bindPort}`);
    for await (const chunk of process.stdin) {
      if (chunk.includes(10)) break;
    }
  } finally {
    await host.close();
  }
  console.log("STOPPED");
}

// These are public deadletter reasons. Unexpected failures must still fail the run.
const routeMiss = 2;
const sendFailed = 7;
const endpointUnavailable = 10;
const replyTimeout = 11;
const allowed = {
  miss: [routeMiss],
  unavailable: [sendFailed, endpointUnavailable, replyTimeout],
  deadline: [replyTimeout],
};

async function checkFailure(host, mode) {
  const destination = mode === "miss" ? "inventory.missing" : target;
  try {
    if (mode === "deadline") {
      // Let Core expire the request before the caller stops waiting, so the
      // application can inspect the typed remote timeout deadletter.
      const request = NodeRuntimeClient.makeRawRequest(
        NodeRuntimeClient.nextMessageId("store"),
        "store",
        target,
        "store.reply",
        sku,
        350,
      );
      await host.askRaw(request, 3000);
    } else {
      await host.askPayload("store", destination, sku, 3000);
    }
  } catch (error) {
    if (
      error instanceof DeadletterError &&
      allowed[mode].includes(error.deadletter.reason)
    ) {
      console.log("Deadletter reason", error.deadletter.reason);
      return;
    }
    if (
      mode !== "miss" &&
      error instanceof CoreStatusError &&
      error.status === CoakkaStatus.ERR_WOULD_BLOCK
    ) {
      console.log("Core status", error.status);
      return;
    }
    throw error;
  }
  throw new Error("unexpected stock reply");
}

async function call(mode, port) {
  const route = port
    ? { target, endpoints: [{ host: address, port }] }
    : localRoute(target);
  const host = RuntimeHost.start({
    systemName: "stock-demo",
    nodeId: "stock-client",
    routes: [route],
    network: port ? outboundOnlyNetwork() : embeddedNetwork(),
  });
  const success = mode === "local" || mode === "client";
  try {
    if (!port) host.registerPayloadHandler(target, lookup);
    if (success) {
      for (const [item, expected] of [
        [sku, stock],
        [Buffer.from("sku:ink"), unknown],
      ]) {
        const reply = await host.askPayload("store", target, item, 3000);
        if (!expected.equals(reply)) throw new Error("unexpected stock reply");
        console.log(item.toString(), reply.toString());
      }
    } else {
      await checkFailure(host, mode);
    }
  } finally {
    await host.close();
  }
  console.log("PASS", success ? "stock" : mode);
}

const [mode, value] = process.argv.slice(2);
const local = ["local", "miss"].includes(mode);
const remote = [
  "worker",
  "slow-worker",
  "client",
  "deadline",
  "unavailable",
].includes(mode);
if (
  process.argv.length !== (local ? 3 : 4) ||
  (!local &&
    (!remote || !/^[1-9][0-9]{0,4}$/.test(value) || Number(value) > 65535))
) {
  throw new Error(
    "Choose local, miss, or worker|slow-worker|client|deadline|unavailable PORT",
  );
}
if (mode === "worker" || mode === "slow-worker") {
  await serve(Number(value), mode === "slow-worker");
} else {
  await call(mode, local ? undefined : Number(value));
}

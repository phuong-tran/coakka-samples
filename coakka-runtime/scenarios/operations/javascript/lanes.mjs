import { Buffer } from "node:buffer";
import { randomBytes } from "node:crypto";
import { existsSync, statSync } from "node:fs";
import { join } from "node:path";

const token = () => randomBytes(32).toString("hex");

async function terminal(read) {
  const deadline = performance.now() + 5000;
  let sequence = 0n;
  while (performance.now() < deadline) {
    const state = await read(
      sequence,
      Math.max(1, Math.ceil(deadline - performance.now())),
    );
    if (state.terminal) return state;
    sequence = state.updateSequence;
  }
  throw new Error("Missing terminal state");
}

async function transfer(
  rt,
  sender,
  receiver,
  root,
  name,
  expectedSha256,
  reject,
) {
  const sourcePath = join(root, "input.bin");
  const destinationPath = join(root, name);
  const spec = {
    transferId: name,
    authorizationToken: token(),
    expectedSize: statSync(sourcePath).size,
    expectedSha256,
  };
  const { SEND, RECEIVE } = rt.FileTransferDirection;
  receiver.prepareReceive({ ...spec, destinationPath });
  sender.submitSend({
    ...spec,
    sourcePath,
    remoteHost: "127.0.0.1",
    remotePort: receiver.boundPort,
    timeoutMs: 3000,
  });
  const sent = await terminal((...args) =>
    sender.waitTransfer(name, SEND, ...args),
  );
  // A refusal before connection leaves the destination reserved.
  const early = sent.result === rt.FileTransferResult.SOURCE_CHANGED;
  if (early) receiver.cancel(name, RECEIVE);
  const received = await terminal((...args) =>
    receiver.waitTransfer(name, RECEIVE, ...args),
  );
  console.log("File terminals", sent.result, received.result);
  if (reject) {
    const canceled = early && received.state === rt.FileTransferState.CANCELED;
    if (
      sent.completed ||
      existsSync(destinationPath) ||
      (!canceled &&
        received.result !== rt.FileTransferResult.INTEGRITY_MISMATCH)
    ) {
      throw new Error("Expected integrity failure without publication");
    }
  } else if (
    !sent.completed ||
    !received.completed ||
    received.committedOffset !== BigInt(spec.expectedSize)
  ) {
    throw new Error("File transfer incomplete");
  }
  sender.forget(name, SEND);
  receiver.forget(name, RECEIVE);
}

export async function fileTransfer(rt, root, hex) {
  if (!/^[0-9a-f]{64}$/.test(hex)) throw new Error("Invalid SHA-256 hex");
  const digest = Buffer.from(hex, "hex");
  const sender = rt.FileLane.open();
  try {
    const receiver = rt.FileLane.open();
    try {
      await transfer(rt, sender, receiver, root, "output.bin", digest, false);
      const wrong = Buffer.from(digest);
      wrong[0] ^= 1;
      await transfer(rt, sender, receiver, root, "rejected.bin", wrong, true);
    } finally {
      await receiver.close();
    }
  } finally {
    await sender.close();
  }
}

export async function pressure(rt, root) {
  const lane = rt.FileLane.open({ queueCapacity: 1 });
  const side = rt.FileTransferDirection.RECEIVE;
  function reserve(id) {
    lane.prepareReceive({
      transferId: id,
      authorizationToken: token(),
      destinationPath: join(root, id),
      expectedSize: 1,
      expectedSha256: new Uint8Array(32),
    });
  }
  async function retire(id) {
    lane.cancel(id, side);
    const state = await terminal((...args) =>
      lane.waitTransfer(id, side, ...args),
    );
    if (state.state !== rt.FileTransferState.CANCELED)
      throw new Error("Transfer still active");
    lane.forget(id, side);
  }
  try {
    reserve("first");
    try {
      reserve("overflow");
      throw new Error("Unexpected spare capacity");
    } catch (error) {
      if (
        !(error instanceof rt.FileLaneError) ||
        error.status !== rt.CoakkaStatus.ERR_WOULD_BLOCK
      )
        throw error;
      console.log("Capacity refusal", error.status);
    }
    await retire("first");
    reserve("next");
    await retire("next");
    const stats = lane.stats();
    if (stats.retainedRecords || stats.preparedReceives)
      throw new Error("Outstanding transfers");
    console.log("Canceled", stats.canceledTransfers);
  } finally {
    await lane.close();
  }
}

async function frames(rt, publisher, subscriber) {
  const { PUBLISH, SUBSCRIBE } = rt.StreamDirection;
  const bun = Boolean(process.versions.bun);
  const expected = ["frame-1", "frame-2", "frame-3"];
  const received = [];
  let index = 0;
  function source(destination) {
    if (index === expected.length) return rt.StreamSourceSignal.END;
    const data = Buffer.from(expected[index++]);
    destination.set(data);
    return { size: data.length };
  }
  function consumer(data) {
    if (received.length >= expected.length) throw new Error("Too many frames");
    received.push(Buffer.from(data).toString());
  }
  const base = {
    sessionId: "orders",
    authorizationToken: token(),
    formatId: 1,
    maxFrameBytes: 1024,
  };
  const connection = {
    ...base,
    remoteHost: "127.0.0.1",
    remotePort: publisher.boundPort,
    initialWindowBytes: 4096,
    timeoutMs: 3000,
  };
  if (bun) {
    publisher.preparePublish({ ...base, mailboxFrames: 4 });
    subscriber.subscribe({ ...connection, mailboxFrames: 4 });
    for (const frame of expected) {
      if (!publisher.push("orders", Buffer.from(frame)))
        throw new Error("Mailbox full");
    }
    if (!publisher.end("orders")) throw new Error("No room for end marker");
  } else {
    publisher.preparePublish({ ...base, source });
    subscriber.subscribe({ ...connection, consumer });
  }
  const sent = await terminal((...args) =>
    publisher.waitSession("orders", PUBLISH, ...args),
  );
  const read = await terminal((...args) =>
    subscriber.waitSession("orders", SUBSCRIBE, ...args),
  );
  if (bun) {
    for (
      let frame = subscriber.poll("orders");
      frame;
      frame = subscriber.poll("orders")
    )
      consumer(frame.bytes);
  }
  for (const state of [sent, read]) {
    if (
      state.state !== rt.StreamState.ENDED ||
      state.result !== rt.StreamResult.OK
    )
      throw new Error("Unexpected stream terminal " + state.result);
  }
  if (
    received.length !== expected.length ||
    received.some((frame, i) => frame !== expected[i])
  )
    throw new Error("Missing or reordered frame");
  publisher.forget("orders", PUBLISH);
  subscriber.forget("orders", SUBSCRIBE);
  const idle = { ...base, sessionId: "idle", authorizationToken: token() };
  publisher.preparePublish(
    bun ? { ...idle, mailboxFrames: 4 } : { ...idle, source },
  );
  publisher.cancel("idle", PUBLISH);
  const canceled = await terminal((...args) =>
    publisher.waitSession("idle", PUBLISH, ...args),
  );
  if (canceled.state !== rt.StreamState.CANCELED)
    throw new Error("Expected canceled publish session");
  publisher.forget("idle", PUBLISH);
  console.log("Frames", received.length, "idle canceled");
}

export async function stream(rt) {
  const publisher = rt.StreamLane.open();
  try {
    const subscriber = rt.StreamLane.open();
    try {
      await frames(rt, publisher, subscriber);
    } finally {
      await subscriber.close();
    }
  } finally {
    await publisher.close();
  }
}

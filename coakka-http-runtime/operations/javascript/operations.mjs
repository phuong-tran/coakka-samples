import { resolve } from "node:path";
import { createInterface } from "node:readline";

const {
  Builder,
  ListenerProtocol,
  Limits,
  MonitorCategory,
  MonitorCollection,
  OutboundReason,
  Response,
  RouteControlCode,
  TransportSecurity,
  sse,
  websocket,
} = process.versions.bun
  ? await import("coakka-http-runtime-bun")
  : await import("coakka-http-runtime-node");

function startDesk(root, port) {
  let file;
  return new Builder()
    .listen("127.0.0.1", 0)
    .limits(new Limits({ maxConnections: 2, maxHandlerBindings: 16 }))
    .inspection({
      runtimeInstanceId: 1n,
      runtimeGeneration: 1n,
      bearerFile: resolve(root, "inspect.token"),
      allowPlaintextLoopback: true,
    })
    .monitor({
      collection: MonitorCollection.AGGREGATES_AND_EVENTS,
      eventCapacity: 32,
      maxEventsPerRead: 8,
      categories: MonitorCategory.LIFECYCLE | MonitorCategory.EXCHANGE,
    })
    .staticMount({
      urlPrefix: "/app",
      rootPath: resolve(root, "public"),
      indexFile: "index.html",
    })
    .outboundTarget({
      name: "origin",
      generation: 1n,
      endpoints: [
        {
          nodeId: "loopback",
          connectHost: "127.0.0.1",
          connectPort: port,
          httpAuthority: `127.0.0.1:${port}`,
        },
      ],
    })
    .get("/version", () => Response.text("v1"))
    .get("/api/status", () => Response.text("online"))
    .put(
      "/upload",
      (request) => {
        // The application owns this copy after the handler returns.
        file = Uint8Array.from(request.bytes());
        return Response.empty({ status: 204 });
      },
      {
        bodyPolicy: {
          enabled: true,
          acceptAbsent: true,
          acceptOther: true,
          maxBodyBytes: 4096,
        },
      },
    )
    .get("/download", () =>
      file === undefined
        ? Response.empty({ status: 404 })
        : Response.bytes(file),
    )
    .get("/events", () => sse([{ data: "ready" }]), { response: "sse" })
    .get(
      "/socket",
      () =>
        websocket({
          message(session, message) {
            session.send(message.data);
          },
        }),
      { response: "websocket" },
    )
    .start();
}

async function fetchOrigin(service) {
  const call = service.outboundSubmit({
    logicalTarget: "origin",
    method: "GET",
    target: "/source",
    timeoutMillis: 3000,
  });
  const result = await service.takeOutbound(5000);
  if (
    !result ||
    result.call.slot !== call.slot ||
    result.call.generation !== call.generation
  ) {
    throw new Error("Missing or unmatched outbound result");
  }
  if (
    [
      OutboundReason.PROVIDER_FAILURE,
      OutboundReason.DEADLINE_EXCEEDED,
    ].includes(result.reason)
  ) {
    console.log("Outbound reason", result.reason);
    return "FETCH failed";
  }
  if (
    result.reason !== OutboundReason.RESPONSE ||
    result.responseStatus !== 200 ||
    new TextDecoder().decode(result.body) !== "origin"
  )
    throw new Error("Unexpected response from origin");
  return "FETCH origin";
}

async function operate(service, lines) {
  const before = service.routes;
  const version = before.routes.find((entry) => entry.routeId === 1n);
  if (!version) throw new Error("Missing version binding");
  service.prepareHandler(100n, () => Response.text("v2"));
  let activationId = 0n;
  for await (const line of lines) {
    if (line === "stop") return;
    if (line === "fetch") {
      console.log(await fetchOrigin(service));
    } else if (line === "stats") {
      const snapshot = service.monitorSnapshot();
      if (!service.health().ready || !snapshot.collecting)
        throw new Error("Service or monitor unavailable");
      console.log("Snapshot", snapshot.snapshotSequence);
      console.log("STATS ready");
    } else if (line === "switch") {
      // Reuse the original revision so a second command demonstrates stale refusal.
      const result = service.rebindHandler({
        activationId: ++activationId,
        expectedRouteGeneration: before.routeGeneration,
        routeId: version.routeId,
        expectedBindingRevision: version.bindingRevision,
        newHandlerBindingId: 100n,
      });
      if (result.changed && result.code === RouteControlCode.APPLIED)
        console.log("SWITCHED");
      else if (
        !result.changed &&
        result.code === RouteControlCode.REVISION_MISMATCH
      )
        console.log("STALE");
      else throw new Error(`Rebind failed: ${result.code}`);
    } else throw new Error("Unknown command");
  }
}

function credentials(root, directory, credentialGeneration) {
  return {
    security: TransportSecurity.MUTUAL_TLS,
    credentialGeneration,
    credentialId: "desk",
    certificateChainFile: resolve(root, directory, "server.pem"),
    privateKeyFile: resolve(root, directory, "server.key"),
    trustRootsFile: resolve(root, directory, "ca.pem"),
  };
}

async function secure(service, root, lines) {
  for await (const line of lines) {
    if (line === "stop") return;
    if (line !== "rotate") throw new Error("Expected rotate or stop");
    const result = service.tlsReload({
      ...credentials(root, "b", 2n),
      expectedGeneration: 1n,
    });
    if (!result.changed) throw new Error(`Rotation failed: ${result.reason}`);
    console.log("ROTATED");
  }
}

const [mode, root, upstream] = process.argv.slice(2);
const tls = mode === "secure";
if (
  !root ||
  (tls
    ? process.argv.length !== 4
    : mode !== "serve" ||
      process.argv.length !== 5 ||
      !/^[1-9][0-9]{0,4}$/.test(upstream) ||
      Number(upstream) > 65535)
) {
  throw new Error("Use serve ROOT UPSTREAM_PORT or secure ROOT");
}
const service = tls
  ? new Builder()
      .listener({
        host: "127.0.0.1",
        port: 0,
        protocol: ListenerProtocol.HTTP_1_1,
        ...credentials(root, "a", 1n),
      })
      .get("/api/status", () => Response.text("online"))
      .start()
  : startDesk(root, Number(upstream));
const lines = createInterface({ input: process.stdin });
try {
  console.log(`READY ${tls ? "https" : "http"}://127.0.0.1:${service.port}`);
  if (tls) await secure(service, root, lines);
  else await operate(service, lines);
} finally {
  lines.close();
  await service.close();
}
console.log("STOPPED");

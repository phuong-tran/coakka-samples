"""A local file desk with bounded uploads and live operational controls."""

import argparse
import sys
from pathlib import Path
from threading import Lock

import coakka_http as http


class FileSlot:
    def __init__(self) -> None:
        self.data = None
        self.lock = Lock()

    def store(self, request):
        # Copy before returning the request. Only the last completed write survives.
        data = bytes(request.body)
        with self.lock:
            self.data = data
        return http.Response(status=204)

    def read(self, _request):
        with self.lock:
            data = self.data
        return http.Response(status=404) if data is None else http.Response(body=data)


def events(_request):
    def produce(writer):
        writer.write(http.SseEvent(b"ready"))

    return http.ServerSentEventsResponse(produce)


def echo(_request):
    def receive(session, event):
        if event.kind is http.WebSocketEventKind.TEXT:
            session.send_text(event.data.decode("utf-8"))

    return http.WebSocketResponse(receive)


def fetch(service):
    call = service.outbound_submit(
        http.OutboundRequest("origin", "GET", "/source", timeout_ms=3000)
    )
    result = service.take_outbound(5000)
    if result is None or result.call != call:
        raise RuntimeError("missing or unmatched outbound result")
    if result.reason in (
        http.OutboundReason.PROVIDER_FAILURE,
        http.OutboundReason.DEADLINE_EXCEEDED,
    ):
        print(result.reason.name)
        return "FETCH failed"
    if (
        result.reason != http.OutboundReason.RESPONSE
        or result.response_status != 200
        or result.response_body != b"origin"
    ):
        raise RuntimeError(f"unexpected origin result {result.reason.name}")
    return "FETCH origin"


def serve(root, port):
    slot = FileSlot()
    endpoint = http.OutboundEndpoint("loopback", "127.0.0.1", port, f"127.0.0.1:{port}")
    policy = http.BodyPolicy(
        enabled=True, accept_absent=True, accept_other=True, max_body_bytes=4096
    )
    monitor = http.MonitorOptions(
        collection=http.MonitorCollection.AGGREGATES_AND_EVENTS,
        event_capacity=32,
        max_events_per_read=8,
        categories=http.MonitorCategory.LIFECYCLE | http.MonitorCategory.EXCHANGE,
    )
    inspect = http.InspectionOptions(str(root / "inspect.token"), 1, 1, True)
    builder = (
        http.Builder()
        .listen("127.0.0.1", 0)
        .limits(http.Limits(max_connections=2))
        .monitor(monitor)
        .handler_bindings(16)
        .outbound_target(http.OutboundTarget("origin", 1, (endpoint,)))
        .static_mount(
            http.StaticMount("/app", str(root / "public"), index_file="index.html")
        )
        .get("/version", lambda _: http.Response.text("v1"))
        .get("/api/status", lambda _: http.Response.text("online"))
        .route("PUT", "/upload", slot.store, body_policy=policy)
        .get("/download", slot.read)
        .get("/events", events)
        .websocket("/socket", echo)
    )
    with builder.start(inspection=inspect) as service:
        service.prepare_handler(100, lambda _: http.Response.text("v2"))
        routes = service.routes
        version = next(route for route in routes.routes if route.route_id == 1)
        activation = 0
        print(f"READY http://127.0.0.1:{service.port}", flush=True)
        for line in sys.stdin:
            command = line.strip()
            if command == "stop":
                break
            if command == "fetch":
                result = fetch(service)
            elif command == "stats":
                health = service.health()
                snapshot = service.monitor_snapshot()
                if not health.ready or not snapshot.collecting:
                    raise RuntimeError("service or monitoring unavailable")
                print("admitted", snapshot.admitted_requests)
                result = "STATS ready"
            elif command == "switch":
                # Keep the old revision for the second attempt. Core must refuse it.
                activation += 1
                change = http.RouteRebind(
                    activation,
                    routes.identity.route_generation,
                    version.route_id,
                    version.binding_revision,
                    100,
                )
                outcome = service.rebind_handler(change)
                if outcome.changed and outcome.code == http.RouteRebindCode.APPLIED:
                    result = "SWITCHED"
                elif (
                    not outcome.changed
                    and outcome.code == http.RouteRebindCode.REVISION_MISMATCH
                ):
                    result = "STALE"
                else:
                    raise RuntimeError(outcome.code)
            else:
                raise ValueError(command)
            print(result, flush=True)


def secure(root):
    def credentials(folder):
        return {
            "security": http.TransportSecurity.MUTUAL_TLS,
            "credential_id": "desk",
            "certificate_chain_file": str(folder / "server.pem"),
            "private_key_file": str(folder / "server.key"),
            "trust_roots_file": str(folder / "ca.pem"),
        }

    listener = http.Listener(credential_generation=1, **credentials(root / "a"))
    builder = (
        http.Builder()
        .listener(listener)
        .get("/api/status", lambda _: http.Response.text("online"))
    )
    with builder.start() as service:
        print(f"READY https://127.0.0.1:{service.port}", flush=True)
        for line in sys.stdin:
            if line.strip() == "stop":
                break
            if line.strip() != "rotate":
                raise ValueError(line)
            change = http.TlsReloadRequest(1, 2, **credentials(root / "b"))
            outcome = service.tls_reload(change)
            if not outcome.changed:
                raise RuntimeError(outcome.reason)
            print("ROTATED", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("serve", "secure"))
    parser.add_argument("root", type=Path)
    parser.add_argument("port", type=int, nargs="?")
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if args.mode == "secure" and args.port is None:
        secure(root)
    elif args.mode == "serve" and args.port and 1 <= args.port <= 65535:
        serve(root, args.port)
    else:
        parser.error("use serve ROOT UPSTREAM_PORT or secure ROOT")
    print("STOPPED")

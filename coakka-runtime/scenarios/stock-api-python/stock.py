"""Serve four local stock requests and observe a bounded log queue."""

import json
from collections.abc import Callable
from contextlib import ExitStack
from http.client import HTTPConnection
from uuid import uuid4

from coakka_http import (
    Builder,
    Header,
    Limits,
    Request,
    Response,
    Service,
    ServiceCloseError,
)
from coakka_logger import (
    CoakkaLoggerLevel,
    CoakkaLoggerStatus,
    Logger,
    LoggerSpec,
    LoggerStatusError,
)
from coakka_v2_connector import (
    ConnectorStartSpec,
    DeadletterError,
    RuntimeHost,
    local_route,
)

HOST = "127.0.0.1"
TARGET = "inventory.lookup"
CAPACITY = 2


def lookup(sku: bytes) -> bytes:
    return b"7" if sku == b"tea" else b"unknown"


def stock_handler(
    runtime: RuntimeHost, event_log: Logger
) -> Callable[[Request], Response]:
    def stock(request: Request) -> Response:
        request_id = str(uuid4())
        try:
            reply = runtime.ask_payload(
                source="stock-api", target=TARGET, payload=request.body, timeout_ms=1000
            )
            body = reply.decode("utf-8")
            status = 404 if body == "unknown" else 200
        except (DeadletterError, TimeoutError):
            status, body = 503, "unavailable"

        # The lookup already finished. A full queue loses only its log record.
        record = {"requestId": request_id, "status": status}
        try:
            event_log.info("stock.lookup", json.dumps(record, separators=(",", ":")))
        except LoggerStatusError as error:
            if error.status != CoakkaLoggerStatus.QUEUE_FULL:
                raise

        return Response.text(
            body,
            status=status,
            headers=[Header("x-correlation-id", request_id)],
        )

    return stock


def check_stock(port: int, sku: str, expected_status: int, expected_body: str) -> None:
    client = HTTPConnection(HOST, port, timeout=4)
    try:
        client.request("POST", "/stock", sku, {"Content-Type": "text/plain"})
        response = client.getresponse()
        body = response.read().decode("utf-8")
        request_id = response.getheader("x-correlation-id")
        print("HTTP", sku, response.status, body, request_id)
        if not request_id or (response.status, body) != (
            expected_status,
            expected_body,
        ):
            raise RuntimeError(f"Unexpected stock response for {sku}")
    finally:
        client.close()


def read_one(event_log: Logger) -> None:
    record = event_log.poll()
    if record is not None:
        print("LOG", record.message)


def report(event_log: Logger) -> None:
    for _ in range(CAPACITY):
        read_one(event_log)
    stats = event_log.stats()
    print(
        f"Logger emitted={stats.emitted_count} delivered={stats.delivered_count} "
        f"dropped={stats.dropped_count}"
    )


def shutdown(service: Service, dependencies: ExitStack) -> None:
    # On timeout or retained ownership a handler may still use both resources.
    # Only completed cleanup permits us to release them, even if drain failed.
    try:
        service.close()
    except ServiceCloseError as error:
        if not error.runtime_retained:
            dependencies.close()
        raise
    dependencies.close()


def main() -> None:
    log_spec = LoggerSpec(
        system_name="stock-api",
        queue_capacity=CAPACITY,
        min_level=CoakkaLoggerLevel.INFO,
    )
    spec = ConnectorStartSpec(
        system_name="shop", node_id="local-shop", routes=[local_route(TARGET)]
    )
    with ExitStack() as startup:
        logger = startup.enter_context(Logger.start(spec=log_spec))
        runtime = startup.enter_context(RuntimeHost.start(start_spec=spec))
        runtime.register_payload_handler(TARGET, lookup)
        builder = Builder().listen(HOST, 0).limits(Limits(max_request_body_bytes=64))
        builder.post("/stock", stock_handler(runtime, logger))
        service = builder.start()
        # Keep both dependencies alive until HTTP drains. Read the records
        # first, then close Runtime and finally Logger, even on a client error.
        startup.callback(report, logger)
        dependencies = startup.pop_all()

    try:
        check_stock(service.port, "tea", 200, "7")
        check_stock(service.port, "ink", 404, "unknown")
        check_stock(service.port, "tea", 200, "7")
        read_one(logger)  # Free one slot before the final request.
        check_stock(service.port, "tea", 200, "7")
    finally:
        shutdown(service, dependencies)


if __name__ == "__main__":
    main()

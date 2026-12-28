"""Register the Customer API using ordinary Python handlers."""

import argparse
import json
import os
import re
import signal
from pathlib import Path
from threading import Event
from uuid import uuid4

from coakka_http import BodyPolicy, Builder, Header, Headers, Response, StaticMount
from repository import Customer, MemoryRepository, SqliteRepository

JSON_HEADER = Header("content-type", "application/json")
BODY_POLICY = BodyPolicy(
    enabled=True, accept_absent=True, accept_other=True, max_body_bytes=4096
)
CUSTOMER_PATH = "/customers/{id}"
ID_PATTERN = re.compile(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}")


def json_response(status, value, extra_headers=()):
    return Response(
        status=status,
        body=json.dumps(value, ensure_ascii=False).encode("utf-8"),
        headers=Headers((JSON_HEADER, *extra_headers)),
    )


def reject_nonfinite(value):
    # The standard decoder also accepts NaN and Infinity unless told otherwise.
    raise ValueError(f"Invalid JSON number: {value}")


def read_name(request):
    try:
        body = json.loads(request.text(), parse_constant=reject_nonfinite)
        if isinstance(body, dict) and isinstance(body.get("name"), str):
            name = body["name"].strip()
            if (
                "\x00" not in name
                and "\ufffd" not in name
                and 0 < len(name.encode("utf-8")) <= 80
            ):
                return name
    except (UnicodeError, ValueError, RecursionError):
        return None
    return None


def register_customer_routes(builder, repository):
    def with_customer_id(handler):
        def handle(request):
            customer_id = next(
                (
                    item.encoded_value
                    for item in request.path_parameters
                    if item.name == "id"
                ),
                "",
            )
            if not ID_PATTERN.fullmatch(customer_id):
                return json_response(400, {"error": "invalid_id"})
            return handler(customer_id, request)

        return handle

    def missing():
        return json_response(404, {"error": "customer_not_found"})

    def invalid_name():
        return json_response(400, {"error": "invalid_name"})

    def list_customers(_):
        return json_response(200, [item._asdict() for item in repository.list()])

    def create_customer(request):
        name = read_name(request)
        if name is None:
            return invalid_name()
        customer = Customer(id=str(uuid4()), name=name)
        repository.insert(customer)
        location = Header("location", "/customers/" + customer.id)
        return json_response(201, customer._asdict(), (location,))

    def read_customer(customer_id, _):
        customer = repository.find(customer_id)
        return json_response(200, customer._asdict()) if customer else missing()

    def update_customer(customer_id, request):
        name = read_name(request)
        if name is None:
            return invalid_name()
        if not repository.update(customer_id, name):
            return missing()
        return json_response(200, Customer(customer_id, name)._asdict())

    def delete_customer(customer_id, _):
        return Response(status=204) if repository.remove(customer_id) else missing()

    builder.get("/customers", list_customers)
    builder.route("POST", "/customers", create_customer, body_policy=BODY_POLICY)
    builder.get(CUSTOMER_PATH, with_customer_id(read_customer))
    builder.route(
        "PUT", CUSTOMER_PATH, with_customer_id(update_customer), body_policy=BODY_POLICY
    )
    builder.delete(CUSTOMER_PATH, with_customer_id(delete_customer))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--db", help="Use this SQLite file instead of memory")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")

    signal.signal(signal.SIGTERM, signal.default_int_handler)
    repository = (
        SqliteRepository(args.db) if args.db is not None else MemoryRepository()
    )
    try:
        builder = Builder().listen("127.0.0.1", args.port)
        if web := os.getenv("CUSTOMER_WEB"):
            root = Path(web)
            builder.static_mount(
                StaticMount(
                    "/app",
                    str(root / "app"),
                    index_file="index.html",
                    spa_fallback_file="index.html",
                    cache_control="no-cache",
                )
            )
            builder.static_mount(
                StaticMount(
                    "/assets",
                    str(root / "assets"),
                    cache_control="public, max-age=31536000, immutable",
                )
            )
        register_customer_routes(builder, repository)
        service = builder.start()
    except BaseException:
        repository.close()
        raise
    try:
        print(f"READY http://127.0.0.1:{service.port}", flush=True)
        Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        # A failed service close must never release a repository still in use.
        service.close()
        repository.close()
    print("STOPPED", flush=True)


if __name__ == "__main__":
    main()

"""One inventory handler, called in this process or over loopback TCP."""

import argparse
import sys
import time

from coakka_v2_connector import (
    ConnectorStartSpec,
    DeadletterError,
    EndpointSpec,
    RouteSpec,
    RuntimeHost,
    RuntimeNetworkConfig,
    local_route,
)

TARGET = "inventory.stock"
LOOPBACK = "127.0.0.1"
# Public deadletter reasons. Let unknown values propagate to the caller.
ROUTE_MISS, SEND_FAILED, ENDPOINT_UNAVAILABLE, REPLY_TIMEOUT = 2, 7, 10, 11


def lookup(payload: bytes) -> bytes:
    return b"available:7" if payload == b"sku:tea" else b"unknown-sku"


def slow_lookup(payload: bytes) -> bytes:
    print("HANDLING", flush=True)
    time.sleep(1.2)
    return lookup(payload)


def serve(port: int, slow: bool) -> None:
    spec = ConnectorStartSpec(
        system_name="stock-demo",
        node_id="stock-worker",
        routes=[local_route(TARGET)],
        network=RuntimeNetworkConfig.network_node(LOOPBACK, port, LOOPBACK),
    )
    with RuntimeHost.start(start_spec=spec) as host:
        host.register_payload_handler(TARGET, slow_lookup if slow else lookup)
        bound = host.runtime_network_config()
        print(f"READY {bound['bindHost']}:{bound['bindPort']}", flush=True)
        sys.stdin.readline()
    print("STOPPED")


def check_failure(host: RuntimeHost, mode: str) -> None:
    target = "inventory.missing" if mode == "miss" else TARGET
    try:
        host.ask_payload(
            "store", target, b"sku:tea", 350 if mode == "deadline" else 3000
        )
    except DeadletterError as error:
        allowed = {
            "miss": (ROUTE_MISS,),
            "unavailable": (SEND_FAILED, ENDPOINT_UNAVAILABLE, REPLY_TIMEOUT),
            "deadline": (REPLY_TIMEOUT,),
        }
        if error.deadletter.reason not in allowed[mode]:
            raise
        print(f"Deadletter reason={error.deadletter.reason}")
    except TimeoutError as error:
        if mode == "miss":
            raise
        print(error)
    else:
        raise RuntimeError("unexpected stock reply")


def call(mode: str, port: int | None) -> None:
    spec = ConnectorStartSpec(
        system_name="stock-demo",
        node_id="stock-client",
        routes=[
            local_route(TARGET)
            if port is None
            else RouteSpec(TARGET, [EndpointSpec(LOOPBACK, port)])
        ],
        network=RuntimeNetworkConfig.embedded()
        if port is None
        else RuntimeNetworkConfig.outbound_only(),
    )
    with RuntimeHost.start(start_spec=spec) as host:
        if port is None:
            host.register_payload_handler(TARGET, lookup)
        if mode in ("local", "client"):
            for item, expected in (
                (b"sku:tea", b"available:7"),
                (b"sku:ink", b"unknown-sku"),
            ):
                reply = host.ask_payload("store", TARGET, item, 3000)
                if reply != expected:
                    raise RuntimeError(f"unexpected stock reply {reply!r}")
                print(item.decode(), reply.decode())
            outcome = "stock"
        else:
            check_failure(host, mode)
            outcome = mode
    print(f"PASS {outcome}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode",
        choices=(
            "local",
            "miss",
            "worker",
            "slow-worker",
            "client",
            "deadline",
            "unavailable",
        ),
    )
    parser.add_argument("port", nargs="?", type=int)
    args = parser.parse_args()
    if args.mode in ("local", "miss"):
        if args.port is not None:
            parser.error("local and miss take no port")
    elif args.port is None or not 1 <= args.port <= 65535:
        parser.error("specify a loopback port between 1 and 65535")
    if args.mode in ("worker", "slow-worker"):
        serve(args.port, args.mode == "slow-worker")
    else:
        call(args.mode, args.port)


if __name__ == "__main__":
    main()

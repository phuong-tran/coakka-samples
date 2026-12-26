"""Warehouse service, callers and data lane exercises."""

import argparse
import ipaddress
import sys
from pathlib import Path

import coakka_v2_connector as rt
import lanes

TARGET = "warehouse.bin"
EVENT = b"stock.changed:tea:7"


def worker(host, port, label):
    def handle(payload):
        if payload == b"locate":
            return label.encode()
        if payload == EVENT:
            print("RECEIVED", payload.decode(), flush=True)
            return b"recorded"
        return b"unknown"

    spec = rt.ConnectorStartSpec(
        system_name="warehouse-demo",
        node_id=f"bin-{label}",
        routes=[rt.local_route(TARGET)],
        network=rt.RuntimeNetworkConfig.network_node(host, port, host),
    )
    with rt.RuntimeHost.start(start_spec=spec) as service:
        service.register_payload_handler(TARGET, handle)
        network = service.runtime_network_config()
        print(f"READY {network['bindHost']}:{network['bindPort']}", flush=True)
        sys.stdin.readline()
    print("STOPPED")


def call(mode, host, port, other=None):
    def routes(*ports):
        strategy = (
            rt.RouteStrategy.WEIGHTED_ROUND_ROBIN
            if len(ports) > 1
            else rt.RouteStrategy.SINGLE_OWNER
        )
        return [
            rt.RouteSpec(TARGET, [rt.EndpointSpec(host, p) for p in ports], strategy)
        ]

    initial = routes(port, other) if mode == "replicas" else routes(port)
    spec = rt.ConnectorStartSpec(
        system_name="warehouse-demo",
        node_id="store-client",
        routes=initial,
        network=rt.RuntimeNetworkConfig.outbound_only(),
    )
    with rt.RuntimeHost.start(start_spec=spec) as client:

        def locate():
            result = client.ask_payload("store", TARGET, b"locate", 3000)
            if result not in (b"A", b"B"):
                raise RuntimeError(f"unknown bin {result!r}")
            print("BIN", result.decode())
            return result

        if mode == "client":
            locate()
        elif mode == "publish":
            # Acknowledgment is part of this app's request/reply protocol.
            if client.ask_payload("store", TARGET, EVENT, 3000) != b"recorded":
                raise RuntimeError("notification not recorded")
        elif mode == "replicas":
            if sorted(locate() for _ in range(4)) != [b"A", b"A", b"B", b"B"]:
                raise RuntimeError("unexpected replica selection")
        else:
            if locate() != b"A":
                raise RuntimeError("wrong initial bin")
            client.apply_snapshot(2, routes(other), seq=2)
            if locate() != b"B":
                raise RuntimeError("replacement did not take effect")
            try:
                client.apply_snapshot(1, initial, seq=3)
            except rt.CoreCallError as error:
                if error.status != rt.CoakkaStatus.ERR_STALE_GENERATION:
                    raise
                print("stale", error.status)
            else:
                raise RuntimeError("stale snapshot accepted")
            if locate() != b"B":
                raise RuntimeError("stale generation changed routing")


def port(value):
    value = int(value)
    if not 1 <= value <= 65535:
        raise argparse.ArgumentTypeError("port outside 1..65535")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for name in ("worker", "client", "publish"):
        cmd = commands.add_parser(name)
        cmd.add_argument("host", type=ipaddress.IPv4Address)
        cmd.add_argument("port", type=port)
        if name == "worker":
            cmd.add_argument("label", choices=("A", "B"))
    for name in ("replicas", "reload"):
        cmd = commands.add_parser(name)
        cmd.add_argument("a", type=port)
        cmd.add_argument("b", type=port)
    commands.add_parser("stream")
    commands.add_parser("pressure").add_argument("root", type=Path)
    cmd = commands.add_parser("file")
    cmd.add_argument("root", type=Path)
    cmd.add_argument("digest", type=bytes.fromhex)
    args = parser.parse_args()
    if args.mode == "worker":
        worker(str(args.host), args.port, args.label)
        return
    if args.mode == "file":
        lanes.files(args.root, args.digest)
    elif args.mode == "pressure":
        lanes.pressure(args.root)
    elif args.mode == "stream":
        lanes.stream()
    elif args.mode in ("replicas", "reload"):
        call(args.mode, "127.0.0.1", args.a, args.b)
    else:
        call(args.mode, str(args.host), args.port)
    print("PASS", args.mode)


if __name__ == "__main__":
    main()

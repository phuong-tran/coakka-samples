import argparse
import signal
from threading import Event
from time import sleep

from coakka_v2_connector import (
    ConnectorStartSpec,
    RuntimeHost,
    RuntimeNetworkConfig,
    local_route,
)

TARGET = "ai.classify"
HOST = "127.0.0.1"
PORT = 19_328
MAX_INPUT_BYTES = 256


def classify(payload: bytes) -> bytes:
    if not payload or len(payload) > MAX_INPUT_BYTES:
        return b"invalid_input"
    try:
        text = payload.decode("utf-8").strip()
    except UnicodeDecodeError:
        return b"invalid_input"
    if not text:
        return b"invalid_input"

    # A deterministic stub exercises the transport without a model download.
    # In a real worker, load the model once and call it here.
    return b"billing" if "invoice" in text.casefold() else b"general"


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve one named inference target over loopback.")
    parser.add_argument("--port", type=int, default=PORT, help="loopback port for the worker")
    parser.add_argument("--delay-ms", type=int, default=0, help="simulate slow model work")
    options = parser.parse_args()
    if not 1 <= options.port <= 65_535:
        parser.error("--port must be between 1 and 65535")
    if not 0 <= options.delay_ms <= 10_000:
        parser.error("--delay-ms must be between 0 and 10000")

    stopping = Event()

    def request_stop(_signum: int, _frame: object) -> None:
        stopping.set()

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)

    def handle(payload: bytes) -> bytes:
        if options.delay_ms:
            print("Classification started.", flush=True)
            sleep(options.delay_ms / 1000)
        result = classify(payload)
        if options.delay_ms:
            print("Classification finished.", flush=True)
        return result

    spec = ConnectorStartSpec(
        system_name="inference-demo",
        node_id="python-worker",
        routes=[local_route(TARGET)],
        network=RuntimeNetworkConfig.network_node(
            bind_host=HOST,
            bind_port=options.port,
            advertise_host=HOST,
            advertise_port=options.port,
        ),
    )
    with RuntimeHost.start(start_spec=spec) as runtime:
        runtime.register_payload_handler(TARGET, handle)
        print(f"Python worker ready on {HOST}:{options.port}", flush=True)
        stopping.wait()
    print("Python worker stopped.", flush=True)


if __name__ == "__main__":
    main()

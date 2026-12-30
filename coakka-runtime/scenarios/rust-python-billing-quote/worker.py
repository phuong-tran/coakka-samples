import signal
import threading
from collections.abc import Callable

from coakka_v2_connector import (
    ConnectorStartSpec,
    RuntimeHost,
    RuntimeNetworkConfig,
    local_route,
)

TARGET = "billing.quote"


def quote(payload: bytes) -> bytes:
    quantity = int(payload.decode("utf-8"))
    unit_price_dollars = 12
    return f"${quantity * unit_price_dollars}.00".encode("utf-8")


def serve(handler: Callable[[bytes], bytes]) -> None:
    stop_requested = threading.Event()

    def request_stop(_signum: int, _frame: object) -> None:
        stop_requested.set()

    start_spec = ConnectorStartSpec(
        system_name="polyglot-billing",
        node_id="python-billing-1",
        routes=[local_route(TARGET)],
        network=RuntimeNetworkConfig.network_node(
            bind_host="127.0.0.1",
            bind_port=19_326,
            advertise_host="127.0.0.1",
            advertise_port=19_326,
        ),
    )
    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)

    with RuntimeHost.start(start_spec=start_spec) as runtime:
        runtime.register_payload_handler(TARGET, handler)
        print("Python billing ready on 127.0.0.1:19326", flush=True)
        stop_requested.wait()


if __name__ == "__main__":
    serve(quote)

"""Run the Python example on its own or compare both public Stock API programs."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from uuid import UUID

HERE = Path(__file__).resolve().parent


def transcript(command: list[str]) -> list[tuple]:
    run = subprocess.run(
        command, capture_output=True, text=True, timeout=15, check=False
    )
    if run.returncode or run.stderr:
        raise RuntimeError(f"{command[0]} exited {run.returncode}\n{run.stderr}")

    # UUIDs differ between processes. Replace each one by its HTTP request number
    # so a missing, repeated or mismatched log cannot hide behind random IDs.
    requests = {}
    events = []
    for line in run.stdout.splitlines():
        if line.startswith("HTTP "):
            _, sku, status, body, request_id = line.split()
            if str(UUID(request_id)) != request_id or request_id in requests:
                raise ValueError(f"Invalid or repeated request ID: {request_id}")
            requests[request_id] = len(requests) + 1
            events.append(("HTTP", sku, int(status), body))
        elif line.startswith("LOG "):
            record = json.loads(line.removeprefix("LOG "))
            events.append(("LOG", requests[record["requestId"]], record["status"]))
        else:
            events.append((line,))
    return events


def check_stock(compare_node: bool) -> None:
    expected = [
        ("HTTP", "tea", 200, "7"),
        ("HTTP", "ink", 404, "unknown"),
        ("HTTP", "tea", 200, "7"),
        ("LOG", 1, 200),
        ("HTTP", "tea", 200, "7"),
        ("LOG", 2, 404),
        ("LOG", 4, 200),
        ("Logger emitted=3 delivered=3 dropped=1",),
    ]
    python = transcript([sys.executable, str(HERE / "stock.py")])
    if python != expected:
        raise AssertionError(f"Unexpected Python output: {python!r}")
    print("PASS Python stock, log pressure and recovery")
    if compare_node:
        node = transcript(["node", str(HERE.parent / "stock-api-node" / "stock.mjs")])
        if python != node:
            raise AssertionError(
                f"Stock API mismatch: Python={python!r}, Node.js={node!r}"
            )
        print("PASS Python and Node.js match on every reply, log ID and counter")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--compare-node", action="store_true", help="also run the Node.js example"
    )
    check_stock(parser.parse_args().compare_node)

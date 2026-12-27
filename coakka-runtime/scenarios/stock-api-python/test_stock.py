"""Check the Stock API in Python and optionally compare Node.js and C#."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from uuid import UUID

HERE = Path(__file__).resolve().parent

PRESSURE = [
    ("HTTP", "tea", 200, "7"),
    ("HTTP", "ink", 404, "unknown"),
    ("HTTP", "tea", 200, "7"),
    ("LOG", 1, 200),
    ("HTTP", "tea", 200, "7"),
    ("LOG", 2, 404),
    ("LOG", 4, 200),
    ("Logger emitted=3 delivered=3 dropped=1",),
]

FAILURES = [
    ("HTTP", "oversized", 413),
    ("HTTP", "tea", 503, "unavailable"),
    ("HTTP", "tea", 200, "7"),
    ("LOG", 1, 503),
    ("LOG", 2, 200),
    ("Logger emitted=2 delivered=2 dropped=0",),
]


def transcript(command: list[str]) -> list[tuple]:
    run = subprocess.run(
        command, capture_output=True, text=True, timeout=15, check=False
    )
    if run.returncode or run.stderr:
        raise RuntimeError(
            f"{command} exited {run.returncode}\n{run.stdout}{run.stderr}"
        )

    # Number only requests that reached the handler. The 413 has no UUID.
    # The numbers preserve each log's relationship to the original response.
    requests = {}
    events = []
    for line in run.stdout.splitlines():
        if line == "HTTP oversized 413":
            events.append(("HTTP", "oversized", 413))
        elif line.startswith("HTTP "):
            _, sku, status, body, request_id = line.split(" ")
            uuid = UUID(request_id)
            if str(uuid) != request_id or uuid.version != 4 or request_id in requests:
                raise ValueError(f"Invalid or repeated request ID: {request_id}")
            requests[request_id] = len(requests) + 1
            events.append(("HTTP", sku, int(status), body))
        elif line.startswith("LOG "):
            record = json.loads(line.removeprefix("LOG "))
            if (
                record.keys() != {"requestId", "status"}
                or type(record["status"]) is not int
            ):
                raise ValueError(f"Unexpected log record: {record!r}")
            events.append(("LOG", requests[record["requestId"]], record["status"]))
        else:
            events.append((line,))
    return events


def check_stock(compare_node: bool, compare_csharp: Path | None = None) -> None:
    programs = {"Python": [sys.executable, str(HERE / "stock.py")]}
    if compare_node:
        programs["Node.js"] = [
            "node",
            str(HERE.parent / "stock-api-node" / "stock.mjs"),
        ]
    if compare_csharp is not None:
        programs["C#"] = ["dotnet", str(compare_csharp.resolve(strict=True))]

    for scenario, args, expected in [
        ("stock, log pressure and recovery", [], PRESSURE),
        ("body limit, missing route and recovery", ["--failures"], FAILURES),
    ]:
        for language, command in programs.items():
            actual = transcript([*command, *args])
            if actual != expected:
                raise AssertionError(
                    f"{language} mismatch for {scenario}\n"
                    f"Expected {expected!r}\nReceived {actual!r}"
                )
        print(f"PASS {', '.join(programs)} {scenario}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--compare-node", action="store_true", help="also run the Node.js example"
    )
    parser.add_argument(
        "--compare-csharp",
        type=Path,
        metavar="PATH_TO_DLL",
        help="also run the built C# example with dotnet",
    )
    options = parser.parse_args()
    check_stock(options.compare_node, options.compare_csharp)

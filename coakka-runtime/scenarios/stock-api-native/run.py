"""Drive a native Stock API with a standard-library HTTP client."""

import argparse
import json
import os
import select
import subprocess
from http.client import HTTPConnection
from pathlib import Path
from typing import TextIO
from uuid import UUID


def next_line(stream: TextIO) -> str:
    if not select.select([stream], [], [], 5)[0]:
        raise TimeoutError("No output from the Stock API")
    line = stream.readline(256)
    if not line.endswith("\n"):
        raise RuntimeError(f"Expected a complete Stock API line, got {line!r}")
    return line.rstrip("\n")


def check_record(line: str, expected: dict[str, str | int]) -> None:
    if not line.startswith("LOG ") or json.loads(line[4:]) != expected:
        raise RuntimeError(f"Unexpected log record: {line}")
    print(line)


def check_stock(server: subprocess.Popen[str], failures: bool) -> None:
    if server.stdout is None:
        raise RuntimeError("No output pipe")
    ready = next_line(server.stdout)
    if not ready.startswith("READY "):
        raise RuntimeError(f"Expected a listening port, got {ready!r}")
    port = int(ready.removeprefix("READY "))
    records = []

    def post(sku: str, status: int, expected: str, path: str = "/stock") -> None:
        client = HTTPConnection("127.0.0.1", port, timeout=4)
        try:
            client.request("POST", path, sku, {"Content-Type": "text/plain"})
            response = client.getresponse()
            body = response.read(256).decode("utf-8")
            request_id = response.getheader("x-correlation-id")
        finally:
            client.close()

        if (response.version, response.status, body) != (11, status, expected):
            raise RuntimeError(f"Unexpected HTTP response: {response.status} {body!r}")
        if status == 413:
            if request_id is not None:
                raise RuntimeError("An oversized request received an application ID")
            print("HTTP oversized 413")
            return
        parsed = UUID(request_id) if request_id else None
        if not parsed or parsed.version != 4 or str(parsed) != request_id:
            raise RuntimeError(f"Invalid correlation ID: {request_id}")
        if any(record["requestId"] == request_id for record in records):
            raise RuntimeError(f"Duplicate correlation ID: {request_id}")
        records.append({"requestId": request_id, "status": response.status})
        print("HTTP", sku, response.status, body, request_id)

    if failures:
        post("x" * 65, 413, "request body too large\n")
        post("tea", 503, "unavailable", "/stock/missing")
        counters = "Logger emitted=2 delivered=2 dropped=0"
    else:
        post("tea", 200, "7")
        post("ink", 404, "unknown")
        post("tea", 200, "7")
        # The server frees one slot before the client sends the final request.
        check_record(next_line(server.stdout), records[0])
        counters = "Logger emitted=3 delivered=3 dropped=1"
    post("tea", 200, "7")

    output, _ = server.communicate(timeout=7)
    lines = output.splitlines()
    if server.returncode or len(lines) != 3 or lines[-1] != counters:
        raise RuntimeError(f"Stock API exited {server.returncode}: {output!r}")
    check_record(lines[0], records[0 if failures else 1])
    check_record(lines[1], records[-1])
    print(lines[-1])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("language", choices=["c", "cpp"])
    parser.add_argument("--failures", action="store_true")
    args = parser.parse_args()
    default = Path(__file__).resolve().parent / "build"
    build = Path(os.environ.get("COAKKA_STOCK_NATIVE_BUILD") or default)
    executable = build.resolve() / f"stock-{args.language}"
    if not executable.is_file():
        parser.error(f"Missing {executable}. Run bash build.sh first.")
    command = [str(executable)]
    if args.failures:
        command.append("--failures")
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as server:
        try:
            check_stock(server, args.failures)
        finally:
            # A client failure leaves the server waiting for its next event.
            # Allow its finite wait and normal cleanup before forcing an exit.
            try:
                server.wait(timeout=7)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
                raise


if __name__ == "__main__":
    main()

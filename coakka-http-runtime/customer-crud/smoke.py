"""Run the same HTTP contract against each published-package example on macOS/Linux."""

import json
import os
import re
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parent
LOCAL = build_opener(ProxyHandler({}))
if not __debug__:
    raise SystemExit("Run without -O so all contract assertions stay enabled.")
MISSING = "/customers/00000000-0000-0000-0000-000000000000"


@contextmanager
def server(command, directory, *, database=None):
    args = [*command, "--port", "0"]
    if database is not None:
        args += ["--db", str(database)]
    log = directory / "server.log"
    with log.open("wb") as output:
        process = subprocess.Popen(args, cwd=ROOT, stdout=output, stderr=output)
        try:
            deadline = monotonic() + 15
            while monotonic() < deadline and process.poll() is None:
                match = re.search(
                    r"^READY (http://127\.0\.0\.1:\d+)$", log.read_text(), re.MULTILINE
                )
                if match:
                    break
                sleep(0.05)
            else:
                raise RuntimeError("Server did not start:\n" + log.read_text())
            yield match.group(1)
        finally:
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                raise RuntimeError("Server shutdown timed out") from None
    if "STOPPED" not in log.read_text() or process.returncode not in (0, 143):
        raise RuntimeError("Server did not close cleanly:\n" + log.read_text())


def request(base, method, path, status, *, body=None, expected=None, raw=False):
    headers = {"content-type": "application/json"} if body is not None else {}
    message = Request(base + path, data=body, headers=headers, method=method)
    try:
        reply = LOCAL.open(message, timeout=5)
    except HTTPError as error:
        reply = error
    with reply:
        payload = reply.read()
        if reply.status != status:
            raise AssertionError(
                f"{method} {path}: expected {status}, got {reply.status} {payload!r}"
            )
        if status == 204:
            assert payload == b""
        elif not raw:
            assert reply.headers.get_content_type() == "application/json"
            payload = json.loads(payload)
            if expected is not None:
                assert payload == expected, payload
        return payload, reply.headers.get("location")


def create(base, name):
    created, location = request(
        base, "POST", "/customers", 201, body=json.dumps({"name": name}).encode()
    )
    assert set(created) == {"id", "name"} and created["name"] == name.strip()
    assert re.fullmatch(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", created["id"])
    assert location == "/customers/" + created["id"]
    return created, location


def exercise_boundaries(base):
    # The app validates the trimmed name in UTF-8 bytes. The HTTP service
    # bounds the whole request, including JSON syntax and whitespace.
    # Every language must round-trip a scalar outside the BMP and reject
    # names that would be truncated or silently replaced by a string binding.
    customer, location = create(base, "  Cà phê 🍵  ")
    request(base, "GET", location, 200, expected=customer)
    request(base, "GET", "/customers", 200, expected=[customer])
    request(base, "DELETE", location, 204)
    longest = "é" * 40
    created, path = create(base, "  " + longest + "  ")
    invalid = [
        b'{"name":"\xff"}',
        b'{"name":"Ada","other":NaN}',
        json.dumps({"name": longest + "x"}, ensure_ascii=False).encode(),
        b'{"name":42}',
        b"{}",
        *(
            json.dumps({"name": name}).encode()
            for name in (
                "A\x00B",
                "A\ud800B",
                "A\udfffB",
                "A\ufffdB",
                "\u00a0",
            )
        ),
    ]
    for method, target in (("POST", "/customers"), ("PUT", path)):
        for body in invalid:
            request(
                base, method, target, 400, body=body, expected={"error": "invalid_name"}
            )
        over = b'{"name":"should not persist"}'.ljust(4097)
        request(base, method, target, 413, body=over, raw=True)
        request(base, "GET", "/customers", 200, expected=[created])

    exact = b'{"name":"Ada"}'.ljust(4096)
    request(base, "PUT", path, 200, body=exact, expected={**created, "name": "Ada"})
    request(base, "DELETE", path, 204)
    saved, location = request(base, "POST", "/customers", 201, body=exact)
    assert saved["name"] == "Ada" and location == "/customers/" + saved["id"]
    request(base, "DELETE", location, 204)
    request(
        base, "PUT", MISSING, 404, body=exact, expected={"error": "customer_not_found"}
    )
    request(base, "DELETE", MISSING, 404, expected={"error": "customer_not_found"})
    request(base, "GET", "/customers", 200, expected=[])


def exercise_contract(base):
    request(base, "GET", "/customers", 200, expected=[])
    request(
        base,
        "POST",
        "/customers",
        400,
        body=b'{"name":',
        expected={"error": "invalid_name"},
    )
    request(
        base,
        "POST",
        "/customers",
        400,
        body=b'{"name":"   "}',
        expected={"error": "invalid_name"},
    )
    request(base, "GET", "/customers/bad-id", 400, expected={"error": "invalid_id"})
    request(base, "GET", MISSING, 404, expected={"error": "customer_not_found"})

    created, path = create(base, "Ada")
    request(base, "GET", "/customers", 200, expected=[created])
    request(base, "GET", path, 200, expected=created)
    changed = {**created, "name": "Zoë O'Connor"}
    request(
        base,
        "PUT",
        path,
        200,
        body=json.dumps({"name": changed["name"]}).encode(),
        expected=changed,
    )
    request(base, "GET", path, 200, expected=changed)
    request(base, "DELETE", path, 204)
    request(base, "GET", path, 404, expected={"error": "customer_not_found"})
    request(base, "GET", "/customers", 200, expected=[])

    exercise_boundaries(base)


def exercise_server(command, directory):
    with server(command, directory) as base:
        exercise_contract(base)
    print(
        "PASS memory: CRUD, malformed/invalid input, missing record, body limit, shutdown"
    )

    database = directory / "customers.sqlite"
    with server(command, directory, database=database) as base:
        exercise_contract(base)
        created, path = create(base, "Zoë O'Connor")
    with server(command, directory, database=database) as base:
        request(base, "GET", path, 200, expected=created)
        request(base, "DELETE", path, 204)
    with server(command, directory, database=database) as base:
        request(base, "GET", path, 404, expected={"error": "customer_not_found"})
    print("PASS SQLite: same contract, persisted record after restart, shutdown")


def main():
    command = sys.argv[1:]
    if not command:
        raise SystemExit("Usage: python3 smoke.py SERVER [ARG ...]")
    work_root = os.environ.get("COAKKA_SAMPLE_WORK_ROOT", ROOT)
    with TemporaryDirectory(prefix=".crud-smoke-", dir=work_root) as temporary:
        directory = Path(temporary)
        exercise_server(command, directory)


if __name__ == "__main__":
    main()

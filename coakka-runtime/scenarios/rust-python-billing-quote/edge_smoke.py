"""Exercise the HTTP client, Rust edge and Python worker on Linux or WSL2."""

import subprocess
import sys
from contextlib import contextmanager
from http.client import HTTPConnection
from urllib.parse import urlsplit

from smoke import ROOT, WORKER, check_line, core_hash, read_line, run_child, send_line


@contextmanager
def edge(port=0):
    # Cargo supplies the library search path for the installed HTTP crate.
    command = [
        "cargo", "run", "--quiet", "--locked", "--example", "edge", "--", str(port)
    ]
    with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, text=True) as child:
        try:
            ready = read_line(child.stdout)
            url = urlsplit(ready.removeprefix("READY "))
            if url.hostname != "127.0.0.1" or not url.port or url.path != "/api/quote":
                raise RuntimeError(ready)
            if port and url.port != port:
                raise AssertionError("The edge reopened a different port")
            print(ready, flush=True)
            yield child, url.port
        finally:
            if child.poll() is None:
                child.terminate()
            try:
                output, _ = child.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
                raise
        if child.returncode or output.strip() != "STOPPED":
            raise RuntimeError(f"HTTP shutdown failed: {child.returncode}, {output!r}")


@contextmanager
def post(port, body):
    connection = HTTPConnection("127.0.0.1", port, timeout=8)
    try:
        connection.request("POST", "/api/quote", body, {"Content-Type": "text/plain"})
        yield connection
    finally:
        connection.close()


def http_result(connection):
    response = connection.getresponse()
    data = response.read()
    print(f"HTTP {response.status} {data!r}", flush=True)
    if response.version != 11:
        raise AssertionError(f"Expected HTTP/1.1, got version {response.version}")
    return response.status, data


def expect_http(connection, status, body):
    actual = http_result(connection)
    if actual != (status, body):
        raise AssertionError(f"Expected HTTP {status} {body!r}, got {actual!r}")


def check(port, quantity, status, body):
    with post(port, quantity) as connection:
        expect_http(connection, status, body)


def check_delayed_reply(server, port):
    with run_child([sys.executable, ROOT / "smoke.py", "--delay"], worker=True) as worker:
        with post(port, b"3") as connection:
            check_line(worker, "Billing received 3")
            expect_http(connection, 504, b"billing timed out")
            send_line(worker, "release")
            check_line(worker, "Billing releasing 3")
        check(port, b"5", 200, b"$60.00")

        # Disconnect the HTTP client after Billing has received the call.
        with post(port, b"3"):
            check_line(worker, "Billing received 3")
        send_line(worker, "release")
        check_line(worker, "Billing releasing 3")
        check(port, b"5", 200, b"$60.00")

        # Signal shutdown with a live call. The edge must finish the response
        # before dropping its Runtime host. Wait for exit before leaving the scope.
        with post(port, b"3") as connection:
            check_line(worker, "Billing received 3")
            server.terminate()
            send_line(worker, "release")
            check_line(worker, "Billing releasing 3")
            expect_http(connection, 200, b"$36.00")
        server.wait(timeout=10)


def main():
    python = [sys.executable, "-I", WORKER]
    with edge() as (server, port):
        with run_child(python, worker=True) as worker:
            check(port, b"3", 200, b"$36.00")
            if core_hash(server) != core_hash(worker):
                raise RuntimeError("The two processes loaded different Runtime builds")
            core_hash(server, "libcoakka_http_host.so.2.5.0")

        # With no worker, invalid requests must still fail at the HTTP edge.
        for invalid in (b"", b"0", b"-1", b"4294967296", b"miss", b"\xff"):
            check(port, invalid, 400, b"invalid quantity")
        check(port, b"12345678901", 413, b"request body too large\n")
        check(port, b"3", 503, b"billing unavailable")
        with run_child(python, worker=True):
            check(port, b"4", 200, b"$48.00")
            check(port, b"4294967295", 200, b"$51539607540.00")

        # Replace a live peer without a call during downtime. The first new
        # request can encounter the old connection. Never replay that request.
        with run_child(python, worker=True):
            with post(port, b"6") as connection:
                first = http_result(connection)
                if first not in ((200, b"$72.00"), (503, b"billing unavailable")):
                    raise AssertionError(f"Unexpected replacement outcome: {first!r}")
            check(port, b"7", 200, b"$84.00")

    # Start independent cases so a stale connection cannot hide a bad reply.
    with edge(port), run_child([sys.executable, __file__, "--bad-price"], worker=True):
        check(port, b"3", 502, b"invalid billing reply")

    with edge(port) as (server, _):
        check_delayed_reply(server, port)

    with edge(port), run_child(python, worker=True):
        check(port, b"3", 200, b"$36.00")
    print("PASS: HTTP replies, worker restart, deadline, shutdown and port reuse")


if __name__ == "__main__":
    if sys.argv[1:] == ["--bad-price"]:
        from worker import serve

        serve(lambda _payload: b"price missing")
    else:
        main()

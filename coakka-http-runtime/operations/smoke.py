"""Check H04–H11 against one installed HTTP Runtime sample on loopback."""

import http.client
import json
import os
import re
import secrets
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from websockets.sync.client import connect

HERE = Path(__file__).resolve().parent
HOST = "127.0.0.1"
if not __debug__:
    raise SystemExit("Run without -O so contract checks are enabled.")


@contextmanager
def fixtures():
    work = os.environ.get("COAKKA_SAMPLE_WORK_ROOT", HERE)
    with tempfile.TemporaryDirectory(dir=work, prefix=".desk-") as path:
        root = Path(path).resolve()
        shutil.copytree(HERE / "public", root / "public")
        for folder in ("a", "b"):
            subprocess.run(
                [
                    "bash",
                    HERE.parent / "scripts/generate-test-certificates.sh",
                    root / folder,
                ],
                timeout=25,
                check=True,
            )
        token = root / "inspect.token"
        token.touch(mode=0o600)
        token.write_text(secrets.token_hex(32), encoding="ascii")
        yield root


class Origin(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def setup(self):
        super().setup()
        self.connection.settimeout(3)

    def do_GET(self):
        if self.path != "/source":
            self.send_error(404)
            return
        self.server.fetches += 1
        self.send_response(200)
        self.send_header("Connection", "close")
        self.send_header("Content-Length", "6")
        self.end_headers()
        self.wfile.write(b"origin")


@contextmanager
def upstream():
    with HTTPServer((HOST, 0), Origin) as server:
        server.fetches = 0
        thread = threading.Thread(target=server.serve_forever, args=(0.05,))
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join(timeout=3)


class Program:
    def __init__(self, process, log):
        self.process = process
        self.log = log
        self.cursor = 0

    def wait(self, pattern):
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            contents = self.log.read_bytes().decode("utf-8", "replace")
            match = re.compile("^" + pattern + "$", re.MULTILINE).search(
                contents, self.cursor
            )
            if match:
                self.cursor = match.end()
                return match
            if self.process.poll() is not None:
                break
            time.sleep(0.03)
        raise RuntimeError(f"Expected {pattern} in application log\n{contents[-2400:]}")

    def command(self, text, reply):
        self.cursor = len(self.log.read_bytes().decode("utf-8", "replace"))
        self.process.stdin.write((text + "\n").encode())
        self.process.stdin.flush()
        self.wait(re.escape(reply))


@contextmanager
def start(command, root, mode, *args):
    log = root / "app.log"
    with log.open("wb") as output:
        process = subprocess.Popen(
            [*command, mode, root, *args],
            stdin=subprocess.PIPE,
            stdout=output,
            stderr=subprocess.STDOUT,
        )
        app = Program(process, log)
        try:
            scheme = "https" if mode == "secure" else "http"
            ready = app.wait(rf"READY {scheme}://127\.0\.0\.1:([0-9]+)")
            app.port = int(ready.group(1))
            yield app
            app.command("stop", "STOPPED")
            assert process.wait(timeout=8) == 0, "unclean shutdown"
            assert log.read_bytes().splitlines().count(b"STOPPED") == 1
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            process.stdin.close()


def request(
    port,
    path,
    status=200,
    expected=None,
    *,
    method="GET",
    body=None,
    headers=None,
    context=None,
):
    if context:
        conn = http.client.HTTPSConnection(HOST, port, timeout=5, context=context)
    else:
        conn = http.client.HTTPConnection(HOST, port, timeout=5)
    try:
        conn.request(method, path, body=body, headers=headers or {})
        reply = conn.getresponse()
        data = reply.read(1024 * 1024 + 1)
        assert len(data) <= 1024 * 1024
        assert reply.length in (0, None), "response ended before Content-Length"
        assert reply.status == status, (method, path, status, reply.status, data[:100])
        if expected is not None:
            assert data == expected, (path, data[:100])
        return data, reply.getheader("Content-Type", "")
    finally:
        conn.close()


def desk(port, root):
    _, mime = request(
        port, "/app/index.html", expected=(root / "public/index.html").read_bytes()
    )
    assert mime.startswith("text/html"), mime
    request(port, "/api/status", expected=b"online")
    print("PASS H04", flush=True)
    request(port, "/download", 404)
    request(port, "/upload", 204, b"", method="PUT", body=b"")
    request(port, "/download", expected=b"")
    data = bytes(range(256)) * 16
    request(port, "/upload", 204, b"", method="PUT", body=data)
    request(port, "/download", expected=data)
    request(port, "/upload", 413, method="PUT", body=data + b"x")
    request(port, "/download", expected=data)
    print("PASS H05", flush=True)


def realtime(port):
    data, mime = request(port, "/events")
    assert mime.startswith("text/event-stream"), mime
    event = data.replace(b"\r\n", b"\n")
    assert event.endswith(b"\n\n") and any(
        line in (b"data:ready", b"data: ready") for line in event.splitlines()
    ), event
    for abort in (True, False):
        with connect(
            f"ws://{HOST}:{port}/socket",
            proxy=None,
            open_timeout=5,
            close_timeout=3,
            compression=None,
        ) as session:
            session.send("hello")
            assert session.recv(timeout=4) == "hello"
            if abort:
                session.socket.shutdown(socket.SHUT_RDWR)
                session.socket.close()
            else:
                session.close()
                assert session.close_code == 1000, session.close_code
    request(port, "/api/status", expected=b"online")
    print("PASS H06", flush=True)


def inspect_app(root, port, binary):
    with socket.socket() as probe:
        probe.bind((HOST, 0))
        browser = probe.getsockname()[1]
    args = [
        binary,
        "serve",
        "--bearer-file",
        root / "inspect.token",
        "--listen-host",
        HOST,
        "--listen-port",
        str(browser),
    ]
    process = subprocess.Popen(args, stdin=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 10
        while process.poll() is None and time.monotonic() < deadline:
            try:
                request(browser, "/healthz")
                break
            except OSError:
                time.sleep(0.05)
        else:
            raise RuntimeError("Inspect did not become ready")
        headers = {
            "X-CoAkka-Inspect-Target-Host": HOST,
            "X-CoAkka-Inspect-Target-Port": str(port),
        }
        request(browser, "/api/connect", method="POST", headers=headers)
        schema, _ = request(browser, "/openapi.json")
        assert "/api/status" in json.loads(schema)["paths"]
        request(browser, "/api/disconnect", method="POST")
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                raise


def controls(app, root, inspect_binary):
    app.command("stats", "STATS ready")
    caps = "/__coakka/inspect/v1/capabilities"
    request(app.port, caps, 404)
    request(app.port, caps, 404, headers={"Authorization": "Bearer wrong-token"})
    bearer = (root / "inspect.token").read_text(encoding="ascii")
    request(app.port, caps, headers={"Authorization": "Bearer " + bearer})
    if inspect_binary:
        inspect_app(root, app.port, inspect_binary)
        print("PASS H09 including Inspect OpenAPI", flush=True)
    else:
        print(
            "H09 health, monitor and authenticated endpoint only. Set COAKKA_INSPECT to check the app."
        )
    request(app.port, "/version", expected=b"v1")
    app.command("switch", "SWITCHED")
    request(app.port, "/version", expected=b"v2")
    app.command("switch", "STALE")
    request(app.port, "/version", expected=b"v2")
    print("PASS H10", flush=True)


def pressure(port):
    # Both admitted clients hold an incomplete request. No handler is running yet.
    with (
        socket.create_connection((HOST, port), timeout=3) as one,
        socket.create_connection((HOST, port), timeout=3) as two,
    ):
        for conn in (one, two):
            conn.sendall(
                b"GET /api/status HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n"
            )
        try:
            request(port, "/api/status", 503)
        except (http.client.RemoteDisconnected, ConnectionResetError, TimeoutError):
            pass
        for conn in (one, two):
            conn.sendall(b"\r\n")
            with http.client.HTTPResponse(conn) as reply:
                reply.begin()
                assert reply.status == 200 and reply.read(32) == b"online"
    request(port, "/api/status", expected=b"online")


def secure(app, root):
    def identity(trust, client):
        context = ssl.create_default_context(cafile=str(root / trust / "ca.pem"))
        if client:
            context.load_cert_chain(
                root / client / "client.pem", root / client / "client.key"
            )
        return context

    def refusal(trust, client):
        try:
            request(app.port, "/api/status", context=identity(trust, client))
        except (ssl.SSLError, http.client.RemoteDisconnected, ConnectionResetError):
            return
        raise AssertionError("mTLS accepted a missing or retired client identity")

    refusal("a", None)
    request(app.port, "/api/status", expected=b"online", context=identity("a", "a"))
    app.command("rotate", "ROTATED")
    refusal("b", None)
    refusal("b", "a")
    request(app.port, "/api/status", expected=b"online", context=identity("b", "b"))


def exercise(command, root, inspect_binary):
    from contextlib import ExitStack

    with ExitStack() as stack:
        service = stack.enter_context(upstream())
        with start(command, root, "serve", str(service.server_port)) as app:
            desk(app.port, root)
            realtime(app.port)
            assert service.fetches == 0
            app.command("fetch", "FETCH origin")
            assert service.fetches == 1, "expected one GET /source at the origin"
            stack.close()
            app.command("fetch", "FETCH failed")
            print("PASS H07", flush=True)
            controls(app, root, inspect_binary)
            pressure(app.port)
        print("PASS H11", flush=True)
    with start(command, root, "secure") as app:
        secure(app, root)
    print("PASS H08", flush=True)


if __name__ == "__main__":
    if not sys.argv[1:]:
        raise SystemExit("python3 smoke.py SERVER [ARGS ...]")
    with fixtures() as root:
        exercise(sys.argv[1:], root, os.environ.get("COAKKA_INSPECT"))

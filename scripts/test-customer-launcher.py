"""Exercise the six Bash launchers offline with local sockets and stand-in services."""

import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = Path("coakka-runtime/scenarios/customer-crud")
PORTS = {
    "spring-boot": (8081, 19101, 19102),
    "node": (8081, 19111, 19112),
    "go": (8081, 19121, 19122),
    "nodes": (8081, 19131, 19132, 19134),
    "csharp": (8081, 19141, 19142),
    "single-process": (8081, 19141, 19142),
}


# No package manager, compiler or real application runs. The service stand-ins
# leave a receipt on graceful retirement so a passing exit alone is insufficient.
TOOL = r"""#!/usr/bin/env python3
import os
from pathlib import Path
import signal
import sys
import time

tool = Path(sys.argv[0]).name
events = Path(os.environ["EVENTS"])


def record(message):
    with events.open("a") as output:
        print(message, file=output)


if tool in ("lsof", "fuser"):
    record("unexpected port lookup")
    raise SystemExit(1)
if tool == "go":
    if sys.argv[1] == "build":
        Path("customer-store-go").symlink_to(Path(sys.argv[0]).resolve())
    raise SystemExit()
if tool == "npm":
    raise SystemExit()
if tool == "dotnet" and sys.argv[1] == "new":
    Path(sys.argv[sys.argv.index("-o") + 1]).mkdir()
    raise SystemExit()
if tool == "dotnet" and sys.argv[1] in ("add", "build"):
    raise SystemExit()

if tool == "java":
    role = {"customer-web.jar": "web", "customer-app.jar": "app",
            "customer-store.jar": "store"}[Path(sys.argv[2]).name]
else:
    entry = Path(sys.argv[1]).name if len(sys.argv) > 1 else ""
    role = "audit" if entry == "audit.mjs" else "store"


def stop(*_):
    record("stop " + role)
    raise SystemExit()


signal.signal(signal.SIGINT, stop)
signal.signal(signal.SIGTERM, stop)
record("start " + role)
if role == os.environ.get("EXIT_ROLE"):
    raise SystemExit(7)
if role == "web" and os.environ.get("WEB_OWNER") == "store":
    # Simulate losing the port between preflight and web startup.
    time.sleep(1)
    raise SystemExit(7)
if role == os.environ.get("WEB_OWNER", "web") and "WEB_PORT" in os.environ:
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class Handler(BaseHTTPRequestHandler):
        def respond(self):
            self.rfile.read(int(self.headers.get("Content-Length", "0")))
            record(self.command + " " + self.path)
            if os.environ.get("HOLD") == self.command:
                time.sleep(20)
            failed = os.environ.get("FAIL") == self.command
            self.send_response(500 if failed else 200)
            self.end_headers()
            transport = os.environ.get("TRANSPORT", "runtime-only")
            self.wfile.write(('{"connector":{"businessTransport":"' + transport + '"}}').encode())

        do_GET = do_POST = do_PUT = do_DELETE = respond

    with HTTPServer(("127.0.0.1", int(os.environ["WEB_PORT"])), Handler) as server:
        server.serve_forever()
else:
    time.sleep(30)
"""


def wait_for(events, entry, process):
    deadline = time.monotonic() + 10
    while entry not in events.read_text().splitlines():
        if process.poll() is not None or time.monotonic() >= deadline:
            raise AssertionError(f"Missing {entry!r}, events: {events.read_text()}")
        time.sleep(0.02)


class CustomerLaunchers(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory(prefix="customer launch test ")
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.stage = self.root / "staging"
        self.stage.mkdir()
        self.events = self.root / "events"
        self.events.touch()
        (self.root / "scripts").symlink_to(ROOT / "scripts")
        (self.root / "coakka-runtime").mkdir()
        (self.root / "coakka-runtime/scripts").symlink_to(
            ROOT / "coakka-runtime/scripts"
        )
        (self.root / "gradlew").write_text(
            'echo build >> "$EVENTS"\nexit "${BUILD_RESULT:-0}"\n'
        )
        for command in ("java", "node", "npm", "dotnet", "go", "lsof", "fuser"):
            tool = self.root / command
            tool.write_text(TOOL)
            tool.chmod(0o700)
        self.environment = {
            "PATH": f"{self.root}:{Path(sys.executable).parent}:/usr/bin:/bin",
            "COAKKA_PYTHON": sys.executable,
            "TMPDIR": str(self.stage),
            "EVENTS": str(self.events),
        }

    def command(self, name, mode, occupied=None):
        # Keep host port use independent of the test. Replace only the declared
        # topology ports in a disposable copy, leaving all control flow intact.
        relative = SCENARIOS / f"spring-boot-{name}"
        directory = self.root / relative
        directory.mkdir(parents=True, exist_ok=True)
        for source in ("store.go", "Program.cs", "store.mjs", "audit.mjs"):
            (directory / source).touch()
        script = (ROOT / relative / "run.sh").read_text()
        for port in PORTS[name]:
            replacement = self.occupied_port if port == occupied else 0
            script = script.replace(str(port), str(replacement))
        launcher = directory / "run.sh"
        launcher.write_text(script)
        return ["bash", str(launcher), mode]

    def run_once(self, command):
        return subprocess.run(
            command,
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=12,
            check=False,
        )

    def test_busy_ports_and_stop_leave_listener_untouched(self):
        # This unrelated child owns the port. No network traffic is sent.
        listener = """
import socket
import sys

with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    sock.listen()
    print(sock.getsockname()[1], flush=True)
    sys.stdin.read()
"""
        with subprocess.Popen(
            [sys.executable, "-I", "-B", "-c", listener],
            stdout=subprocess.PIPE,
            stdin=subprocess.PIPE,
        ) as sentinel:
            self.occupied_port = int(sentinel.stdout.readline())
            for name, ports in PORTS.items():
                for port in ports:
                    if name == "single-process":
                        mode = "app"
                    else:
                        mode = ("web", "web", "store", "audit")[ports.index(port)]
                    for command in ("dev", mode):
                        with self.subTest(name=name, port=port, command=command):
                            result = self.run_once(self.command(name, command, port))
                            self.assertNotEqual(result.returncode, 0)
                            self.assertIn(
                                f"TCP port {self.occupied_port}", result.stderr
                            )
                    stopped = self.run_once(self.command(name, "stop", port))
                    self.assertEqual(stopped.returncode, 0)
                    self.assertIn("Ctrl+C", stopped.stderr)
                    self.assertIsNone(sentinel.poll())
            self.assertEqual(self.events.read_text(), "")
            self.assertEqual(list(self.stage.iterdir()), [])

    def smoke_command(self, port=None):
        # Exercise the actual wrapper with an ephemeral listener. The real
        # lsof must find that exact web child, and curl contacts loopback only.
        if port is None:
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
        self.occupied_port = port
        self.environment["WEB_PORT"] = str(port)
        self.command("spring-boot", "dev", occupied=8081)
        (self.root / SCENARIOS / "spring-boot-spring-boot/routes.yml").touch()
        inspector = self.root / "lsof"
        inspector.unlink()
        lsof = shutil.which("lsof")
        self.assertIsNotNone(lsof, "install lsof for the supervised smoke checks")
        inspector.symlink_to(lsof)
        return [
            "bash",
            str(self.root / "coakka-runtime/scripts/smoke-customer-runtime.sh"),
        ]

    def assert_smoke_cleanup(self):
        events = self.events.read_text().splitlines()
        self.assertEqual(events[:3], ["build", "start store", "start web"])
        self.assertEqual(events[-2:], ["stop web", "stop store"])
        self.assertEqual(list(self.stage.iterdir()), [])
        return events[3:-2]

    def test_smoke_success(self):
        result = self.run_once(self.smoke_command())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("business transport is runtime-only", result.stdout)
        self.assertEqual(
            self.assert_smoke_cleanup(),
            [
                "GET /api/customers/runtime",
                "GET /api/customers/runtime",
                "POST /api/customers/runtime/reload-routes",
                "POST /api/customers/route-miss",
                "POST /api/customers",
                "PUT /api/customers/cust-001",
                "GET /api/customers",
                "DELETE /api/customers/cust-001",
            ],
        )

    def test_smoke_occupied_listener_gets_no_requests(self):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            result = self.run_once(self.smoke_command(listener.getsockname()[1]))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("is unavailable", result.stderr)
            listener.setblocking(False)
            with self.assertRaises(BlockingIOError):
                listener.accept()
        self.assertEqual(self.events.read_text(), "")
        self.assertEqual(list(self.stage.iterdir()), [])

    def test_smoke_refuses_listener_claimed_after_preflight(self):
        self.environment["WEB_OWNER"] = "store"
        result = self.run_once(self.smoke_command())
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertEqual(
            self.events.read_text().splitlines(),
            ["build", "start store", "start web", "stop store"],
        )
        self.assertEqual(list(self.stage.iterdir()), [])

    def test_smoke_rejects_wrong_diagnostics_before_mutation(self):
        self.environment["TRANSPORT"] = "wrong"
        result = self.run_once(self.smoke_command())
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected runtime-only", result.stderr)
        self.assertEqual(self.assert_smoke_cleanup(), ["GET /api/customers/runtime"])

    def test_smoke_http_failure_stops_services(self):
        self.environment["FAIL"] = "PUT"
        result = self.run_once(self.smoke_command())
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("returned HTTP 500", result.stderr)
        self.assertEqual(self.assert_smoke_cleanup()[-1], "PUT /api/customers/cust-001")

    def test_smoke_interrupt_during_request(self):
        self.environment["HOLD"] = "PUT"
        process = subprocess.Popen(self.smoke_command(), env=self.environment)
        try:
            wait_for(self.events, "PUT /api/customers/cust-001", process)
            process.terminate()
            self.assertEqual(process.wait(timeout=8), 143)
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=12)
        self.assertEqual(self.assert_smoke_cleanup()[-1], "PUT /api/customers/cust-001")

    def test_build_failure_never_starts_a_service(self):
        self.environment["BUILD_RESULT"] = "9"
        result = self.run_once(self.command("node", "dev"))
        self.assertEqual(result.returncode, 9, result.stderr)
        self.assertEqual(self.events.read_text(), "build\n")
        self.assertEqual(list(self.stage.iterdir()), [])

    def test_failed_service_retires_its_sibling(self):
        self.environment["EXIT_ROLE"] = "store"
        result = self.run_once(self.command("nodes", "dev"))
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertEqual(
            self.events.read_text().splitlines(),
            ["build", "start audit", "start store", "stop audit"],
        )
        self.assertEqual(list(self.stage.iterdir()), [])

    def test_interrupt_during_startup_and_after_launch(self):
        for name, roles in (
            ("nodes", ["audit"]),  # interrupt during the first startup delay
            ("nodes", ["audit", "store", "web"]),
            ("single-process", ["app"]),
            ("spring-boot", ["store", "web"]),
            ("node", ["store", "web"]),
            ("go", ["store", "web"]),
            ("csharp", ["store", "web"]),
        ):
            with self.subTest(name=name, roles=roles):
                self.events.write_text("")
                process = subprocess.Popen(
                    self.command(name, "dev"), env=self.environment
                )
                try:
                    wait_for(self.events, "start " + roles[-1], process)
                    standalone = self.run_once(self.command(name, "stop"))
                    self.assertEqual(standalone.returncode, 0)
                    self.assertIsNone(process.poll())
                    process.send_signal(signal.SIGINT)
                    self.assertEqual(process.wait(timeout=8), 130)
                finally:
                    if process.poll() is None:
                        process.terminate()
                        process.wait(timeout=12)
                self.assertEqual(
                    self.events.read_text().splitlines(),
                    ["build"]
                    + ["start " + role for role in roles]
                    + ["stop " + role for role in reversed(roles)],
                )
                self.assertEqual(list(self.stage.iterdir()), [])


if __name__ == "__main__":
    unittest.main()

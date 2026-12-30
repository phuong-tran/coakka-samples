"""Local integration check for Linux/WSL2. Run with the worker's Python interpreter."""

import hashlib
import os
import selectors
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = Path(os.environ.get("CARGO_TARGET_DIR", ROOT / "target"))
CLIENT = TARGET / "debug" / "billing-quote"
WORKER = ROOT / "worker.py"


def read_line(stream):
    with selectors.DefaultSelector() as selector:
        selector.register(stream, selectors.EVENT_READ)
        if not selector.select(timeout=8):
            raise TimeoutError("Timed out waiting for the next line")
    line = stream.readline()
    if not line:
        raise RuntimeError("Child or test driver closed its pipe early")
    return line.rstrip("\n")


def core_hash(child, library="libcoakka_runtime_v2.so"):
    # Measure only the library actually mapped into this child process.
    paths = {
        line.split(maxsplit=5)[-1]
        for line in Path(f"/proc/{child.pid}/maps").read_text().splitlines()
        if line.endswith("/" + library)
    }
    if len(paths) != 1:
        raise RuntimeError(f"Unexpected {library} mapping for child {child.pid}")
    image = Path(paths.pop())
    digest = hashlib.sha256(image.read_bytes()).hexdigest()
    print(f"pid={child.pid} Core SHA256={digest} loaded={image.name}", flush=True)
    return digest


@contextmanager
def run_child(command, *, worker=False):
    with subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    ) as child:
        try:
            if worker:
                line = read_line(child.stdout)
                if line != "Python billing ready on 127.0.0.1:19326":
                    raise RuntimeError(line)
            yield child
        finally:
            # Python handles SIGTERM. Rust drops its host on stdin EOF.
            if child.poll() is None:
                if worker:
                    child.terminate()
                else:
                    child.stdin.close()
            try:
                child.wait(timeout=8)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
                raise
        if child.returncode:
            raise RuntimeError(f"Child {child.pid} exited with {child.returncode}")


def send_line(child, value):
    child.stdin.write(value + "\n")
    child.stdin.flush()


def check_line(child, expected):
    line = read_line(child.stdout)
    print(line, flush=True)
    if line != expected:
        raise AssertionError(f"Expected {expected!r}, got {line!r}")


def expect(client, value, expected):
    send_line(client, value)
    check_line(client, expected)


def run_delayed_worker():
    from worker import quote, serve

    def hold_first_quote(payload: bytes) -> bytes:
        if payload == b"3":
            # Only this test handler waits. The driver releases it after Rust
            # reports the timeout, so the test needs no timing guesses.
            print("Billing received 3", flush=True)
            if read_line(sys.stdin) != "release":
                raise RuntimeError("Missing release signal")
            print("Billing releasing 3", flush=True)
        return quote(payload)

    serve(hold_first_quote)


def main():
    python = [sys.executable, "-I", WORKER]
    with run_child([CLIENT, "--session"]) as client:
        with run_child(python, worker=True) as worker:
            expect(client, "3", "billing.quote quantity=3 reply=$36.00")
            expected_core = core_hash(client)
            if expected_core != core_hash(worker):
                raise RuntimeError("The two packages loaded different Core builds")
            expect(client, "5", "billing.quote quantity=5 reply=$60.00")
            expect(
                client,
                "miss",
                "deadletter target=billing.missing reason=DEADLETTER_REASON_ROUTE_MISS attempts=0",
            )
        expect(
            client,
            "3",
            "deadletter target=billing.quote reason=DEADLETTER_REASON_REMOTE_TRANSPORT_FAILED attempts=1",
        )
        with run_child(python, worker=True) as restarted:
            if expected_core != core_hash(restarted):
                raise RuntimeError("Restart changed the Core build")
            expect(client, "4", "billing.quote quantity=4 reply=$48.00")
    with run_child([sys.executable, __file__, "--delay"], worker=True) as delayed:
        with run_child([CLIENT, "--session"]) as client:
            send_line(client, "3")
            check_line(delayed, "Billing received 3")
            check_line(client, "timeout target=billing.quote")
            send_line(delayed, "release")
            check_line(delayed, "Billing releasing 3")
            expect(client, "5", "billing.quote quantity=5 reply=$60.00")
    print("PASS: route miss, worker restart, late reply and clean shutdown")


if __name__ == "__main__":
    if sys.argv[1:] == ["--delay"]:
        run_delayed_worker()
    else:
        main()

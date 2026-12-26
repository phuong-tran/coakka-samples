"""Run the stock contract on macOS or Linux, optionally with a second language."""

import os
import socket
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep


def next_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return str(probe.getsockname()[1])


def call(command, mode, *args):
    result = subprocess.run(
        [*command, mode, *args], capture_output=True, text=True, timeout=12, check=False
    )
    expected = "stock" if mode in ("local", "client") else mode
    if result.returncode or f"PASS {expected}" not in result.stdout.splitlines():
        raise RuntimeError(f"{mode} failed\n{result.stdout}\n{result.stderr}")
    print(mode, result.stdout.strip(), flush=True)


@contextmanager
def serving(command, directory, *, slow=False):
    # The probe cannot reserve the port across startup. Refuse a failed bind
    # and require readiness from our own child before sending any requests.
    port = next_port()
    mode = "slow-worker" if slow else "worker"
    log = directory / "worker.log"
    with log.open("wb") as output:
        worker = subprocess.Popen(
            [*command, mode, port],
            stdin=subprocess.PIPE,
            stdout=output,
            stderr=subprocess.STDOUT,
        )
        try:
            ready = f"READY 127.0.0.1:{port}"
            deadline = monotonic() + 12
            while worker.poll() is None and monotonic() < deadline:
                if ready in log.read_text().splitlines():
                    break
                sleep(0.025)
            else:
                raise RuntimeError("Worker failed to start\n" + log.read_text())
            yield port
            if worker.poll() is not None:
                raise RuntimeError("Worker exited early\n" + log.read_text())
            worker.communicate(input=b"\n", timeout=10)
        finally:
            if worker.poll() is None:
                worker.kill()
                worker.wait()
            worker.stdin.close()
    lines = log.read_text().splitlines()
    if worker.returncode or lines.count("STOPPED") != 1:
        raise RuntimeError("Worker failed to stop\n" + log.read_text())
    if slow and lines.count("HANDLING") != 1:
        raise RuntimeError("Expected a single delayed request\n" + log.read_text())


def exercise(caller, worker, directory):
    with serving(worker, directory) as port:
        call(caller, "client", port)
    call(caller, "unavailable", port)
    with serving(worker, directory, slow=True) as port:
        call(caller, "deadline", port)


def main(args):
    commands = [args]
    if "--peer" in args:
        index = args.index("--peer")
        commands = [args[:index], args[index + 1 :]]
    if not all(commands):
        raise SystemExit(
            "Usage: python3 smoke.py COMMAND [ARG ...] [--peer COMMAND [ARG ...]]"
        )
    root = os.environ.get("COAKKA_SAMPLE_WORK_ROOT", Path(__file__).resolve().parent)
    with TemporaryDirectory(prefix=".stock-", dir=root) as temporary:
        directory = Path(temporary)
        for command in commands:
            call(command, "local")
            call(command, "miss")
            exercise(command, command, directory)
        if len(commands) == 2:
            exercise(commands[0], commands[1], directory)
            exercise(commands[1], commands[0], directory)
    print("PASS stock checks and worker shutdown")


if __name__ == "__main__":
    main(sys.argv[1:])

"""Run a warehouse program as client and worker, with an optional routing peer."""

import os
import socket
import subprocess
import sys
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep

HOST = "127.0.0.1"
NOTICE = "RECEIVED stock.changed:tea:7"
if not __debug__:
    raise SystemExit("Enable Python assertions to check the sample contract.")


def call(command, mode, *args, expect=None):
    result = subprocess.run(
        [*command, mode, *args], timeout=20, capture_output=True, text=True, check=False
    )
    marker = expect or f"PASS {mode}"
    if result.returncode or marker not in result.stdout.splitlines():
        raise RuntimeError(
            f"{mode} failed\n{result.stdout[-1200:]}\n{result.stderr[-1400:]}"
        )
    print(mode, result.stdout.strip(), flush=True)


def wait_for(process, log, marker):
    deadline = monotonic() + 12
    while monotonic() < deadline and process.poll() is None:
        if marker in log.read_text().splitlines():
            return
        sleep(0.03)
    raise RuntimeError(f"Expected {marker}\n{log.read_text()[-1500:]}")


@contextmanager
def worker(command, root, label):
    with socket.socket() as probe:
        probe.bind((HOST, 0))
        port = str(probe.getsockname()[1])
    log = root / f"bin-{label}.log"
    with log.open("wb") as output:
        process = subprocess.Popen(
            [*command, "worker", HOST, port, label],
            stdin=subprocess.PIPE,
            stdout=output,
            stderr=subprocess.STDOUT,
        )
        try:
            wait_for(process, log, f"READY {HOST}:{port}")
            yield port
            if process.poll() is not None:
                raise RuntimeError(f"Worker stopped early\n{log.read_text()}")
            process.communicate(input=b"\n", timeout=8)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            process.stdin.close()
    if process.returncode or log.read_text().splitlines().count("STOPPED") != 1:
        raise RuntimeError(f"Shutdown failed\n{log.read_text()}")


def check_files(command, root):
    files = root / "files"
    files.mkdir()
    original = bytes(range(256)) * 256 + b"!"
    mismatch = root / "wrong-digest"
    mismatch.mkdir()
    (mismatch / "input.bin").write_bytes(original)
    wrong = bytearray(sha256(original).digest())
    wrong[0] ^= 1
    refused = subprocess.run(
        [*command, "file", mismatch, wrong.hex()],
        capture_output=True,
        text=True,
        check=False,
        timeout=12,
    )
    assert refused.returncode > 0 and "PASS file" not in refused.stdout
    print("Wrong input digest, exit", refused.returncode, flush=True)
    assert not (mismatch / "output.bin").exists()
    assert not (mismatch / "rejected.bin").exists()
    assert (mismatch / "input.bin").read_bytes() == original
    (files / "input.bin").write_bytes(original)
    call(command, "file", files, sha256(original).hexdigest())
    assert (files / "output.bin").read_bytes() == original
    assert not (files / "rejected.bin").exists()
    print("PASS R08", flush=True)
    call(command, "stream")
    print("PASS R09", flush=True)
    pressure = root / "pressure"
    pressure.mkdir()
    call(command, "pressure", pressure)
    # Cancelled receives may leave resumable staging files. No destination may be published.
    for entry in pressure.iterdir():
        assert entry.is_file() and entry.name.endswith(
            (".coakka-part", ".coakka-part.checkpoint")
        ), entry.name
    print("PASS R10", flush=True)


def check_routes(command, root, *, replicas=None, reload=None):
    with worker(command, root, "A") as a, worker(command, root, "B") as b:
        call(command, "client", HOST, a, expect="BIN A")
        call(command, "client", HOST, b, expect="BIN B")
        print("PASS R11 loopback", flush=True)
        call(command, "publish", HOST, a)
        # The reply must correspond to a recorded notification on the selected worker.
        assert (root / "bin-A.log").read_text().splitlines().count(NOTICE) == 1
        assert NOTICE not in (root / "bin-B.log").read_text().splitlines()
        print("PASS R04 application notification", flush=True)
        call(replicas or command, "replicas", a, b)
        print("PASS R06", "peer caller" if replicas else "both roles", flush=True)
        call(reload or command, "reload", a, b)
        print("PASS R07", "peer caller" if reload else "both roles", flush=True)


def exercise(command, **peers):
    work = os.environ.get("COAKKA_SAMPLE_WORK_ROOT", Path(__file__).resolve().parent)
    with TemporaryDirectory(prefix=".warehouse-", dir=work) as name:
        root = Path(name).resolve()
        check_routes(command, root, **peers)
        check_files(command, root)
    print("PASS warehouse and shutdown", flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    peers = {}
    for option in ("--routing-peer", "--reload-peer"):
        if option in args:
            split = args.index(option)
            args, other = args[:split], args[split + 1 :]
            if not other:
                raise SystemExit("Missing peer command")
            peers["reload"] = other
            if option == "--routing-peer":
                peers["replicas"] = other
    if not args:
        raise SystemExit(
            "python3 smoke.py PROGRAM [ARG ...] [--routing-peer COMMAND | --reload-peer COMMAND]"
        )
    exercise(args, **peers)

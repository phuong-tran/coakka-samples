"""Exercise the published Go, JVM and Python connectors over loopback."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import selectors
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic


ROOT = Path(__file__).resolve().parents[1]
TIMEOUT_MS = 650
WORKER_DELAY_MS = 4_000


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def free_port():
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        return reservation.getsockname()[1]


def read_line(process, timeout):
    with selectors.DefaultSelector() as waiting:
        waiting.register(process.stdout, selectors.EVENT_READ)
        if not waiting.select(timeout):
            return None
        return process.stdout.readline().decode("utf-8").strip()


@contextmanager
def worker(port, delay_ms=0):
    process = subprocess.Popen(
        [sys.executable, "-B", str(ROOT / "worker" / "inference_worker.py"),
         "--port", str(port), "--delay-ms", str(delay_ms)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        bufsize=0,
    )
    try:
        ready = read_line(process, timeout=12)
        require(ready == f"Python worker ready on 127.0.0.1:{port}",
                f"Python worker failed to start: {ready!r}")
        yield process
    finally:
        if process.poll() is None:
            process.terminate()
        try:
            output, _ = process.communicate(timeout=8)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate(timeout=5)
            raise
        require(process.returncode == 0 and b"Python worker stopped." in output,
                f"Python worker failed to stop cleanly: {output.decode('utf-8', errors='replace')}")


def request(launcher, port, milliseconds, text):
    completed = subprocess.run(
        launcher(port, milliseconds, text),
        check=False,
        capture_output=True,
        text=True,
        timeout=15,
    )
    return completed.returncode, completed.stdout.strip(), completed.stderr.strip()


def check_failure(result, context):
    status, reply, diagnostic = result
    require(status == 1 and reply == "" and "request ai.classify failed:" in diagnostic,
            f"{context}: expected one failed request and no classification, got {result!r}")
    return next(line for line in diagnostic.splitlines() if "request ai.classify failed:" in line)


def check_client(name, launcher):
    port = free_port()
    with worker(port):
        result = request(launcher, port, 2_000, "Where is my invoice?")
        require(result[:2] == (0, "Python classified: billing"), f"{name}: {result!r}")
        result = request(launcher, port, 2_000, "")
        require(result[:2] == (0, "Python classified: invalid_input"), f"{name}: {result!r}")
        print(f"{name}: billing and invalid_input returned as application replies")

    start = monotonic()
    stopped = check_failure(request(launcher, port, TIMEOUT_MS, "Where is my invoice?"), name)
    print(f"{name}: stopped worker failed after {monotonic() - start:.2f}s ({stopped})")

    # Reusing the port also checks that the first worker released its listener.
    with worker(port, WORKER_DELAY_MS) as slow:
        expired = check_failure(request(launcher, port, TIMEOUT_MS, "Where is my invoice?"), name)
        require(read_line(slow, timeout=2) == "Classification started.",
                f"{name}: the slow worker did not receive the request")
        require(read_line(slow, timeout=0) is None,
                f"{name}: the slow worker had finished before the deadline was observed")
        require(read_line(slow, timeout=6) == "Classification finished.",
                f"{name}: expected the worker to finish the one admitted classification")
        print(f"{name}: caller deadline expired while Python was still working ({expired})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--go-client", required=True, type=Path, help="path to the built Go executable")
    parser.add_argument("--jvm-classpath", required=True, help="classpath for the built InferenceClientKt")
    options = parser.parse_args()
    java_home = os.environ.get("JAVA_HOME")
    java = str(Path(java_home) / "bin" / "java") if java_home else "java"

    def go(port, timeout, text):
        return [str(options.go_client.resolve()), "--port", str(port),
                "--timeout-ms", str(timeout), "--text", text]

    check_client("Go", go)

    # Each test run owns its native cache, leaving other JVM processes' files alone.
    with TemporaryDirectory(prefix=".inference-smoke-", dir=ROOT) as native_cache:
        def jvm(port, timeout, text):
            return [java, f"-Dcoakka.runtime.nativeDir={native_cache}",
                    "-cp", options.jvm_classpath, "InferenceClientKt",
                    str(port), str(timeout), text]

        check_client("Kotlin/JVM", jvm)


if __name__ == "__main__":
    main()

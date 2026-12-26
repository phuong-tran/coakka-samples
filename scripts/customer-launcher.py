"""Run a foreground CRUD sample and retire only the processes it started."""

import argparse
import errno
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack
from pathlib import Path


def check_ports(ports):
    # A bind checks the local namespace without sending traffic or guessing who
    # owns a socket. It does not reserve the port through application startup.
    for port in ports:
        for family, address in ((socket.AF_INET, "0.0.0.0"), (socket.AF_INET6, "::")):
            try:
                with socket.socket(family, socket.SOCK_STREAM) as probe:
                    probe.bind((address, port))
            except OSError as error:
                if family == socket.AF_INET6 and error.errno in (
                    errno.EAFNOSUPPORT,
                    errno.EPROTONOSUPPORT,
                    errno.EADDRNOTAVAIL,
                ):
                    continue
                raise RuntimeError(
                    f"TCP port {port} is unavailable ({error.strerror}). "
                    "Free it before launching the sample. No listener was stopped."
                ) from error


def start(script, work, action, role):
    # The build and each service have separate sessions. Service functions
    # exec the actual executable, so each Popen tracks the service itself.
    return subprocess.Popen(
        [
            "bash",
            "-c",
            'source "$1"; "$2" "$3" "$4"',
            "customer-launcher",
            script,
            action,
            work,
            role,
        ],
        start_new_session=True,
    )


def stop_owned(process, *, process_group=False):
    # The supervisor is the only waiter. An exited but unreaped child still
    # owns its PID. Never signal after poll/wait has collected that child.
    if process.poll() is not None:
        return
    try:
        if process_group:
            # The build and smoke shells own their subprocess groups.
            os.killpg(process.pid, signal.SIGTERM)
        else:
            process.send_signal(signal.SIGINT)
        process.wait(timeout=10)
    except ProcessLookupError:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        if process_group:
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()
        process.wait(timeout=5)
        raise RuntimeError("sample child did not finish graceful shutdown")


def web_ready(web, port):
    # A successful bind check before launch cannot prove who won the port.
    # The still-owned child must be listening before we send even a GET.
    listener = subprocess.run(
        ["lsof", "-nP", "-a", "-p", str(web.pid), f"-iTCP:{port}", "-sTCP:LISTEN"],
        stdout=subprocess.DEVNULL,
        check=False,
        timeout=3,
    )
    if listener.returncode != 0 or web.poll() is not None:
        return False
    diagnostics = subprocess.run(
        [
            "curl",
            "-q",
            "--noproxy",
            "*",
            "--silent",
            "--fail",
            "--max-time",
            "2",
            "--max-filesize",
            "262144",
            f"http://127.0.0.1:{port}/api/customers/runtime",
        ],
        stdout=subprocess.PIPE,
        check=False,
        timeout=3,
    )
    if diagnostics.returncode or web.poll() is not None:
        return False
    try:
        transport = json.loads(diagnostics.stdout)["connector"]["businessTransport"]
    except (ValueError, KeyError, TypeError) as error:
        raise RuntimeError("invalid customer runtime diagnostics") from error
    if transport != "runtime-only":
        raise RuntimeError(
            f"expected runtime-only business transport, got {transport!r}"
        )
    print("[ok] customer runtime business transport is runtime-only", flush=True)
    return True


def supervise(script, ports, roles, work, *, smoke=False):
    interrupted = None

    def request_stop(signum, _frame):
        nonlocal interrupted
        interrupted = signum

    # Record the request without throwing between spawn and registration.
    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, request_stop)

    mode = "dev" if len(roles) > 1 else roles[0]
    build = start(script, work, "prepare_services", mode)
    try:
        while not interrupted and build.poll() is None:
            time.sleep(0.1)
        if interrupted:
            return 128 + interrupted
        if build.returncode:
            return build.returncode
    finally:
        stop_owned(build, process_group=True)

    check_ports(ports)
    children = []
    smoke_process = None
    with ExitStack() as owned_services:
        for role in roles:
            if interrupted:
                return 128 + interrupted
            child = start(script, work, "run_service", role)
            owned_services.callback(stop_owned, child)
            children.append(child)
            # Preserve the original stagger without losing early failures.
            delay = 1 if role == "audit" else 2
            deadline = time.monotonic() + delay
            last = len(children) == len(roles)
            if last and role in ("web", "app"):
                print("[coakka-samples] Starting http://localhost:8081", flush=True)
            if smoke and last:
                deadline = time.monotonic() + 90
            while last or time.monotonic() < deadline:
                if interrupted:
                    return 128 + interrupted
                for owned in children:
                    status = owned.poll()
                    if status is not None:
                        if len(roles) > 1 and status == 0:
                            raise RuntimeError("a sample service exited early")
                        return status if status >= 0 else 128 - status
                if smoke and last:
                    if time.monotonic() >= deadline:
                        stage = "readiness" if smoke_process is None else "smoke"
                        raise RuntimeError(f"customer {stage} timed out")
                    if smoke_process is None:
                        if not web_ready(child, ports[0]):
                            time.sleep(0.5)
                            continue
                        if interrupted:
                            return 128 + interrupted
                        # Give the Bash checks their own process group and keep
                        # curl scratch files inside this launch's directory.
                        smoke_process = subprocess.Popen(
                            ["bash", script, "smoke"],
                            env={
                                **os.environ,
                                "TMPDIR": work,
                                "COAKKA_SMOKE_WEB_PID": str(child.pid),
                            },
                            start_new_session=True,
                        )
                        owned_services.callback(
                            stop_owned, smoke_process, process_group=True
                        )
                        deadline = time.monotonic() + 90
                    else:
                        status = smoke_process.poll()
                        if status is not None:
                            return status if status >= 0 else 128 - status
                time.sleep(0.1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("ports", type=int, nargs="+")
    parser.add_argument(
        "--services", choices=("audit", "store", "web", "app"), nargs="+", required=True
    )
    parser.add_argument(
        "--smoke", action="store_true", help="verify and stop a store/web pair"
    )
    args = parser.parse_args()
    if args.smoke and args.services != ["store", "web"]:
        parser.error("--smoke requires --services store web")
    check_ports(args.ports)
    with tempfile.TemporaryDirectory(prefix="coakka-customer-") as work:
        return supervise(args.script, args.ports, args.services, work, smoke=args.smoke)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        sys.exit(f"[coakka-samples] {error}")

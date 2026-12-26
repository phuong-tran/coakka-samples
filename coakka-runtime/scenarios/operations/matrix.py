"""Run every warehouse exercise locally. Use --pairs for all caller/worker pairs."""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from smoke import HOST, NOTICE, call, exercise, worker

HOSTS = {
    "C": ["./build/native/warehouse-c"],
    "C++": ["./build/native/warehouse-cpp"],
    "Go": ["./go/warehouse"],
    "Java": [
        "java",
        "-cp",
        "java/target/classes:java/target/dependency/*",
        "Warehouse",
    ],
    "Kotlin": [
        "java",
        "-cp",
        "kotlin/target/classes:kotlin/target/dependency/*",
        "WarehouseKt",
    ],
    "Python": ["python/.venv/bin/python", "python/warehouse.py"],
    "Node.js": ["node", "javascript/warehouse.mjs"],
    "Bun": ["bun", "javascript/warehouse.mjs"],
    "C#": ["dotnet", "csharp/bin/Release/net8.0/Operations.dll"],
    "Swift": ["swift/.build/release/Operations"],
}

# These public 3.4.1 packages can serve the worker role. Give the routing
# decision to a peer with the matching API and label each such result.
REPLICA_WORKERS_ONLY = {"Swift"}
RELOAD_WORKERS_ONLY = {"Swift", "C#"}


def run(commands):
    for name, command in commands.items():
        print("Checking", name, flush=True)
        exercise(
            command,
            replicas=commands["Go"] if name in REPLICA_WORKERS_ONLY else None,
            reload=commands["Go"] if name in RELOAD_WORKERS_ONLY else None,
        )
        print("PASS host", name, flush=True)


def pairs(commands):
    work = os.environ.get("COAKKA_SAMPLE_WORK_ROOT", Path(__file__).resolve().parent)
    with TemporaryDirectory(prefix=".warehouse-pairs-", dir=work) as folder:
        root = Path(folder)
        for name, program in commands.items():
            results = []
            with worker(program, root, "A") as a, worker(program, root, "B") as b:
                for index, (source, caller) in enumerate(commands.items(), 1):
                    print("Caller", source, "worker", name, flush=True)
                    call(caller, "client", HOST, a, expect="BIN A")
                    call(caller, "client", HOST, b, expect="BIN B")
                    call(caller, "publish", HOST, a)
                    assert (root / "bin-A.log").read_text().splitlines().count(
                        NOTICE
                    ) == index
                    assert NOTICE not in (root / "bin-B.log").read_text().splitlines()
                    cases = ["client", "publish"]
                    if source not in REPLICA_WORKERS_ONLY:
                        call(caller, "replicas", a, b)
                        cases.append("replicas")
                    if source not in RELOAD_WORKERS_ONLY:
                        call(caller, "reload", a, b)
                        cases.append("reload")
                    results.append((source, cases))
            for source, cases in results:
                print("PASS pair", source, "->", name, *cases, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pairs", action="store_true", help="run just the directed messaging pairs"
    )
    if parser.parse_args().pairs:
        pairs(HOSTS)
    else:
        run(HOSTS)

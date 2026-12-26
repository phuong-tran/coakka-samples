"""Exercise every caller/worker pair and the failure cases on each host."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

from smoke import call, serving

HOSTS = {
    "C": ["./build/stock-c"],
    "C++": ["./build/stock-cpp"],
    "Go": ["./go/stock-go"],
    "Java": [
        "java",
        "-cp",
        "java/target/classes:java/target/dependency/*",
        "StockCheck",
    ],
    "Kotlin": [
        "java",
        "-cp",
        "kotlin/target/classes:kotlin/target/dependency/*",
        "StockCheckKt",
    ],
    "Python": ["python/.venv/bin/python", "python/stock.py"],
    "Node.js": ["node", "javascript/stock.mjs"],
    "Bun": ["bun", "javascript/stock.mjs"],
    "C#": ["dotnet", "csharp/bin/Release/net8.0/StockCheck.dll"],
    "Swift": ["swift/.build/release/StockCheck"],
}


def check_pairs(commands, directory):
    pairs = 0
    for name, worker in commands.items():
        print("Checking", name, flush=True)
        call(worker, "local")
        call(worker, "miss")
        with serving(worker, directory) as port:
            for other, caller in commands.items():
                print(f"{other} -> {name}", flush=True)
                call(caller, "client", port)
                pairs += 1
        # Reuse the port only after observing the worker's clean shutdown.
        call(worker, "unavailable", port)
        with serving(worker, directory, slow=True) as port:
            call(worker, "deadline", port)
    print(
        f"PASS {pairs} caller/worker pairs and {len(commands)} local and failure suites"
    )


if __name__ == "__main__":
    root = os.environ.get("COAKKA_SAMPLE_WORK_ROOT", Path(__file__).resolve().parent)
    with TemporaryDirectory(prefix=".stock-matrix-", dir=root) as workspace:
        check_pairs(HOSTS, Path(workspace))

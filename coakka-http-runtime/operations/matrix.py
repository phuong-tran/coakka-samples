"""Check the ten built HTTP operations programs using one set of fixtures."""

import os
from pathlib import Path

from smoke import exercise, fixtures

SERVERS = {
    "C": ["./build/native/operations-c"],
    "C++": ["./build/native/operations-cpp"],
    "Go": ["./go/operations"],
    "Java": [
        "java",
        "-Djava.library.path=java/target/coakka/native",
        "-cp",
        "java/target/classes:java/target/dependency/*",
        "Operations",
    ],
    "Kotlin": [
        "java",
        "-Djava.library.path=kotlin/target/coakka/native",
        "-cp",
        "kotlin/target/classes:kotlin/target/dependency/*",
        "OperationsKt",
    ],
    "Python": ["python/.venv/bin/python", "python/operations.py"],
    "Node.js": ["node", "javascript/operations.mjs"],
    "Bun": ["bun", "javascript/operations.mjs"],
    "C#": ["dotnet", "csharp/bin/Release/net8.0/Operations.dll"],
    "Swift": ["swift/.build/release/Operations"],
}


def run(servers):
    binary = Path(os.environ.get("COAKKA_INSPECT", ""))
    if not binary.is_file():
        raise SystemExit("Set COAKKA_INSPECT to the Inspect 2.5.0 executable.")
    with fixtures() as root:
        for name, command in servers.items():
            print("Checking", name, flush=True)
            exercise(command, root, binary.resolve())
            print("PASS host", name, flush=True)


if __name__ == "__main__":
    run(SERVERS)

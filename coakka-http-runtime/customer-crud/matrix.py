"""Run the same contract on eleven built apps and reopen one file across hosts."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

from smoke import ROOT, create, exercise_server, request, server

SERVERS = {
    "C": ["./build/customer-c"],
    "C++": ["./build/customer-cpp"],
    "Go": ["./go/customer-go"],
    # Cargo selects the registry crate's native library on macOS and Linux.
    "Rust": ["cargo", "run", "--locked", "--manifest-path", "rust/Cargo.toml", "--"],
    "Java": [
        "java",
        "-Djava.library.path=java/target/coakka/native",
        "-cp",
        "java/target/classes:java/target/dependency/*",
        "CustomerApi",
    ],
    "Kotlin": [
        "java",
        "-Djava.library.path=kotlin/target/coakka/native",
        "-cp",
        "kotlin/target/classes:kotlin/target/dependency/*",
        "CustomerApiKt",
    ],
    "Python": ["python/.venv/bin/python", "python/server.py"],
    "Node.js": ["node", "node/server.mjs"],
    "Bun": ["bun", "node/server.mjs"],
    "C#": ["dotnet", "csharp/bin/Release/net8.0/CustomerApi.dll"],
    "Swift": ["swift/.build/release/CustomerApi"],
}


def check_hosts(commands, directory):
    for name, command in commands.items():
        print("Checking", name, flush=True)
        exercise_server(command, directory)
        print("PASS", name, "memory and SQLite", flush=True)


def check_handoffs(commands, directory):
    # Stop each writer before handing its file to the next language.
    database = directory / "shared.sqlite"
    previous = None
    first = next(iter(commands))
    for name in [*commands, first]:
        with server(commands[name], directory, database=database) as base:
            if previous is not None:
                writer, saved, location = previous
                request(base, "GET", location, 200, expected=saved)
                request(base, "GET", "/customers", 200, expected=[saved])
                request(base, "DELETE", location, 204)
                print(f"PASS SQLite {writer} -> {name}", flush=True)
            if previous is None or name != first:
                saved, location = create(base, f"Cà phê 🍵 {name}")
                previous = name, saved, location


if __name__ == "__main__":
    root = os.environ.get("COAKKA_SAMPLE_WORK_ROOT", ROOT)
    with TemporaryDirectory(prefix=".crud-matrix-", dir=root) as workspace:
        check_hosts(SERVERS, Path(workspace))
        check_handoffs(SERVERS, Path(workspace))

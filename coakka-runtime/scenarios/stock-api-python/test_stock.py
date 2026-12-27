"""Check Python Stock API results and compare selected sibling applications."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import UUID

HERE = Path(__file__).resolve().parent
GO_EXECUTABLE = (
    HERE.parent
    / "stock-api-go"
    / "build"
    / "stock-api-go"
    / ("stock-api-go.exe" if os.name == "nt" else "stock-api-go")
)

PRESSURE = [
    ("HTTP", "tea", 200, "7"),
    ("HTTP", "ink", 404, "unknown"),
    ("HTTP", "tea", 200, "7"),
    ("LOG", 1, 200),
    ("HTTP", "tea", 200, "7"),
    ("LOG", 2, 404),
    ("LOG", 4, 200),
    ("Logger emitted=3 delivered=3 dropped=1",),
]

FAILURES = [
    ("HTTP", "oversized", 413),
    ("HTTP", "tea", 503, "unavailable"),
    ("HTTP", "tea", 200, "7"),
    ("LOG", 1, 503),
    ("LOG", 2, 200),
    ("Logger emitted=2 delivered=2 dropped=0",),
]


def jvm_command(language: str) -> list[str]:
    target = HERE.parent / f"stock-api-{language}" / "target"
    main = {"java": "Stock", "kotlin": "StockKt"}[language]
    classes = target / "classes"
    native = target / "coakka/native"
    if not (classes / f"{main}.class").is_file() or not native.is_dir():
        raise FileNotFoundError(f"Run mvn compile in {target.parent} first")
    classpath = os.pathsep.join((str(classes), str(target / "dependency/*")))
    return ["java", f"-Djava.library.path={native}", "-cp", classpath, main]


def transcript(command: list[str]) -> list[tuple]:
    env = None
    if command[0] == "java" and os.name == "nt":
        # Windows also looks up the bridge's dependent DLLs on PATH.
        native = command[1].removeprefix("-Djava.library.path=")
        env = os.environ.copy()
        env["PATH"] = native + os.pathsep + env.get("PATH", "")
    run = subprocess.run(
        command, capture_output=True, text=True, timeout=15, check=False, env=env
    )
    if run.returncode or run.stderr:
        raise RuntimeError(
            f"{command} exited {run.returncode}\n{run.stdout}{run.stderr}"
        )

    # Number only requests that reached the handler. The 413 has no UUID.
    # The numbers preserve each log's relationship to the original response.
    requests = {}
    events = []
    for line in run.stdout.splitlines():
        if line == "HTTP oversized 413":
            events.append(("HTTP", "oversized", 413))
        elif line.startswith("HTTP "):
            _, sku, status, body, request_id = line.split(" ")
            uuid = UUID(request_id)
            if str(uuid) != request_id or uuid.version != 4 or request_id in requests:
                raise ValueError(f"Invalid or repeated request ID: {request_id}")
            requests[request_id] = len(requests) + 1
            events.append(("HTTP", sku, int(status), body))
        elif line.startswith("LOG "):
            record = json.loads(line.removeprefix("LOG "))
            if (
                record.keys() != {"requestId", "status"}
                or type(record["status"]) is not int
            ):
                raise ValueError(f"Unexpected log record: {record!r}")
            events.append(("LOG", requests[record["requestId"]], record["status"]))
        else:
            events.append((line,))
    return events


def check_stock(
    compare_node: bool,
    compare_csharp: Path | None = None,
    compare_java: bool = False,
    compare_kotlin: bool = False,
    compare_go: Path | None = None,
    *,
    compare_swift: bool = False,
    compare_bun: bool = False,
    compare_rust: bool = False,
    compare_native: bool = False,
) -> None:
    programs = {"Python": [sys.executable, str(HERE / "stock.py")]}
    if compare_node:
        programs["Node.js"] = [
            "node",
            str(HERE.parent / "stock-api-node" / "stock.mjs"),
        ]
    if compare_csharp is not None:
        programs["C#"] = ["dotnet", str(compare_csharp.resolve(strict=True))]

    if compare_java:
        programs["Java"] = jvm_command("java")
    if compare_kotlin:
        programs["Kotlin"] = jvm_command("kotlin")

    if compare_go is not None:
        if not compare_go.is_file():
            raise FileNotFoundError(
                f"Missing {compare_go}. Run bash package.sh in stock-api-go first."
            )
        programs["Go"] = [str(compare_go.resolve(strict=True))]

    if compare_swift:
        swift = HERE.parent / "stock-api-swift/.build/release/Stock"
        if not swift.is_file():
            raise FileNotFoundError("Build the Swift example in release mode first")
        programs["Swift"] = [str(swift)]
    if compare_bun:
        programs["Bun"] = ["bun", str(HERE.parent / "stock-api-bun/stock.mjs")]
    if compare_rust:
        programs["Rust"] = ["bash", str(HERE.parent / "stock-api-rust/run.sh")]
    if compare_native:
        driver = str(HERE.parent / "stock-api-native/run.py")
        programs["C"] = [sys.executable, driver, "c"]
        programs["C++"] = [sys.executable, driver, "cpp"]

    for scenario, args, expected in [
        ("stock, log pressure and recovery", [], PRESSURE),
        ("body limit, missing route and recovery", ["--failures"], FAILURES),
    ]:
        for language, command in programs.items():
            actual = transcript([*command, *args])
            if actual != expected:
                raise AssertionError(
                    f"{language} mismatch for {scenario}\n"
                    f"Expected {expected!r}\nReceived {actual!r}"
                )
        print(f"PASS {', '.join(programs)} {scenario}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--compare-node", action="store_true", help="also run the Node.js example"
    )
    parser.add_argument(
        "--compare-csharp",
        type=Path,
        metavar="PATH_TO_DLL",
        help="also run the built C# example with dotnet",
    )
    parser.add_argument(
        "--compare-java", action="store_true", help="run the built Java sample"
    )
    parser.add_argument(
        "--compare-kotlin", action="store_true", help="run the built Kotlin sample"
    )
    parser.add_argument(
        "--compare-go",
        type=Path,
        metavar="EXECUTABLE",
        nargs="?",
        const=GO_EXECUTABLE,
        help="run the packaged Go example, optionally from another location",
    )
    for name, help_text in (
        ("swift", "run the Swift release executable on Apple silicon"),
        ("bun", "run the Bun sample with its own dependencies"),
        ("rust", "run the Rust sample after prepare.sh"),
        ("native", "run the C and C++ samples after build.sh"),
    ):
        parser.add_argument(f"--compare-{name}", action="store_true", help=help_text)

    groups = parser.add_mutually_exclusive_group()
    groups.add_argument(
        "--compare-six",
        "--compare-all",
        action="store_true",
        help="compare Python, Node.js, C#, Java, Kotlin and Go",
    )
    groups.add_argument(
        "--compare-eleven",
        action="store_true",
        help="run all eleven hosts after setup on macOS ARM64",
    )
    options = parser.parse_args()
    if options.compare_eleven or options.compare_six:
        options.compare_node = options.compare_java = options.compare_kotlin = True
        if options.compare_go is None:
            options.compare_go = GO_EXECUTABLE
        if options.compare_csharp is None:
            options.compare_csharp = (
                HERE.parent / "stock-api-csharp/bin/Release/net8.0/StockApi.dll"
            )
    check_stock(
        options.compare_node,
        options.compare_csharp,
        options.compare_java,
        options.compare_kotlin,
        options.compare_go,
        compare_swift=options.compare_eleven or options.compare_swift,
        compare_bun=options.compare_eleven or options.compare_bun,
        compare_rust=options.compare_eleven or options.compare_rust,
        compare_native=options.compare_eleven or options.compare_native,
    )

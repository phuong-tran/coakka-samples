"""Check the public, version-specific sample index without starting any service."""

import argparse
import ast
import json
import re
import shlex
import sys
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
HTTP = "coakka-http-runtime"
RUNTIME = "coakka-runtime"
MAVEN_GROUP = "io.github.phuong-tran.coakka"
JVM_RUNTIME = (MAVEN_GROUP, "runtime", "3.4.1")
HOSTS = ("C", "C++", "Go", "Java", "Kotlin", "Python", "Node.js", "Bun", "C#", "Swift")
SCENARIOS = {
    "H01": "HTTP/1.1, HTTP/2, HTTP/3 and MultiProtocol",
    "H02": "Customer JSON API and validation",
    "H03": "SQLite persistence across restart",
    "H04": "Static frontend and API",
    "H05": "Upload and download",
    "H06": "SSE, WebSocket and disconnect",
    "H07": "Outbound HTTP and upstream failure",
    "H08": "TLS, client certificates and rotation",
    "H09": "Health, monitoring and Inspect",
    "H10": "Live route updates",
    "H11": "Overload and graceful shutdown",
    "R01": "Local request and reply",
    "R02": "Two processes over TCP",
    "R03": "Caller and worker in different languages",
    "R04": "Application events with a receipt",
    "R05": "Route miss, stopped peer and deadline",
    "R06": "Routing and replicas",
    "R07": "Replacing a route snapshot",
    "R08": "File transfer and integrity",
    "R09": "Stream delivery and cancellation",
    "R10": "Pressure and shutdown diagnostics",
    "R11": "Multi-host deployment",
}

# A role in a larger example is useful, but cannot fill a whole scenario.
LISTENERS = {
    "C": "server.c",
    "C++": "server.cpp",
    "Go": "go/main.go",
    "Java": "Server.java",
    "Kotlin": "Server.kt",
    "Python": "server.py",
    "Node.js": "server.mjs",
    "Bun": "server.mjs",
    "C#": "csharp/Program.cs",
    "Swift": "swift/Sources/Server/main.swift",
}
CUSTOMERS = {
    "C": "native/server.c",
    "C++": "native/server.cpp",
    "Go": "go/main.go",
    "Java": "java/src/main/java/CustomerApi.java",
    "C#": "csharp/Program.cs",
    "Swift": "swift/Sources/CustomerApi/main.swift",
    "Bun": "node/server.mjs",
    "Kotlin": "kotlin/src/main/kotlin/CustomerApi.kt",
    "Node.js": "node/server.mjs",
    "Python": "python/server.py",
}
STOCK = {
    "C": "native/main.c",
    "C++": "native/main.cpp",
    "Go": "go/main.go",
    "Java": "java/src/main/java/StockCheck.java",
    "Kotlin": "kotlin/src/main/kotlin/StockCheck.kt",
    "Python": "python/stock.py",
    "Node.js": "javascript/stock.mjs",
    "Bun": "javascript/stock.mjs",
    "C#": "csharp/Program.cs",
    "Swift": "swift/Sources/StockCheck/StockCheck.swift",
}

HTTP_OPERATIONS = {
    "C": "native/main.c",
    "C++": "native/main.cpp",
    "Go": "go/main.go",
    "Java": "java/src/main/java/Operations.java",
    "Kotlin": "kotlin/src/main/kotlin/Operations.kt",
    "Python": "python/operations.py",
    "Node.js": "javascript/operations.mjs",
    "Bun": "javascript/operations.mjs",
    "C#": "csharp/Program.cs",
    "Swift": "swift/Sources/Operations/main.swift",
}
WAREHOUSE = {
    "C": "native/main.c",
    "C++": "native/main.cpp",
    "Go": "go/main.go",
    "Java": "java/src/main/java/Warehouse.java",
    "Kotlin": "kotlin/src/main/kotlin/Warehouse.kt",
    "Python": "python/warehouse.py",
    "Node.js": "javascript/warehouse.mjs",
    "Bun": "javascript/warehouse.mjs",
    "C#": "csharp/Program.cs",
    "Swift": "swift/Sources/Operations/Operations.swift",
}
# File Lane and Stream Lane exercises, respectively.
LANES = {
    "C": ("native/files.c", "native/streams.c"),
    "C++": ("native/files.c", "native/streams.c"),
    "Go": ("go/files.go", "go/stream.go"),
    "Java": ("java/src/main/java/Transfers.java", "java/src/main/java/Frames.java"),
    "Kotlin": (
        "kotlin/src/main/kotlin/Transfers.kt",
        "kotlin/src/main/kotlin/Frames.kt",
    ),
    "Python": ("python/lanes.py", "python/lanes.py"),
    "Node.js": ("javascript/lanes.mjs", "javascript/lanes.mjs"),
    "Bun": ("javascript/lanes.mjs", "javascript/lanes.mjs"),
    "C#": ("csharp/Files.cs", "csharp/Streams.cs"),
    "Swift": (
        "swift/Sources/Operations/Files.swift",
        "swift/Sources/Operations/Streams.swift",
    ),
}
WORKERS_ONLY = {"R06": {"Swift"}, "R07": {"Swift", "C#"}}


def catalog():
    rows = {code: {} for code in SCENARIOS}

    def include(codes, language, path, status="Source"):
        for code in codes.split():
            if language not in HOSTS or language in rows[code]:
                raise ValueError(f"Invalid or repeated entry for {code} {language}")
            rows[code][language] = status, path

    for language, entry in LISTENERS.items():
        path = f"{HTTP}/protocol-listeners/{entry}"
        include("H01", language, path)
    for language, entry in CUSTOMERS.items():
        include("H02 H03", language, f"{HTTP}/customer-crud/{entry}")
    for language, entry in HTTP_OPERATIONS.items():
        include(
            "H04 H05 H06 H07 H08 H09 H10 H11", language, f"{HTTP}/operations/{entry}"
        )
    for language, entry in STOCK.items():
        include("R01 R02 R03 R05", language, f"{RUNTIME}/scenarios/stock-check/{entry}")
    operations = f"{RUNTIME}/scenarios/operations"
    for language, entry in WAREHOUSE.items():
        path = f"{operations}/{entry}"
        include("R04 R11", language, path)
        for code, workers in WORKERS_ONLY.items():
            include(code, language, path, "Worker" if language in workers else "Source")
        files, streams = LANES[language]
        include("R08 R10", language, f"{operations}/{files}")
        include("R09", language, f"{operations}/{streams}")
    return rows


def check_matrix(directory, name):
    # Read the command table without executing a sample or loading any package.
    matrix = directory / "matrix.py"
    if not (directory / "smoke.py").is_file():
        raise ValueError(f"{directory.name}: missing smoke.py")
    for node in ast.parse(matrix.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(
            isinstance(item, ast.Name) and item.id == name for item in node.targets
        ):
            commands = ast.literal_eval(node.value)
            if set(commands) != set(HOSTS) or len(node.value.keys) != len(HOSTS):
                raise ValueError(f"{directory.name}: expected one command per host")
            if (
                any(not cmd for cmd in commands.values())
                or commands["Node.js"] == commands["Bun"]
            ):
                raise ValueError(
                    f"{directory.name}: missing or repeated launch command"
                )
            return
    raise ValueError(f"{matrix}: missing {name}")


def check_python_examples(root):
    runtime = root / RUNTIME
    logger = root / "coakka-logger"
    requirements = runtime / "scenarios/stock-api-python/requirements.txt"
    runtime_pin = "coakka-runtime-python==3.4.1"
    logger_pin = "coakka-logger==1.2.2"
    imports = {
        runtime_pin: "coakka_v2_connector",
        "coakka-http-runtime-python==2.5.1": "coakka_http",
        logger_pin: "coakka_logger",
    }
    installed = [
        line.strip()
        for line in requirements.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if sorted(installed) != sorted(imports):
        raise ValueError(f"{requirements.relative_to(root)}: expected {list(imports)}")
    for page in (
        requirements.with_name("README.md"),
        root / "docs/common/ai-assistants.md",
    ):
        guide = page.read_text(encoding="utf-8")
        for pin, module in imports.items():
            if f"`{pin}` | `{module}`" not in guide:
                raise ValueError(
                    f"{page.relative_to(root)}: expected {pin} with {module}"
                )

    # Read the install command without executing it. A pin in a comment
    # cannot qualify a launcher that still selects a local wheel.
    for product, lanes, pin in (
        (runtime, ("basic", "deadletter", "hot-reload"), runtime_pin),
        (logger, ("basic", "pressure"), logger_pin),
    ):
        for lane in lanes:
            path = product / "python" / lane / "run.sh"
            script = path.read_text(encoding="utf-8").replace("\\\n", " ")
            calls = []
            for line in script.splitlines():
                words = shlex.split(line, comments=True)
                if "coakka_with_python_package_env" in words:
                    calls.append(
                        words[words.index("coakka_with_python_package_env") + 1 :]
                    )
            if len(calls) != 1 or calls[0][:1] != [pin]:
                raise ValueError(f"{path.relative_to(root)}: expected {pin}")


def check_stock_launcher(directory, helper, *arguments):
    launcher = directory / "run.sh"
    calls = [
        shlex.split(line, comments=True)
        for line in launcher.read_text(encoding="utf-8").splitlines()
        if line.lstrip().startswith("exec ")
    ]
    script = f"$project/../../../scripts/{helper}"
    expected = ["exec", "bash", script, "$project", *arguments, "$@"]
    if calls != [expected]:
        raise ValueError(f"{launcher}: expected {helper} with forwarded arguments")


def check_go_stock(root):
    directory = root / RUNTIME / "scenarios/stock-api-go"
    manifest = directory / "go.mod"
    # Each published module has separate checksums for its archive and go.mod.
    pins = {
        "github.com/phuong-tran/coakka-http-runtime-go/v2 v2.5.1": (
            "h1:cxURUwbIAqUemkzkNkR6BliLpsoQaJ0uNq4Iux7+BlU=",
            "h1:2B9IEEQAK1NX0p5cVjjNvbcWv8EbxIAd6EojXeq1L3E=",
        ),
        "github.com/phuong-tran/coakka-logger-go v1.2.6": (
            "h1:rCdD/Y2fM89yUgNFUy92g3icUH5JXnOmpDFrYjPYQts=",
            "h1:UG6JKsPZtIHnpzFWBc6ce1uG/wZrm0c7sz0hO1Y2bKk=",
        ),
        "github.com/phuong-tran/coakka-runtime-go/v3 v3.4.1": (
            "h1:32YB8qGRNpI1H+LXosrDNDCycJD588CVhmwRzIipFww=",
            "h1:YbxEwaKnLkDglr5ztXvOKWYeUzJV5LCOMa7D6dJj4Po=",
        ),
    }
    # Match this sample's single require block without invoking Go. A replace
    # directive could select local code even if all public pins were present.
    lines = [
        " ".join(line.split())
        for line in manifest.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("//")
    ]
    if (
        lines[:3] != ["module example.com/stock-api-go", "go 1.23", "require ("]
        or lines[-1] != ")"
        or sorted(lines[3:-1]) != sorted(pins)
    ):
        raise ValueError(
            f"{manifest.relative_to(root)}: expected example.com/stock-api-go, "
            f"Go 1.23 and only {list(pins)}"
        )

    sums = directory / "go.sum"
    expected = []
    for pin, (archive, metadata) in pins.items():
        expected.extend([f"{pin} {archive}", f"{pin}/go.mod {metadata}"])
    if sorted(sums.read_text(encoding="utf-8").splitlines()) != sorted(expected):
        raise ValueError(
            f"{sums.relative_to(root)}: expected checksums for {list(pins)}"
        )
    check_stock_launcher(directory, "run-go-http.sh")


def check_csharp_stock(root):
    directory = root / RUNTIME / "scenarios/stock-api-csharp"
    project = directory / "StockApi.csproj"
    pins = {
        "CoAkka.Http.Runtime": "2.5.1",
        "CoAkka.Runtime": "3.4.1",
        "CoAkka.Logger": "1.2.3",
    }
    for page in (directory / "README.md", root / "docs/common/ai-assistants.md"):
        guide = page.read_text(encoding="utf-8")
        for name, version in pins.items():
            namespace = "CoAkka.Http" if name == "CoAkka.Http.Runtime" else name
            if f"| `{name}` {version} | `{namespace}` |" not in guide:
                raise ValueError(
                    f"{page.relative_to(root)}: expected {name} {version} with {namespace}"
                )

    try:
        manifest = ElementTree.fromstring(project.read_text(encoding="utf-8"))
    except ElementTree.ParseError as error:
        raise ValueError(f"{project.relative_to(root)}: {error}") from error
    if manifest.findtext("./PropertyGroup/TargetFramework") != "net8.0":
        raise ValueError(f"{project.relative_to(root)}: expected net8.0")
    if manifest.findtext("./PropertyGroup/RestorePackagesWithLockFile") != "true":
        raise ValueError(f"{project.relative_to(root)}: enable the NuGet lockfile")
    # NuGet treats a bare version as a minimum. The sample pins [version].
    references = [
        (ref.get("Include"), ref.get("Version"))
        for ref in manifest.findall("./ItemGroup/PackageReference")
    ]
    expected = {name: f"[{version}]" for name, version in pins.items()}
    if len(references) != len(pins) or dict(references) != expected:
        raise ValueError(f"{project.relative_to(root)}: expected {expected}")

    lock = directory / "packages.lock.json"
    deps = json.loads(lock.read_text(encoding="utf-8")).get("dependencies", {})
    locked = deps.get("net8.0", {})
    if set(locked) != set(pins):
        raise ValueError(f"{lock.relative_to(root)}: expected {list(pins)} for net8.0")
    for name, version in pins.items():
        entry = locked.get(name, {})
        if (
            entry.get("type") != "Direct"
            or entry.get("requested") != f"[{version}, {version}]"
            or entry.get("resolved") != version
            or not entry.get("contentHash")
        ):
            raise ValueError(
                f"{lock.relative_to(root)}: expected {name} [{version}] with a hash"
            )


def read_pom(path):
    try:
        project = ElementTree.fromstring(path.read_text(encoding="utf-8"))
    except ElementTree.ParseError as error:
        raise ValueError(f"{path}: {error}") from error
    for node in project.iter():
        node.tag = node.tag.removeprefix("{http://maven.apache.org/POM/4.0.0}")
    return project


def coordinates(artifact):
    return tuple(artifact.findtext(key) for key in ("groupId", "artifactId", "version"))


def check_jvm_profiles(project, path):
    # Match the JVM's OS name or family and architecture, not the profile ID.
    expected = {
        (None, "mac", "aarch64"): "macos-aarch64",
        ("Linux", None, "amd64"): "linux-x86_64",
        ("Linux", None, "x86_64"): "linux-x86_64",
        ("Linux", None, "aarch64"): "linux-aarch64",
        (None, "windows", "amd64"): "windows-x86_64",
        (None, "windows", "x86_64"): "windows-x86_64",
        (None, "windows", "aarch64"): "windows-aarch64",
    }
    if project.find("properties/native.classifier") is not None:
        raise ValueError(f"{path}: unexpected default native.classifier")
    for profile in project.findall("profiles/profile"):
        platform = tuple(
            profile.findtext(f"activation/os/{key}")
            for key in ("name", "family", "arch")
        )
        classifier = profile.findtext("properties/native.classifier")
        if platform not in expected or expected.pop(platform) != classifier:
            raise ValueError(f"{path}: unexpected mapping {platform} to {classifier}")
    if expected:
        raise ValueError(f"{path}: missing JVM profiles for {list(expected)}")


def check_jvm_examples(root):
    parent = (root / HTTP / "jvm/pom.xml").resolve()
    project = read_pom(parent)
    http = (MAVEN_GROUP, "coakka-http-runtime-jvm", "${coakka.version}")
    jars = project.findall("dependencies/dependency")
    archives = project.findall(
        "build/plugins/plugin[artifactId='maven-dependency-plugin']"
        "/executions/execution/configuration/artifactItems/artifactItem"
    )
    if (
        project.findtext("properties/coakka.version") != "2.5.1"
        or [coordinates(jar) for jar in jars] != [http]
        or jars[0].findtext("type", "jar") != "jar"
        or jars[0].find("classifier") is not None
        or [coordinates(item) for item in archives] != [http]
        or archives[0].findtext("type") != "zip"
        or archives[0].findtext("classifier") != "${native.classifier}"
    ):
        raise ValueError(f"{parent}: expected HTTP 2.5.1 JAR and platform ZIP")
    check_jvm_profiles(project, parent)

    scenarios = root / RUNTIME / "scenarios"
    for directory, main in (
        (root / HTTP / "protocol-listeners", None),
        (scenarios / "stock-api-java", "Stock"),
        (scenarios / "stock-api-kotlin", "StockKt"),
    ):
        path = directory / "pom.xml"
        child = read_pom(path)
        reference = child.find("parent")
        if (
            reference is None
            or coordinates(reference) != coordinates(project)
            or (directory / reference.findtext("relativePath", "")).resolve() != parent
            or child.find(".//properties/coakka.version") is not None
            or child.find(".//properties/native.classifier") is not None
        ):
            raise ValueError(f"{path}: expected HTTP settings inherited from {parent}")
        pins = [JVM_RUNTIME, (MAVEN_GROUP, "logger", "1.2.2")] if main else []
        deps = [coordinates(dep) for dep in child.findall("dependencies/dependency")]
        if len(deps) != len(pins) or set(deps) != set(pins):
            raise ValueError(f"{path}: expected dependencies {pins}")
        if main:
            check_stock_launcher(directory, "run-jvm-http.sh", main)


def check_sources(root, rows):
    for code, entries in rows.items():
        for language, (_, path) in entries.items():
            source = root / path
            if not source.is_file() or not source.stat().st_size:
                raise ValueError(f"{code} {language}: missing {path}")

    http = root / HTTP
    runtime = root / RUNTIME
    check_python_examples(root)
    check_go_stock(root)
    check_csharp_stock(root)
    check_jvm_examples(root)
    stock = runtime / "scenarios/stock-check"
    check_matrix(http / "customer-crud", "SERVERS")
    check_matrix(stock, "HOSTS")
    desk = http / "operations"
    warehouse = runtime / "scenarios/operations"
    check_matrix(desk, "SERVERS")
    check_matrix(warehouse, "HOSTS")
    for asset in (
        desk / "public/index.html",
        warehouse / "javascript/stream-worker.mjs",
        runtime / "scenarios/stock-api-node/stock.mjs",
        runtime / "scenarios/stock-api-node/stock.test.mjs",
        runtime / "scenarios/stock-api-python/stock.py",
        runtime / "scenarios/stock-api-python/test_stock.py",
        runtime / "scenarios/stock-api-go/main.go",
        runtime / "scenarios/stock-api-go/checks.go",
        runtime / "scenarios/stock-api-go/run.sh",
        runtime / "scenarios/stock-api-go/package.sh",
        runtime / "scenarios/stock-api-csharp/Program.cs",
        runtime / "scenarios/stock-api-csharp/StockApi.cs",
        runtime / "scenarios/stock-api-java/src/main/java/Stock.java",
        runtime / "scenarios/stock-api-kotlin/src/main/kotlin/Stock.kt",
        root / "scripts/run-go-http.sh",
        root / "scripts/run-jvm-http.sh",
        root / "coakka-logger/python/pressure/test_pressure.py",
    ):
        if not asset.is_file() or not asset.stat().st_size:
            raise ValueError(f"Missing {asset.relative_to(root)}")
    matrix = ast.parse((warehouse / "matrix.py").read_text(encoding="utf-8"))
    for code, key in (("R06", "REPLICA_WORKERS_ONLY"), ("R07", "RELOAD_WORKERS_ONLY")):
        roles = [
            ast.literal_eval(node.value)
            for node in matrix.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(target, ast.Name) and target.id == key
                for target in node.targets
            )
        ]
        if roles != [WORKERS_ONLY[code]]:
            raise ValueError(f"{code}: worker roles differ from matrix.py")
    listener_guide = (http / "protocol-listeners/README.md").read_text(encoding="utf-8")
    for pin in (
        "coakka-http-runtime-node@2.5.1",
        "coakka-http-runtime-bun@2.5.1",
        "coakka-http-runtime-python==2.5.1",
        "coakka-http-runtime-jvm:2.5.1",
    ):
        if not re.search(re.escape(pin) + r"(?![.\w+-])", listener_guide):
            raise ValueError(f"H01: expected {pin}")
    checks = {
        desk / "native/CMakeLists.txt": "CoAkkaHttpHost 2.5.0 EXACT",
        desk / "go/go.mod": "github.com/phuong-tran/coakka-http-runtime-go/v2 v2.5.1",
        desk
        / "csharp/Operations.csproj": 'Include="CoAkka.Http.Runtime" Version="[2.5.1]"',
        desk / "swift/Package.swift": 'coakka-http-runtime-swift.git", exact: "2.5.1"',
        desk / "python/requirements.txt": "coakka-http-runtime-python==2.5.1",
        desk / "java/pom.xml": "<coakka.version>2.5.1</coakka.version>",
        desk / "kotlin/pom.xml": "<coakka.version>2.5.1</coakka.version>",
        warehouse / "native/CMakeLists.txt": "CoAkkaRuntimeNativeV2 3.4 EXACT",
        warehouse
        / "csharp/Operations.csproj": 'Include="CoAkka.Runtime" Version="[3.4.1]"',
        warehouse / "swift/Package.swift": 'coakka-runtime-swift.git", exact: "3.4.1"',
        warehouse / "python/requirements.txt": "coakka-runtime-python==3.4.1",
        stock / "native/CMakeLists.txt": "CoAkkaRuntimeNativeV2 3.4 EXACT",
        stock
        / "csharp/StockCheck.csproj": 'Include="CoAkka.Runtime" Version="[3.4.1]"',
        stock / "swift/Package.swift": 'coakka-runtime-swift.git", exact: "3.4.1"',
        stock / "python/requirements.txt": "coakka-runtime-python==3.4.1",
        http / "protocol-listeners/CMakeLists.txt": "CoAkkaHttpHost 2.5.0 EXACT",
        http / "customer-crud/native/CMakeLists.txt": "CoAkkaHttpHost 2.5.0 EXACT",
        http
        / "customer-crud/go/go.mod": "github.com/phuong-tran/coakka-http-runtime-go/v2 v2.5.1",
        http
        / "customer-crud/csharp/CustomerApi.csproj": 'Include="CoAkka.Http.Runtime" Version="[2.5.1]"',
        http
        / "customer-crud/swift/Package.swift": 'coakka-http-runtime-swift.git", exact: "2.5.1"',
        http / "customer-crud/java/pom.xml": "<coakka.version>2.5.1</coakka.version>",
        http
        / "protocol-listeners/go/go.mod": "github.com/phuong-tran/coakka-http-runtime-go/v2 v2.5.1",
        http
        / "protocol-listeners/csharp/Server.csproj": 'Include="CoAkka.Http.Runtime" Version="[2.5.1]"',
        http
        / "protocol-listeners/swift/Package.swift": 'coakka-http-runtime-swift.git", exact: "2.5.1"',
        http / "customer-crud/kotlin/pom.xml": "<coakka.version>2.5.1</coakka.version>",
        http
        / "customer-crud/python/requirements.txt": "coakka-http-runtime-python==2.5.1",
        runtime
        / "csharp/registry-basic/CoAkkaRuntimeFirstRun.csproj": 'Include="CoAkka.Runtime" Version="3.4.1"',
        runtime
        / "jvm/registry-basic/build.gradle.kts": 'io.github.phuong-tran.coakka:runtime:3.4.1"',
        runtime
        / "swift/registry-basic/Package.swift": 'coakka-runtime-swift.git", exact: "3.4.1"',
        runtime / "scripts/sample-metadata.sh": 'COAKKA_RUNTIME_NATIVE_VERSION="3.4"',
    }
    for folder in (
        "go/registry-basic",
        "scenarios/python-inference/go-client",
        "scenarios/stock-check/go",
        "scenarios/operations/go",
    ):
        checks[runtime / folder / "go.mod"] = (
            "github.com/phuong-tran/coakka-runtime-go/v3 v3.4.1"
        )
    for folder in (
        "scenarios/order-quote-node-python",
        "scenarios/python-inference/worker",
    ):
        checks[runtime / folder / "requirements.txt"] = "coakka-runtime-python==3.4.1"
    for path, pin in checks.items():
        if not re.search(
            re.escape(pin) + r"(?![.\w+-])", path.read_text(encoding="utf-8")
        ):
            raise ValueError(f"{path.relative_to(root)}: expected {pin}")

    packages = {
        desk / "javascript": {
            "coakka-http-runtime-node": "2.5.1",
            "coakka-http-runtime-bun": "2.5.1",
        },
        warehouse / "javascript": {
            "coakka-runtime-node": "3.4.1",
            "coakka-runtime-bun": "3.4.1",
        },
        stock / "javascript": {
            "coakka-runtime-node": "3.4.1",
            "coakka-runtime-bun": "3.4.1",
        },
        http / "customer-crud/node": {
            "coakka-http-runtime-node": "2.5.1",
            "coakka-http-runtime-bun": "2.5.1",
        },
    }
    combined = (
        runtime / "scenarios/order-quote-node-python",
        runtime / "scenarios/stock-api-node",
    )
    for directory in combined:
        packages[directory] = {
            "coakka-http-runtime-node": "2.5.1",
            "coakka-logger-node": "1.2.7",
            "coakka-runtime-node": "3.4.1",
        }
    for name in ("node", "bun", "electron"):
        packages[runtime / name / "registry-basic"] = {
            f"coakka-runtime-{name}": "3.4.1"
        }
    for directory, pins in packages.items():
        manifest = directory / "package.json"
        deps = json.loads(manifest.read_text(encoding="utf-8"))["dependencies"]
        lock = directory / "package-lock.json"
        require_lock = directory in (
            *combined,
            stock / "javascript",
            http / "customer-crud/node",
            desk / "javascript",
            warehouse / "javascript",
        )
        locked = (
            json.loads(lock.read_text(encoding="utf-8"))["packages"]
            if require_lock
            else {}
        )
        for package, version in pins.items():
            if deps.get(package) != version:
                raise ValueError(
                    f"{manifest.relative_to(root)}: expected {package}@{version}"
                )

            if (
                require_lock
                and locked.get(f"node_modules/{package}", {}).get("version") != version
            ):
                raise ValueError(
                    f"{lock.relative_to(root)}: expected {package}@{version}"
                )

    for project in (
        warehouse / "java",
        warehouse / "kotlin",
        stock / "java",
        stock / "kotlin",
        runtime / "scenarios/python-inference/jvm-client",
    ):
        pom = project / "pom.xml"
        dependencies = read_pom(pom).findall("dependencies/dependency")
        if JVM_RUNTIME not in map(coordinates, dependencies):
            raise ValueError(f"{pom.relative_to(root)}: expected Runtime 3.4.1")


def render(rows):
    lines = [
        "# Sample coverage by language",
        "",
        "Start with [HTTP Runtime](coakka-http-runtime/README.md) or [Runtime](coakka-runtime/README.md).",
        "For Rust, try the [HTTP server](coakka-http-runtime/rust/registry-basic/README.md),",
        "[local request and reply](coakka-runtime/rust/registry-basic/README.md) or",
        "[Tauri command](coakka-runtime/tauri/registry-basic/README.md) from crates.io.",
        "These first runs are separate from the cross-language exercises below.",
        "",
        "Each row describes one exercise. **Source** opens its entry point. A named role",
        "or feature covers only that part of the exercise. A dash means the catalog has",
        "no current example for the full exercise. It says nothing about API support.",
        "This is a source inventory. A link does not certify execution on any platform.",
        "",
    ]
    for prefix, title in (
        ("H", "HTTP Runtime 2.5.1 · SDK 2.5.0"),
        ("R", "Runtime 3.4.1 · Core 3.4"),
    ):
        lines += [
            f"## {title}",
            "",
            "| ID | Exercise | " + " | ".join(HOSTS) + " |",
            "| --- | --- |" + " --- |" * len(HOSTS),
        ]
        for code, description in SCENARIOS.items():
            if code.startswith(prefix):
                cells = [code, description]
                for host in HOSTS:
                    entry = rows[code].get(host)
                    cells.append(f"[{entry[0]}]({entry[1]})" if entry else "—")
                lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    lines += [
        "**Worker** means that the host serves both bins and Go runs the routing commands.",
        "Swift needs this for R06 and R07, C# for R07. R04 sends a stock change as an",
        "application request with a receipt. The native one-way EVENT envelope is separate.",
        "R11 accepts explicit host addresses. The automated check uses loopback.",
        "",
        "## Run a complete application",
        "",
        "- [Customer CRUD](coakka-http-runtime/customer-crud/README.md) uses the same HTTP checks in memory and after a SQLite restart.",
        "- [HTTP file desk](coakka-http-runtime/operations/README.md) serves a frontend and binary data. Try streaming, credential rotation, Inspect and recovery under load.",
        "- [Warehouse](coakka-runtime/scenarios/operations/README.md) routes stock changes, switches replicas and moves files and frames.",
        "- [Stock check](coakka-runtime/scenarios/stock-check/README.md) lets any host act as the caller or worker. Check both directions and failure outcomes.",
        "- Stock API combines HTTP Runtime, Runtime and Logger in one process. Run [Java](coakka-runtime/scenarios/stock-api-java/README.md), [Kotlin](coakka-runtime/scenarios/stock-api-kotlin/README.md), [Python](coakka-runtime/scenarios/stock-api-python/README.md), [Node.js](coakka-runtime/scenarios/stock-api-node/README.md), [C#](coakka-runtime/scenarios/stock-api-csharp/README.md) or [Go](coakka-runtime/scenarios/stock-api-go/README.md). [Compare all six languages](coakka-runtime/scenarios/stock-api-python/README.md#compare-all-six-languages) to check four replies, three log records, body rejection and recovery after a missing route.",
        "- [Checkout](coakka-runtime/scenarios/order-quote-node-python/README.md) connects Node.js and Python. Choose the checkout API to add HTTP Runtime and Logger.",
        "- [Classification](coakka-runtime/scenarios/python-inference/README.md) includes a Go or Kotlin caller, a Python worker and a deadline test.",
        "- [Camera](coakka-runtime/demos/rpi-camera/README.md) combines native streaming with a browser UI and needs Raspberry Pi hardware.",
        "",
        "## Scope and checks",
        "",
        "Node.js and Bun are separate hosts even when they share JavaScript or TypeScript source.",
        "The [desktop, framework and version-specific examples](coakka-runtime/README.md) have",
        "their own requirements. Historical exercises and private package checks stay",
        "outside these tables. Only the public API of each released package applies.",
        "",
        "With Python 3.11+, run `bash run.sh coverage --check` from the repository root to validate the index.",
        "Use `bash run.sh coverage --require H01 H02 H03 R01 R02 R03 R05` to report every missing host in",
        "those exercises. This stricter check also rejects partial entries.",
        "Follow the build and matrix instructions in each application guide to exercise live services.",
        "",
    ]
    return "\n".join(lines)


def gaps(rows, codes):
    return [
        f"{code} {host}"
        for code in codes
        for host in HOSTS
        if rows[code].get(host, ("Missing", ""))[0] != "Source"
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--markdown", action="store_true")
    group.add_argument("--require", nargs="+", choices=SCENARIOS)
    args = parser.parse_args()
    rows = catalog()
    check_sources(ROOT, rows)
    report = render(rows)
    if args.markdown:
        print(report, end="")
        return 0
    if report != (ROOT / "SCENARIOS.md").read_text(encoding="utf-8"):
        raise ValueError("SCENARIOS.md is out of date")
    if args.require:
        missing = gaps(rows, args.require)
        if missing:
            print("Missing full examples: " + ", ".join(missing), file=sys.stderr)
            return 1
    if not args.check:
        for code in args.require or SCENARIOS:
            full = len(HOSTS) - len(gaps(rows, [code]))
            partial = len(rows[code]) - full
            print(
                f"{code} {SCENARIOS[code]}: {full}/{len(HOSTS)} full examples, {partial} partial"
            )
    print(
        f"Checked {len(rows)} scenarios across {len(HOSTS)} hosts. No services started."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(str(error))

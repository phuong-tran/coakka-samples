"""Cold dispatcher regression: product ownership, argument handoff and CWD independence."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class ProductLayoutControls(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(
            prefix="product-layout-", dir=os.environ["COAKKA_DOC_TEST_ROOT"]
        )
        self.addCleanup(self.temporary.cleanup)
        self.work = Path(self.temporary.name)
        self.repo = self.work / "repository"
        self.cwd = self.work / "unrelated"
        self.cwd.mkdir()
        for name in (
            "run.sh",
            "scripts/sample-utils.sh",
            "scripts/sample-metadata.sh",
            "coakka-http-runtime/run.sh",
            "coakka-http-runtime/protocol-listeners/swift/run.sh",
            "coakka-http-runtime/protocol-listeners/swift/Package.swift",
            "coakka-http-runtime/protocol-listeners/swift/Sources/Server/main.swift",
            "scripts/run-jvm-http.sh",
            "scripts/run-go-http.sh",
            "scripts/install-go-http-sdk.sh",
            "scripts/go-http-sdk.sha256",
            "coakka-runtime/run.sh",
            "coakka-runtime/run-all.sh",
            "coakka-runtime/scripts/sample-metadata.sh",
            "coakka-runtime/jvm/registry-basic/run.sh",
            "coakka-runtime/go/registry-basic/run.sh",
            "coakka-runtime/swift/registry-basic/run.sh",
            "coakka-runtime/csharp/registry-basic/run.sh",
            "coakka-logger/run.sh",
            "coakka-logger/scripts/sample-metadata.sh",
        ):
            destination = self.repo / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / name, destination)
        for name in (
            "coakka-runtime/rust/registry-basic",
            "coakka-runtime/tauri/registry-basic",
            "coakka-runtime/csharp/basic",
            "coakka-http-runtime/kotlin",
            "coakka-http-runtime/go",
            "coakka-http-runtime/c",
            "coakka-http-runtime/cpp",
            "coakka-http-runtime/python",
            "coakka-http-runtime/typescript",
            "coakka-http-runtime/protocol-listeners",
            "coakka-runtime/go/basic",
            "coakka-runtime/go/deadletter",
            "coakka-runtime/go/replica-file-fanout",
            "coakka-logger/go/basic",
            "coakka-logger/go/pressure",
            "coakka-runtime/jvm/basic",
            "coakka-runtime/jvm/java-basic",
            "coakka-runtime/jvm/deadletter",
            "coakka-runtime/jvm/java-deadletter",
            "coakka-logger/jvm/basic",
            "coakka-logger/jvm/java-basic",
            "coakka-logger/jvm/pressure",
            "coakka-logger/jvm/java-pressure",
            "coakka-http-runtime/rust/registry-basic",
            "coakka-runtime/rust/basic",
            "coakka-runtime/tauri/intent-command",
            "coakka-runtime/node/basic",
            "coakka-runtime/swift/basic",
            "coakka-runtime/bun/basic",
            "coakka-runtime/electron/basic",
            "coakka-runtime/node/registry-basic",
            "coakka-runtime/bun/registry-basic",
            "coakka-runtime/python/registry-basic",
            "coakka-runtime/electron/registry-basic",
            "coakka-logger/node/basic",
            "coakka-runtime/tools/coakka-client",
            "coakka-runtime/tools/coakka-runtime-inspect",
            "coakka-runtime/addons/artifact-publisher-https/native",
            "coakka-runtime/containers/node-python",
        ):
            directory = self.repo / name
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "run.sh").write_text(
                "#!/usr/bin/env bash\nprintf '%s\\n' '" + name + '\' "$@"\n'
            )

        # Record the exact project and arguments without downloading a toolchain.
        gradlew = self.repo / "gradlew"
        gradlew.write_text('#!/usr/bin/env bash\npwd -P\nprintf "%s\\n" "$@"\n')
        gradlew.chmod(0o755)
        (self.repo / "coakka-http-runtime/protocol-listeners/go").mkdir(parents=True)
        self.sdk = self.cwd / "http sdk"
        self.stub_command("go", 'pwd -P\nprintf "%s\\n" "$@"')
        self.stub_command("uname", "echo Linux")
        self.java_home = self.work / "test JDK"
        (self.java_home / "bin").mkdir(parents=True)
        self.stub_command("mvn", 'pwd -P\nprintf "%s\\n" mvn "$@"')
        self.stub_command("java", 'echo "Unexpected java from PATH" >&2\nexit 71')
        self.stub_command("test JDK/bin/java", 'printf "%s\\n" java "$@"')
        publish_entry = (
            self.work / "coakka-publish/coakka-runtime/coakka-runtime-test/run.sh"
        )
        publish_entry.parent.mkdir(parents=True)
        publish_entry.write_text(
            "#!/usr/bin/env bash\nprintf '%s\n' 'coakka-runtime/coakka-runtime-test' \"$@\"\n"
        )

    def stub_command(self, name: str, body: str) -> None:
        path = self.work / name
        path.write_text(f"#!/usr/bin/env bash\n{body}\n")
        path.chmod(0o755)

    def run_entry(self, *args: str) -> subprocess.CompletedProcess[str]:
        # A caller's real checkout must never replace this test's stub runner.
        env = os.environ.copy()
        env.pop("COAKKA_PUBLISH_ROOT", None)
        env.pop("COAKKA_HTTP_SWIFT_PACKAGE", None)
        env.pop("SDKROOT", None)
        env["COAKKA_HTTP_SDK"] = self.sdk.name
        env["JAVA_HOME"] = str(self.java_home.resolve())
        env["PATH"] = str(self.work.resolve()) + os.pathsep + env["PATH"]
        return subprocess.run(
            ["bash", str(self.repo / "run.sh"), *args],
            cwd=self.cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    def test_full_products_and_semantic_selectors(self) -> None:
        for product, alias in (
            ("coakka-runtime", "runtime"),
            ("coakka-logger", "logger"),
        ):
            for selector in (product, alias):
                for args in ((selector, "node", "basic"), (selector + "/node/basic",)):
                    with self.subTest(args=args):
                        result = self.run_entry(*args)
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(
                            result.stdout.splitlines(), [product + "/node/basic"]
                        )

    def test_swift_runtime_and_http_use_their_own_swiftpm_projects(self) -> None:
        self.stub_command("uname", "echo Darwin")
        self.stub_command("swift", 'pwd -P\nprintf "%s\\n" "$@"')
        runtime = self.repo.resolve() / "coakka-runtime/swift/registry-basic"
        for command in (
            ("coakka-runtime", "swift"),
            ("coakka-runtime", "swift", "registry-basic"),
            ("coakka-runtime/swift/registry-basic",),
        ):
            with self.subTest(command=command):
                result = self.run_entry(*command)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    result.stdout.splitlines(),
                    [
                        str(runtime),
                        "run",
                        "--scratch-path",
                        "build",
                        "--force-resolved-versions",
                        "-c",
                        "release",
                        "CoAkkaFirstRun",
                    ],
                )
        project = self.repo.resolve() / "coakka-http-runtime/protocol-listeners/swift"
        result = self.run_entry("coakka-http-runtime", "swift")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [str(project / "build"), "run", "Server", "http1"],
        )
        self.assertEqual(
            (project / "Package.swift").read_bytes(),
            (project / "build/Package.swift").read_bytes(),
        )

    def test_runtime_public_defaults_and_explicit_candidates(self) -> None:
        for language in ("bun", "node", "python", "electron"):
            path = f"coakka-runtime/{language}/registry-basic"
            for command in (
                ("coakka-runtime", language),
                ("runtime", language, "registry-basic"),
                (path,),
            ):
                with self.subTest(command=command):
                    result = self.run_entry(*command)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.splitlines(), [path])
        quickstart = self.run_entry("quickstart")
        self.assertEqual(quickstart.returncode, 0, quickstart.stderr)
        self.assertEqual(
            quickstart.stdout.splitlines(), ["coakka-runtime/python/registry-basic"]
        )
        for language in ("swift", "node", "bun", "electron"):
            explicit = self.run_entry("coakka-runtime", language, "basic")
            self.assertEqual(explicit.returncode, 0, explicit.stderr)
            self.assertEqual(
                explicit.stdout.splitlines(), [f"coakka-runtime/{language}/basic"]
            )

    def test_logger_default_and_pressure_selection(self) -> None:
        paired = ("swift", "node", "bun", "python", "rust", "native", "csharp")
        for language in (*paired, "electron", "tauri", "zig", "mojo"):
            for sample in ("basic", "pressure"):
                if sample == "pressure" and language not in paired:
                    continue
                path = f"coakka-logger/{language}/{sample}"
                entry = self.repo / path / "run.sh"
                entry.parent.mkdir(parents=True, exist_ok=True)
                entry.write_text(
                    f'echo {path}\nfor arg in "$@"; do echo "$arg"; done\n'
                )
                selectors = (
                    [language, "c", "cpp"] if language == "native" else [language]
                )
                for selector in selectors:
                    args = ["coakka-logger", selector]
                    if sample == "pressure":
                        args.append(sample)
                    with self.subTest(args=args):
                        result = self.run_entry(*args)
                        self.assertEqual(result.returncode, 0, result.stderr)
                        expected = [path] if selector == language else [path, selector]
                        self.assertEqual(result.stdout.splitlines(), expected)

    def test_runtime_archive_defaults_and_native_aliases(self) -> None:
        for language in ("native", "zig", "mojo"):
            path = f"coakka-runtime/{language}/basic"
            entry = self.repo / path / "run.sh"
            entry.parent.mkdir(parents=True)
            entry.write_text(f"echo {path}\n")
            selectors = [language, "c", "cpp"] if language == "native" else [language]
            for selector in selectors:
                with self.subTest(selector=selector):
                    result = self.run_entry("coakka-runtime", selector)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.splitlines(), [path])

    def test_public_http_listeners_and_relative_certificates(self) -> None:
        self.stub_command("uname", "echo Darwin")
        self.stub_command("swift", 'printf "%s\\n" "$@"')
        self.stub_command("dotnet", 'printf "%s\\n" "$@"')
        certs = self.cwd / "test certificates"
        certs.mkdir()
        for language in ("node", "bun", "python", "csharp", "swift", "c", "cpp"):
            for mode in ("", "multi"):
                args = ["coakka-http-runtime", language]
                if mode:
                    args += [mode, certs.name]
                with self.subTest(args=args):
                    result = self.run_entry(*args)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    expected = [mode, str(certs.resolve())] if mode else ["http1"]
                    if language == "swift":
                        expected = ["run", "Server", *expected]
                    elif language == "csharp":
                        expected = ["run", "--project", "csharp", "--", *expected]
                    else:
                        if not mode:
                            expected.append(".")
                        expected = [
                            "coakka-http-runtime/protocol-listeners",
                            language,
                            *expected,
                        ]
                    self.assertEqual(result.stdout.splitlines(), expected)

    def test_explicit_http_archive_commands_keep_their_own_launchers(self) -> None:
        for language, command in (
            ("c", "smoke"),
            ("c", "host-server"),
            ("cpp", "outbound"),
            ("python", "check"),
            ("python", "adverse-smoke"),
            ("typescript", "smoke"),
            ("typescript", "http2-bun"),
        ):
            with self.subTest(language=language, command=command):
                result = self.run_entry("coakka-http-runtime", language, command)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    result.stdout.splitlines(),
                    [f"coakka-http-runtime/{language}", command],
                )

    def test_invalid_language_options_do_not_start_a_runner(self) -> None:
        for command in (
            ("coakka-runtime", "node", "basic", "extra"),
            ("coakka-runtime", "cpp", "pressure"),
            ("coakka-logger", "swift", "pressure", "extra"),
            ("coakka-logger", "electron", "pressure"),
            ("coakka-http-runtime", "swift", "http3"),
            ("coakka-http-runtime", "node", "smoke"),
            ("coakka-http-runtime", "c", "smoke", "extra"),
            ("coakka-http-runtime", "typescript"),
        ):
            with self.subTest(command=command):
                result = self.run_entry(*command)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_javascript_first_runs_stop_on_install_failure(self) -> None:
        self.stub_command("npm", '[[ "$1" == ci ]] && exit 39\necho "unexpected start"')
        self.stub_command("node", 'echo "unexpected start"')
        self.stub_command(
            "bun",
            '[[ "$1" == install && "$2" == --frozen-lockfile ]] && exit 39\necho "unexpected start"',
        )
        for host in ("node", "bun", "electron"):
            project = Path("coakka-runtime") / host / "registry-basic"
            for source in (REPO / project).iterdir():
                if source.is_file() and source.suffix != ".md":
                    shutil.copyfile(source, self.repo / project / source.name)
            with self.subTest(host=host):
                result = self.run_entry("coakka-runtime", host)
                self.assertEqual(result.returncode, 39, result.stderr)
                self.assertEqual(result.stdout, "")

    def test_python_setup_failure_cleans_the_selected_temporary_root(self) -> None:
        scratch = self.work / "reader's scratch"
        scratch.mkdir()
        self.stub_command(
            "python", '[[ "$3" == --help ]] && exit 0\necho "$3"\nexit 41'
        )
        result = subprocess.run(
            ["bash", str(REPO / "run.sh"), "coakka-runtime", "python"],
            cwd=self.cwd,
            env=dict(
                os.environ, TMPDIR=str(scratch), COAKKA_PYTHON=str(self.work / "python")
            ),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(result.returncode, 41, result.stderr)
        self.assertEqual(Path(result.stdout.strip()).parent.parent, scratch.resolve())
        self.assertEqual(list(scratch.iterdir()), [])

    def test_registry_first_rust_examples(self) -> None:
        for product, language in (
            ("coakka-runtime", "rust"),
            ("coakka-runtime", "tauri"),
            ("coakka-http-runtime", "rust"),
        ):
            path = f"{product}/{language}/registry-basic"
            for args in (
                (product, language),
                (product, language, "registry-basic"),
                (path,),
            ):
                with self.subTest(args=args):
                    result = self.run_entry(*args)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.splitlines(), [path])
            self.assertNotEqual(
                self.run_entry(product, language, "missing").returncode, 0
            )

    def test_go_doctor_checks_runtime_patch_floor(self) -> None:
        # Keep the doctor's other toolchain probes offline and independent of the host.
        tools = self.work / "doctor-tools"
        tools.mkdir()
        for utility in ("bash", "cat", "dirname", "head", "sed"):
            (tools / utility).symlink_to(shutil.which(utility))
        for version, platform, warning in (
            ("1.22.11", "darwin/arm64", "1.22.12"),
            ("1.22.12", "darwin/arm64", ""),
            ("1.25.4", "windows/arm64", "1.25.5"),
            ("1.25.5", "windows/arm64", ""),
        ):
            with self.subTest(version=version, platform=platform):
                self.stub_command(
                    "doctor-tools/go", f"echo go version go{version} {platform}"
                )
                result = subprocess.run(
                    ["bash", str(REPO / "run.sh"), "doctor"],
                    env={
                        "PATH": str(tools),
                        "COAKKA_PUBLISH_ROOT": str(self.cwd / "absent"),
                    },
                    cwd=self.cwd,
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=10,
                )
                warnings = [
                    row
                    for row in result.stdout.splitlines()
                    if row.startswith("[warn]") and "Runtime v3" in row
                ]
                if warning:
                    self.assertIn(f"expect {warning} or newer", "\n".join(warnings))
                else:
                    self.assertEqual(warnings, [])

    def test_go_runtime_uses_public_module_and_selected_macos_sdk(self) -> None:
        path = "coakka-runtime/go/registry-basic"
        self.stub_command("uname", "echo Darwin")
        self.stub_command("xcrun", 'echo "/test Xcode/macOS.sdk"')
        self.stub_command(
            "go", 'pwd -P\nprintf "%s\\n" "$@" "$SDKROOT" "$GOWORK" "$CGO_ENABLED"'
        )
        for args in (
            ("coakka-runtime", "go"),
            ("coakka-runtime", "go", "registry-basic"),
            (path,),
        ):
            with self.subTest(args=args):
                result = self.run_entry(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    result.stdout.splitlines(),
                    [
                        str(self.repo.resolve() / path),
                        "run",
                        "-mod=readonly",
                        ".",
                        "/test Xcode/macOS.sdk",
                        "off",
                        "1",
                    ],
                )

    def test_go_sdk_refuses_bad_archives_before_unpacking(self) -> None:
        self.stub_command(
            "go", 'case "$2" in GOOS) echo darwin ;; GOARCH) echo arm64 ;; esac'
        )
        self.stub_command(
            "curl",
            'while [[ $# -gt 0 && "$1" != -o ]]; do shift; done\n'
            'printf "modified archive" > "$2"',
        )
        self.stub_command("tar", 'touch "$EXTRACTION_STARTED"; exit 51')
        marker = self.work / "unexpected extraction"
        env = dict(
            os.environ,
            PATH=str(self.work) + os.pathsep + os.environ["PATH"],
            EXTRACTION_STARTED=str(marker),
        )
        script = self.repo / "scripts/install-go-http-sdk.sh"
        dest = self.cwd / "new sdk"
        result = subprocess.run(
            ["bash", str(script), str(dest)],
            cwd=self.cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(
            "coakka-http-runtime-native-2.5.0-macos-aarch64.tar.gz",
            result.stdout + result.stderr,
        )
        self.assertFalse(marker.exists())
        self.assertFalse(dest.exists())
        self.assertEqual(list(self.cwd.glob(".coakka-http-sdk.*")), [])

    def test_go_runtime_batch_skips_private_examples(self) -> None:
        for name in (
            "python/basic",
            "python/deadletter",
            "python/hot-reload",
            "node/deadletter",
        ):
            directory = self.repo / "coakka-runtime" / name
            directory.mkdir(parents=True)
            (directory / "run.sh").write_text("exit 0\n")
        (self.repo / "coakka-runtime/csharp/registry-basic/run.sh").write_text(
            "exit 42\n"
        )
        result = self.run_entry("coakka-runtime", "all")
        self.assertEqual(result.returncode, 42, result.stderr)
        self.assertIn("coakka-runtime/node/registry-basic", result.stdout)
        self.assertNotIn("coakka-runtime/node/basic", result.stdout)
        self.assertIn(
            str(self.repo.resolve() / "coakka-runtime/go/registry-basic"), result.stdout
        )
        for name in ("basic", "deadletter", "replica-file-fanout"):
            path = f"coakka-runtime/go/{name}"
            self.assertNotIn(path, result.stdout)
            explicit = self.run_entry("coakka-runtime", "go", name)
            self.assertEqual(explicit.returncode, 0, explicit.stderr)
            self.assertEqual(explicit.stdout.splitlines(), [path])

    def test_go_logger_defaults_to_basic_and_accepts_pressure(self) -> None:
        for sample in ("basic", "pressure"):
            path = f"coakka-logger/go/{sample}"
            commands = [("coakka-logger", "go", sample), (path,)]
            if sample == "basic":
                commands.append(("coakka-logger", "go"))
            for args in commands:
                with self.subTest(args=args):
                    result = self.run_entry(*args)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.splitlines(), [path])

    def make_go_sdk(self) -> None:
        header = self.sdk / "include/coakka/http/host.h"
        header.parent.mkdir(parents=True)
        header.touch()
        (self.sdk / "lib").mkdir()

    def test_go_http_preserves_sdk_and_certificate_paths(self) -> None:
        self.make_go_sdk()
        self.stub_command("uname", "echo Linux")
        self.stub_command(
            "go",
            r"""pwd -P
printf "%s\n" "$@" "$CGO_CFLAGS" "$CGO_LDFLAGS"
cat > build/local-go-sample <<'EOF'
#!/usr/bin/env bash
printf "%s\n" "$@"
EOF
chmod +x build/local-go-sample""",
        )
        certificates = self.cwd / "test certificates"
        certificates.mkdir()
        sdk = self.sdk.resolve()
        project = self.repo.resolve() / "coakka-http-runtime/protocol-listeners/go"
        for mode in ("", "http1", "http2", "http3", "multi"):
            args = ["coakka-http-runtime", "go"]
            directory = "."
            if mode:
                args.append(mode)
            if mode in ("http2", "http3", "multi"):
                args.append(certificates.name)
                directory = str(certificates.resolve())
            with self.subTest(args=args):
                result = self.run_entry(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    result.stdout.splitlines(),
                    [
                        str(project),
                        "build",
                        "-mod=readonly",
                        "-ldflags",
                        f'-r "{sdk}/lib"',
                        "-o",
                        "build/local-go-sample",
                        ".",
                        f'"-I{sdk}/include"',
                        f'"-L{sdk}/lib"',
                        mode or "http1",
                        directory,
                    ],
                )

    def test_go_http_windows_uses_sdk_bin_for_dlls(self) -> None:
        self.make_go_sdk()
        self.stub_command("uname", "echo MINGW64_NT")
        self.stub_command("cygpath", 'echo "C:/http sdk"')
        self.stub_command(
            "go",
            r"""printf "%s\n" "${PATH%%:*}" "$CGO_CFLAGS" "$CGO_LDFLAGS"
printf '#!/usr/bin/env bash\nexit 0\n' > build/local-go-sample.exe
chmod +x build/local-go-sample.exe""",
        )
        result = self.run_entry("coakka-http-runtime/go")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                str(self.sdk.resolve() / "bin"),
                '"-IC:/http sdk/include"',
                '"-LC:/http sdk/lib"',
            ],
        )

    def test_go_http_does_not_start_a_previous_binary_on_build_error(self) -> None:
        self.make_go_sdk()
        self.stub_command("go", "exit 27")
        (self.repo / "coakka-http-runtime/protocol-listeners/go/build").mkdir()
        self.stub_command(
            "repository/coakka-http-runtime/protocol-listeners/go/build/local-go-sample",
            "echo stale",
        )
        result = self.run_entry("coakka-http-runtime", "go")
        self.assertEqual(result.returncode, 27, result.stderr)
        self.assertNotIn("stale", result.stdout)

    def test_go_http_archive_commands_still_use_historical_runner(self) -> None:
        for command in (
            "check",
            "smoke",
            "run",
            "adverse-smoke",
            "security-smoke",
            "tuning-smoke",
        ):
            with self.subTest(command=command):
                result = self.run_entry("coakka-http-runtime", "go", command)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    result.stdout.splitlines(), ["coakka-http-runtime/go", command]
                )

    def test_go_missing_sdk_and_invalid_selectors_fail_before_launch(self) -> None:
        result = self.run_entry("coakka-http-runtime", "go")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("COAKKA_HTTP_SDK", result.stderr)
        self.assertEqual(result.stdout, "")
        self.make_go_sdk()
        for args in (
            ("coakka-runtime", "go", "missing"),
            ("coakka-runtime", "go", "registry-basic", "extra"),
            ("coakka-logger", "go", "missing"),
            ("coakka-logger", "go", "pressure", "extra"),
            ("coakka-http-runtime", "go", "java-smoke"),
            ("coakka-http-runtime", "go", "smoke", "extra"),
            ("coakka-http-runtime", "go", "http1", "extra"),
            ("coakka-http-runtime", "go", "http2"),
            ("coakka-http-runtime", "go", "http3", "missing"),
            ("coakka-http-runtime", "go", "multi"),
        ):
            with self.subTest(args=args):
                result = self.run_entry(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_runtime_jvm_uses_standalone_maven_central_project(self) -> None:
        project = "coakka-runtime/jvm/registry-basic"
        for language, task in (("java", "runJava"), ("kotlin", "run"), ("jvm", "run")):
            for args in (
                ("coakka-runtime", language),
                ("coakka-runtime", language, "registry-basic"),
                (f"coakka-runtime/{language}",),
            ):
                with self.subTest(args=args):
                    result = self.run_entry(*args)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(
                        result.stdout.splitlines(),
                        [str(self.repo.resolve()), "-p", project, task],
                    )
        result = self.run_entry(project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(), [str(self.repo.resolve()), "-p", project, "run"]
        )

    def test_runtime_batch_uses_the_two_published_jvm_examples(self) -> None:
        # Stop at the first non-JVM entry, without installing another language.
        after_jvm = self.repo / "coakka-runtime/python/basic"
        after_jvm.mkdir(parents=True)
        (after_jvm / "run.sh").write_text("exit 42\n")
        result = self.run_entry("coakka-runtime", "all")
        self.assertEqual(result.returncode, 42, result.stderr)
        calls = [
            line
            for line in result.stdout.splitlines()
            if not line.startswith("[runtime/run-all]")
        ]
        project = [str(self.repo.resolve()), "-p", "coakka-runtime/jvm/registry-basic"]
        self.assertEqual(calls, [*project, "run", *project, "runJava"])

    def test_runtime_jvm_candidate_requires_explicit_selection(self) -> None:
        for sample in ("basic", "java-basic", "deadletter", "java-deadletter"):
            with self.subTest(sample=sample):
                result = self.run_entry("coakka-runtime", "jvm", sample)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    result.stdout.splitlines(), [f"coakka-runtime/jvm/{sample}"]
                )

    def test_jvm_logger_language_selects_basic_or_pressure(self) -> None:
        for language, prefix in (("java", "java-"), ("kotlin", "")):
            for sample in ("basic", "pressure"):
                expected = f"coakka-logger/jvm/{prefix}{sample}"
                commands = [("coakka-logger", language, sample), (expected,)]
                if sample == "basic":
                    commands.append(("coakka-logger", language))
                for args in commands:
                    with self.subTest(args=args):
                        result = self.run_entry(*args)
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(result.stdout.splitlines(), [expected])

    def test_http_jvm_selects_main_and_preserves_certificate_path(self) -> None:
        project = str(self.repo.resolve() / "coakka-http-runtime/protocol-listeners")
        self.stub_command("uname", "echo Linux")
        expected = [
            project,
            "mvn",
            "-q",
            "compile",
            "java",
            "-Djava.library.path=target/coakka/native",
            "-cp",
            "target/classes:target/dependency/*",
        ]
        certificates = self.cwd / "example certificates"
        certificates.mkdir()
        for language, main in (("java", "Server"), ("kotlin", "ServerKt")):
            for mode in ("", "http1", "http2", "http3", "multi"):
                args = ["coakka-http-runtime", language]
                directory = "."
                if mode:
                    args.append(mode)
                if mode in ("http2", "http3", "multi"):
                    args.append(certificates.name)
                    directory = str(certificates.resolve())
                with self.subTest(args=args):
                    result = self.run_entry(*args)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(
                        result.stdout.splitlines(),
                        [*expected, main, mode or "http1", directory],
                    )

    def test_http_jvm_does_not_run_stale_classes_after_compile_failure(self) -> None:
        self.stub_command("mvn", "exit 27")
        result = self.run_entry("coakka-http-runtime", "java")
        self.assertEqual(result.returncode, 27, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_http_jvm_windows_classpath_and_native_search_path(self) -> None:
        self.stub_command("uname", "echo MINGW64_NT")
        self.stub_command("test JDK/bin/java", 'printf "%s\\n" "${PATH%%:*}" "$@"')
        result = self.run_entry("coakka-http-runtime", "kotlin")
        self.assertEqual(result.returncode, 0, result.stderr)
        project = self.repo.resolve() / "coakka-http-runtime/protocol-listeners"
        self.assertEqual(
            result.stdout.splitlines(),
            [
                str(project),
                "mvn",
                "-q",
                "compile",
                str(project / "target/coakka/native"),
                "-Djava.library.path=target/coakka/native",
                "-cp",
                "target/classes;target/dependency/*",
                "ServerKt",
                "http1",
                ".",
            ],
        )

    def test_http_kotlin_archive_commands_still_use_historical_runner(self) -> None:
        for command in (
            "check",
            "smoke",
            "security-smoke",
            "run",
            "java-smoke",
            "adverse-smoke",
            "tuning-smoke",
        ):
            with self.subTest(command=command):
                result = self.run_entry("coakka-http-runtime", "kotlin", command)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    result.stdout.splitlines(), ["coakka-http-runtime/kotlin", command]
                )

    def test_jvm_invalid_selectors_fail_before_launch(self) -> None:
        for args in (
            ("coakka-runtime", "java", "basic"),
            ("coakka-runtime", "kotlin", "registry-basic", "extra"),
            ("coakka-logger", "java", "unknown"),
            ("coakka-logger", "kotlin", "basic", "extra"),
            ("coakka-http-runtime", "java", "smoke"),
            ("coakka-http-runtime", "kotlin", "http2"),
            ("coakka-http-runtime", "java", "http3", "missing"),
            ("coakka-http-runtime", "kotlin", "multi"),
            ("coakka-http-runtime", "kotlin", "smoke", "extra"),
        ):
            with self.subTest(args=args):
                result = self.run_entry(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_csharp_first_run_selects_nuget_project_from_checkout_root(self) -> None:
        # Running dotnet inside csharp/ would select the private candidate's SDK.
        dotnet = self.work / "dotnet"
        dotnet.write_text("#!/usr/bin/env bash\npwd -P\nprintf '%s\\n' \"$@\"\n")
        dotnet.chmod(0o755)
        path = "coakka-runtime/csharp/registry-basic"
        project = f"{path}/CoAkkaRuntimeFirstRun.csproj"
        for args in (
            ("coakka-runtime", "csharp"),
            ("coakka-runtime", "csharp", "registry-basic"),
            (path,),
        ):
            with self.subTest(args=args):
                result = self.run_entry(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(), [str(self.repo.resolve()), "run", "--project", project])
        self.assertNotEqual(self.run_entry("coakka-runtime", "csharp", "missing").returncode, 0)

    def test_explicit_examples_keep_their_own_runner(self) -> None:
        for language, sample in (("csharp", "basic"), ("rust", "basic"), ("tauri", "intent-command")):
            result = self.run_entry("coakka-runtime", language, sample)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines(), [f"coakka-runtime/{language}/{sample}"])

    def test_tool_harness_addon_and_container_argument_ownership(self) -> None:
        for selector, expected in (("runtime-test", "coakka-runtime-test"), ("coakka-runtime-test", "coakka-runtime-test"), ("client", "tools/coakka-client"),
                                   ("inspect", "tools/coakka-runtime-inspect")):
            result = self.run_entry("coakka-runtime", selector, "one argument; no shell", "--flag")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines(), ["coakka-runtime/" + expected, "one argument; no shell", "--flag"])
        for args, expected_lines in [(("coakka-runtime", "addons", "https", "check"), ["coakka-runtime/addons/artifact-publisher-https/native", "check"]),
                               (("coakka-runtime", "containers", "node-python", "smoke"), ["coakka-runtime/containers/node-python", "smoke"])]:
            result = self.run_entry(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines(), expected_lines)

    def test_traversal_absolute_unknown_and_incomplete_selection_refuse(self) -> None:
        for args in (("coakka-runtime/../coakka-logger/node/basic",), ("coakka-runtime", "../coakka-logger/node/basic"),
                     ("coakka-runtime", "/absolute"), ("coakka-logger", "../node/basic"),
                     ("unknown-product",), ("coakka-runtime", "scenario", "only-one")):
            with self.subTest(args=args):
                result = self.run_entry(*args)
                self.assertNotEqual(result.returncode, 0)

    def test_list_is_product_separated_from_unrelated_cwd(self) -> None:
        result = self.run_entry("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("coakka-runtime/node/basic", result.stdout)
        self.assertIn("coakka-runtime/csharp/registry-basic", result.stdout)
        self.assertIn("coakka-runtime/csharp/basic", result.stdout)
        self.assertIn("coakka-runtime/jvm/registry-basic", result.stdout)
        self.assertIn("coakka-runtime/go/registry-basic", result.stdout)
        self.assertIn("coakka-logger/swift/pressure", result.stdout)
        for language in ("swift", "bun", "node", "python", "electron"):
            self.assertIn(f"coakka-runtime/{language}/registry-basic", result.stdout)
        for language in ("swift", "bun", "node", "python", "csharp", "c", "cpp"):
            self.assertIn(f"coakka-http-runtime/{language} ", result.stdout)
        self.assertIn("coakka-http-runtime/go", result.stdout)
        self.assertIn("coakka-logger/go/pressure", result.stdout)
        self.assertRegex(result.stdout, r"coakka-runtime/go/basic\s+Private Go candidate")
        self.assertRegex(result.stdout, r"coakka-runtime/jvm/basic\s+Private JVM candidate")
        self.assertIn("coakka-http-runtime/java", result.stdout)
        self.assertIn("coakka-http-runtime/kotlin", result.stdout)
        self.assertIn("coakka-logger/node/basic", result.stdout)
        self.assertIn("coakka-http-runtime/verify", result.stdout)
        for line in result.stdout.splitlines()[1:]:
            self.assertTrue(line.strip().startswith(("coakka-runtime/", "coakka-logger/", "coakka-http-runtime/")))

    def test_every_product_language_listing_has_a_real_entrypoint(self) -> None:
        # The repository's actual discovery output, not the synthetic fixture, must resolve.
        result = subprocess.run(["bash", str(REPO / "run.sh"), "list"], cwd=self.cwd,
                                capture_output=True, text=True, timeout=10, check=True)
        for line in result.stdout.splitlines():
            name = line.strip().split(maxsplit=1)[0]
            parts = name.split("/")
            if len(parts) == 3 and parts[0] in ("coakka-runtime", "coakka-logger") and parts[1] in (
                "jvm", "python", "node", "bun", "electron", "tauri", "go", "csharp", "rust", "swift", "zig", "mojo", "native"):
                self.assertTrue((REPO / name / "run.sh").is_file(), name)


if __name__ == "__main__":
    unittest.main()

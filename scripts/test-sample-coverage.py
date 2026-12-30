"""Check the inventory without installing packages or modifying the checkout."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import sample_coverage as inventory

CSHARP_STOCK = inventory.ROOT / inventory.RUNTIME / "scenarios/stock-api-csharp"
GO_STOCK = inventory.ROOT / inventory.RUNTIME / "scenarios/stock-api-go"
JVM_PARENT = inventory.ROOT / inventory.HTTP / "jvm/pom.xml"
SCENARIOS = inventory.ROOT / inventory.RUNTIME / "scenarios"


class StockApiTest(unittest.TestCase):
    def test_eleven_stock_hosts_are_separate_from_the_exercise_tables(self):
        self.assertEqual(set(inventory.STOCK_API), {*inventory.HOSTS, "Rust"})
        report = inventory.render(inventory.catalog())
        self.assertIn("#compare-all-eleven-hosts", report)
        self.assertIn("`--compare-eleven`", report)
        self.assertNotIn("#compare-all-six-languages", report)
        for host, (directory, *_) in inventory.STOCK_API.items():
            self.assertIn(
                f"[{host}](coakka-runtime/scenarios/stock-api-{directory}/README.md)",
                report,
            )

    def test_missing_host_or_shared_source(self):
        is_file = Path.is_file
        for name in (
            "native/main.c",
            "native/main.cpp",
            "native/stock.c",
            "native/stock.h",
            "native/run.py",
            "go/main.go",
            "java/src/main/java/Stock.java",
            "kotlin/src/main/kotlin/Stock.kt",
            "python/stock.py",
            "node/stock.mjs",
            "node/application.mjs",
            "node/stock.test.mjs",
            "bun/stock.mjs",
            "csharp/Program.cs",
            "swift/Sources/Stock/Stock.swift",
            "swift/Sources/Stock/Checks.swift",
            "rust/src/main.rs",
            "rust/src/checks.rs",
        ):
            missing = SCENARIOS / f"stock-api-{name}"

            def present(file, missing=missing):
                return file != missing and is_file(file)

            with (
                self.subTest(name=name),
                patch.object(Path, "is_file", present),
                self.assertRaisesRegex(ValueError, f"stock-api-{name}"),
            ):
                inventory.check_stock_api(inventory.ROOT)

    def reject_change(self, path, old, new, check=inventory.check_stock_api):
        read = Path.read_text
        original = read(path, encoding="utf-8")
        self.assertIn(old, original)

        def drift(file, **kwargs):
            if file == path:
                return original.replace(old, new, 1)
            return read(file, **kwargs)

        with (
            self.subTest(path=path, old=old),
            patch.object(Path, "read_text", drift),
            self.assertRaisesRegex(ValueError, path.name),
        ):
            check(inventory.ROOT)

    def test_comparison_requires_each_host_and_the_eleven_host_option(self):
        runner = SCENARIOS / "stock-api-python/test_stock.py"
        self.reject_change(runner, "--compare-eleven", "--compare-ten")
        self.reject_change(runner, 'driver, "cpp"', 'driver, "c"')
        for host in inventory.STOCK_API:
            key = f'programs["{host}"]' if host != "Python" else 'programs = {"Python":'
            self.reject_change(runner, key, key.replace(host, "Unknown"))

    def test_node_and_bun_use_distinct_packages_and_the_same_application_and_tests(
        self,
    ):
        node = SCENARIOS / "stock-api-node"
        bun = SCENARIOS / "stock-api-bun"
        for folder, host, lock in (
            (node, "node", "package-lock.json"),
            (bun, "bun", "bun.lock"),
        ):
            for pin in ("2.5.1", "3.4.1", "1.2.7"):
                self.reject_change(folder / "package.json", pin, pin + "0")
                self.reject_change(folder / lock, pin, pin + "0")
            self.reject_change(
                folder / "stock.mjs", f"coakka-logger-{host}", "wrong-package"
            )
            self.reject_change(folder / "stock.mjs", "application.mjs", "other.mjs")
            self.reject_change(
                folder / "package.json", "stock.test.mjs", "other.test.mjs"
            )
        self.reject_change(
            node / "stock.test.mjs", "../stock-api-bun/stock.mjs", "stock.mjs"
        )
        self.reject_change(
            node / "package-lock.json", '"version": "1.2.7"', '"version": "1.2.8"'
        )
        self.reject_change(
            bun / "bun.lock", "coakka-logger-bun@1.2.7", "coakka-logger-node@1.2.7"
        )

    def test_swift_requires_exact_tags_and_revisions(self):
        directory = SCENARIOS / "stock-api-swift"
        for pin in ("2.5.1", "3.4.1", "1.2.2"):
            self.reject_change(directory / "Package.swift", pin, pin + "0")
            self.reject_change(directory / "Package.resolved", pin, pin + "0")
        self.reject_change(directory / "Package.swift", ".package(", "// .package(")
        self.reject_change(directory / "Package.resolved", "2e839fb6", "00000000")

    def test_billing_quote_requires_all_three_published_connectors(self):
        directory = SCENARIOS / "rust-python-billing-quote"
        for name, old, new in (
            ("Cargo.toml", "=2.5.2", "2.5.2"),
            ("Cargo.lock", "2.5.2", "2.5.1"),
            ("Cargo.toml", "=3.4.2", "3.4.2"),
            ("Cargo.lock", "3.4.2", "3.4.1"),
            ("requirements.txt", "==3.4.1", ">=3.4.1"),
        ):
            self.reject_change(directory / name, old, new, inventory.check_billing_quote)

    def test_rust_requires_exact_crates_and_verified_logger_archive(self):
        directory = SCENARIOS / "stock-api-rust"
        for pin in ("2.5.2", "3.4.2", "1.2.1"):
            self.reject_change(directory / "Cargo.toml", "=" + pin, pin)
            self.reject_change(directory / "Cargo.lock", pin, pin + "0")
        self.reject_change(
            directory / "Cargo.toml", "build/coakka-logger-rs", "../other"
        )
        self.reject_change(directory / "prepare.sh", "f50756ebff0d", "000000000000")
        self.reject_change(directory / "prepare.sh", "142857bb", "00000000")

    def test_native_requires_both_executables_and_the_pinned_public_sdks(self):
        directory = SCENARIOS / "stock-api-native"
        for pin in (
            "2.5.0 EXACT",
            "3.4 EXACT",
            "CoAkkaLoggerNative",
            "main.c",
            "main.cpp",
        ):
            self.reject_change(directory / "CMakeLists.txt", pin, "other")
        for pin in ("v2.5.1", "native-2.5.0", "1.2.1+f50756ebff0d", "6411abdc"):
            self.reject_change(directory / "build.sh", pin, "other")
        metadata = SCENARIOS.parent / "scripts/sample-metadata.sh"
        self.reject_change(metadata, "3.4+2af7d7bb", "3.4+00000000")
        self.reject_change(metadata, "79e06520", "00000000")
        sdk = inventory.ROOT / "scripts/go-http-sdk.sha256"
        self.reject_change(sdk, "321efe7f", "00000000")


class CoverageTest(unittest.TestCase):
    def test_full_and_partial(self):
        rows = inventory.catalog()
        self.assertEqual(
            inventory.gaps(rows, ("H01", "H02", "H03", "R01", "R02", "R03", "R05")), []
        )
        del rows["H02"]["Bun"]
        rows["H02"]["Java"] = ("Preview", "example")
        self.assertEqual(inventory.gaps(rows, ("H02",)), ["H02 Java", "H02 Bun"])

    def test_advanced_roles(self):
        rows = inventory.catalog()
        self.assertEqual(
            inventory.gaps(rows, inventory.SCENARIOS),
            ["R06 Swift", "R07 C#", "R07 Swift"],
        )
        for code, entries in rows.items():
            self.assertEqual(set(entries), set(inventory.HOSTS), code)

    def test_worker_role_drift(self):
        read = Path.read_text

        def drift(file, **kwargs):
            contents = read(file, **kwargs)
            if (
                file
                == inventory.ROOT / inventory.RUNTIME / "scenarios/operations/matrix.py"
            ):
                return contents.replace('{"Swift", "C#"}', '{"Swift"}')
            return contents

        with (
            patch.object(Path, "read_text", drift),
            self.assertRaisesRegex(ValueError, "R07"),
        ):
            inventory.check_sources(inventory.ROOT, inventory.catalog())

    def test_unknown_host(self):
        hosts = patch.dict(inventory.CUSTOMERS, {"Fake": "node/server.mjs"})
        with hosts, self.assertRaisesRegex(ValueError, "H02 Fake"):
            inventory.catalog()

    def test_missing_source(self):
        rows = inventory.catalog()
        rows["H01"]["Go"] = ("Source", "absent.go")
        with self.assertRaisesRegex(ValueError, "H01 Go"):
            inventory.check_sources(inventory.ROOT, rows)

    def test_crud_runner_must_include_rust(self):
        matrix = inventory.ROOT / inventory.HTTP / "customer-crud/matrix.py"
        read = Path.read_text

        def drift(file, **kwargs):
            text = read(file, **kwargs)
            return text.replace('"Rust":', '"Unknown":') if file == matrix else text

        with (
            patch.object(Path, "read_text", drift),
            self.assertRaisesRegex(ValueError, "customer-crud: expected one command"),
        ):
            inventory.check_sources(inventory.ROOT, inventory.catalog())

    def test_runner_cannot_omit_bun(self):
        source = 'HOSTS = {"Node.js": ["node", "stock.mjs"]}'
        with (
            patch.object(Path, "read_text", return_value=source),
            self.assertRaisesRegex(ValueError, "one command per host"),
        ):
            inventory.check_matrix(
                inventory.ROOT / inventory.RUNTIME / "scenarios/stock-check", "HOSTS"
            )

    def test_combined_examples_check_logger_in_the_lockfile(self):
        read = Path.read_text
        scenarios = inventory.ROOT / inventory.RUNTIME / "scenarios"
        for name in ("stock-api-node", "order-quote-node-python"):
            lock = scenarios / name / "package-lock.json"

            def drift(file, lock=lock, **kwargs):
                contents = read(file, **kwargs)
                return (
                    contents.replace('"1.2.7"', '"1.2.8"') if file == lock else contents
                )

            with (
                self.subTest(name=name),
                patch.object(Path, "read_text", drift),
                self.assertRaisesRegex(ValueError, "coakka-logger-node@1.2.7"),
            ):
                inventory.check_sources(inventory.ROOT, inventory.catalog())

    def test_pin_drift(self):
        read = Path.read_text

        def drift(file, **kwargs):
            contents = read(file, **kwargs)
            if (
                file
                == inventory.ROOT / inventory.HTTP / "customer-crud/node/package.json"
            ):
                return contents.replace('"2.5.1"', '"2.5.10"')
            return contents

        altered = patch.object(Path, "read_text", drift)
        with (
            altered,
            self.assertRaisesRegex(ValueError, "coakka-http-runtime-node@2.5.1"),
        ):
            inventory.check_sources(inventory.ROOT, inventory.catalog())

    def test_python_stock_requires_all_three_exact_packages(self):
        path = "coakka-runtime/scenarios/stock-api-python/requirements.txt"
        for pin in (
            "coakka-runtime-python==3.4.1",
            "coakka-http-runtime-python==2.5.1",
            "coakka-logger==1.2.2",
        ):
            with self.subTest(pin=pin):
                self.check_rejected_python_pin(path, pin)

    def test_python_package_import_tables(self):
        for page in (
            "docs/common/ai-assistants.md",
            "coakka-runtime/scenarios/stock-api-python/README.md",
        ):
            with self.subTest(page=page):
                self.check_rejected_python_pin(page, "coakka_v2_connector")

    def test_python_launchers_reject_commented_or_changed_pins(self):
        for product, cases, pin in (
            (
                "coakka-runtime",
                ("basic", "deadletter", "hot-reload"),
                "coakka-runtime-python==3.4.1",
            ),
            ("coakka-logger", ("basic", "pressure"), "coakka-logger==1.2.2"),
        ):
            for case in cases:
                path = f"{product}/python/{case}/run.sh"
                with self.subTest(path=path):
                    self.check_rejected_python_pin(path, pin)

    def check_rejected_python_pin(self, path, pin):
        read = Path.read_text

        def drift(file, **kwargs):
            text = read(file, **kwargs)
            if file == inventory.ROOT / path:
                return f"# {pin}\n" + text.replace(pin, pin + "0")
            return text

        with (
            patch.object(Path, "read_text", drift),
            self.assertRaisesRegex(ValueError, pin),
        ):
            inventory.check_python_examples(inventory.ROOT)

    def test_go_stock_requires_the_public_modules(self):
        manifest = GO_STOCK / "go.mod"
        text = manifest.read_text(encoding="utf-8")
        for value in (
            "example.com/stock-api-go",
            "go 1.23",
            "v2.5.1",
            "v1.2.6",
            "v3.4.1",
        ):
            with self.subTest(value=value):
                changed = text.replace(value, value + "0")
                self.check_rejected_go_stock(manifest, f"// {value}\n{changed}")
        replace = "replace github.com/phuong-tran/coakka-logger-go => ../local"
        self.check_rejected_go_stock(manifest, f"{text}\n{replace}\n")

    def test_go_stock_checks_archives_and_module_files(self):
        sums = GO_STOCK / "go.sum"
        text = sums.read_text(encoding="utf-8")
        for entry in text.splitlines():
            with self.subTest(entry=entry):
                pin, digest = entry.split(" h1:")
                changed = f"{pin} h1:{digest.swapcase()}"
                self.check_rejected_go_stock(sums, text.replace(entry, changed))

    def test_go_stock_forwards_the_failure_mode(self):
        launcher = GO_STOCK / "run.sh"
        text = launcher.read_text(encoding="utf-8")
        self.check_rejected_go_stock(launcher, text.replace('"$@"', ""))

    def check_rejected_go_stock(self, path, replacement):
        read = Path.read_text

        def drift(file, **kwargs):
            return replacement if file == path else read(file, **kwargs)

        with (
            patch.object(Path, "read_text", drift),
            self.assertRaisesRegex(ValueError, path.name),
        ):
            inventory.check_go_stock(inventory.ROOT)

    def test_go_stock_requires_source_and_launchers(self):
        is_file = Path.is_file
        for name in ("main.go", "checks.go", "run.sh", "package.sh"):
            missing = GO_STOCK / name

            def present(file, missing=missing):
                return file != missing and is_file(file)

            with (
                self.subTest(name=name),
                patch.object(Path, "is_file", present),
                self.assertRaisesRegex(ValueError, f"stock-api-go/{name}"),
            ):
                inventory.check_sources(inventory.ROOT, inventory.catalog())

    def test_csharp_stock_documents_the_http_namespace(self):
        for path in (
            CSHARP_STOCK / "README.md",
            inventory.ROOT / "docs/common/ai-assistants.md",
        ):
            with self.subTest(page=path):
                guide = path.read_text(encoding="utf-8")
                self.check_rejected_csharp_stock(
                    path, guide.replace("`CoAkka.Http`", "`CoAkka.Http.Runtime`")
                )

    def test_csharp_stock_requires_net8_and_exact_nuget_versions(self):
        project = CSHARP_STOCK / "StockApi.csproj"
        text = project.read_text(encoding="utf-8")
        for old, new in (
            ("net8.0", "net9.0"),
            (
                "true</RestorePackagesWithLockFile>",
                "false</RestorePackagesWithLockFile>",
            ),
            ("[2.5.1]", "2.5.1"),
            ("[3.4.1]", "[3.4.10]"),
            ("[1.2.3]", "[1.2.3,)"),
        ):
            with self.subTest(pin=old):
                self.check_rejected_csharp_stock(project, text.replace(old, new))

    def test_csharp_stock_rejects_lock_drift(self):
        path = CSHARP_STOCK / "packages.lock.json"
        text = path.read_text(encoding="utf-8")
        for name, field, value in (
            ("CoAkka.Http.Runtime", "type", "Transitive"),
            ("CoAkka.Runtime", "requested", "[3.4.1, )"),
            ("CoAkka.Logger", "resolved", "1.2.4"),
            ("CoAkka.Logger", "contentHash", ""),
        ):
            with self.subTest(package=name, field=field):
                lock = json.loads(text)
                lock["dependencies"]["net8.0"][name][field] = value
                self.check_rejected_csharp_stock(path, json.dumps(lock))

    def check_rejected_csharp_stock(self, path, replacement):
        read = Path.read_text

        def drift(file, **kwargs):
            return replacement if file == path else read(file, **kwargs)

        with (
            patch.object(Path, "read_text", drift),
            self.assertRaisesRegex(ValueError, path.name),
        ):
            inventory.check_csharp_stock(inventory.ROOT)

    def test_http_jvm_requires_matching_jar_and_zip(self):
        for old, new in (
            ("2.5.1", "2.5.10"),
            ("<version>${coakka.version}", "<version>2.5.0"),
            ("maven-dependency-plugin", "maven-clean-plugin"),
            ("<type>zip", "<type>jar"),
            ("${native.classifier}", "linux-x86_64"),
        ):
            self.check_rejected_jvm_change(JVM_PARENT, old, new)

    def test_http_jvm_profiles_match_os_and_architecture(self):
        for old, new in (
            ("<family>mac", "<family>unix"),
            ("<name>Linux", "<name>Solaris"),
            ("<arch>amd64", "<arch>x86_64"),
            ("<arch>x86_64", "<arch>x86"),
            ("<native.classifier>windows-aarch64", "<native.classifier>windows-x86_64"),
        ):
            self.check_rejected_jvm_change(JVM_PARENT, old, new)

    def test_jvm_inheritance_pins_and_main_classes(self):
        listener = inventory.ROOT / inventory.HTTP / "protocol-listeners/pom.xml"
        self.check_rejected_jvm_change(listener, "../jvm/pom.xml", "../pom.xml")
        for language, main in (("java", "Stock"), ("kotlin", "StockKt")):
            app = inventory.ROOT / inventory.RUNTIME / f"scenarios/stock-api-{language}"
            for old, new in (
                ("http-jvm-sample", "wrong-parent"),
                ("3.4.1", "3.4.10"),
                ("1.2.2", "1.2.3"),
                (
                    "</parent>",
                    "</parent><properties><coakka.version>2.5.0</coakka.version></properties>",
                ),
            ):
                self.check_rejected_jvm_change(app / "pom.xml", old, new)
            self.check_rejected_jvm_change(app / "run.sh", main, "Server")

    def check_rejected_jvm_change(self, path, old, new):
        read = Path.read_text

        def drift(file, **kwargs):
            text = read(file, **kwargs)
            return text.replace(old, new, 1) if file == path else text

        with (
            self.subTest(path=path, old=old),
            patch.object(Path, "read_text", drift),
            self.assertRaisesRegex(ValueError, str(path.relative_to(inventory.ROOT))),
        ):
            inventory.check_jvm_examples(inventory.ROOT)


if __name__ == "__main__":
    unittest.main()

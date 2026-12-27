"""Check the inventory without installing packages or modifying the checkout."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import sample_coverage as inventory

CSHARP_STOCK = inventory.ROOT / inventory.RUNTIME / "scenarios/stock-api-csharp"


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


if __name__ == "__main__":
    unittest.main()

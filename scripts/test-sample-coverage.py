"""Check the inventory without installing packages or modifying the checkout."""

import unittest
from pathlib import Path
from unittest.mock import patch

import sample_coverage as inventory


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

            def drift(file, **kwargs):
                contents = read(file, **kwargs)
                return contents.replace('"1.2.7"', '"1.2.8"') if file == lock else contents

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


if __name__ == "__main__":
    unittest.main()

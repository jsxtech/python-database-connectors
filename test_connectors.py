import ast
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import odoo_connector

ROOT = Path(__file__).resolve().parent


class ConnectorTests(unittest.TestCase):
    def run_sqlite(self, database):
        return subprocess.run(
            [sys.executable, str(ROOT / "sqlite_connector.py")],
            env={**os.environ, "SQLITE_DATABASE": database},
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_sqlite_success(self):
        result = self.run_sqlite(":memory:")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("SQLite version:", result.stdout)

    def test_sqlite_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_sqlite(directory)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Failed to connect to SQLite", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_cli_connection_failures(self):
        def fail():
            raise ConnectionError("offline")

        # Run only the script entry point to avoid importing optional drivers.
        for path in ROOT.glob("*_connector.py"):
            with self.subTest(connector=path.name):
                tree = ast.parse(path.read_text(), filename=str(path))
                tree.body = [node for node in tree.body if isinstance(node, ast.If)]
                script = compile(tree, str(path), "exec")
                with self.assertRaisesRegex(SystemExit, "offline"):
                    exec(script, {"__name__": "__main__", "connect": fail})  # noqa: S102

    def test_odoo_rejected_login(self):
        with patch("odoo_connector.xmlrpc.client.ServerProxy") as proxy:
            proxy.return_value.authenticate.return_value = False
            with self.assertRaises(PermissionError):
                odoo_connector.connect()
            proxy.assert_called_once()

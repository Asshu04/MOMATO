import importlib
import os
import subprocess
import sys
import unittest


class BackendImportsTest(unittest.TestCase):
    def test_backend_main_imports(self):
        module = importlib.import_module("backend.main")
        self.assertTrue(hasattr(module, "app"))

    def test_database_rejects_missing_configuration(self):

        env = os.environ.copy()

        env["POSTGRES_PASSWORD"] = ""
        result = subprocess.run(
            [sys.executable, "-c", "import backend.database"],
            env=env,
            capture_output=True,
            text=True,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Database configuration is incomplete", result.stderr)

    def test_auth_rejects_missing_secret_key(self):

        env = os.environ.copy()
        env["SECRET_KEY"] = ""

        result = subprocess.run(
            [sys.executable, "-c", "import backend.auth"],
            env=env,
            capture_output=True,
            text=True,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SECRET_KEY is missing", result.stderr)


if __name__ == "__main__":
    unittest.main()

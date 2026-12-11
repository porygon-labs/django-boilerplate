import os
import subprocess
import sys

from django.test import SimpleTestCase

# Variables that would leak the developer's or CI's configuration into these checks.
CONFIG_VARIABLES = {
    "DEBUG",
    "SECRET_KEY",
    "DB_BACKEND",
    "POSTGRES_DB_NAME",
    "POSTGRES_USER",
    "POSTGRES_PASSWORD",
    "POSTGRES_HOST",
    "POSTGRES_PORT",
}


class SettingsDefaultsTests(SimpleTestCase):
    """A fresh clone must run without a .env file or any edits to settings."""

    def load_settings(self, **environment):
        process_environment = {
            key: value for key, value in os.environ.items() if key not in CONFIG_VARIABLES
        }
        process_environment["DJANGO_ENV_FILE"] = os.devnull
        process_environment.update(environment)
        return subprocess.run(
            [
                sys.executable,
                "-c",
                "from django.conf import settings; "
                "print(settings.DATABASES['default']['ENGINE']); "
                "print(bool(settings.SECRET_KEY))",
            ],
            capture_output=True,
            env=process_environment,
            text=True,
        )

    def test_development_needs_no_configuration(self):
        result = self.load_settings(DEBUG="True")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(), ["django.db.backends.sqlite3", "True"]
        )

    def test_production_requires_secret_key(self):
        result = self.load_settings(DEBUG="False")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SECRET_KEY is required", result.stderr)

    def test_postgres_is_inferred_from_existing_configuration(self):
        result = self.load_settings(DEBUG="True", POSTGRES_DB_NAME="app")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], "django.db.backends.postgresql")

    def test_postgres_requires_database_name(self):
        result = self.load_settings(DEBUG="True", DB_BACKEND="postgres")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("POSTGRES_DB_NAME is required", result.stderr)

    def test_unknown_database_backend_is_rejected(self):
        result = self.load_settings(DEBUG="True", DB_BACKEND="mysql")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unsupported DB_BACKEND", result.stderr)

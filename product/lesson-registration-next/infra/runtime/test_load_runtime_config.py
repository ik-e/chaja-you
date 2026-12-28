"""Offline tests for dev-only runtime secret projection."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from load_runtime_config import fetch_config, install_config, validate_config


def config() -> dict:
    return {
        "DB_DSN": "postgresql://app:encoded%40password@db.example:5432/app?sslmode=verify-full",
        "DB_MIGRATION_DSN": "postgresql://migration:encoded%40password@db.example:5432/app?sslmode=verify-full",
        "GOOGLE_CLIENT_ID": "synthetic.apps.googleusercontent.com",
        "SESSION_SECRET": "x" * 48,
        "BROWSER_WORKER_TOKEN": "worker_token_32_chars_abcdefghijkl",
        "S3_BUCKET": "chaja-you-dev-materials",
        "MATERIALS_BASE_URL": "https://materials.example.com",
        "PUBLIC_ORIGIN": "https://d111111abcdef8.cloudfront.net",
        "AWS_REGION": "ap-northeast-2",
        "CONSENT_POLICY_VERSION": "dev-consent-v1",
        "UPLOAD_GRANT_BUDGET_BYTES": "629145600",
        "BROWSER_EGRESS_ALLOWED_HOSTS": ["kmong.com", "www.google.com"],
    }


class LoadRuntimeConfigTests(unittest.TestCase):
    def test_exact_parameter_name_and_get_value_are_used_without_echo(self):
        seen = {}

        def run(args, **kwargs):
            seen["args"] = args
            seen["kwargs"] = kwargs
            return SimpleNamespace(stdout=json.dumps(config()))

        result = fetch_config("/chaja-you/dev/cell01/api-config", run=run)
        self.assertEqual(result, config())
        self.assertIn("--with-decryption", seen["args"])
        self.assertEqual(seen["kwargs"]["stderr"], -3)
        self.assertNotIn(config()["SESSION_SECRET"], " ".join(seen["args"]))

    def test_rejects_bad_parameter_names_and_extra_fields(self):
        for name in ("plain", "/x/../secret", "/x//secret"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                fetch_config(name, run=lambda *_args, **_kwargs: None)
        value = config()
        value["unexpected"] = "value"
        with self.assertRaises(ValueError):
            validate_config(value)

    def test_requires_verify_full_and_external_writes_stay_disabled(self):
        value = config()
        value["DB_DSN"] = value["DB_DSN"].replace("verify-full", "require")
        with self.assertRaises(ValueError):
            validate_config(value)
        value = config()
        with tempfile.TemporaryDirectory() as directory:
            api_path = Path(directory) / "api.env"
            worker_path = Path(directory) / "browser-worker.env"
            install_config(value, api_path, worker_path)
            api = api_path.read_text(encoding="ascii")
            worker = worker_path.read_text(encoding="ascii")
            migration = (Path(directory) / "migration.env").read_text(encoding="ascii")
            proxy = (Path(directory) / "egress-proxy.env").read_text(encoding="ascii")
            self.assertIn("EXTERNAL_EXECUTION_ENABLED=false", api)
            self.assertIn("DB_SSLMODE=verify-full", api)
            self.assertIn("DB_SSLROOTCERT=/etc/ssl/certs/rds-global-bundle.pem", api)
            self.assertIn("BROWSER_EXTERNAL_WRITES_ENABLED=false", worker)
            self.assertNotIn("DB_DSN", worker)
            self.assertNotIn("SESSION_SECRET", worker)
            self.assertNotIn("DB_MIGRATION_DSN", api)
            self.assertNotIn("DB_MIGRATION_DSN", worker)
            self.assertIn("DB_DSN=postgresql://migration:", migration)
            self.assertIn("APP_DB_DSN=postgresql://app:", migration)
            self.assertIn("BROWSER_EGRESS_ALLOWED_HOSTS=kmong.com,www.google.com", proxy)
            if os.name != "nt":
                self.assertEqual(api_path.stat().st_mode & 0o777, 0o600)
                self.assertEqual(worker_path.stat().st_mode & 0o777, 0o600)

    def test_rejects_unsafe_env_chars(self):
        value = config()
        value["SESSION_SECRET"] = "x" * 30 + "#bad"
        with self.assertRaises(ValueError):
            validate_config(value)


if __name__ == "__main__":
    unittest.main()

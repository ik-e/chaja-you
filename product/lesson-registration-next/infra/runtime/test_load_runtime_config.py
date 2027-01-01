"""Offline tests for dev-only runtime secret projection."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import load_runtime_config

from load_runtime_config import fetch_config, install_config, reference_allowlists, validate_config


def config() -> dict:
    egress, writes, pages = reference_allowlists()
    origin = "https://d111111abcdef8.cloudfront.net"
    return {
        "DB_DSN": "postgresql://app:encoded%40password@db.example:5432/app?sslmode=verify-full",
        "DB_MIGRATION_DSN": "postgresql://migration:encoded%40password@db.example:5432/app?sslmode=verify-full",
        "GOOGLE_CLIENT_ID": "synthetic.apps.googleusercontent.com",
        "SESSION_SECRET": "x" * 48,
        "BROWSER_WORKER_TOKEN": "worker_token_32_chars_abcdefghijkl",
        "S3_BUCKET": "chaja-you-dev-materials",
        "MATERIALS_BASE_URL": origin,
        "PUBLIC_ORIGIN": origin,
        "TRUSTED_ORIGINS": origin,
        "REMOTE_VIEWER_BASE_URL": origin,
        "AWS_REGION": "ap-northeast-2",
        "CONSENT_POLICY_VERSION": "dev-consent-v1",
        "UPLOAD_GRANT_BUDGET_BYTES": "629145600",
        "BROWSER_EGRESS_ALLOWED_HOSTS": sorted(egress),
        "BROWSER_EXTERNAL_WRITE_HOSTS": sorted(writes),
        "BROWSER_REFERENCE_PUBLIC_PAGES": sorted(pages),
        "BROWSER_REFERENCE_PUBLIC_ASSETS": [],
        "EXTERNAL_EXECUTION_ENABLED": True,
        "BROWSER_EXTERNAL_WRITES_ENABLED": True,
        "DEV_QA_REFERENCE_POLICY_ENABLED": True,
        "BROWSER_LOGIN_ALLOW_ANY_HOSTS": False,
        "REFERENCE_OBSERVATION_ENABLED": False,
        "OPENAI_API_KEY": "sk-development-synthetic-never-used",
        "OPENAI_MODEL": "gpt-6-luna",
        "W03_MAX_INPUT_TOKENS": 32768,
        "W03_MAX_OUTPUT_TOKENS": 2048,
        "MA_MAX_INPUT_TOKENS": 16384,
        "MA_MAX_OUTPUT_TOKENS": 1024,
        "AI_MONTHLY_BUDGET_USD": 20,
        "AI_STOP_AT_USD": 18,
        "AI_TRANSFER_POLICY_VERSION": "dev-ai-transfer-20261228-v1",
    }


class LoadRuntimeConfigTests(unittest.TestCase):
    def test_deployed_scope_manifest_matches_repo_and_rejects_changes(self):
        hosts, writes, pages = reference_allowlists()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            manifest = path / "reference_scope.json"
            scope = {"hosts": sorted(hosts), "write_hosts": sorted(writes), "public_pages": sorted(pages)}
            manifest.write_text(json.dumps(scope), encoding="utf-8")
            with patch.object(load_runtime_config, "__file__", str(path / "load_runtime_config.py")):
                self.assertEqual(reference_allowlists(), (hosts, writes, pages))
                scope["write_hosts"].append("*.invalid.example")
                manifest.write_text(json.dumps(scope), encoding="utf-8")
                with self.assertRaises(ValueError):
                    reference_allowlists()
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

    def test_requires_verify_full_and_projects_exact_dev_runtime_controls(self):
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
            key = (Path(directory) / "openai.key").read_text(encoding="ascii")
            migration = (Path(directory) / "migration.env").read_text(encoding="ascii")
            proxy = (Path(directory) / "egress-proxy.env").read_text(encoding="ascii")
            self.assertIn("PUBLIC_ORIGIN=https://d111111abcdef8.cloudfront.net", api)
            self.assertIn("TRUSTED_ORIGINS=https://d111111abcdef8.cloudfront.net", api)
            self.assertIn("REMOTE_VIEWER_BASE_URL=https://d111111abcdef8.cloudfront.net", api)
            self.assertIn("EXTERNAL_EXECUTION_ENABLED=true", api)
            self.assertIn("BROWSER_EXTERNAL_WRITES_ENABLED=true", api)
            self.assertIn("BROWSER_EXTERNAL_WRITE_HOSTS=hiphople.com,hiphopplaya.com,kmong.com,prompie.com,soomgo.com,www.mule.co.kr", api)
            self.assertIn("DEV_QA_REFERENCE_POLICY_ENABLED=true", api)
            self.assertIn("DEV_QA_CELL_NAME=DevCell01", api)
            self.assertIn("CHAJAYOU_DEPLOYMENT_ENV=development", api)
            self.assertIn("CHAJAYOU_DEV_QA_ENABLED=true", api)
            self.assertIn("CHAJAYOU_DEV_QA_ORIGIN=https://d111111abcdef8.cloudfront.net", api)
            self.assertIn("AI_TRANSFER_POLICY_VERSION=dev-ai-transfer-20261228-v1", api)
            self.assertIn("OPENAI_MODEL=gpt-6-luna", api)
            self.assertIn("W03_MAX_INPUT_TOKENS=32768", api)
            self.assertIn("W03_MAX_OUTPUT_TOKENS=2048", api)
            self.assertIn("MA_MAX_INPUT_TOKENS=16384", api)
            self.assertIn("MA_MAX_OUTPUT_TOKENS=1024", api)
            self.assertIn("AI_MONTHLY_BUDGET_USD=20", api)
            self.assertIn("AI_STOP_AT_USD=18", api)
            self.assertIn("DEV_QA_AI_BUDGET_ENABLED=true", api)
            self.assertNotIn(config()["OPENAI_API_KEY"], api)
            self.assertEqual(key, config()["OPENAI_API_KEY"])
            metrics_path = Path(directory) / "metrics.key"
            token = metrics_path.read_text()
            self.assertGreaterEqual(len(token), 32)
            self.assertNotIn(token, api)
            self.assertNotIn(token, worker)
            self.assertIn("METRICS_BEARER_TOKEN_FILE=/run/secrets/backend_metrics_token", api)
            if os.name == "nt":
                (Path(directory) / "openai.key").chmod(0o600)
            install_config(config(), api_path, worker_path)
            self.assertEqual(metrics_path.read_text(), token)
            self.assertIn("DB_SSLMODE=verify-full", api)
            self.assertIn("DB_SSLROOTCERT=/etc/ssl/certs/rds-global-bundle.pem", api)
            self.assertIn("BROWSER_EXTERNAL_WRITES_ENABLED=true", worker)
            self.assertIn("BROWSER_LOGIN_ALLOW_ANY_HOSTS=false", worker)
            self.assertIn("BROWSER_EXTERNAL_WRITE_HOSTS=hiphople.com,hiphopplaya.com,kmong.com,prompie.com,soomgo.com,www.mule.co.kr", worker)
            self.assertNotIn("DB_DSN", worker)
            self.assertNotIn("SESSION_SECRET", worker)
            self.assertNotIn("DB_MIGRATION_DSN", api)
            self.assertNotIn("DB_MIGRATION_DSN", worker)
            self.assertIn("DB_DSN=postgresql://migration:", migration)
            self.assertIn("APP_DB_DSN=postgresql://app:", migration)
            self.assertIn("BROWSER_EGRESS_ALLOWED_HOSTS=", proxy)
            self.assertIn("dev.mania.kr", proxy)
            self.assertIn("static.cdn.kmong.com", proxy)
            self.assertIn("kid.kmong.com", proxy)
            self.assertNotIn("kid.kmong.com", config()["BROWSER_EXTERNAL_WRITE_HOSTS"])
            self.assertIn("api.soomgo.com", proxy)
            if os.name != "nt":
                self.assertEqual(api_path.stat().st_mode & 0o777, 0o600)
                self.assertEqual(worker_path.stat().st_mode & 0o777, 0o600)
                self.assertEqual((Path(directory) / "openai.key").stat().st_mode & 0o777, 0o440)

    def test_rejects_origin_mismatch_or_reference_scope_expansion(self):
        value = config()
        value["REMOTE_VIEWER_BASE_URL"] = "https://different.example"
        with self.assertRaises(ValueError):
            validate_config(value)
        value = config()
        value["BROWSER_EXTERNAL_WRITE_HOSTS"].append("evil.example")
        with self.assertRaises(ValueError):
            validate_config(value)
        value = config()
        value["BROWSER_EXTERNAL_WRITES_ENABLED"] = False
        with self.assertRaises(ValueError):
            validate_config(value)

    def test_kmong_renewal_flags_default_off_and_require_paired_verified_opt_in(self):
        enable = "BROWSER_KMONG_DEV_AUTH_RENEWAL"
        verified = "BROWSER_KMONG_DEV_AUTH_RENEWAL_PROXY_VERIFIED"
        for extra in ({enable: True}, {verified: True},
                      {enable: "true", verified: True},
                      {enable: True, verified: False}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                validate_config({**config(), **extra})
        for extra, expected in (({}, "false"), ({enable: False, verified: False}, "false"),
                                ({enable: True, verified: True}, "true")):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                install_config({**config(), **extra}, base / "api.env", base / "browser-worker.env")
                worker = (base / "browser-worker.env").read_text(encoding="ascii")
                self.assertIn(f"{enable}={expected}", worker)
                self.assertIn(f"{verified}={expected}", worker)
                self.assertIn("CHAJAYOU_DEPLOYMENT_ENV=development", worker)
                self.assertIn("DEV_QA_CELL_NAME=DevCell01", worker)
                self.assertIn("BROWSER_UPSTREAM_PROXY=egress-proxy:3128", worker)

    def test_local_demo_flags_default_off_and_require_exact_owner(self):
        enabled = "CHAJAYOU_DEV_LOCAL_DEMO_ENABLED"
        owner = "CHAJAYOU_DEV_LOCAL_DEMO_OWNER_ID"
        for extra in ({enabled: True}, {owner: 7}, {enabled: "true", owner: 7},
                      {enabled: True, owner: True}, {enabled: True, owner: 0},
                      {enabled: False, owner: 7}, {enabled: True, owner: "7"}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                validate_config({**config(), **extra})
        for extra, expected, identity in (({}, "false", ""), ({enabled:False, owner:None}, "false", ""),
                                            ({enabled:True, owner:7}, "true", "7")):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                install_config({**config(), **extra}, base / "api.env", base / "browser-worker.env")
                api = (base / "api.env").read_text(encoding="ascii")
                worker = (base / "browser-worker.env").read_text(encoding="ascii")
                self.assertIn(f"{enabled}={expected}\n", api)
                self.assertIn(f"{owner}={identity}\n", api)
                self.assertNotIn(enabled, worker)
                self.assertNotIn(owner, worker)
    def test_rejects_unsafe_env_chars(self):
        value = config()
        value["SESSION_SECRET"] = "x" * 30 + "#bad"
        with self.assertRaises(ValueError):
            validate_config(value)


if __name__ == "__main__":
    unittest.main()

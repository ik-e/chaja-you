#!/usr/bin/env python3
"""Load one dev API configuration through the API role into root-only env files."""

from __future__ import annotations

import json
import os
import re
import secrets
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

_PARAMETER_NAME = re.compile(r"^/[A-Za-z0-9_.\-/]{1,254}$")
_GOOGLE_CLIENT = re.compile(r"^[A-Za-z0-9._-]+\.apps\.googleusercontent\.com$")
_TOKEN = re.compile(r"^[A-Za-z0-9_-]{32,256}$")
_BUCKET = re.compile(r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$")
_CONFIG_KEYS = {
    "DB_DSN",
    "GOOGLE_CLIENT_ID",
    "SESSION_SECRET",
    "BROWSER_WORKER_TOKEN",
    "S3_BUCKET",
    "MATERIALS_BASE_URL",
    "PUBLIC_ORIGIN",
    "AWS_REGION",
    "CONSENT_POLICY_VERSION",
    "UPLOAD_GRANT_BUDGET_BYTES",
}


def fetch_config(parameter_name: str, run=subprocess.run) -> dict:
    parts = parameter_name.split("/")[1:] if parameter_name.startswith("/") else []
    if not _PARAMETER_NAME.fullmatch(parameter_name) or any(p in ("", ".", "..") for p in parts):
        raise ValueError("invalid app configuration parameter name")
    result = run(
        [
            "aws",
            "ssm",
            "get-parameter",
            "--name",
            parameter_name,
            "--with-decryption",
            "--query",
            "Parameter.Value",
            "--output",
            "text",
            "--no-cli-pager",
        ],
        check=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        timeout=20,
        shell=False,
    )
    value = json.loads(result.stdout)
    if not isinstance(value, dict) or set(value) != _CONFIG_KEYS:
        raise ValueError("app configuration fields do not match the fixed schema")
    validate_config(value)
    return value


def validate_config(value: dict) -> None:
    if not isinstance(value, dict) or set(value) != _CONFIG_KEYS:
        raise ValueError("app configuration fields do not match the fixed schema")
    if not isinstance(value["DB_DSN"], str) or any(c in value["DB_DSN"] for c in "\r\n$#'\""):
        raise ValueError("invalid DB_DSN value")
    dsn = urlsplit(value["DB_DSN"])
    query = parse_qs(dsn.query)
    if dsn.scheme != "postgresql" or not dsn.hostname or query.get("sslmode") != ["verify-full"]:
        raise ValueError("DB_DSN must use PostgreSQL TLS verify-full")
    if not _GOOGLE_CLIENT.fullmatch(str(value["GOOGLE_CLIENT_ID"])):
        raise ValueError("invalid Google client ID")
    if not isinstance(value["SESSION_SECRET"], str) or len(value["SESSION_SECRET"]) < 32:
        raise ValueError("session secret is too short")
    if not _TOKEN.fullmatch(str(value["BROWSER_WORKER_TOKEN"])):
        raise ValueError("invalid Browser Worker token")
    if not _BUCKET.fullmatch(str(value["S3_BUCKET"])):
        raise ValueError("invalid materials bucket")
    for key in ("MATERIALS_BASE_URL", "PUBLIC_ORIGIN"):
        parsed = urlsplit(str(value[key]))
        if parsed.scheme != "https" or not parsed.hostname or parsed.path not in ("", "/"):
            raise ValueError(f"{key} must be an exact HTTPS origin")
    if not re.fullmatch(r"[a-z0-9-]{3,32}", str(value["AWS_REGION"])):
        raise ValueError("invalid AWS region")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", str(value["CONSENT_POLICY_VERSION"])):
        raise ValueError("invalid consent policy version")
    if not str(value["UPLOAD_GRANT_BUDGET_BYTES"]).isdigit():
        raise ValueError("invalid upload grant budget")
    if any(isinstance(v, str) and any(c in v for c in "\r\n$#'\"") for v in value.values()):
        raise ValueError("unsupported character in app configuration")


def _write_env(path: Path, values: dict[str, str]) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        if hasattr(os, "fchmod"):
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="ascii", newline="\n", closefd=False) as stream:
            for key, value in values.items():
                stream.write(f"{key}={value}\n")
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        os.close(fd)
    os.replace(temporary, path)


def install_config(value: dict, api_path: Path, worker_path: Path) -> None:
    validate_config(value)
    api = {
        "DB_DSN": value["DB_DSN"],
        "DB_SSLMODE": "verify-full",
        "DB_SSLROOTCERT": "/etc/ssl/certs/rds-global-bundle.pem",
        "GOOGLE_CLIENT_ID": value["GOOGLE_CLIENT_ID"],
        "SESSION_SECRET": value["SESSION_SECRET"],
        "BROWSER_WORKER_TOKEN": value["BROWSER_WORKER_TOKEN"],
        "S3_BUCKET": value["S3_BUCKET"],
        "MATERIALS_BASE_URL": value["MATERIALS_BASE_URL"],
        "TRUSTED_ORIGINS": value["PUBLIC_ORIGIN"],
        "COOKIE_SECURE": "true",
        "EXTERNAL_EXECUTION_ENABLED": "false",
        "REFERENCE_OBSERVATION_ENABLED": "false",
        "CONSENT_POLICY_VERSION": value["CONSENT_POLICY_VERSION"],
        "UPLOAD_GRANT_BUDGET_BYTES": value["UPLOAD_GRANT_BUDGET_BYTES"],
        "AWS_REGION": value["AWS_REGION"],
    }
    worker = {
        "BROWSER_WORKER_TOKEN": value["BROWSER_WORKER_TOKEN"],
        "BROWSER_EXTERNAL_WRITES_ENABLED": "false",
        "BROWSER_LOGIN_ALLOW_ANY_HOSTS": "false",
        "TRUSTED_ORIGINS": value["PUBLIC_ORIGIN"],
    }
    _write_env(api_path, api)
    _write_env(worker_path, worker)


def main() -> int:
    try:
        parameter_name = os.environ["APP_CONFIG_PARAMETER_NAME"]
        config = fetch_config(parameter_name)
        install_config(
            config,
            Path("/run/chaja-you-dev/api.env"),
            Path("/run/chaja-you-dev/browser-worker.env"),
        )
    except Exception:
        print("Development app configuration refresh failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

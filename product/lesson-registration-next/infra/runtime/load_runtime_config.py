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
from urllib.parse import parse_qs, unquote, urlsplit

_PARAMETER_NAME = re.compile(r"^/[A-Za-z0-9_.\-/]{1,254}$")
_GOOGLE_CLIENT = re.compile(r"^[A-Za-z0-9._-]+\.apps\.googleusercontent\.com$")
_TOKEN = re.compile(r"^[A-Za-z0-9_-]{32,256}$")
_BUCKET = re.compile(r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$")
_EGRESS_HOST = re.compile(r"^(?=.{1,253}$)[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$", re.I)
_AI_POLICY_VERSION = "dev-ai-transfer-20261228-v1"
_PUBLIC_REFERENCE_PAGES = {
    "https://hiphople.com/",
    "https://hiphople.com/market",
    "https://hiphople.com/market/category/27718911",
    "https://hiphopplaya.com/",
    "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise",
    "https://hiphopplaya.com/g2/bbs/login.php",
    "https://kmong.com/",
    "https://prompie.com/",
    "https://prompie.com/accounts/login/",
    "https://soomgo.com/",
    "https://soomgo.com/login",
    "https://www.mule.co.kr/",
    "https://www.mule.co.kr/bbs/info/lesson",
}
_PLAYA_EDITOR_HOST = "dev.mania.kr"
_AI_LEDGER_PATH = "/var/lib/chaja-you-dev/ai-budget/spend.sqlite3"
_CONFIG_KEYS = {
    "DB_DSN",
    "DB_MIGRATION_DSN",
    "GOOGLE_CLIENT_ID",
    "SESSION_SECRET",
    "BROWSER_WORKER_TOKEN",
    "S3_BUCKET",
    "MATERIALS_BASE_URL",
    "PUBLIC_ORIGIN",
    "TRUSTED_ORIGINS",
    "REMOTE_VIEWER_BASE_URL",
    "AWS_REGION",
    "CONSENT_POLICY_VERSION",
    "UPLOAD_GRANT_BUDGET_BYTES",
    "BROWSER_EGRESS_ALLOWED_HOSTS",
    "BROWSER_EXTERNAL_WRITE_HOSTS",
    "BROWSER_REFERENCE_PUBLIC_PAGES",
    "BROWSER_REFERENCE_PUBLIC_ASSETS",
    "EXTERNAL_EXECUTION_ENABLED",
    "BROWSER_EXTERNAL_WRITES_ENABLED",
    "DEV_QA_REFERENCE_POLICY_ENABLED",
    "BROWSER_LOGIN_ALLOW_ANY_HOSTS",
    "REFERENCE_OBSERVATION_ENABLED",
    "OPENAI_API_KEY",
    "OPENAI_MODEL",
    "W03_MAX_INPUT_TOKENS",
    "W03_MAX_OUTPUT_TOKENS",
    "MA_MAX_INPUT_TOKENS",
    "MA_MAX_OUTPUT_TOKENS",
    "AI_MONTHLY_BUDGET_USD",
    "AI_STOP_AT_USD",
    "AI_TRANSFER_POLICY_VERSION",
}
# Optional, paired dev-only controls. Missing means OFF; keep existing
# deployment parameters compatible until the operator approves activation.
_KMONG_RENEWAL_FLAGS = {
    "BROWSER_KMONG_DEV_AUTH_RENEWAL",
    "BROWSER_KMONG_DEV_AUTH_RENEWAL_PROXY_VERIFIED",
}


_LOCAL_DEMO_FLAGS = {"CHAJAYOU_DEV_LOCAL_DEMO_ENABLED", "CHAJAYOU_DEV_LOCAL_DEMO_OWNER_ID"}


def reference_allowlists() -> tuple[set[str], set[str], set[str]]:
    """Return exact hosts and public observation pages from the pinned seed Reference set."""
    # The deployed host has the digest-verified generated scope next to this loader.
    manifest = Path(__file__).with_name("reference_scope.json")
    if manifest.is_file():
        value = json.loads(manifest.read_text(encoding="utf-8"))
        if not isinstance(value, dict) or set(value) != {"hosts", "write_hosts", "public_pages"}:
            raise ValueError("invalid deployed Reference scope manifest")
        for entries in value.values():
            if not isinstance(entries, list) or any(not isinstance(item, str) for item in entries) or len(entries) != len(set(entries)):
                raise ValueError("invalid deployed Reference scope entries")
        hosts, write_hosts, pages = (set(value[name]) for name in ("hosts", "write_hosts", "public_pages"))
        if (not hosts or not write_hosts or not write_hosts <= hosts
                or any(not _EGRESS_HOST.fullmatch(host) or host != host.lower() for host in hosts)
                or pages != _PUBLIC_REFERENCE_PAGES):
            raise ValueError("deployed Reference scope violates the fixed policy")
        return hosts, write_hosts, pages
    root = Path(__file__).resolve().parents[2] / "backend" / "app" / "adapters" / "platform_seed"
    roles = json.loads((root / "read_roles.json").read_text(encoding="utf-8"))
    hosts: set[str] = set()
    write_hosts: set[str] = set()
    for origin, role in roles.items():
        parsed = urlsplit(origin)
        if parsed.scheme != "https" or not parsed.hostname or parsed.path not in ("", "/"):
            raise ValueError("pinned platform role has an invalid HTTPS origin")
        hosts.add(parsed.hostname)
        write_hosts.add(parsed.hostname)
        for host in (*role.get("extra_hosts", ()), *role.get("login_hosts", ())):
            if not isinstance(host, str) or not _EGRESS_HOST.fullmatch(host) or host != host.lower():
                raise ValueError("pinned platform role has an invalid exact extra host")
            hosts.add(host)
    # This exact editor asset host is required by the pinned Hiphopplaya write adapter.
    hosts.add(_PLAYA_EDITOR_HOST)
    pages: set[str] = set()
    for path in sorted((root / "references").glob("*.json")):
        reference = json.loads(path.read_text(encoding="utf-8")).get("reference", {})
        pages.update(
            page["page_url"] for page in reference.get("pages", [])
            if isinstance(page, dict) and isinstance(page.get("page_url"), str)
            and "{" not in page["page_url"] and "}" not in page["page_url"]
        )
    if not _PUBLIC_REFERENCE_PAGES <= pages:
        raise ValueError("public QA scope is not contained in the pinned Reference pages")
    return hosts, write_hosts, set(_PUBLIC_REFERENCE_PAGES)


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
    validate_config(value)
    return value


def validate_config(value: dict) -> None:
    if not isinstance(value, dict) or set(value) not in (
            _CONFIG_KEYS, _CONFIG_KEYS | _KMONG_RENEWAL_FLAGS,
            _CONFIG_KEYS | _LOCAL_DEMO_FLAGS, _CONFIG_KEYS | _KMONG_RENEWAL_FLAGS | _LOCAL_DEMO_FLAGS):
        raise ValueError("app configuration fields do not match the fixed schema")
    if _KMONG_RENEWAL_FLAGS <= set(value):
        enabled = value["BROWSER_KMONG_DEV_AUTH_RENEWAL"]
        verified = value["BROWSER_KMONG_DEV_AUTH_RENEWAL_PROXY_VERIFIED"]
        if type(enabled) is not bool or type(verified) is not bool or enabled != verified:
            raise ValueError("Kmong renewal flags must be explicit paired booleans")
    if _LOCAL_DEMO_FLAGS <= set(value):
        enabled, owner = value["CHAJAYOU_DEV_LOCAL_DEMO_ENABLED"], value["CHAJAYOU_DEV_LOCAL_DEMO_OWNER_ID"]
        if type(enabled) is not bool or (enabled and (type(owner) is not int or not 1 <= owner < 10**18)) or (not enabled and owner is not None):
            raise ValueError("local demo requires a paired explicit development owner")
    for key in ("DB_DSN", "DB_MIGRATION_DSN"):
        raw_dsn = value[key]
        if not isinstance(raw_dsn, str) or any(c in raw_dsn for c in "\r\n$#'\""):
            raise ValueError(f"invalid {key} value")
        dsn = urlsplit(raw_dsn)
        if dsn.scheme != "postgresql" or not dsn.hostname or parse_qs(dsn.query).get("sslmode") != ["verify-full"]:
            raise ValueError(f"{key} must use PostgreSQL TLS verify-full")
    app_dsn = urlsplit(value["DB_DSN"])
    migration_dsn = urlsplit(value["DB_MIGRATION_DSN"])
    if (not app_dsn.username or not migration_dsn.username
            or unquote(app_dsn.username) == unquote(migration_dsn.username)
            or app_dsn.path != migration_dsn.path):
        raise ValueError("application and migration DSNs require separate users for the same database")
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
        if parsed.scheme != "https" or not parsed.hostname or parsed.path != "" or parsed.query or parsed.fragment:
            raise ValueError(f"{key} must be an exact HTTPS origin")
    origin = value["PUBLIC_ORIGIN"]
    if any(value[name] != origin for name in ("TRUSTED_ORIGINS", "REMOTE_VIEWER_BASE_URL", "MATERIALS_BASE_URL")):
        raise ValueError("public, trusted, remote-viewer and materials origins must be identical")
    if origin != origin.lower():
        raise ValueError("development HTTPS origin must be canonical lowercase")
    if not re.fullmatch(r"[a-z0-9-]{3,32}", str(value["AWS_REGION"])):
        raise ValueError("invalid AWS region")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", str(value["CONSENT_POLICY_VERSION"])):
        raise ValueError("invalid consent policy version")
    if not str(value["UPLOAD_GRANT_BUDGET_BYTES"]).isdigit():
        raise ValueError("invalid upload grant budget")
    hosts, write_hosts, public_pages = reference_allowlists()
    for name, expected, allow_empty in (
        ("BROWSER_EGRESS_ALLOWED_HOSTS", hosts, False),
        ("BROWSER_EXTERNAL_WRITE_HOSTS", write_hosts, False),
        ("BROWSER_REFERENCE_PUBLIC_PAGES", public_pages, False),
        ("BROWSER_REFERENCE_PUBLIC_ASSETS", set(), True),
    ):
        entries = value[name]
        if (not isinstance(entries, list) or any(not isinstance(item, str) for item in entries)
                or len(entries) != len(set(entries)) or (not entries and not allow_empty)
                or set(entries) != expected):
            raise ValueError(f"{name} does not match the exact development Reference scope")
    if (value["EXTERNAL_EXECUTION_ENABLED"] is not True
            or value["BROWSER_EXTERNAL_WRITES_ENABLED"] is not True
            or value["DEV_QA_REFERENCE_POLICY_ENABLED"] is not True
            or value["REFERENCE_OBSERVATION_ENABLED"] is not False
            or value["BROWSER_LOGIN_ALLOW_ANY_HOSTS"] is not False):
        raise ValueError("development QA execution settings do not match the bounded policy")
    if not isinstance(value["OPENAI_API_KEY"], str) or len(value["OPENAI_API_KEY"].strip()) < 20:
        raise ValueError("development OpenAI SecureString must contain a key")
    if value["OPENAI_MODEL"] != "gpt-6-luna":
        raise ValueError("development OpenAI model is not the approved pinned model")
    if any(value[name] != wanted for name, wanted in {
        "W03_MAX_INPUT_TOKENS": 32768, "W03_MAX_OUTPUT_TOKENS": 2048,
        "MA_MAX_INPUT_TOKENS": 16384, "MA_MAX_OUTPUT_TOKENS": 1024,
        "AI_MONTHLY_BUDGET_USD": 20, "AI_STOP_AT_USD": 18,
        "AI_TRANSFER_POLICY_VERSION": _AI_POLICY_VERSION,
    }.items()):
        raise ValueError("development AI profile does not match the approved policy")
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


def _write_secret(path: Path, secret: str) -> None:
    if not secret or any(char.isspace() for char in secret):
        raise ValueError("invalid OpenAI key material")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o440)
    try:
        if hasattr(os, "fchmod"):
            os.fchmod(fd, 0o440)
        if hasattr(os, "fchown") and hasattr(os, "geteuid") and os.geteuid() == 0:
            os.fchown(fd, 0, 10001)
        with os.fdopen(fd, "w", encoding="ascii", closefd=False) as stream:
            stream.write(secret.strip())
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        os.close(fd)
    os.replace(temporary, path)
    path.chmod(0o440)


def install_config(value: dict, api_path: Path, worker_path: Path) -> None:
    validate_config(value)
    hosts = value["BROWSER_EGRESS_ALLOWED_HOSTS"]
    pages = value["BROWSER_REFERENCE_PUBLIC_PAGES"]
    write_hosts = value["BROWSER_EXTERNAL_WRITE_HOSTS"]
    key_path = api_path.with_name("openai.key")
    _write_secret(key_path, value["OPENAI_API_KEY"])
    metrics_path = api_path.with_name("metrics.key")
    if not metrics_path.exists():
        _write_secret(metrics_path, secrets.token_urlsafe(48))
    api = {
        "DB_DSN": value["DB_DSN"],
        "DB_SSLMODE": "verify-full",
        "DB_SSLROOTCERT": "/etc/ssl/certs/rds-global-bundle.pem",
        "GOOGLE_CLIENT_ID": value["GOOGLE_CLIENT_ID"],
        "SESSION_SECRET": value["SESSION_SECRET"],
        "BROWSER_WORKER_TOKEN": value["BROWSER_WORKER_TOKEN"],
        "S3_BUCKET": value["S3_BUCKET"],
        "MATERIALS_BASE_URL": value["MATERIALS_BASE_URL"],
        "PUBLIC_ORIGIN": value["PUBLIC_ORIGIN"],
        "TRUSTED_ORIGINS": value["TRUSTED_ORIGINS"],
        "REMOTE_VIEWER_BASE_URL": value["REMOTE_VIEWER_BASE_URL"],
        "COOKIE_SECURE": "true",
        "EXTERNAL_EXECUTION_ENABLED": "true",
        "BROWSER_EXTERNAL_WRITES_ENABLED": "true",
        "BROWSER_EXTERNAL_WRITE_HOSTS": ",".join(write_hosts),
        "DEV_QA_REFERENCE_POLICY_ENABLED": "true",
        "DEV_QA_CELL_NAME": "DevCell01",
        "CHAJAYOU_DEPLOYMENT_ENV": "development",
        "CHAJAYOU_DEV_QA_ENABLED": "true",
        "CHAJAYOU_DEV_QA_ORIGIN": value["PUBLIC_ORIGIN"],
        "CHAJAYOU_DEV_LOCAL_DEMO_ENABLED": str(value.get("CHAJAYOU_DEV_LOCAL_DEMO_ENABLED", False)).lower(),
        "CHAJAYOU_DEV_LOCAL_DEMO_OWNER_ID": str(value.get("CHAJAYOU_DEV_LOCAL_DEMO_OWNER_ID") or ""),
        "REFERENCE_OBSERVATION_ENABLED": "false",
        "BROWSER_REFERENCE_PUBLIC_PAGES": ",".join(pages),
        "CONSENT_POLICY_VERSION": value["CONSENT_POLICY_VERSION"],
        "AI_TRANSFER_POLICY_VERSION": value["AI_TRANSFER_POLICY_VERSION"],
        "OPENAI_API_KEY_FILE": "/run/secrets/openai_api_key",
        "METRICS_BEARER_TOKEN_FILE": "/run/secrets/backend_metrics_token",
        "OPENAI_MODEL": value["OPENAI_MODEL"],
        "W03_MAX_INPUT_TOKENS": str(value["W03_MAX_INPUT_TOKENS"]),
        "W03_MAX_OUTPUT_TOKENS": str(value["W03_MAX_OUTPUT_TOKENS"]),
        "MA_MAX_INPUT_TOKENS": str(value["MA_MAX_INPUT_TOKENS"]),
        "MA_MAX_OUTPUT_TOKENS": str(value["MA_MAX_OUTPUT_TOKENS"]),
        "DEV_QA_AI_BUDGET_ENABLED": "true",
        "AI_BUDGET_LEDGER_PATH": _AI_LEDGER_PATH,
        "AI_MONTHLY_BUDGET_USD": str(value["AI_MONTHLY_BUDGET_USD"]),
        "AI_STOP_AT_USD": str(value["AI_STOP_AT_USD"]),
        "UPLOAD_GRANT_BUDGET_BYTES": value["UPLOAD_GRANT_BUDGET_BYTES"],
        "AWS_REGION": value["AWS_REGION"],
    }
    worker = {
        "BROWSER_WORKER_TOKEN": value["BROWSER_WORKER_TOKEN"],
        "BROWSER_EXTERNAL_WRITES_ENABLED": "true",
        "BROWSER_EXTERNAL_WRITE_HOSTS": ",".join(write_hosts),
        "BROWSER_LOGIN_ALLOW_ANY_HOSTS": "false",
        "TRUSTED_ORIGINS": value["TRUSTED_ORIGINS"],
        "BROWSER_REFERENCE_PUBLIC_PAGES": ",".join(pages),
        "BROWSER_REFERENCE_PUBLIC_ASSETS": ",".join(value["BROWSER_REFERENCE_PUBLIC_ASSETS"]),
        "BROWSER_UPSTREAM_PROXY": "egress-proxy:3128",
        "CHAJAYOU_DEPLOYMENT_ENV": "development",
        "DEV_QA_CELL_NAME": "DevCell01",
        "BROWSER_KMONG_DEV_AUTH_RENEWAL": str(value.get("BROWSER_KMONG_DEV_AUTH_RENEWAL", False)).lower(),
        "BROWSER_KMONG_DEV_AUTH_RENEWAL_PROXY_VERIFIED": str(value.get("BROWSER_KMONG_DEV_AUTH_RENEWAL_PROXY_VERIFIED", False)).lower(),
    }
    migration_path = api_path.with_name("migration.env")
    egress_path = api_path.with_name("egress-proxy.env")
    _write_env(api_path, api)
    _write_env(worker_path, worker)
    _write_env(migration_path, {"DB_DSN": value["DB_MIGRATION_DSN"], "APP_DB_DSN": value["DB_DSN"],
                                "DB_SCHEMA": "chajayou",
                                "DB_SSLMODE": "verify-full",
                                "DB_SSLROOTCERT": "/etc/ssl/certs/rds-global-bundle.pem"})
    _write_env(egress_path, {"BROWSER_EGRESS_ALLOWED_HOSTS": ",".join(hosts)})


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

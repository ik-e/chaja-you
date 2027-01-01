"""Reject newly added files that must not be published in this repository."""

from __future__ import annotations

import argparse
import subprocess
import sys

FORBIDDEN_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".p8", ".jks", ".keystore"}
FORBIDDEN_NAMES = {
    "credentials",
    "credentials.json",
    "service-account.json",
    "service_account.json",
    "id_rsa",
    "id_ecdsa",
    "id_ed25519",
}


def forbidden_reason(path: str) -> str | None:
    normalized = path.replace("\\", "/").lower()
    parts = normalized.split("/")
    name = parts[-1]
    if name.startswith(".env") and name != ".env.example":
        return "environment file"
    if name in FORBIDDEN_NAMES:
        return "credential file"
    if any(part in {".ssh", ".aws"} for part in parts):
        return "private credential directory"
    if any(name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
        return "private key or certificate file"
    return None


def changed_paths(base: str, head: str) -> list[str]:
    result = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=ACMR", "-z", f"{base}...{head}"],
        check=True,
        capture_output=True,
    )
    return [
        item.decode("utf-8", errors="surrogateescape")
        for item in result.stdout.split(b"\0")
        if item
    ]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    args = parser.parse_args()
    try:
        paths = changed_paths(args.base, args.head)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Unable to inspect changed paths: {exc}", file=sys.stderr)
        return 2

    violations = [(path, forbidden_reason(path)) for path in paths]
    violations = [(path, reason) for path, reason in violations if reason]
    if violations:
        for path, reason in violations:
            print(f"Blocked prohibited file ({reason}): {path}")
        return 1
    print(f"Checked {len(paths)} added or modified paths; no prohibited files found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

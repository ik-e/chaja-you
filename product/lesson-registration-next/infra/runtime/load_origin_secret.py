"""Read a SecureString into a root-owned, caddy-readable tmpfs env file."""

from __future__ import annotations

import argparse
import os
import re
import secrets
import subprocess
import sys
from pathlib import Path

try:
    import grp
except ImportError:  # Windows unit tests do not have Unix group lookup.
    grp = None

_PARAMETER_NAME = re.compile(r"^/[A-Za-z0-9_.\-/]{1,254}$")
_ORIGIN_SECRET = re.compile(r"^[A-Za-z0-9_-]{43}$")


def fetch_origin_secret(parameter_name: str, run=subprocess.run) -> str:
    segments = parameter_name.split("/")[1:] if parameter_name.startswith("/") else []
    if not _PARAMETER_NAME.fullmatch(parameter_name) or any(
        part in ("", ".", "..") for part in segments
    ):
        raise ValueError("invalid origin secret parameter name")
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
        ],
        check=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        timeout=15,
        shell=False,
    )
    value = result.stdout.rstrip("\r\n")
    if not _ORIGIN_SECRET.fullmatch(value):
        raise ValueError("origin secret has an invalid format")
    return value


def write_origin_secret_env(path: Path, value: str, *, group_id: int | None = None) -> None:
    if not _ORIGIN_SECRET.fullmatch(value):
        raise ValueError("origin secret has an invalid format")
    path.parent.mkdir(mode=0o750, parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o640)
    try:
        if hasattr(os, "fchmod"):
            os.fchmod(fd, 0o640)
        else:
            os.chmod(temporary, 0o640)
        if group_id is not None:
            os.fchown(fd, os.getuid(), group_id)
        with os.fdopen(fd, "w", encoding="ascii", newline="\n", closefd=False) as stream:
            stream.write(f"ORIGIN_SECRET={value}\n")
            stream.flush()
            os.fsync(fd)
        os.close(fd)
        fd = -1
        os.replace(temporary, path)
        os.chmod(path, 0o640)
        if group_id is not None:
            os.chown(path, os.getuid(), group_id)
        if os.name != "nt":
            directory_fd = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
    finally:
        if fd >= 0:
            os.close(fd)
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("/run/chaja-caddy/origin-secret.env"))
    args = parser.parse_args(argv)
    try:
        parameter_name = os.environ["ORIGIN_SECRET_PARAMETER_NAME"]
        value = fetch_origin_secret(parameter_name)
        if grp is None:
            raise RuntimeError("Unix caddy group lookup is unavailable")
        caddy_gid = grp.getgrnam("caddy").gr_gid
        write_origin_secret_env(args.output, value, group_id=caddy_gid)
    except Exception:
        print("Caddy origin secret refresh failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

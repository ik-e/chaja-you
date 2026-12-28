#!/usr/bin/env python3
"""Short-lived API role credentials over a private Unix socket."""

from __future__ import annotations

import json
import os
import socket
import socketserver
import struct
import subprocess
import threading
import time
from datetime import datetime, timezone

SOCKET_PATH = "/run/chaja-you-dev/credentials/aws.sock"
_ALLOWED_UIDS = {0, 10001}


def assume_role(role_arn: str, *, run=subprocess.run) -> dict:
    result = run(
        [
            "aws",
            "sts",
            "assume-role",
            "--role-arn",
            role_arn,
            "--role-session-name",
            "chaja-you-dev-api",
            "--duration-seconds",
            "3600",
            "--output",
            "json",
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
    credentials = json.loads(result.stdout)["Credentials"]
    response = {
        "Version": 1,
        "AccessKeyId": credentials["AccessKeyId"],
        "SecretAccessKey": credentials["SecretAccessKey"],
        "SessionToken": credentials["SessionToken"],
        "Expiration": credentials["Expiration"],
    }
    expiry = datetime.fromisoformat(response["Expiration"].replace("Z", "+00:00"))
    if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):
        raise ValueError("assumed role credentials are expired")
    return response


class CredentialCache:
    def __init__(self, role_arn: str, *, run=subprocess.run):
        self.role_arn = role_arn
        self.run = run
        self._lock = threading.Lock()
        self._value: dict | None = None
        self._expiry = 0.0

    def get(self) -> dict:
        with self._lock:
            if self._value is not None and time.time() < self._expiry - 300:
                return self._value
            value = assume_role(self.role_arn, run=self.run)
            expiry = datetime.fromisoformat(value["Expiration"].replace("Z", "+00:00"))
            self._value = value
            self._expiry = expiry.timestamp()
            return value


class BrokerHandler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        try:
            if not hasattr(socket, "SO_PEERCRED"):
                raise PermissionError("peer credentials unavailable")
            credentials = self.request.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
            _pid, uid, _gid = struct.unpack("3i", credentials)
            if uid not in _ALLOWED_UIDS:
                raise PermissionError("peer rejected")
            if self.rfile.readline(32) != b"credentials\n":
                raise ValueError("unsupported request")
            value = self.server.cache.get()  # type: ignore[attr-defined]
            self.wfile.write(json.dumps(value, separators=(",", ":")).encode("ascii") + b"\n")
        except Exception:
            self.wfile.write(b"{}\n")


if hasattr(socketserver, "UnixStreamServer"):

    class BrokerServer(socketserver.ThreadingUnixStreamServer):
        daemon_threads = True
        allow_reuse_address = False

        def __init__(self, path: str, cache: CredentialCache):
            self.cache = cache
            super().__init__(path, BrokerHandler)

else:  # pragma: no cover - exercised only by Windows offline test hosts

    class BrokerServer:
        def __init__(self, path: str, cache: CredentialCache):
            raise RuntimeError("credential broker requires Linux Unix sockets")


def main() -> int:
    role_arn = os.environ.get("API_ROLE_ARN", "")
    if not role_arn.startswith("arn:aws:iam::"):
        return 2
    os.makedirs(os.path.dirname(SOCKET_PATH), mode=0o750, exist_ok=True)
    try:
        os.unlink(SOCKET_PATH)
    except FileNotFoundError:
        pass
    with BrokerServer(SOCKET_PATH, CredentialCache(role_arn)) as server:
        os.chmod(SOCKET_PATH, 0o660)
        os.chown(SOCKET_PATH, 0, int(os.environ.get("API_SOCKET_GID", "10002")))
        server.serve_forever(poll_interval=0.5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

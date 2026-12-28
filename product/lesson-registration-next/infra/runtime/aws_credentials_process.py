#!/usr/bin/env python3
"""AWS credential_process client for the API-only Unix socket broker."""

from __future__ import annotations

import json
import socket
import sys

SOCKET_PATH = "/run/chaja-you-dev/credentials/aws.sock"


def main() -> int:
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            connection.settimeout(5)
            connection.connect(SOCKET_PATH)
            connection.sendall(b"credentials\n")
            with connection.makefile("rb") as stream:
                raw = stream.readline(16_385)
        if not raw or len(raw) > 16_384:
            raise ValueError("invalid broker response")
        value = json.loads(raw)
        required = {"Version", "AccessKeyId", "SecretAccessKey", "SessionToken", "Expiration"}
        if set(value) != required or value["Version"] != 1:
            raise ValueError("invalid broker response")
        sys.stdout.write(json.dumps(value, separators=(",", ":")) + "\n")
        return 0
    except Exception:
        print("API credential broker unavailable", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

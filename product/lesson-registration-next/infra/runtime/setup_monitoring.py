#!/usr/bin/env python3
"""Initialize private monitoring storage and a unique Grafana admin credential."""
import os
import secrets
from pathlib import Path

ROOT = Path("/var/lib/chaja-you-dev")

def main() -> None:
    for name, uid, gid in (("prometheus", 65534, 65534), ("grafana", 472, 472),
                           ("monitoring-secrets", 0, 0)):
        path = ROOT / name
        path.mkdir(mode=0o700, exist_ok=True)
        os.chown(path, uid, gid)
        path.chmod(0o700)
    textfiles = ROOT / "node-textfiles"
    textfiles.mkdir(mode=0o755, exist_ok=True)
    os.chown(textfiles, 0, 0)
    textfiles.chmod(0o755)
    password = ROOT / "monitoring-secrets/grafana-admin"
    if not password.exists():
        fd = os.open(password, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o440)
        try:
            os.fchown(fd, 0, 472)
            os.write(fd, secrets.token_urlsafe(48).encode("ascii"))
            os.fsync(fd)
        finally:
            os.close(fd)
    if password.stat().st_uid != 0 or password.stat().st_gid != 472 or password.stat().st_mode & 0o777 != 0o440:
        raise RuntimeError("invalid Grafana credential ownership")

if __name__ == "__main__":
    main()

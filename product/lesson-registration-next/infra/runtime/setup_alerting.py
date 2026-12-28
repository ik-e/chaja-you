#!/usr/bin/env python3
"""Create only the opt-in alerting state and webhook credential; never print it."""
import os
import secrets
from pathlib import Path

ROOT = Path("/var/lib/chaja-you-dev")

def main():
    state = ROOT / "alertmanager"
    state.mkdir(mode=0o700, exist_ok=True)
    os.chown(state,65534,65534)
    state.chmod(0o700)
    parent = ROOT / "monitoring-secrets"
    parent.mkdir(mode=0o700,exist_ok=True)
    os.chown(parent,0,0)
    parent.chmod(0o700)
    token = parent / "alert-webhook"
    if not token.exists():
        fd=os.open(token,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o440)
        try:
            os.fchown(fd,0,65534)
            os.fchmod(fd,0o440)
            os.write(fd,secrets.token_urlsafe(48).encode("ascii"))
            os.fsync(fd)
        finally:
            os.close(fd)
    st=token.stat()
    if (st.st_uid,st.st_gid,st.st_mode&0o777)!=(0,65534,0o440):
        raise RuntimeError("invalid webhook credential permissions")

if __name__=="__main__":
    main()

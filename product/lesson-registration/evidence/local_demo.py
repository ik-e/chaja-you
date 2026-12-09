"""Start the user-operated, loopback-only synthetic lesson-registration demo."""
from __future__ import annotations

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests/modules/app"))

OWNER = "a4a4a4a4-0000-4000-8000-000000000004"
ACCOUNT = "a4a4a4a4-0000-4000-8000-0000000000e1"
NATIVE = "r04-native-1"


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def main():
    if os.name != "nt":
        raise SystemExit("This retained-auth demo requires Windows DPAPI CurrentUser.")
    dsn = os.environ.get("LR_DATABASE_URL", "").strip()
    if not dsn:
        raise SystemExit("Set LR_DATABASE_URL to an initialized local lr_demo_* database; the value is never printed.")
    import psycopg
    from psycopg.conninfo import conninfo_to_dict
    from lesson_registration.app.pg_admin import inspect

    parts = conninfo_to_dict(dsn)
    if parts.get("host") not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("The local demo accepts a loopback PostgreSQL host only.")
    if not (parts.get("dbname") or "").startswith("lr_demo_"):
        raise SystemExit("Use a disposable database whose name starts with lr_demo_.")
    with psycopg.connect(dsn) as conn:
        version = int(conn.execute("SHOW server_version_num").fetchone()[0])
        schema = inspect(conn)
    if (not 140000 <= version < 150000 or schema["tables"] != 9 or schema["columns"] != 97
            or schema["missing"]):
        raise SystemExit("The demo needs an initialized PostgreSQL 14 database (9 tables, 97 columns).")

    os.environ["LR_ENVIRONMENT"] = "mock"
    from fixtures.platforms.kmong.mock_kmong import MockKmong
    from tests.modules.app.e2e_kmong_first_registration import ACCOUNT as _ACCOUNT
    from tests.modules.app.e2e_kmong_first_registration import NATIVE as _NATIVE

    assert (_ACCOUNT, _NATIVE) == (ACCOUNT, NATIVE)
    # Stretch only synthetic site responses so the read-only backend-browser observer can attach and show frames.
    site = MockKmong(accounts=(NATIVE,), response_delay_ms=600).start()
    server = None
    with tempfile.TemporaryDirectory(prefix="lr-demo-assets-") as assets, \
            tempfile.TemporaryDirectory(prefix="lr-demo-auth-") as auth_state:
        (Path(assets) / "synthetic-image").write_bytes(
            (ROOT / "fixtures/shared/mock-image.png").read_bytes())
        with psycopg.connect(dsn, autocommit=True) as conn:
            conn.execute((ROOT / "web/dev/seed-local-owner.sql").read_text(encoding="utf-8"))
        port = free_port()
        origin = f"http://127.0.0.1:{port}"
        env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(ROOT / "src"), str(ROOT)]),
               "LR_BIND": "127.0.0.1", "LR_PORT": str(port), "LR_WORKER_INTERVAL": "1.5",
               "LR_PORTS": "integration", "LR_R05_PORTS": "lesson_registration.platforms.kmong.host_ports:build",
               "LR_R05_KMONG_MOCK_ORIGIN": site.base_url,
               "LR_R05_KMONG_MOCK_ALLOWED_ACCOUNT_ID": ACCOUNT,
               "LR_R05_KMONG_MOCK_ALLOWED_NATIVE_KEY": NATIVE,
               "LR_MOCK_ASSET_DIR": assets, "LR_AUTH_STATE_DIR": auth_state,
               "LR_WEB_DIR": str(ROOT / "web"), "LR_MOCK_OWNER": OWNER,
               "LR_ALLOWED_ORIGINS": origin}
        server = subprocess.Popen([sys.executable, "-m", "lesson_registration.app.pg_serve"],
                                  cwd=ROOT, env=env)
        try:
            for _ in range(150):
                try:
                    with urllib.request.urlopen(origin + "/healthz", timeout=1) as response:
                        health = json.loads(response.read())
                    break
                except OSError:
                    if server.poll() is not None:
                        raise SystemExit("The local demo server stopped during startup.")
                    time.sleep(0.2)
            else:
                raise SystemExit("The local demo server did not become ready.")
            if health.get("ports", {}).get("runtime") != "r05" or health.get("ports", {}).get("preparer") != "r02":
                raise SystemExit("The server did not load the expected R02/R05 integration ports.")
            # The browser otherwise falls back to the development API at port 8000.
            # Pin the page to this launcher's random API port and seeded mock owner.
            demo_url = f"{origin}/?api={origin}&owner={OWNER}"
            print(f"Local synthetic demo: {demo_url}", flush=True)
            print("Login in the Viewer with this synthetic account:", flush=True)
            print(f"  account: {NATIVE}\n  password: {site.accounts[NATIVE]}", flush=True)
            print("Environment: MOCK + loopback; no OpenAI or real platform calls. Ctrl+C stops both servers.", flush=True)
            while server.poll() is None:
                time.sleep(0.5)
        except KeyboardInterrupt:
            print("Stopping the local demo.", flush=True)
        finally:
            if server.poll() is None:
                server.terminate()
                try:
                    server.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait(timeout=5)
            site.stop()


if __name__ == "__main__":
    main()

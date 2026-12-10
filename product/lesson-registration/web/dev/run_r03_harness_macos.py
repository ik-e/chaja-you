"""R04 F6 로컬 재현용 래퍼(macOS). R03 후보 체크아웃에 이 web/을 얹은 뒤 그 product/lesson-registration에서 실행한다. R03 하네스(e2e_kmong_*.py)는 고치지 않고 두 가지 환경 차이만 바꿔 끼운다.

1) DB: 하네스는 Windows PostgreSQL 14(initdb.exe/pg_ctl.exe)로 임시 클러스터를 만든다. macOS에는 PG 14 실행 파일이 없어서
   매번 새 비밀번호로 임시 Docker postgres:14 컨테이너를 띄우고, 하네스와 같은 고정 설계 커밋의 DDL을 적용한다.
2) 브라우저: Playwright 번들 Chromium 대신 설치된 Google Chrome(channel="chrome")을 쓴다.

사용: cwd = <R03 작업 폴더>/product/lesson-registration
    uv run --locked --python 3.12 --group app --group remote --group verification --with jsonschema \
        python web/dev/run_r03_harness_macos.py first|scenarios|f3 [KM-T06 ...]
필요: Docker(postgres:14 이미지), Google Chrome. Windows에서 R03 기본 절차(PG_BIN)를 쓸 수 있으면 이 래퍼는 필요 없다.
비밀번호는 환경변수로만 docker에 넘기고 출력하지 않는다.
"""
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time

ROOT = Path.cwd()
APP_TESTS = ROOT / "tests" / "modules" / "app"
sys.path.insert(0, str(APP_TESTS))
sys.path.insert(0, str(APP_TESTS / "postgres"))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

import psycopg  # noqa: E402
from playwright.sync_api._generated import BrowserType  # noqa: E402

import test_foundation  # noqa: E402

_launch = BrowserType.launch


def _launch_chrome(self, *args, **kwargs):
    kwargs.setdefault("channel", "chrome")
    return _launch(self, *args, **kwargs)


BrowserType.launch = _launch_chrome
# 서버 안의 R05 Runtime도 같은 브라우저를 쓰게 한다(R05가 지원하는 설정: remote/browser.py LR_BROWSER_CHANNEL).
os.environ.setdefault("LR_BROWSER_CHANNEL", "chrome")


def _free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _setup(cls):
    port, name = _free_port(), "r04-f6-pg14-" + secrets.token_hex(4)
    password = secrets.token_hex(24)
    env = {**os.environ, "POSTGRES_PASSWORD": password}
    subprocess.run(["docker", "run", "-d", "--rm", "--name", name, "-e", "POSTGRES_USER=r03", "-e", "POSTGRES_PASSWORD",
                    "-p", f"127.0.0.1:{port}:5432", "postgres:14"], check=True, env=env, stdout=subprocess.DEVNULL)
    cls.addClassCleanup(subprocess.run, ["docker", "stop", name], check=False, stdout=subprocess.DEVNULL)
    cls.dsn = f"host=127.0.0.1 port={port} user=r03 password={password} dbname=postgres"
    end = time.monotonic() + 60
    while True:
        try:
            with psycopg.connect(cls.dsn, connect_timeout=2) as conn:
                version = conn.execute("SHOW server_version").fetchone()[0]
                break
        except psycopg.OperationalError:
            if time.monotonic() > end:
                raise
            time.sleep(0.5)
    print(f"[F6] disposable PostgreSQL {version} ({name})", flush=True)
    ddl = subprocess.check_output(["git", "show", f"{test_foundation.DESIGN}:{test_foundation.DDL}"], cwd=ROOT).decode("utf-8")
    with psycopg.connect(cls.dsn, autocommit=True) as conn:
        conn.execute(ddl)
    cls.store = test_foundation.PostgresStore(cls.dsn)


test_foundation.FoundationTests.setUpClass = classmethod(_setup)

if __name__ == "__main__":
    mode, rest = sys.argv[1], sys.argv[2:]
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    print(f"[F6] R03 HEAD {head}; web overlay: {subprocess.check_output(['git', 'status', '--short', 'web'], cwd=ROOT, text=True).count(chr(10))} files", flush=True)
    if mode == "f3":  # R04 대조 시험(web/dev/e2e_review_values_r03.py)
        sys.argv = [sys.argv[0], *rest]
        import runpy
        runpy.run_path(str(ROOT / "web" / "dev" / "e2e_review_values_r03.py"), run_name="__main__")
    if mode == "first":
        import e2e_kmong_first_registration as first
        sys.exit(first.main())
    import e2e_kmong_scenarios as scenarios
    sys.exit(scenarios.main(set(rest) or None))

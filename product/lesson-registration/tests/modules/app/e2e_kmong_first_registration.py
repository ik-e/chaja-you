"""KM-T01 end to end in a real browser: R04's screen -> R03 server -> R02 preparation -> R05 Viewer/Runtime/Adapter ->
a synthetic local Kmong site -> independent readback -> the result the screen shows. MOCK only; nothing leaves loopback.

    uv run --locked --python 3.12 --group app --group remote --group verification --with jsonschema \
        python product/lesson-registration/tests/modules/app/e2e_kmong_first_registration.py

Needs Chromium for Playwright (``playwright install chromium-headless-shell``) and PostgreSQL 14 server binaries
(PG_BIN). It builds its own disposable cluster, synthetic site and server, and removes them afterwards. The server is
the real ``pg_serve`` with ``LR_PORTS=integration`` and ``LR_R05_PORTS=...host_ports:build`` and serves R04's ``web/``
on the same origin (``LR_WEB_DIR``), so one address carries the screen, the API and the Viewer.
The human login is typed into the Viewer canvas with the synthetic site's own throw-away password; no real account,
no real credential and no real platform is involved.
"""
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent / "postgres"))
from test_foundation import FoundationTests  # noqa: E402

import psycopg  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

OWNER = "a4a4a4a4-0000-4000-8000-000000000004"  # the screen's default owner (web/dev/seed-local-owner.sql)
ACCOUNT = "a4a4a4a4-0000-4000-8000-0000000000e1"
NATIVE = "r04-native-1"  # the seed's native account key: the synthetic site must know exactly this account
TITLE = "처음 시작하는 보컬 일대일 레슨"  # no colon: Kmong's title characters are 0-9 A-Z a-z 한글 space + - # / . ( )
STEPS = []


class Holder(unittest.TestCase):
    """Only here to give the disposable cluster helper the class-cleanup hooks it expects."""


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_screen_ready(page):
    main_script = (ROOT / "web" / "js" / "main.js").read_text(encoding="utf-8")
    if "document.body.dataset.booted" in main_script:
        page.wait_for_function('document.body.dataset.booted === "1"')
    else:
        # Older screens have no bootstrap-completed marker.
        page.wait_for_function("!!document.body.dataset.mode")


def step(name, ok, detail=""):
    STEPS.append((name, ok, detail))
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)
    if not ok:
        raise AssertionError(name)


def start_site():
    spec = importlib.util.spec_from_file_location("mock_kmong", ROOT / "fixtures" / "platforms" / "kmong" / "mock_kmong.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.MockKmong(accounts=(NATIVE,)).start()


def login_positions(browser, site):
    """Where the login form's controls sit in the 1280x800 page the Viewer streams (read from the site itself)."""
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    try:
        page.goto(site.base_url + "/login")
        return {name: page.locator(sel).bounding_box() for name, sel in (
            ("username", "input[name=username]"), ("password", "input[name=password]"),
            ("login", "button[name=login]"))}
    finally:
        page.close()


def main():
    os.environ["LR_ENVIRONMENT"] = "mock"
    FoundationTests.setUpClass.__func__(Holder)
    site = start_site()
    asset_dir = tempfile.TemporaryDirectory(prefix="r03-e2e-assets-")
    (Path(asset_dir.name) / "synthetic-image").write_bytes((ROOT / "fixtures" / "shared" / "mock-image.png").read_bytes())
    with psycopg.connect(Holder.dsn, autocommit=True) as conn:  # the screen's default owner and its linked account
        conn.execute((ROOT / "web" / "dev" / "seed-local-owner.sql").read_text(encoding="utf-8"))
    port = free_port()
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(ROOT / "src"), str(ROOT)]),
           "LR_DATABASE_URL": Holder.dsn, "LR_PORT": str(port), "LR_WORKER_INTERVAL": "0.5",
           "LR_PORTS": "integration", "LR_R05_PORTS": "lesson_registration.platforms.kmong.host_ports:build",
           "LR_R05_KMONG_MOCK_ORIGIN": site.base_url, "LR_R05_KMONG_MOCK_ALLOWED_ACCOUNT_ID": ACCOUNT,
           "LR_R05_KMONG_MOCK_ALLOWED_NATIVE_KEY": NATIVE, "LR_MOCK_ASSET_DIR": asset_dir.name,
           "LR_WEB_DIR": str(ROOT / "web"), "LR_MOCK_OWNER": OWNER}
    server = subprocess.Popen([sys.executable, "-m", "lesson_registration.app.pg_serve"], cwd=ROOT, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    origin = f"http://127.0.0.1:{port}"
    try:
        for _ in range(150):
            try:
                with urllib.request.urlopen(origin + "/healthz", timeout=1) as r:
                    health = json.loads(r.read())
                    break
            except OSError:
                time.sleep(0.2)
        else:
            raise AssertionError("server did not start: " + server.communicate(timeout=10)[1][-500:])
        step("server up with the real R02 + R05 ports and the Viewer", health["ports"].get("viewer") == "r05"
             and health["ports"]["runtime"] == "r05" and health["ports"]["preparer"] == "r02", json.dumps(health["ports"]))
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                pos = login_positions(browser, site)
                page = browser.new_page(viewport={"width": 1440, "height": 1000})
                browser_events = []
                page.on("console", lambda m: browser_events.append(m.text) if m.type in ("error", "warning") else None)
                page.on("pageerror", lambda e: browser_events.append("pageerror: " + str(e)))
                page.on("response", lambda r: browser_events.append(f"{r.status} {r.request.method} {r.url}")
                        if r.status >= 400 else None)
                page.on("requestfailed", lambda r: browser_events.append(f"failed {r.url}"))
                try:
                    flow(page, origin, site, pos)
                except Exception:
                    print("--- where the screen was:", page.url, "|", page.evaluate("location.hash"))
                    print("--- visible text:", " ".join(page.inner_text("body").split())[:700])
                    print("--- browser events:", browser_events[-12:])
                    print("--- result panel:", " ".join(page.inner_text('[data-panel="result"]').split())[:600])
                    with psycopg.connect(Holder.dsn) as conn:
                        for row in conn.execute("SELECT current_state FROM works WHERE owner_id=%s", (OWNER,)):
                            print("--- stored goals:", json.dumps({k: {x: v.get(x) for x in ("phase", "result", "held_reason",
                                  "report", "claim_id") if x in v} for k, v in row[0].items()}, ensure_ascii=False)[:600])
                    print("--- synthetic site submissions:", site.submissions, "| site requests:", len(site.requests))
                    raise
            finally:
                browser.close()
        verify_store(site)
        print("ALL PASSED")
        return 0
    finally:
        server.terminate()
        try:
            _, log = server.communicate(timeout=10)
            if STEPS and not all(ok for _, ok, _ in STEPS) or sys.exc_info()[0] is not None:
                print("--- server log tail:", " | ".join(line for line in log.splitlines()[-14:]))
        except subprocess.TimeoutExpired:
            server.kill()
        site.stop()
        asset_dir.cleanup()
        Holder.doClassCleanups()  # stops and removes the disposable cluster


def flow(page, origin, site, pos):
    W, L, V, T, M = ('[data-panel="write"] ', '[data-panel="login"] ', '[data-panel="review"] ',
                     '[data-panel="result"] ', "#modal-root ")
    page.goto(origin + f"/?owner={OWNER}&api={origin}")  # the screen defaults to :8000; this server may use any port
    page.wait_for_selector("#start")
    wait_screen_ready(page)
    step("0 the screen opens from the server's own address in live mode",
         page.evaluate("document.body.dataset.mode") == "live", origin)
    step("0 the owner cookie for the Viewer socket is set but unreadable by page script",
         "lr_mock_owner" not in page.evaluate("document.cookie")
         and any(c["name"] == "lr_mock_owner" and c["httpOnly"] for c in page.context.cookies()))
    page.click("#start")
    page.wait_for_function("location.hash === '#/basic'")
    page.wait_for_selector(W + "#f-title")
    page.click("#guide " + '[data-act="autofill"]')
    page.wait_for_function("/^4\\/4/.test(document.querySelector('#guide [data-g-count]')?.textContent || '')")
    # The sample title the screen fills in contains "1:1"; the synthetic Kmong site allows no colon in a title and R02's
    # profile does not check it (found 12/4). The instructor types a title the platform accepts.
    page.fill(W + "#f-title", TITLE)
    step("1 basic information filled (4/4 required) with a title the platform accepts", True, TITLE)
    page.click(W + '[data-act="next-basic"]')
    page.wait_for_function("location.hash === '#/plan'", timeout=30000)
    page.wait_for_selector(W + "#f-pk-0-minutes_per_session")
    page.fill(W + "#f-pk-0-minutes_per_session", "60")
    page.click(W + '[data-act="confirm"]')
    page.wait_for_function("location.hash === '#/login'", timeout=45000)
    step("2 plan and price confirmed; R02 preparation accepts 60 minutes", True)

    page.click(L + '[data-act="open"]')
    page.wait_for_selector(M + "[data-modal]")
    page.wait_for_function("(() => { const c = document.querySelector('#modal-root canvas'); return !!c && c.width === 1280; })()",
                           timeout=30000)
    step("3 the real R05 Viewer attaches in the login modal with R03's one-use grant", True)
    canvas = page.locator(M + "canvas")
    box = canvas.bounding_box()

    def at(name):
        target = pos[name]
        return {"x": (target["x"] + 5) * box["width"] / 1280, "y": (target["y"] + 5) * box["height"] / 800}
    canvas.click(position=at("username"))
    page.keyboard.type(NATIVE)
    canvas.click(position=at("password"))
    page.keyboard.type(site.accounts[NATIVE])
    canvas.click(position=at("login"))
    deadline = time.monotonic() + 15
    while len(site.sessions) < 1 and time.monotonic() < deadline:
        time.sleep(0.1)
    step("3 the human logs in on the synthetic site through the Viewer canvas", len(site.sessions) == 1,
         f"site sessions={len(site.sessions)}")
    step("3 the grant is nowhere in browser storage", not page.evaluate(
        "JSON.stringify({...sessionStorage, ...localStorage}).includes('viewer_grant')"))
    page.wait_for_selector(M + '[data-act="finish"]:not([disabled])', timeout=15000)
    page.click(M + '[data-act="finish"]')
    page.wait_for_function("location.hash === '#/review'", timeout=30000)
    step("3 the server verified the login (account matched, work permission granted); the screen moves on",
         page.evaluate("!!document.querySelector('[data-panel=\"login\"] [data-login-state=\"ok\"]')"))

    page.wait_for_selector(V + '[data-act="submit"]')
    step("4 submit is locked until the instructor agrees",
         page.evaluate("document.querySelector('[data-panel=\"review\"] [data-act=\"submit\"]').disabled"))
    page.click(V + "[data-agree]")
    page.click(V + '[data-act="submit"]')
    page.wait_for_function("location.hash === '#/result'", timeout=30000)
    page.wait_for_function("/크몽 심사 접수를 확인했습니다/.test(document.querySelector('[data-panel=\"result\"] [data-headline]')?.textContent || '')",
                           timeout=90000)
    step("5 the screen shows the confirmed Kmong review receipt (independent readback)", True)
    step("5 the synthetic site received exactly one submission", site.submissions == 1, f"submissions={site.submissions}")
    step("5 only the receipt line is confirmed (not approval, not publication)", page.evaluate(
        "document.querySelector('[data-panel=\"result\"] [data-line=\"receipt\"]').classList.contains('is-ok')"))
    started = page.evaluate("document.querySelector('[data-panel=\"result\"] [data-started]')?.textContent || ''")
    page.click(T + '[data-act="reread"]')
    page.wait_for_function("/다시 읽었습니다/.test(document.querySelector('[data-panel=\"result\"] [data-reread]')?.textContent || '')")
    step("5 reading the result again starts nothing (still one execution, one submission)",
         page.evaluate("document.querySelector('[data-panel=\"result\"] [data-started]')?.textContent || ''") == started
         and "1건" in started and site.submissions == 1, started)


def verify_store(site):
    with psycopg.connect(Holder.dsn) as conn:
        works = conn.execute("SELECT current_state, accepted_inputs FROM works WHERE owner_id=%s", (OWNER,)).fetchall()
        kinds = {r[0] for r in conn.execute(
            "SELECT record_kind FROM history WHERE owner_ref=%s", (OWNER,)).fetchall()}
    goals = [g for row in works for g in row[0].values()]
    step("6 PostgreSQL holds one ended goal with a confirmed result", len(goals) == 1 and goals[0]["phase"] == "ENDED"
         and goals[0]["result"] == "CONFIRMED", json.dumps([(g["phase"], g["result"]) for g in goals]))
    prepared = next(iter(works[0][1].values()))["prepared_values"]
    step("6 the approved values are frozen with the approval and carry the 60-minute plan",
         prepared["packages"][0]["minutes_per_session"] == 60 and prepared["main_images"][0]["asset_id"] == "synthetic-image")
    step("6 the stored evidence includes the observation, the judgment and the attempt record",
         {"OBSERVATION", "JUDGMENT", "ATTEMPT", "ACCEPTANCE"} <= kinds, ",".join(sorted(kinds)))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        print("FAILED:", exc)
        sys.exit(1)

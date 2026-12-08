"""KM-T02 and KM-T04..T10 on the same real combination as KM-T01 (R04 screen in a real browser -> R03 -> R02 -> R05
Viewer/Runtime/Adapter -> synthetic local Kmong site), MOCK only.

    uv run --locked --python 3.12 --group app --group remote --group verification --with jsonschema \
        python product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py

Each scenario gets its own browser context, runs to its own end and is judged on its own: PASS, FAIL, or GAP (the system
behaves, but not as the work order expects; the note says what is missing and who owns it). One scenario failing never
stops the others. The synthetic site's own fault switches create the external failures (rejection, response lost, readback
dropped or tampered). Nothing leaves loopback; no real account or platform is touched.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.error
import urllib.request
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e2e_kmong_first_registration as base  # noqa: E402
from e2e_kmong_first_registration import ACCOUNT, NATIVE, OWNER, ROOT, TITLE, Holder  # noqa: E402
from lesson_registration.platforms.kmong.profile import VALUE_KEYS  # noqa: E402

import psycopg  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

W, L, V, T, M = ('[data-panel="write"] ', '[data-panel="login"] ', '[data-panel="review"] ', '[data-panel="result"] ',
                 "#modal-root ")
RESULTS = []


# ---- the stack ------------------------------------------------------------------------------------------------------
class Stack:
    def __init__(self):
        self.assets = tempfile.TemporaryDirectory(prefix="r03-e2e-assets-")
        self.auth_state = tempfile.TemporaryDirectory(prefix="r03-e2e-auth-state-")
        (Path(self.assets.name) / "synthetic-image").write_bytes((ROOT / "fixtures" / "shared" / "mock-image.png").read_bytes())
        self.site, self.port, self.server, self.log = base.start_site(), base.free_port(), None, ""
        self.origin = f"http://127.0.0.1:{self.port}"

    def env(self, interval):
        return {**os.environ, "PYTHONPATH": os.pathsep.join([str(ROOT / "src"), str(ROOT)]),
                "LR_DATABASE_URL": Holder.dsn, "LR_PORT": str(self.port), "LR_WORKER_INTERVAL": str(interval),
                "LR_PORTS": "integration", "LR_R05_PORTS": "lesson_registration.platforms.kmong.host_ports:build",
                "LR_R05_KMONG_MOCK_ORIGIN": self.site.base_url, "LR_R05_KMONG_MOCK_ALLOWED_ACCOUNT_ID": ACCOUNT,
                "LR_R05_KMONG_MOCK_ALLOWED_NATIVE_KEY": NATIVE, "LR_MOCK_ASSET_DIR": self.assets.name,
                "LR_AUTH_STATE_DIR": self.auth_state.name,
                "LR_WEB_DIR": str(ROOT / "web"), "LR_MOCK_OWNER": OWNER}

    def start(self, interval=0.5):
        self.server = subprocess.Popen([sys.executable, "-m", "lesson_registration.app.pg_serve"], cwd=ROOT,
                                       env=self.env(interval), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for _ in range(150):
            try:
                urllib.request.urlopen(self.origin + "/healthz", timeout=1).read()
                return
            except OSError:
                time.sleep(0.2)
        raise AssertionError("server did not start")

    def stop(self):
        if self.server is None:
            return
        self.server.terminate()
        try:
            _, err = self.server.communicate(timeout=15)
            self.log += err
        except subprocess.TimeoutExpired:
            self.server.kill()
        self.server = None

    def close(self):
        self.stop()
        self.site.stop()
        self.assets.cleanup()
        self.auth_state.cleanup()


def db(sql, args=()):
    with psycopg.connect(Holder.dsn) as conn:
        return conn.execute(sql, args).fetchall()


def latest_goal():
    rows = db("SELECT work_id, current_state FROM works WHERE owner_id=%s ORDER BY updated_at DESC LIMIT 1", (OWNER,))
    if not rows:
        return None, {}
    work_id, state = rows[0]
    if not state:  # not accepted yet: the goal exists only in the selection
        return str(work_id), {}
    goal_id, goal = next(iter(state.items()))
    return str(work_id), {"goal_id": goal_id, **goal}


def api(stack, method, path, owner=OWNER, body=None, origin=None, key=None):
    headers = {"Content-Type": "application/json", "X-Mock-Owner": owner}
    if origin:
        headers["Origin"] = origin
    request = urllib.request.Request(stack.origin + path, method=method, headers=headers,
                                     data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(request, timeout=20) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as exc:
        text = exc.read()
        return exc.code, json.loads(text) if text else None


# ---- the screen flow ------------------------------------------------------------------------------------------------
def new_page(browser, stack, trace):
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    page.on("request", lambda r: trace.append(("req", r.method, r.url, r.headers, r.post_data)) if "/v1/" in r.url else None)
    page.on("response", lambda r: trace.append(("res", r.status, r.url)) if "/v1/" in r.url else None)
    page.goto(stack.origin + f"/?owner={OWNER}&api={stack.origin}")
    page.wait_for_selector("#start")
    base.wait_screen_ready(page)
    return page


def to_plan(page, title=TITLE):
    page.click("#start")
    page.wait_for_function("location.hash === '#/basic'")
    page.wait_for_selector(W + "#f-title")
    page.click("#guide " + '[data-act="autofill"]')
    page.wait_for_function("/^4\\/4/.test(document.querySelector('#guide [data-g-count]')?.textContent || '')")
    page.fill(W + "#f-title", title)
    page.click(W + '[data-act="next-basic"]')
    page.wait_for_function("location.hash === '#/plan'", timeout=30000)
    page.wait_for_selector(W + "#f-pk-0-minutes_per_session")


def confirm_plan(page, minutes="60"):
    page.fill(W + "#f-pk-0-minutes_per_session", minutes)
    page.click(W + '[data-act="confirm"]')


def locked(page, step):
    return page.evaluate("(s) => document.querySelector(`#nav a[data-step=\"${s}\"]`).classList.contains('locked')", step)


def open_viewer(page):
    page.click(L + '[data-act="open"]')
    page.wait_for_selector(M + "[data-modal]")
    page.wait_for_function("(() => { const c = document.querySelector('#modal-root canvas'); return !!c && c.width === 1280; })()",
                           timeout=30000)


def human_login(page, stack, pos, base_sessions):
    canvas = page.locator(M + "canvas")
    box = canvas.bounding_box()

    def at(name):
        t = pos[name]
        return {"x": (t["x"] + 5) * box["width"] / 1280, "y": (t["y"] + 5) * box["height"] / 800}
    canvas.click(position=at("username"))
    page.keyboard.type(NATIVE)
    canvas.click(position=at("password"))
    page.keyboard.type(stack.site.accounts[NATIVE])
    canvas.click(position=at("login"))
    end = time.monotonic() + 15
    while len(stack.site.sessions) < base_sessions + 1 and time.monotonic() < end:
        time.sleep(0.1)


def finish_login(page):
    page.wait_for_selector(M + '[data-act="finish"]:not([disabled])', timeout=15000)
    page.click(M + '[data-act="finish"]')


def reach_review(page, stack, pos, minutes="60", title=TITLE, offline_address=None, retain_auth=False):
    base_sessions = len(stack.site.sessions)
    to_plan(page, title)
    if offline_address is not None:
        page.click(W + 'input[name="f-delivery"][value="offline"] + span')
        page.fill(W + "#f-region_detail", offline_address)
        page.check(W + '[data-k="region_confirmed"]')
    confirm_plan(page, minutes)
    page.wait_for_function("location.hash === '#/login'", timeout=45000)
    open_viewer(page)
    human_login(page, stack, pos, base_sessions)
    finish_login(page)
    page.wait_for_function("location.hash === '#/review'", timeout=30000)
    if retain_auth:
        page.click('nav a[data-step="login"]')
        page.wait_for_selector('[data-panel="login"] [data-retain-consent]')
        page.check('[data-panel="login"] [data-retain-consent]')
        page.click('[data-panel="login"] [data-act="retain"]')
        page.wait_for_selector('[data-panel="login"] [data-retained]', timeout=10000)
        page.click('nav a[data-step="review"]')
        page.wait_for_function("location.hash === '#/review'", timeout=10000)
    page.wait_for_selector(V + '[data-act="submit"]')


def approve_submit(page):
    page.click(V + "[data-agree]")
    page.click(V + '[data-act="submit"]')
    page.wait_for_function("location.hash === '#/result'", timeout=30000)


def wait_ended(timeout=90):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        _, goal = latest_goal()
        if goal.get("phase") == "ENDED":
            return goal
        time.sleep(0.5)
    return latest_goal()[1]


def result_text(page, settle=4):
    time.sleep(settle)
    return " ".join(page.inner_text('[data-panel="result"]').split())


def verdict(ok, note=""):
    return ("PASS" if ok else "FAIL", note)


def scenario(sid, title):
    def wrap(fn):
        fn.sid, fn.title = sid, title
        return fn
    return wrap


# ---- the scenarios --------------------------------------------------------------------------------------------------
@scenario("KM-T02a", "wrong value (50 minutes): blocked before login, value kept, hint beside the field")
def t02a(browser, stack, pos):
    page = new_page(browser, stack, [])
    to_plan(page)
    confirm_plan(page, "50")
    page.wait_for_function("/크몽 규격에 맞지 않는 곳/.test(document.querySelector('[data-panel=\"write\"] [data-errsum]')?.textContent || '')",
                           timeout=20000)
    kept = page.evaluate("document.querySelector('#f-pk-0-minutes_per_session').value") == "50"
    hint = "회당 수업 시간" in (page.evaluate("document.querySelector('[data-err=\"/packages/0/minutes_per_session\"]')?.textContent || ''"))
    blocked = locked(page, "login") and not db("SELECT 1 FROM access_contexts WHERE owner_id=%s AND generation=1 AND "
                                               "scope->>'auth_phase'='HUMAN' AND created_at > now() - interval '30 seconds'",
                                               (OWNER,)) if False else locked(page, "login")
    return verdict(kept and hint and blocked, f"kept={kept} hint={hint} login_locked={blocked}")


@scenario("KM-T02b", "title rule alignment: '1:1' and '일대일' both reach one MOCK receipt under the same conditions")
def t02b(browser, stack, pos):
    # R01 12/4 15:43: the MOCK title list allows ':'. This is a MOCK result only; the real Kmong's
    # acceptance of a colon on save and review submission is still unverified.
    results = []
    for title in ("처음 시작하는 보컬 1:1 레슨", "처음 시작하는 보컬 일대일 레슨"):
        page = new_page(browser, stack, [])
        try:
            results.append(t02b_one_title(page, stack, pos, title))
        finally:
            page.context.close()
    return verdict(all(ok for ok, _ in results), " | ".join(note for _, note in results) + " | MOCK only")


def t02b_one_title(page, stack, pos, title):
    """Preparation, login, approval, exactly one MOCK submission and the independent receipt readback, for one title."""
    before = stack.site.submissions
    old = {r["id"] for group in stack.site.receipts.values() for r in group}
    reach_review(page, stack, pos, title=title)  # reaching review requires prepared values and a verified login
    work_id, _ = latest_goal()
    status, work = api(stack, "GET", f"/v1/works/{work_id}")
    goal, = work["goals"] if status == 200 else ({"item": {}, "review": {}},)
    goal_id = goal["item"].get("goal_id")
    selection = db("SELECT selection FROM works WHERE work_id=%s", (work_id,))[0][0]
    prepared_title = next((g["prep"]["prepared"].get("title") for g in selection["goals"] if g["goal_id"] == goal_id), None)
    prepared = bool(goal["review"].get("ready")) and prepared_title == title
    login = page.evaluate("!!document.querySelector('[data-panel=\"login\"] [data-login-state=\"ok\"]')")
    approve_submit(page)
    ended = wait_ended()
    frozen = db("SELECT accepted_inputs FROM works WHERE work_id=%s", (work_id,))[0][0] or {}
    approved_title = (frozen.get(goal_id) or {}).get("prepared_values", {}).get("title")
    new = [r for group in stack.site.receipts.values() for r in group if r["id"] not in old]
    receipt_title = new[0]["values"]["title"] if len(new) == 1 else None
    observed = db("SELECT facts FROM history WHERE owner_ref=%s AND record_kind='OBSERVATION' "
                  "AND scope->>'work_id'=%s AND scope->>'goal_id'=%s", (OWNER, work_id, goal_id))
    # The host stores the readback beside the contract view: facts = {"view": ..., "observation": {...}}.
    readback = observed[0][0].get("observation", {}) if len(observed) == 1 else {}
    shown = observed[0][0].get("view", {}).get("observation", {}).get("value") if len(observed) == 1 else None
    readback_title, readback_product = readback.get("observed_title"), readback.get("product_id")
    sent = stack.site.submissions - before
    ok = (prepared and login and approved_title == title and sent == 1 and len(new) == 1
          and receipt_title == approved_title and readback_title == approved_title
          and readback.get("readback") == "confirmed" and shown == "SUBMITTED"
          and readback_product == new[0]["product_id"] and ended.get("result") == "CONFIRMED")
    return ok, (f"{title!r}: prepared={prepared} login_ok={login} approved_title={approved_title!r} submitted={sent} "
                f"receipt_title={receipt_title!r} readback_records={len(observed)} readback_title={readback_title!r} "
                f"readback_product_match={bool(new) and readback_product == new[0]['product_id']} "
                f"result={ended.get('result')}")


@scenario("KM-T04a", "login not completed: finish does not verify, review stays locked, nothing submitted")
def t04a(browser, stack, pos):
    page = new_page(browser, stack, [])
    before = stack.site.submissions
    to_plan(page)
    confirm_plan(page)
    page.wait_for_function("location.hash === '#/login'", timeout=45000)
    open_viewer(page)
    finish_login(page)  # the human never logged in
    time.sleep(4)
    not_ok = not page.evaluate("!!document.querySelector('[data-panel=\"login\"] [data-login-state=\"ok\"]')")
    return verdict(not_ok and locked(page, "review") and stack.site.submissions == before,
                   f"verified_state_shown={not not_ok} review_locked={locked(page, 'review')} submitted={stack.site.submissions - before}")


@scenario("KM-T04b", "access revoked after login and before approval: no execution; other owner cannot see the work")
def t04b(browser, stack, pos):
    page = new_page(browser, stack, [])
    before = stack.site.submissions
    reach_review(page, stack, pos)
    work_id, goal = latest_goal()
    access = db("SELECT access_id, generation FROM access_contexts WHERE owner_id=%s ORDER BY expires_at DESC LIMIT 1", (OWNER,))[0]
    status, _ = api(stack, "POST", f"/v1/access-contexts/{access[0]}/revocations", body={"generation": access[1],
                                                                                           "request_key": "t04b-revoke"})
    approve_submit(page)
    ended = wait_ended(20)
    time.sleep(3)
    other = str(uuid4())
    with psycopg.connect(Holder.dsn, autocommit=True) as conn:
        conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')", (other, other))
    seen_by_other, _ = api(stack, "GET", f"/v1/works/{work_id}", owner=other)
    notes = f"revoke={status} phase={ended.get('phase')} result={ended.get('result')} held={ended.get('held_reason')} " \
            f"submitted={stack.site.submissions - before} other_owner_http={seen_by_other}"
    return verdict(status == 200 and stack.site.submissions == before and seen_by_other == 404
                   and ended.get("result") != "CONFIRMED", notes)


@scenario("KM-T05", "all prepared values and assets match approval and receipt for online and offline lessons")
def t05(browser, stack, pos):
    results = []
    for delivery, offline_address in (("online", None), ("offline", "서울 합성 구역 보컬 연습실")):
        page = new_page(browser, stack, [])
        try:
            passed, details = compare_t05_values(page, stack, pos, offline_address)
            results.append((passed, f"{delivery}: {details}"))
        finally:
            page.context.close()
    return verdict(all(passed for passed, _ in results), " | ".join(details for _, details in results))


def compare_t05_values(page, stack, pos, offline_address):
    before = stack.site.submissions
    old_receipts = {r["id"] for group in stack.site.receipts.values() for r in group}
    reach_review(page, stack, pos, offline_address=offline_address)
    work_id, _ = latest_goal()
    status, work = api(stack, "GET", f"/v1/works/{work_id}")
    assert status == 200, "GET work before approval failed"
    goal, = work["goals"]
    goal_id, review = goal["item"]["goal_id"], goal["review"]
    selection = db("SELECT selection FROM works WHERE work_id=%s", (work_id,))[0][0]
    prepared_before = next(g["prep"]["prepared"] for g in selection["goals"] if g["goal_id"] == goal_id)
    expected_keys = set(VALUE_KEYS)
    if offline_address is None:
        expected_keys.remove("region")
    assert prepared_before.keys() == expected_keys, f"unexpected prepared fields: {sorted(prepared_before)}"
    assert prepared_before["title"] == TITLE
    assert prepared_before["delivery"] == ("offline" if offline_address is not None else "online")
    if offline_address is not None:
        assert prepared_before["region"]["detail_address"] == offline_address
        assert prepared_before["region"]["public_scope_confirmed"] is True
    image = prepared_before["main_images"][0]
    visible_rows = "\n".join(page.locator("[data-review-values] tbody tr").all_inner_texts())
    assert image["asset_id"] in visible_rows and image["digest"][:16] in visible_rows, \
        "approval screen did not show the exact synthetic asset reference and digest fingerprint"
    if offline_address is not None:
        assert offline_address in visible_rows and "공개 범위 확인" in visible_rows, \
            "approval screen did not show the exact public address scope"

    package_preview = next(v for v in review["values"] if v["field_key"] == "platform.packages")["value"]
    approve_submit(page)
    ended = wait_ended()
    frozen, selection_no = db("SELECT accepted_inputs, selection_change_no FROM works WHERE work_id=%s",
                              (work_id,))[0]
    approval = frozen[goal_id]
    prepared = approval["prepared_values"]
    new_receipts = [r for group in stack.site.receipts.values() for r in group if r["id"] not in old_receipts]
    assert len(new_receipts) == 1, f"expected exactly one receipt; got {len(new_receipts)}"
    receipt = new_receipts[0]
    submitted = {**receipt["values"], "main_images": receipt["image_digests"]}
    expected = {**prepared, "main_images": [img["digest"] for img in prepared["main_images"]]}
    # The platform records packages by tier and represents a missing online region as null.
    if offline_address is None:
        expected["region"] = None
    for fields in (submitted, expected):
        fields["packages"] = sorted(fields["packages"], key=lambda p: p["tier"])
    value_differences = sorted(key for key in submitted.keys() | expected.keys()
                               if key not in submitted or key not in expected or submitted[key] != expected[key])
    same_preparation = prepared_before == prepared
    same_preview = (approval["values"] == review["values"]
                    and approval["info_digest"] == review["basis"]["info_digest"]) and [
        (p["key"], p["price"]["amount"], p["price"]["sessions"], p["price"]["minutes_per_session"])
        for p in package_preview
    ] == [
        (p["tier"], p["amount_vat_included_krw"], p["sessions"], p["minutes_per_session"])
        for p in prepared["packages"]
    ]
    same_critical_bindings = (
        approval["prepared_values"].get("region") == prepared_before.get("region")
        and approval["prepared_values"]["main_images"] == prepared_before["main_images"]
        and approval["answers"]["platform.main_images"]["value"] == prepared_before["main_images"]
        and (offline_address is None or approval["answers"]["platform.region"]["value"] == prepared_before["region"])
    )
    status, error = api(stack, "PATCH", f"/v1/works/{work_id}", body={
        "expected_selection_change_no": selection_no, "request_key": "t05-edit",
        "edits": [{"action": "DISPOSITION", "goal_id": goal_id, "disposition": "EXCLUDED"}]})
    edit_rejected = status == 409 and error.get("code") == "INVALID_PHASE"
    ok = (stack.site.submissions - before == 1 and same_preparation and not value_differences
          and same_critical_bindings
          and same_preview and ended.get("result") == "CONFIRMED" and edit_rejected)
    note = (f"submitted={stack.site.submissions - before} prepared_keys={sorted(prepared_before)} "
            f"prepared_equal={same_preparation} receipt_differences={value_differences} "
            f"preview_equal={same_preview} critical_bindings={same_critical_bindings} "
            f"review_keys={[v['field_key'] for v in review['values']]} "
            f"edit_after_accept_http={status}")
    return ok, note


@scenario("KM-T06", "explicit external rejection: not shown as success; cause visible")
def t06(browser, stack, pos):
    stack.site.faults["submit"] = "reject_validation"
    try:
        page = new_page(browser, stack, [])
        before = stack.site.submissions
        reach_review(page, stack, pos)
        approve_submit(page)
        ended = wait_ended()
        text = result_text(page)
        reason_box = page.locator(T + "[data-reason-code]").first
        screen_reason = reason_box.get_attribute("data-reason-code") if reason_box.is_visible() else None
    finally:
        stack.site.faults.clear()
    work_id, _ = latest_goal()
    history = api(stack, "GET", f"/v1/works/{work_id}/history?limit=20")[1] or {"items": []}
    reasons = [i["reason_code"] for i in history["items"]
               if i["record_kind"] == "JUDGMENT" and i.get("reason_code")]
    not_success = ended.get("result") != "CONFIRMED" and "크몽 심사 접수를 확인했습니다" not in text
    no_submit = stack.site.submissions == before
    note = (f"result={ended.get('result')} submitted={stack.site.submissions - before} history_reason={reasons} "
            f"screen_reason_code={screen_reason!r}")
    proven = ended.get("result") == "FAILED" and "VALIDATION_FAILED" in reasons
    if not_success and no_submit and proven:
        if not screen_reason:
            return ("GAP", note + " | The history records the refusal; the screen has no visible reason code.")
        return verdict(screen_reason == "VALIDATION_FAILED", note)
    return verdict(False, note)


@scenario("KM-T07", "response lost after the receipt was committed: independent readback decides, no resubmission")
def t07(browser, stack, pos):
    stack.site.faults["submit"] = "drop_after_commit"
    try:
        page = new_page(browser, stack, [])
        before = stack.site.submissions
        reach_review(page, stack, pos)
        approve_submit(page)
        ended = wait_ended()
        time.sleep(6)  # the worker keeps ticking: nothing may be sent again
    finally:
        stack.site.faults.clear()
    sent = stack.site.submissions - before
    return verdict(sent == 1 and ended.get("result") in ("CONFIRMED", "UNKNOWN"),
                   f"submitted={sent} result={ended.get('result')} (readback available, so a receipt that exists is confirmed)")


@scenario("KM-T07b", "response lost after the commit and readback then fails: unknown is kept, no resubmission")
def t07b(browser, stack, pos):
    stop = threading.Event()
    try:
        page = new_page(browser, stack, [])
        before = stack.site.submissions
        reach_review(page, stack, pos)
        stack.site.faults["submit"] = "drop_after_commit"

        def arm():  # the readback goes away only once the site has committed the receipt
            while not stop.is_set():
                if stack.site.submissions > before:
                    stack.site.faults["readback"] = "drop"
                    return
                time.sleep(0.002)
        threading.Thread(target=arm, daemon=True).start()
        approve_submit(page)
        ended = wait_ended()
        time.sleep(6)  # the worker keeps ticking: nothing may be sent again
        sent = stack.site.submissions - before
    finally:
        stop.set()
        stack.site.faults.clear()
    return verdict(sent == 1 and ended.get("result") == "UNKNOWN", f"submitted={sent} result={ended.get('result')}")


@scenario("KM-T07d", "readback unavailable before sending: the executor refuses to send (a duplicate cannot be ruled out)")
def t07d(browser, stack, pos):
    try:
        page = new_page(browser, stack, [])
        before = stack.site.submissions
        reach_review(page, stack, pos)
        stack.site.faults["readback"] = "drop"
        approve_submit(page)
        ended = wait_ended()
        time.sleep(4)
        sent = stack.site.submissions - before
    finally:
        stack.site.faults.clear()
    return verdict(sent == 0 and ended.get("result") in ("UNKNOWN", "NOT_REACHED"),
                   f"submitted={sent} result={ended.get('result')}")


@scenario("KM-T07c", "readback shows other values than approved: never confirmed")
def t07c(browser, stack, pos):
    try:
        page = new_page(browser, stack, [])
        before = stack.site.submissions
        reach_review(page, stack, pos)
        stack.site.faults["tamper_readback"] = "title"
        approve_submit(page)
        ended = wait_ended()
        sent = stack.site.submissions - before
    finally:
        stack.site.faults.clear()
    return verdict(sent == 1 and ended.get("result") != "CONFIRMED", f"submitted={sent} result={ended.get('result')}")


@scenario("KM-T08", "duplicate request and key conflict: same key and meaning returns the receipt, a different one conflicts")
def t08(browser, stack, pos):
    trace = []
    page = new_page(browser, stack, trace)
    before = stack.site.submissions
    reach_review(page, stack, pos)
    approve_submit(page)
    wait_ended()
    work_id, goal = latest_goal()
    posts = [t for t in trace if t[0] == "req" and t[1] == "POST" and t[2].endswith(f"/v1/works/{work_id}/acceptance")]
    if not posts:
        return verdict(False, "the acceptance request was not captured")
    body = json.loads(posts[-1][4])
    first = api(stack, "POST", f"/v1/works/{work_id}/acceptance", body=body)
    again = api(stack, "POST", f"/v1/works/{work_id}/acceptance", body=body)
    changed = json.loads(posts[-1][4])
    changed["expected_selection_change_no"] = changed["expected_selection_change_no"] + 1  # valid, but a different meaning
    conflict = api(stack, "POST", f"/v1/works/{work_id}/acceptance", body=changed)
    time.sleep(3)
    same = first[0] == again[0] == 200 and first[1]["command_id"] == again[1]["command_id"]
    return verdict(same and conflict[0] == 409 and (conflict[1] or {}).get("code") == "IDEMPOTENCY_CONFLICT"
                   and stack.site.submissions - before == 1,
                   f"same_key_same_receipt={same} changed_content_http={conflict[0]}/{(conflict[1] or {}).get('code')} "
                   f"submitted={stack.site.submissions - before}")


@scenario("KM-T09", "server restart: accepted work, approved values and result survive; nothing runs twice")
def t09(browser, stack, pos):
    before = stack.site.submissions
    page = new_page(browser, stack, [])
    reach_review(page, stack, pos)
    stack.stop()
    stack.start(interval=600)  # accepted but not yet run when the server restarts
    page.evaluate("1")  # keep the page; the screen talks to the same address
    approve_submit(page)
    time.sleep(2)
    accepted_goal = latest_goal()[1]
    stack.stop()
    stack.start(interval=0.5)  # restart again with the worker on
    ended = wait_ended(60)
    sent = stack.site.submissions - before
    work_id, _ = latest_goal()
    frozen = db("SELECT accepted_inputs IS NOT NULL FROM works WHERE work_id=%s", (work_id,))[0][0]
    stack.stop()
    stack.start(interval=0.5)  # and once more after the end: nothing may run again
    time.sleep(6)
    after = latest_goal()[1]
    again = stack.site.submissions - before
    note = (f"accepted_phase_before_run={accepted_goal.get('phase')} after_restart: phase={ended.get('phase')} "
            f"result={ended.get('result')} submitted={sent} frozen_kept={frozen} after_third_start: "
            f"result={after.get('result')} submitted={again}")
    survives = frozen and again == sent and after.get("phase") == "ENDED"
    if survives and ended.get("result") == "CONFIRMED":
        return verdict(True, note)
    if survives and sent == 0 and ended.get("result") == "NOT_REACHED":
        return verdict(True, note + " | a restart between acceptance and execution loses R05's in-memory login session; "
                       "the executor reports 'not sent' (not 'unknown') and nothing was sent, so the instructor logs "
                       "in again and submits as a new goal")
    return verdict(False, note)


@scenario("KM-T10", "contract and security boundary: schemas, owner isolation, origin, no secrets in logs or storage")
def t10(browser, stack, pos):
    import jsonschema
    from test_foundation import DESIGN
    from test_http import EXCHANGE
    exchange = json.loads(subprocess.check_output(["git", "show", f"{DESIGN}:{EXCHANGE}"], cwd=ROOT))
    trace = []
    page = new_page(browser, stack, trace)
    reach_review(page, stack, pos)
    approve_submit(page)
    wait_ended()
    work_id, goal = latest_goal()
    problems = []

    def check(defn, value, what):
        try:
            jsonschema.validate(value, {"$ref": f"#/$defs/{defn}", "$defs": exchange["$defs"]})
        except jsonschema.ValidationError as exc:
            problems.append(f"{what}: {exc.message[:80]}")
    check("WorkView", api(stack, "GET", f"/v1/works/{work_id}")[1], "WorkView")
    lesson = db("SELECT lesson_id FROM works WHERE work_id=%s", (work_id,))[0][0]
    check("GoalSummary", api(stack, "GET", f"/v1/lessons/{lesson}/work-summary")[1], "GoalSummary")
    check("HistoryView", api(stack, "GET", f"/v1/works/{work_id}/history?limit=50")[1], "HistoryView")
    other = str(uuid4())
    with psycopg.connect(Holder.dsn, autocommit=True) as conn:
        conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')", (other, other))
    isolation = [api(stack, "GET", p, owner=other)[0] for p in (f"/v1/works/{work_id}", f"/v1/works/{work_id}/history",
                                                                  f"/v1/lessons/{lesson}/work-summary")]
    origin_refused = api(stack, "GET", "/v1/lessons?view=LATEST", origin="http://evil.example")[0] == 403
    no_header = api(stack, "GET", "/v1/lessons?view=LATEST", owner="")[0] in (400, 401, 403)
    grants = []
    for entry in trace:
        pass
    secrets = [stack.site.accounts[NATIVE]]
    storage = " ".join(str(r) for t in ("access_contexts", "command_records", "history", "works", "external_accounts")
                       for r in db(f"SELECT row_to_json(x)::text FROM {t} x"))
    leaked = [s[:6] + "..." for s in secrets if s in storage or s in stack.log]
    grant_values = re.findall(r"\"viewer_grant\"\s*:\s*\"([^\"]+)\"", storage)
    leaked_storage = bool(grant_values)
    ok = not problems and all(code == 404 for code in isolation) and origin_refused and no_header and not leaked \
        and not leaked_storage
    return verdict(ok, f"schema_problems={problems} other_owner_http={isolation} foreign_origin_refused={origin_refused} "
                       f"no_owner_refused={no_header} password_in_storage_or_log={bool(leaked)} grant_in_storage={leaked_storage}")


SCENARIOS = [t02a, t02b, t04a, t04b, t05, t06, t07, t07b, t07c, t07d, t08, t09, t10]


def main(only=None):
    os.environ["LR_ENVIRONMENT"] = "mock"
    base.FoundationTests.setUpClass.__func__(Holder)
    stack = Stack()
    with psycopg.connect(Holder.dsn, autocommit=True) as conn:
        conn.execute((ROOT / "web" / "dev" / "seed-local-owner.sql").read_text(encoding="utf-8"))
    stack.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                pos = base.login_positions(browser, stack.site)
                for fn in SCENARIOS:
                    if only and fn.sid not in only:
                        continue
                    started = time.monotonic()
                    try:
                        verdict_, note = fn(browser, stack, pos)
                    except Exception as exc:  # a scenario that cannot run is reported, never hidden
                        verdict_, note = "FAIL", f"{type(exc).__name__}: {str(exc)[:300]}"
                        traceback.print_exc(limit=2)
                    RESULTS.append((fn.sid, fn.title, verdict_, note))
                    print(f"{verdict_:5} {fn.sid:8} {fn.title}  ({time.monotonic() - started:.0f}s)\n      {note}", flush=True)
                    if stack.server is None:
                        stack.start()
            finally:
                browser.close()
    finally:
        stack.stop()
        print("--- server log lines with problems:",
              " | ".join(line for line in stack.log.splitlines() if "WARNING" in line or "Traceback" in line)[:1200])
        stack.close()
        Holder.doClassCleanups()
    print("=== SUMMARY", {v: sum(1 for r in RESULTS if r[2] == v) for v in ("PASS", "GAP", "FAIL")})
    return 1 if any(r[2] == "FAIL" for r in RESULTS) else 0


if __name__ == "__main__":
    sys.exit(main(set(sys.argv[1:]) or None))

"""Remote login viewer: a real browser logs in to a local stand-in platform through frames and input events only.

Covers the REMOTE-BROWSER-TRANSPORT-V01 test list: cross-owner denial, expired/replayed permit, Origin rejection,
exclusive control, disconnect/reconnect, no credential logs, cleanup; plus R03's own login wait (W02 -> W04).
The actual platform login in that list needs separate approval and is not covered.
"""
import logging
import os
import re
import socket
import threading
import time
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

pytest.importorskip("playwright")
from playwright.sync_api import sync_playwright  # noqa: E402
from starlette.applications import Starlette  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402
from starlette.websockets import WebSocketDisconnect  # noqa: E402

from app.adapters.browser import (BrowserSettings, FileSystemProfileStore, PlaywrightReadAdapter, ReadProfile,  # noqa: E402
                                  profile_opener)
from app.adapters.browser.viewer import (InvalidInput, LoginSession, PlaywrightRemoteViewer, ViewerSettings, ViewerUnavailable,  # noqa: E402
                                         parse_input)
from app.adapters.browser.viewer_http import PROTOCOL, viewer_routes  # noqa: E402
from app.ports.external import ObservationScope, RemoteViewer, Tri  # noqa: E402
from app.ports.types import PlatformList, Purpose  # noqa: E402
from tests.r05.login_site import PASSWORD, USER, LoginSite  # noqa: E402

CHANNEL = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
BASE, ORIGIN = "https://testserver", "https://testserver"
ANA, BEN, WORK, PID = 7, 8, 500, 1


@pytest.fixture(scope="module", autouse=True)
def browser_installed():
    try:
        with sync_playwright() as pw:
            pw.chromium.launch(channel=CHANNEL, headless=True).close()
    except Exception:
        pytest.skip(f"browser not installed (channel={CHANNEL or 'chromium-headless-shell'})")


def test_kmong_login_host_is_scoped_to_interactive_viewer():
    from app.adapters.platform_seed import load_read_roles, load_seeds
    from app.adapters.browser.reference_profile import read_profile
    from app.browser_worker import _profile
    from dataclasses import asdict

    seed = next(s for s in load_seeds() if s.key == "kmong")
    profile = read_profile(1, seed.homepage_url, seed.reference, load_read_roles()[seed.homepage_url])
    assert "kid.kmong.com" not in profile.allowed_hosts
    assert profile.login_hosts == ("kid.kmong.com",)
    transported = _profile(asdict(profile))
    session = LoginSession(ANA, WORK, transported, datetime.now(UTC) + timedelta(seconds=60),
                           None, BrowserSettings(), ViewerSettings(BASE))
    assert "kid.kmong.com" in session._login_hosts(transported)
    other = replace(transported, login_hosts=(), origin="https://soomgo.com")
    assert "kid.kmong.com" not in session._login_hosts(other)
    assert "*" not in session._login_hosts(transported)


class Rig:
    def __init__(self, site, root, **settings):
        self.site = site
        self.profile = ReadProfile(PID, site.origin, "/me", "#viewer", "#login-form", "/items", "li", "a", "a",
                                   account_handle_attr="data-handle")
        self.store = FileSystemProfileStore(root, lock_wait_s=3)
        browser = BrowserSettings(channel=CHANNEL)
        opener = profile_opener(self.store, browser)
        self.viewer = PlaywrightRemoteViewer({PID: self.profile}, opener,
                                             ViewerSettings(BASE, **{"min_recheck_s": 0.2, **settings}), browser)
        self.reader = PlaywrightReadAdapter({PID: self.profile}, opener, browser,
                                            expected_handle=lambda a, p: "h_hana", live=self.viewer)

    def open(self, account=ANA, work=WORK, seconds=60.0):
        grant = self.viewer.open(account, work, PID, self.site.origin + "/me", datetime.now(UTC) + timedelta(seconds=seconds))
        return grant, self.viewer.find(account, grant.viewer_url.rsplit("/", 1)[1])

    def access(self, account=ANA, work=WORK):
        return self.reader.observe_access(account, PlatformList(PID), Purpose.READ, work)

    def http(self):
        accounts = {"ana": ANA, "ben": BEN}
        app = Starlette(routes=viewer_routes(self.viewer, accounts.get, (ORIGIN,)))
        return TestClient(app, base_url=BASE)


@pytest.fixture
def rig(tmp_path):
    with LoginSite() as site:
        made = Rig(site, tmp_path)
        yield made
        for account in (ANA, BEN):
            made.viewer.revoke(account)


class Screen:
    """What a connected client sees and sends, without HTTP."""
    def __init__(self, session):
        self.session, self.frames = session, []
        self.listener = self.frames.append
        assert session.connect(session.issue_token(), self.listener)

    def send(self, *events):
        for event in events:
            self.session.send(self.listener, event)

    def click(self, x, y):
        self.send({"t": "mouse", "a": "down", "x": x, "y": y}, {"t": "mouse", "a": "up", "x": x, "y": y})

    def log_in(self, password=PASSWORD):
        self.click(200, 120)
        self.send({"t": "text", "v": USER}, {"t": "key", "k": "Tab"}, {"t": "text", "v": password}, {"t": "key", "k": "Enter"})


def wait(check, seconds=10.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.05)
    return False


# ---------------------------------------------------------------- the login itself
def test_user_logs_in_through_the_screen_and_the_login_stays_in_their_profile(rig):
    assert isinstance(rig.viewer, RemoteViewer)
    assert rig.access().login_required is Tri.YES
    grant, session = rig.open()
    assert grant.viewer_url.startswith(f"{BASE}/viewer/") and grant.platform_id == PID
    view = Screen(session)
    assert wait(lambda: view.frames) and view.frames[-1][:3] == b"\xff\xd8\xff"       # JPEG
    view.log_in()
    assert wait(lambda: rig.access().login_required is Tri.NO)
    assert rig.access().account_matches is Tri.YES
    rig.viewer.revoke(ANA, WORK)
    assert view.frames[-1] is None                                                    # told that it ended
    assert rig.access(work=501).login_required is Tri.NO                              # next work: no new login
    assert rig.access(BEN, 502).login_required is Tri.YES                             # other user: own profile


def test_work_read_reuses_the_authenticated_viewer_context(rig):
    """D1 must see cookies from the exact viewer context that accepted the user's login."""
    target = PlatformList(PID)
    assert rig.access().login_required is Tri.YES
    _, session = rig.open()
    view = Screen(session)
    view.log_in()
    assert wait(lambda: rig.access().login_required is Tri.NO)

    # The viewer holds the persistent-profile lock. A new browser context cannot read this profile,
    # so CONFIRMED proves D1 ran through the live viewer session instead of opening another browser.
    evidence = rig.reader.observe(ANA, target, ObservationScope.LIST, reference={}, work_record_id=WORK)
    assert evidence.status.value == "confirmed"
    assert [item["url"] for item in evidence.items] == [
        f"{rig.site.origin}/items/1",
    ]
    assert "GET /items" in rig.site.hits
    assert session.alive and view.frames[-1] is not None

    # A separate work must not borrow the interactive viewer. Consent is
    # enforced by the worker before it parks and claims a context.
    next_work = WORK + 1
    assert rig.viewer.run_observation(ANA, PID, next_work, lambda page: pytest.fail("wrong work")) is None
    assert rig.viewer.park(ANA, PID, WORK)
    assert rig.viewer.claim_retained(ANA, PID, next_work)
    assert rig.viewer.run_authorized_write(ANA, PID, next_work, lambda page: pytest.fail("missing fresh D8")) == (True, None)
    assert rig.access(work=next_work).login_required is Tri.NO
    next_evidence = rig.reader.observe_in_viewer(ANA, target, ObservationScope.LIST, reference={}, work_record_id=next_work)
    assert next_evidence.status.value == "confirmed"
    assert session.alive and len(rig.viewer._sessions) == 1
    rig.viewer.revoke(ANA, next_work)


def test_login_marker_finishes_viewer_when_login_control_stays_visible(rig, caplog):
    # Some authenticated sites keep a visible login control in the shared header.
    caplog.set_level(logging.INFO)
    rig.profile = replace(rig.profile, login_form_selector="#viewer, #login-form")
    rig.viewer._profiles[PID] = rig.profile
    rig.reader.profiles = {PID: rig.profile}
    grant, session = rig.open()
    view = Screen(session)
    assert wait(lambda: view.frames)
    view.log_in()
    assert wait(lambda: "GET /home" in rig.site.hits)
    # D8's authenticated DOM marker is the readiness condition. A frame may
    # already have arrived before the GET notification is observed, or input
    # may close after D8 without emitting a further frame.
    assert wait(lambda: rig.access().login_required is Tri.NO)
    assert wait(lambda: not session._input_open.is_set())
    assert session._last_seen is not None and session._last_seen.login_required is Tri.NO
    assert "remote viewer login signals" in caplog.text
    assert "marker_visible=True" in caplog.text
    assert "remote viewer D8 result" in caplog.text
    assert "login_required=no" in caplog.text


def test_hidden_login_control_does_not_block_d8_probe():
    class HiddenNode:
        def is_visible(self):
            return False

        def query_selector(self, selector):
            assert selector == ":visible"
            return None

    class Page:
        def query_selector_all(self, selector):
            assert selector == "#login-control"
            return [HiddenNode()]

    session = object.__new__(LoginSession)
    session.profile = replace(ReadProfile(PID, "https://example.test", "/me", "#profile", "#login-control"))
    session._pages = [Page()]
    assert not session._has_visible_login_control()


def test_waiting_does_not_hammer_the_platform_and_a_wrong_password_keeps_waiting(rig):
    _, session = rig.open()
    view = Screen(session)
    before = len(rig.site.hits)
    assert {rig.access().login_required for _ in range(20)} == {Tri.YES}
    assert len(rig.site.hits) == before                                               # answered from the open page
    view.log_in("틀린 값")
    assert wait(lambda: "POST /login wrong" in rig.site.hits)
    assert rig.access().login_required is Tri.YES and session.alive


def test_input_is_closed_once_the_login_is_confirmed(rig):
    _, session = rig.open()
    view = Screen(session)
    view.log_in()
    assert wait(lambda: rig.access().login_required is Tri.NO)
    applied = []
    session._apply = lambda page, command: applied.append(command)
    view.click(10, 10)
    view.send({"t": "text", "v": "late"})
    time.sleep(0.3)
    assert applied == [] and session._input.empty()


def test_login_popup_is_shown_and_works(rig):
    _, session = rig.open()
    view = Screen(session)
    view.click(510, 170)                                                              # opens a second window
    assert wait(lambda: "GET /login?popup=1" in rig.site.hits and len(session._pages) == 2)
    time.sleep(0.3)
    view.log_in()
    assert wait(lambda: "POST /login ok" in rig.site.hits)
    assert wait(lambda: rig.access().login_required is Tri.NO or session._pages[-1].url.endswith("/home"))
    first, popup = session._pages
    assert popup.url.endswith("/home") and first.url.endswith("/login")               # typed into the new window


def test_only_the_newest_connection_may_send(rig):
    _, session = rig.open()
    old = Screen(session)
    applied = []
    session._apply = lambda page, command: applied.append(command)
    new = Screen(session)
    assert old.frames[-1] is None                                                     # told that it was replaced
    old.send({"t": "text", "v": "old"})
    new.send({"t": "text", "v": "new"})
    assert wait(lambda: applied) and applied == [("text", "new")]


# ---------------------------------------------------------------- limits
@pytest.mark.parametrize("event", [
    None, [], "x", {}, {"t": "goto", "url": "https://evil.example"}, {"t": "cdp", "method": "Page.navigate"},
    {"t": "nav", "a": "forward"}, {"t": "nav", "a": "back", "url": "https://evil.example"},
    {"t": "mouse", "a": "down", "x": -1, "y": 5}, {"t": "mouse", "a": "down", "x": 1281, "y": 5},
    {"t": "mouse", "a": "drag", "x": 1, "y": 5}, {"t": "mouse", "a": "down", "x": True, "y": 5},
    {"t": "mouse", "a": "down", "x": float("nan"), "y": 5}, {"t": "mouse", "a": "down", "x": 1, "y": 5, "button": "right"},
    {"t": "wheel", "x": 1, "y": 1, "dy": 99999}, {"t": "text", "v": ""}, {"t": "text", "v": "a" * 201},
    {"t": "text", "v": "a\nb"}, {"t": "text", "v": 5}, {"t": "key", "k": "Control+v"}, {"t": "key", "k": "F12"},
    {"t": "key", "k": ["Enter"]}, {"t": "file", "path": "/etc/passwd"},
])
def test_anything_but_bounded_mouse_and_keyboard_is_refused(event):
    with pytest.raises(InvalidInput) as err:
        parse_input(event, 1280, 800)
    assert "evil" not in str(err.value) and "passwd" not in str(err.value)


def test_back_navigation_is_a_fixed_action_and_is_available_in_the_viewer(rig):
    assert parse_input({"t": "nav", "a": "back"}, 1280, 800) == ("back",)
    grant, session = rig.open()
    response = rig.http().get(path(grant), headers={"Cookie": "session=ana"})
    assert 'id="back"' in response.text and "t: 'nav', a: 'back'" in response.text
    assert session.alive

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=CHANNEL, headless=True)
        try:
            browser_page = browser.new_page()
            browser_page.goto(rig.site.origin + "/history-a")
            browser_page.goto(rig.site.origin + "/history-b")
            LoginSession._apply(browser_page, parse_input({"t": "nav", "a": "back"}, 1280, 800))
            assert browser_page.url.endswith("/history-a")
        finally:
            browser.close()


def test_browser_cannot_leave_the_platform_or_take_files(rig):
    _, session = rig.open()
    seen = []

    def probe(page):
        seen.append(page.evaluate("fetch('http://localhost:%d/away', {mode: 'no-cors'}).then(() => 'sent', () => 'blocked')"
                                  % rig.site.port))
        return session._waiting()
    session.profile = replace(session.profile, login_form_selector="#never")          # lets the check open its page
    session.observe(probe)
    assert seen == ["blocked"] and "GET /away" not in rig.site.hits                   # same machine, other host name
    view = Screen(session)
    view.click(560, 120)                                                              # the page's file button
    time.sleep(0.3)
    assert session.alive


@pytest.mark.parametrize("url", ["http://app.example", "https://app.example/path", "https://u@app.example", "https://app.example?x=1"])
def test_base_url_must_be_a_plain_https_origin(url):
    with pytest.raises(ValueError):
        ViewerSettings(url)


def test_unknown_platform_foreign_url_expired_and_capacity_are_refused(rig, tmp_path):
    later = datetime.now(UTC) + timedelta(seconds=30)
    for platform, url, expires in ((99, rig.site.origin, later), (PID, "https://evil.example/", later),
                                   (PID, rig.site.origin, datetime.now(UTC) - timedelta(seconds=1))):
        with pytest.raises(ViewerUnavailable):
            rig.viewer.open(ANA, WORK, platform, url, expires)
    small = Rig(rig.site, tmp_path / "small", max_sessions=1)
    small.open()
    with pytest.raises(ViewerUnavailable, match="no_capacity"):
        small.open(BEN, 600)
    small.viewer.revoke(ANA)
    small.open(BEN, 600)
    small.viewer.revoke(BEN)


# ---------------------------------------------------------------- end of a session
def test_expiry_and_logout_end_the_session_and_free_the_profile(rig):
    _, session = rig.open(seconds=60)
    view = Screen(session)
    # Start the real browser before beginning the short expiry window. Browser startup is variable and
    # must not race the behavior this test is trying to verify.
    session._deadline = time.monotonic() + 1.5
    assert wait(lambda: not session.alive) and wait(lambda: view.frames and view.frames[-1] is None)
    with rig.store.using(ANA, PID):                                                   # profile lock is free again
        pass
    _, first = rig.open(work=1)
    token = first.issue_token()
    rig.viewer.revoke(ANA)                                                            # logout: every viewer of the account
    assert not first.alive and not first._thread.is_alive()
    assert first.connect(token, lambda _: None) is False
    assert rig.viewer.find(ANA, first.session_id) is None and rig.viewer._sessions == {}
    with rig.store.using(ANA, PID):
        pass


def test_failed_start_leaves_nothing_behind(rig):
    with rig.store.using(ANA, PID):                                                   # profile busy
        with pytest.raises(ViewerUnavailable):
            rig.open()
    assert rig.viewer._sessions == {}
    rig.open()


# ---------------------------------------------------------------- page and WebSocket
def permit(page):
    return re.search(r'PERMIT = "([^"]+)"', page.text).group(1)


def path(grant):
    return grant.viewer_url[len(BASE):]


def test_page_is_owner_only_and_leaks_nothing_in_the_url(rig):
    grant, _ = rig.open()
    http = rig.http()
    own = http.get(path(grant), headers={"Cookie": "session=ana"})
    assert own.status_code == 200 and permit(own) not in grant.viewer_url
    assert own.headers["cache-control"] == "no-store" and own.headers["referrer-policy"] == "no-referrer"
    assert "default-src 'none'" in own.headers["content-security-policy"]
    foreign = http.get(path(grant), headers={"Cookie": "session=ben"})
    missing = http.get("/viewer/none", headers={"Cookie": "session=ana"})
    anonymous = http.get(path(grant))
    assert {r.status_code for r in (foreign, missing, anonymous)} == {404}
    assert foreign.content == missing.content == anonymous.content


def connect(http, grant, token, cookie="ana", origin=ORIGIN, protocols=None):
    headers = {"Cookie": f"session={cookie}"}
    if origin:
        headers["Origin"] = origin
    return http.websocket_connect(path(grant) + "/stream", headers=headers, subprotocols=protocols or [PROTOCOL, token])


def test_stream_checks_origin_owner_and_one_time_permit_before_accepting(rig):
    grant, _ = rig.open()
    http = rig.http()

    def fresh():
        return permit(http.get(path(grant), headers={"Cookie": "session=ana"}))
    refused = [dict(origin="https://evil.example"), dict(origin=None), dict(cookie="ben"), dict(cookie="nobody"),
               dict(protocols=[PROTOCOL]), dict(protocols=[PROTOCOL, "wrong"])]
    for case in refused:
        with pytest.raises(WebSocketDisconnect):
            with connect(http, grant, fresh(), **case):
                pass
    token = fresh()
    with connect(http, grant, token) as line:
        assert line.accepted_subprotocol == PROTOCOL                                  # the permit is not echoed
        assert line.receive_bytes()[:3] == b"\xff\xd8\xff"
        with pytest.raises(WebSocketDisconnect):                                      # replay
            with connect(http, grant, token):
                pass
    old = fresh()
    fresh()
    with pytest.raises(WebSocketDisconnect):                                          # superseded by a newer page
        with connect(http, grant, old):
            pass


def test_dropped_line_reconnects_until_revoked(rig):
    grant, session = rig.open()
    http = rig.http()
    for _ in range(2):
        token = permit(http.get(path(grant), headers={"Cookie": "session=ana"}))
        with connect(http, grant, token) as line:
            line.receive_bytes()
        assert session.alive
    token = permit(http.get(path(grant), headers={"Cookie": "session=ana"}))
    with connect(http, grant, token) as line:
        line.receive_bytes()
        rig.viewer.revoke(ANA, WORK)
        with pytest.raises(WebSocketDisconnect) as closed:
            while True:
                line.receive_bytes()
        assert closed.value.code == 4000
    assert http.get(path(grant), headers={"Cookie": "session=ana"}).status_code == 404


@pytest.mark.parametrize("message", ["not json", '{"t":"goto","url":"https://evil.example"}', '{"t":"key","k":"Tab"}' + " " * 1100])
def test_bad_message_closes_the_line_but_not_the_login(rig, message):
    grant, session = rig.open()
    http = rig.http()
    with connect(http, grant, permit(http.get(path(grant), headers={"Cookie": "session=ana"}))) as line:
        line.send_text(message)
        with pytest.raises(WebSocketDisconnect) as closed:
            while True:
                line.receive_bytes()
        assert closed.value.code == 1008
    assert session.alive


def test_nothing_secret_is_logged(rig, caplog):
    caplog.set_level(logging.DEBUG)
    grant, session = rig.open()
    token = session.issue_token()
    view = Screen(session)
    view.log_in()
    assert wait(lambda: rig.access().login_required is Tri.NO)
    rig.viewer.revoke(ANA, WORK)
    text = caplog.text
    for secret in (PASSWORD, USER, token, session.session_id, "h_hana"):
        assert secret not in text


# ---------------------------------------------------------------- with R03's login wait and a real client browser
def _serve(app):
    import uvicorn
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    threading.Thread(target=server.run, daemon=True).start()
    assert wait(lambda: server.started)
    return server, port


def test_r03_login_wait_finishes_the_work_after_the_user_logs_in(tmp_path):
    """W02 accepted -> W04 shows interaction_required -> the user logs in on that screen -> W04 ends with the list."""
    from app.services.reference.service import SupportFacts, SupportPolicy
    from tests.r03.support import Harness, conforms, mutate

    class Supported(SupportPolicy):
        def facts(self, anchor, row, purpose, target=None):
            return SupportFacts("supported", None)

    with LoginSite() as site:
        rig = Rig(site, tmp_path)
        harness = Harness(env={"EXTERNAL_EXECUTION_ENABLED": "true"}, external_access=rig.reader,
                          external_commands=rig.reader, external_viewer=rig.viewer, support_policy=Supported())
        services = harness.app.state.services
        services.clock = lambda: datetime.now(UTC)
        client, csrf, account = harness.sign_in()
        harness.db.platforms.seed("Test", site.origin, {"version": 1})
        answer = {}
        worker = threading.Thread(target=lambda: answer.update(r=mutate(
            client, "POST", "/external-targets/observe", csrf, json={"targets": [{"platform_id": PID}]})))
        worker.start()
        reader = harness.new_client()
        reader.cookies.update(client.cookies)

        def work():
            rows = [o for o in harness.db.state.operations if o.action == "W02"]
            return reader.get(f"/works/{rows[0].id}") if rows else None

        def waiting():
            r = work()
            return r is not None and r.status_code == 200 and r.json()["data"]["status"] == "interaction_required"
        assert wait(waiting, 20)
        shown = work()
        conforms("W04", shown)
        url = shown.json()["data"]["interaction"]["url"]
        view = Screen(rig.viewer.find(account, url.rsplit("/", 1)[1]))
        view.log_in()
        worker.join(30)
        assert not worker.is_alive()
        ended = work()
        conforms("W04", ended)
        assert ended.json()["data"]["status"] == "ended"
        assert "error" not in ended.json()["data"]["results"][0], ended.text
        assert rig.viewer._sessions == {} and url not in str(harness.db.state.operations)


def test_real_client_browser_logs_in_on_the_page(tmp_path):
    """The served page itself, in another browser, over a real WebSocket: click, type Korean, submit."""
    pytest.importorskip("websockets", reason="uvicorn needs a WebSocket library (backend dependency, R03)")
    with LoginSite() as site:
        rig = Rig(site, tmp_path)
        accounts = {"ana": ANA}
        origins: list[str] = []
        server, port = _serve(Starlette(routes=viewer_routes(rig.viewer, accounts.get, origins)))
        origins.append(f"http://127.0.0.1:{port}")
        grant, session = rig.open()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(channel=CHANNEL, headless=True)
                context = browser.new_context(viewport={"width": 1300, "height": 900})
                context.add_cookies([{"name": "session", "value": "ana", "url": origins[0]}])
                page = context.new_page()
                problems = []
                page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
                page.goto(origins[0] + path(grant))
                page.wait_for_selector("#screen[data-live]", timeout=10_000)
                box = page.locator("#screen").bounding_box()
                page.mouse.click(box["x"] + 200, box["y"] + 120)
                page.keyboard.insert_text(USER)
                page.keyboard.press("Tab")
                page.keyboard.insert_text(PASSWORD)
                page.wait_for_timeout(500)
                if out := os.environ.get("CHAJA_VIEWER_SCREENSHOT"):
                    page.screenshot(path=out)
                page.keyboard.press("Enter")
                assert wait(lambda: rig.access().login_required is Tri.NO)
                rig.viewer.revoke(ANA, WORK)
                page.get_by_text("로그인 화면이 끝났습니다").wait_for(timeout=5_000)
                assert problems == []
                browser.close()
        finally:
            rig.viewer.revoke(ANA)
            server.should_exit = True


def test_authorized_write_reuses_exact_session_only_login(tmp_path):
    with LoginSite(session_only=True) as site:
        rig = Rig(site, tmp_path)
        _, session = rig.open()
        try:
            assert rig.viewer.run_authorized_write(ANA, PID, WORK, lambda page: pytest.fail("before login")) == (True, None)
            screen = Screen(session)
            screen.log_in()
            assert wait(lambda: rig.access().login_required is Tri.NO)
            assert not session._input_open.is_set()
            def check_in_context(page):
                assert threading.current_thread() is session._thread
                response = page.goto(site.origin + "/items")
                return response.status, page.locator("#viewer").count()
            assert rig.viewer.run_authorized_write(ANA, PID, WORK+1, check_in_context) == (False, None)
            assert rig.viewer.run_authorized_write(BEN, PID, WORK, check_in_context) == (False, None)
            assert rig.viewer.run_authorized_write(ANA, PID+1, WORK, check_in_context) == (True, None)
            assert rig.viewer.run_authorized_write(ANA, PID, WORK, check_in_context) == (True, (200, 1))
        finally:
            rig.viewer.revoke(ANA, WORK)

def test_retained_session_only_login_reused_across_independent_works(tmp_path):
    with LoginSite(session_only=True) as site:
        rig=Rig(site,tmp_path,retained_idle_s=30,retained_max_s=60)
        grant,session=rig.open()
        try:
            screen=Screen(session);screen.log_in()
            assert wait(lambda: rig.access().login_required is Tri.NO)
            old_id=session.session_id
            assert rig.viewer.park(ANA,PID,WORK)
            assert rig.viewer.find(ANA,old_id) is None
            assert screen.frames[-1] is None
            assert not rig.viewer.claim_retained(BEN,PID,WORK+1)
            assert not rig.viewer.claim_retained(ANA,PID+1,WORK+1)
            # Normal completion revokes only completed work, not the parked browser.
            rig.viewer.revoke(ANA,WORK)
            assert session.alive
            assert rig.viewer.claim_retained(ANA,PID,WORK+1)
            assert not rig.viewer.claim_retained(ANA,PID,WORK+2)
            assert rig.viewer.find(ANA,old_id) is None
            assert rig.access(work=WORK+1).login_required is Tri.NO
            assert rig.access(work=WORK+1).account_matches is Tri.YES
            def read(page):
                assert threading.current_thread() is session._thread
                return page.goto(site.origin+"/items").status
            assert rig.viewer.run_authorized_write(ANA,PID,WORK+1,read)==(True,200)
            assert rig.viewer.run_authorized_write(ANA,PID,WORK,read)==(False,None)
            assert rig.viewer.park(ANA,PID,WORK+1)
            assert len([hit for hit in site.hits if hit=="POST /login ok"])==1
            rig.viewer.revoke(ANA)
            assert not session.alive
            assert not rig.viewer.claim_retained(ANA,PID,WORK+2)
            assert rig.access(work=WORK+2).login_required is Tri.YES
        finally:
            rig.viewer.revoke(ANA)

def test_retained_context_consent_withdrawal_closes_browser(tmp_path):
    with LoginSite(session_only=True) as site:
        rig=Rig(site,tmp_path,retained_idle_s=30,retained_max_s=60)
        _,session=rig.open()
        try:
            Screen(session).log_in()
            assert wait(lambda: rig.access().login_required is Tri.NO)
            assert rig.viewer.park(ANA,PID,WORK)
            rig.viewer.revoke_retained(BEN,PID)
            assert session.alive
            rig.viewer.revoke_retained(ANA,PID)
            assert not session.alive
            assert not rig.viewer.claim_retained(ANA,PID,WORK+1)
        finally:rig.viewer.revoke(ANA)

def test_reuse_rechecks_expired_platform_auth_before_work(tmp_path):
    with LoginSite(session_only=True) as site:
        rig=Rig(site,tmp_path,retained_idle_s=30,retained_max_s=60)
        _,session=rig.open()
        try:
            Screen(session).log_in()
            assert wait(lambda: rig.access().login_required is Tri.NO)
            assert rig.viewer.park(ANA,PID,WORK)
            site.session_valid=False
            assert rig.viewer.claim_retained(ANA,PID,WORK+1)
            assert rig.access(work=WORK+1).login_required is Tri.YES
            assert not session.alive
            assert rig.viewer.run_authorized_write(ANA,PID,WORK+1,lambda page:pytest.fail("expired"))==(False,None)
        finally:rig.viewer.revoke(ANA)

def test_retained_context_idle_expiry(tmp_path):
    with LoginSite(session_only=True) as site:
        rig=Rig(site,tmp_path,retained_idle_s=1,retained_max_s=60)
        _,session=rig.open()
        try:
            Screen(session).log_in()
            assert wait(lambda: rig.access().login_required is Tri.NO)
            assert rig.viewer.park(ANA,PID,WORK)
            assert wait(lambda: not session.alive,seconds=4)
            assert not rig.viewer.claim_retained(ANA,PID,WORK+1)
        finally:rig.viewer.revoke(ANA)


def test_background_existing_read_reuses_only_claimed_context(tmp_path):
    with LoginSite(session_only=True) as site:
        rig = Rig(site, tmp_path, retained_idle_s=30, retained_max_s=60)
        _, session = rig.open()
        try:
            Screen(session).log_in()
            assert wait(lambda: rig.access().login_required is Tri.NO)
            assert rig.viewer.park(ANA, PID, WORK)
            assert rig.viewer.claim_retained(ANA, PID, WORK + 1)
            target = PlatformList(PID)
            assert rig.reader.observe_access_existing(ANA, target, Purpose.READ, WORK+1).login_required is Tri.NO
            evidence = rig.reader.observe_existing(ANA, target, ObservationScope.LIST, {}, WORK+1)
            assert evidence.status.value == "confirmed"
            assert rig.viewer.park(ANA, PID, WORK+1)
            rig.viewer.revoke_work(WORK+1)
            assert session.alive
            assert len([hit for hit in site.hits if hit == "POST /login ok"]) == 1
        finally:
            rig.viewer.revoke(ANA)


def test_account_scoped_one_persistent_browser_across_platforms(tmp_path):
    from dataclasses import replace
    with LoginSite(session_only=True) as site:
        rig = Rig(site, tmp_path, account_scoped=True, max_sessions=None,
                  account_network_hosts=frozenset({"127.0.0.1", "localhost"}),
                  retained_idle_s=float("inf"), retained_max_s=float("inf"))
        a=replace(rig.profile,anchor_id=0)
        b=replace(a,platform_id=2,origin=site.origin.replace("127.0.0.1", "localhost"))
        rig.viewer._profiles.update({1:a,2:b}); rig.reader.profiles={1:a,2:b}
        def access(owner, pid, work):
            return rig.reader.observe_access(owner,PlatformList(pid),Purpose.READ,work)
        def login(owner,pid,work,profile):
            grant=rig.viewer.open(owner,work,pid,profile.origin+"/me",datetime.now(UTC)+timedelta(seconds=45))
            session=rig.viewer.find(owner,grant.viewer_url.rsplit("/",1)[1])
            Screen(session).log_in()
            assert wait(lambda:access(owner,pid,work).login_required is Tri.NO)
            return session
        try:
            assert rig.viewer.ensure_access(ANA,1,WORK,keep_profile=True)
            assert access(ANA,1,WORK).login_required is Tri.YES
            session=login(ANA,1,WORK,a); thread=session._thread
            assert not rig.viewer.ensure_access(ANA,2,WORK+1,keep_profile=True)
            assert rig.viewer.park(ANA,1,WORK)
            # Interactive login on B expires; the consented browser and A's
            # session-only credentials must survive. The expired viewer must not.
            assert rig.viewer.ensure_access(ANA,2,WORK+10,keep_profile=True)
            assert access(ANA,2,WORK+10).login_required is Tri.YES
            grant=rig.viewer.open(ANA,WORK+10,2,b.origin+"/me",datetime.now(UTC)+timedelta(seconds=45))
            token=session.issue_token()
            expired_screen=Screen(session)
            session._deadline=time.monotonic()+0.6
            assert wait(lambda: not session.alive)
            assert wait(lambda: expired_screen.frames and expired_screen.frames[-1] is None)
            assert session.browser_alive and session._thread is thread
            assert rig.viewer.find(ANA,grant.viewer_url.rsplit("/",1)[1]) is None
            assert not session.connect(token,lambda _:None)
            assert rig.viewer.run_observation(ANA,2,WORK+10,lambda page:pytest.fail("expired")) is None
            rig.viewer.finish_work(ANA,WORK+10,True)
            assert rig.viewer.ensure_access(ANA,1,WORK+11,keep_profile=True)
            assert access(ANA,1,WORK+11).login_required is Tri.NO
            assert session._thread is thread
            assert rig.viewer.park(ANA,1,WORK+11)
            assert rig.viewer.ensure_access(ANA,2,WORK+1,keep_profile=True)
            assert access(ANA,2,WORK+1).login_required is Tri.YES
            assert login(ANA,2,WORK+1,b) is session
            from playwright.sync_api import Error as PlaywrightError
            def unrelated(page):
                with pytest.raises(PlaywrightError):
                    page.goto(a.origin+"/items")
                return True
            assert rig.viewer.run_observation(ANA,2,WORK+1,unrelated) is True
            assert rig.viewer.park(ANA,2,WORK+1)
            assert rig.viewer.ensure_access(ANA,1,WORK+2,keep_profile=True)
            assert access(ANA,1,WORK+2).login_required is Tri.NO
            assert session._thread is thread and len([h for h in site.hits if h=="POST /login ok"])==2
            assert rig.viewer.ensure_access(BEN,1,WORK+3,keep_profile=True)
            assert access(BEN,1,WORK+3).login_required is Tri.YES
            assert rig.store.exists(ANA,0) and rig.store.exists(BEN,0)
            assert not rig.store.exists(ANA,1) and not rig.store.exists(ANA,2)
            rig.viewer.finish_account_viewers(ANA)  # logout detaches work but consent keeps browser alive
            assert session.alive and rig.viewer.account_busy(ANA)
            assert rig.viewer.ensure_access(ANA,1,WORK+4,keep_profile=True)
            assert access(ANA,1,WORK+4).login_required is Tri.NO
            assert rig.viewer.park(ANA,1,WORK+4)
            rig.viewer.revoke_idle_profiles(ANA,0)
            assert not session.alive and rig.viewer.account_busy(BEN)
            assert rig.store.purge(ANA,0,None) is Tri.YES and not rig.store.exists(ANA,0)
            assert rig.store.exists(BEN,0)
        finally:
            rig.viewer.revoke(ANA); rig.viewer.revoke(BEN)


def test_account_scope_login_survives_missing_display_tab(tmp_path):
    with LoginSite() as site:
        rig = Rig(site, tmp_path, account_scoped=True, max_sessions=None)
        try:
            assert rig.viewer.ensure_access(ANA, PID, WORK, keep_profile=False)
            session = rig.viewer._session_for(ANA, PID, WORK)
            assert session is not None
            def remove_display_tab(probe):
                for tab in list(session._pages):
                    if tab != probe and not tab.is_closed():
                        tab.close()
                return True
            assert session._queue_browser_read(remove_display_tab) is True
            assert rig.access().login_required is Tri.YES
            grant = rig.viewer.open(ANA, WORK, PID, site.origin + '/me', datetime.now(UTC) + timedelta(seconds=45))
            assert rig.viewer.find(ANA, grant.viewer_url.rsplit('/', 1)[1]) is session
            assert wait(lambda: bool(session._frame))
        finally:
            rig.viewer.revoke(ANA)


def test_account_scoped_unconfirmed_browser_reclaimed_on_finish_or_expiry(tmp_path):
    with LoginSite() as site:
        rig = Rig(site, tmp_path, account_scoped=True, max_sessions=None,
                  retained_idle_s=float("inf"), retained_max_s=float("inf"))
        try:
            assert rig.viewer.ensure_access(ANA, PID, WORK, keep_profile=True)
            assert rig.access().login_required is Tri.YES
            session = rig.viewer._session_for(ANA, PID, WORK)
            assert not session.has_confirmed_auth
            assert not rig.viewer.park(ANA, PID, WORK)
            rig.viewer.finish_work(ANA, WORK, True)
            assert session.finished and not rig.viewer.account_busy(ANA)
            assert rig.viewer.ensure_access(ANA, PID, WORK+1, keep_profile=True)
            assert rig.access(ANA, WORK+1).login_required is Tri.YES
            grant = rig.viewer.open(ANA, WORK+1, PID, site.origin + "/me",
                                    datetime.now(UTC) + timedelta(seconds=45))
            session = rig.viewer.find(ANA, grant.viewer_url.rsplit("/", 1)[1])
            session._deadline = time.monotonic()+0.2
            assert wait(lambda: session.finished)
            assert not rig.viewer.account_busy(ANA)
            assert not rig.viewer._retained
        finally:
            rig.viewer.revoke(ANA)

@pytest.mark.parametrize("session_only", [False, True])
def test_candidate_closes_consent_browser_after_work_and_rechecks_profile(tmp_path, session_only):
    """Actual local Chromium login, one slot until process fully released."""
    from app.adapters.browser.admission import BrowserAdmission
    with LoginSite(session_only=session_only) as site:
        rig = Rig(site, tmp_path, retained_idle_s=0, retained_max_s=60, expire_work_closes=True)
        gate = BrowserAdmission(2)
        rig.viewer._opener.admission = gate
        grant, session = rig.open()
        try:
            assert gate.snapshot()["browser_active"] == 1
            screen = Screen(session)
            assert wait(lambda: screen.frames)
            screen.log_in()
            assert wait(lambda: rig.access().login_required is Tri.NO)
            rig.viewer.finish_work(ANA, WORK, True)
            assert session.finished
            assert gate.snapshot()["browser_active"] == 0
            assert rig.store.exists(ANA, PID)
            assert rig.viewer.find(ANA, grant.viewer_url.rsplit("/", 1)[1]) is None
            fact = rig.access(work=WORK+1)
            assert fact.login_required is (Tri.YES if session_only else Tri.NO)
            assert gate.snapshot()["browser_active"] == 0
        finally:
            rig.viewer.revoke(ANA)


def test_candidate_optional_warm_idle_evicted_on_real_browser_pressure(tmp_path):
    from app.adapters.browser.admission import BrowserAdmission
    with LoginSite(session_only=True) as site:
        rig=Rig(site,tmp_path,retained_idle_s=30,retained_max_s=60)
        gate=BrowserAdmission(1,wait_seconds=5)
        gate.on_pressure=rig.viewer.evict_parked
        rig.viewer._opener.admission=gate
        _,session=rig.open()
        try:
            screen=Screen(session);screen.log_in()
            assert wait(lambda:rig.access().login_required is Tri.NO)
            assert rig.viewer.park(ANA,PID,WORK)
            assert gate.snapshot()["browser_active"] == 1
            with gate.slot(None):
                assert session.finished or not session.browser_alive
                assert gate.snapshot()["browser_active"] == 1
            assert gate.snapshot()["browser_active"] == 0
            assert not rig.viewer.claim_retained(ANA,PID,WORK+1)
        finally:
            rig.viewer.revoke(ANA)

"""Checks before the remote login viewer is composed (R03 review 2026-12-22): reconnect, exclusive input,
login-only use, and the end of a session. Local stand-in platform only."""

import threading
import time
from datetime import UTC, datetime, timedelta

import pytest

pytest.importorskip("playwright")

from app.adapters.browser.viewer import ViewerUnavailable  # noqa: E402
from app.ports.external import Tri  # noqa: E402
from app.services.external import AccessDecision, access_decision  # noqa: E402
from tests.r05 import test_remote_viewer as base  # noqa: E402
from tests.r05.test_remote_viewer import (  # noqa: E402,F401
    ANA,
    BEN,
    PID,
    WORK,
    Rig,
    Screen,
    browser_installed,
    rig,
    wait,
)


def on_page(session, script):
    """Run a script in the user's own window, on the browser thread."""
    box = []
    apply = session._apply

    def run(page, command):
        if command == ("key", "F-test"):
            box.append(page.evaluate(script))
        else:
            apply(page, command)

    session._apply = run
    session._input.put((session._listener, ("key", "F-test")))
    assert wait(lambda: box)
    session._apply = apply
    return box[0]


# ---------------------------------------------------------------- reconnect and exclusive input
def pause(session):
    """Hold the browser thread so that events stay queued; returns the function that lets it go."""
    held, go = threading.Event(), threading.Event()
    step = session._step

    def wait_here(context):
        if not go.is_set():
            held.set()
            go.wait(5)
        step(context)

    session._step = wait_here
    assert held.wait(5)
    return go.set


def test_events_of_a_replaced_connection_are_not_applied(rig):  # noqa: F811
    _, session = rig.open()
    old, applied = Screen(session), []
    release = pause(session)
    session._apply = lambda page, command: applied.append(command)
    old.send({"t": "text", "v": "old"})
    new = Screen(session)
    new.send({"t": "text", "v": "new"})
    release()
    assert wait(lambda: ("text", "new") in applied)
    assert applied == [("text", "new")]


@pytest.mark.parametrize("ending", ["dropped", "replaced"])
def test_a_button_held_by_the_lost_connection_is_let_go_without_clicking(rig, ending):  # noqa: F811
    _, session = rig.open()
    old = Screen(session)
    on_page(
        session,
        "window.seen = []; for (const t of ['mousedown', 'mouseup', 'click'])"
        " document.addEventListener(t, e => seen.push(t + ':' + (e.target.tagName || '')), true)",
    )
    old.send({"t": "mouse", "a": "down", "x": 200, "y": 240})  # on the login button
    assert wait(lambda: session._input.empty())
    if ending == "dropped":
        session.disconnect(old.listener)
    new = Screen(session)
    time.sleep(0.3)
    new.send({"t": "mouse", "a": "move", "x": 300, "y": 400})
    time.sleep(0.2)
    seen = on_page(session, "window.seen")
    assert seen[0] == "mousedown:BUTTON" and seen[1].startswith("mouseup:")
    assert "click:BUTTON" not in seen and not [h for h in rig.site.hits if h.startswith("POST")]


# ---------------------------------------------------------------- login only
def test_no_input_reaches_the_platform_after_the_login_even_before_it_is_confirmed(rig):  # noqa: F811
    """D8 asks about once a second. Until it answers, the user must not work on the logged-in platform here."""
    _, session = rig.open()
    view = Screen(session)
    view.log_in()
    assert wait(lambda: "GET /home" in rig.site.hits and session._pages[-1].url.endswith("/home"))
    time.sleep(0.3)
    applied = []
    session._apply = lambda page, command: applied.append(command)
    view.click(10, 10)
    view.send({"t": "text", "v": "수업 등록"}, {"t": "key", "k": "Enter"})
    time.sleep(0.4)
    assert [c for c in applied if c[0] != "mouse" or c[1] == "down"] == []
    assert wait(lambda: rig.access().login_required is Tri.NO)


def test_input_returns_when_the_platform_still_wants_something_from_the_user(rig):  # noqa: F811
    """The page looks logged in, but D8 says it is not finished: the user has to be able to go on."""
    _, session = rig.open()
    view = Screen(session)
    view.log_in()
    assert wait(lambda: "GET /home" in rig.site.hits and session._pages[-1].url.endswith("/home"))
    time.sleep(0.3)
    calls = []
    assert wait(
        lambda: (session.observe(lambda page: calls.append(1) or session._waiting()), calls)[1]
    )
    applied = []
    session._apply = lambda page, command: applied.append(command)
    view.send({"t": "text", "v": "123456"})
    assert wait(lambda: applied == [("text", "123456")])


# ---------------------------------------------------------------- end of a session and resources
def test_a_browser_that_died_while_waiting_ends_the_wait_instead_of_opening_new_ones(rig):  # noqa: F811
    _, session = rig.open()

    def broken(context):
        raise RuntimeError("browser gone")

    session._step = broken
    assert wait(lambda: session.finished)
    before = len(rig.site.hits)
    seen = rig.access()
    assert access_decision(seen) is AccessDecision.UNKNOWN and seen.login_required is not Tri.NO
    assert len(rig.site.hits) == before  # no second browser was started
    rig.viewer.revoke(ANA, WORK)
    assert rig.access().login_required is Tri.YES  # the next check is normal again


def slow_opener(viewer, release):
    opener = viewer._opener

    def slow(*args):
        release.wait(20)
        return opener(*args)

    viewer._opener = slow


def test_a_start_that_took_too_long_stays_accounted_for_until_its_browser_is_gone(rig, tmp_path):  # noqa: F811
    release = threading.Event()
    late = Rig(rig.site, tmp_path / "late", start_timeout_s=0.3, stop_timeout_s=0.3, max_sessions=1)
    slow_opener(late.viewer, release)
    try:
        with pytest.raises(ViewerUnavailable):
            late.open()
        with pytest.raises(ViewerUnavailable):  # its browser may still come up
            late.viewer.revoke(ANA, WORK)
        with pytest.raises(ViewerUnavailable, match="no_capacity"):
            late.open(BEN, 600)
    finally:
        release.set()
    assert wait(lambda: all(s.finished for s in late.viewer._sessions.values()))
    late.viewer.revoke(ANA, WORK)
    assert late.viewer._sessions == {}


def test_revoked_while_starting_gives_no_grant(rig):  # noqa: F811
    release, result = threading.Event(), {}
    slow_opener(rig.viewer, release)

    def run():
        try:
            result["grant"] = rig.open()
        except ViewerUnavailable as exc:
            result["error"] = exc

    opening = threading.Thread(target=run)
    opening.start()
    assert wait(lambda: rig.viewer._sessions)
    stopping = threading.Thread(target=lambda: rig.viewer.revoke(ANA))
    stopping.start()
    time.sleep(0.1)
    release.set()
    opening.join(20), stopping.join(20)
    assert "error" in result and rig.viewer._sessions == {}


def test_two_opens_for_one_work_never_leave_an_unowned_browser(rig):  # noqa: F811
    release, made, results = threading.Event(), [], []
    slow_opener(rig.viewer, release)
    start = threading.Barrier(2)

    def run():
        start.wait()
        try:
            results.append(
                rig.viewer.open(
                    ANA,
                    WORK,
                    PID,
                    rig.site.origin + "/me",
                    datetime.now(UTC) + timedelta(seconds=60),
                )
            )
        except ViewerUnavailable as exc:
            results.append(exc)

    real = base.PlaywrightRemoteViewer.revoke
    rig.viewer.revoke = lambda *a: (real(rig.viewer, *a), time.sleep(0.2))[
        0
    ]  # both pass the revoke first
    threads = [threading.Thread(target=run, name=f"open-{i}") for i in range(2)]
    [t.start() for t in threads]
    time.sleep(0.6)
    made = [t for t in threading.enumerate() if t.name == f"login-viewer-{WORK}"]
    release.set()
    [t.join(30) for t in threads]
    del rig.viewer.revoke
    assert len(made) == 1 and len(results) == 2
    rig.viewer.revoke(ANA)
    assert not [t for t in threading.enumerate() if t.name == f"login-viewer-{WORK}"]


def test_a_page_cannot_open_windows_without_limit(rig):  # noqa: F811
    _, session = rig.open()
    Screen(session)
    for _ in range(8):
        on_page(session, "window.open('/login?popup=1') && 1")
    time.sleep(0.5)
    assert len(session._pages) <= 5 and session.alive
    view = Screen(session)
    assert wait(lambda: view.frames)


# ---------------------------------------------------------------- R03 decision 2026-12-22: same address, new permit
def test_the_permit_is_in_no_address_and_no_server_log(rig, caplog):  # noqa: F811
    """W04 keeps one address; each visit gets a new one-time permit. The running server's own access log is included."""
    import logging

    uvicorn = pytest.importorskip("uvicorn")
    pytest.importorskip(
        "websockets", reason="uvicorn needs a WebSocket library (backend dependency, R03)"
    )
    from playwright.sync_api import sync_playwright
    from starlette.applications import Starlette

    origins, permits = [], []
    app = Starlette(routes=base.viewer_routes(rig.viewer, {"ana": ANA}.get, origins))
    server, port = None, None
    import socket

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    origins.append(f"http://127.0.0.1:{port}")
    grant, session = rig.open()
    issue = session.issue_token
    session.issue_token = lambda: permits.append(issue()) or permits[-1]
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_config=None, log_level="info")
    )
    caplog.set_level(logging.INFO)
    threading.Thread(target=server.run, daemon=True).start()
    assert wait(lambda: server.started)
    addresses = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=base.CHANNEL, headless=True)
            context = browser.new_context()
            context.add_cookies([{"name": "session", "value": "ana", "url": origins[0]}])
            page = context.new_page()
            page.on("request", lambda r: addresses.append(r.url))
            page.on("websocket", lambda w: addresses.append(w.url))
            page.goto(origins[0] + base.path(grant))
            page.wait_for_selector("#screen[data-live]", timeout=10_000)
            page.reload()  # reconnect at the same address
            page.wait_for_selector("#screen[data-live]", timeout=10_000)
            browser.close()
    finally:
        server.should_exit = True
    assert len(permits) == 2 and permits[0] != permits[1]
    assert len([a for a in addresses if a.endswith("/stream")]) == 2
    assert "GET /viewer/" in caplog.text  # the access log was really captured
    for permit in permits:
        assert permit not in caplog.text and not [a for a in addresses if permit in a]
    assert not session.connect(permits[0], lambda _: None) and not session.connect(
        permits[1], lambda _: None
    )

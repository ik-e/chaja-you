"""The login page on a phone: its own page width, taps, swipes and an on-screen keyboard (no key names).

The phone is Chrome's own touch and mobile emulation against the local stand-in platform. A real phone and its
keyboard app are not covered here.
"""

import os
from contextlib import contextmanager

import pytest

pytest.importorskip("playwright")
pytest.importorskip("websockets", reason="uvicorn needs a WebSocket library")
from playwright.sync_api import sync_playwright  # noqa: E402
from starlette.applications import Starlette  # noqa: E402

from app.adapters.browser.viewer import parse_input  # noqa: E402
from app.adapters.browser.viewer_http import viewer_routes  # noqa: E402
from app.ports.external import Tri  # noqa: E402
from tests.r05.login_site import PASSWORD, USER  # noqa: E402
from tests.r05.test_remote_viewer import (  # noqa: E402, F401
    ANA,
    CHANNEL,
    WORK,
    Screen,
    _serve,
    browser_installed,
    path,
    rig,
    wait,
)
from tests.r05.test_remote_viewer_precheck import on_page  # noqa: E402

VALUES = "[...document.querySelectorAll('input')].slice(0, 2).map(i => i.value)"


@contextmanager
def client(rig, width, height, phone=True):  # noqa: F811
    origins: list[str] = []
    server, port = _serve(Starlette(routes=viewer_routes(rig.viewer, {"ana": ANA}.get, origins)))
    origins.append(f"http://127.0.0.1:{port}")
    grant, session = rig.open()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=CHANNEL, headless=True)
            context = browser.new_context(
                viewport={"width": width, "height": height},
                is_mobile=phone,
                has_touch=phone,
                device_scale_factor=2 if phone else 1,
            )
            context.add_cookies([{"name": "session", "value": "ana", "url": origins[0]}])
            page = context.new_page()
            problems = []
            page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: problems.append(str(e)))
            page.goto(origins[0] + path(grant))
            page.wait_for_selector("#screen[data-live]", timeout=10_000)
            yield page, session, context
            assert problems == []
            browser.close()
    finally:
        rig.viewer.revoke(ANA)
        server.should_exit = True


def size(session):
    return on_page(session, "[innerWidth, innerHeight]")


def tap(page, x, y):
    box = page.locator("#screen").bounding_box()
    page.touchscreen.tap(box["x"] + x, box["y"] + y)


def touch(page, *steps):
    cdp = page.context.new_cdp_session(page)
    box = page.locator("#screen").bounding_box()
    for kind, x, y in steps:
        points = (
            [] if kind in ("touchEnd", "touchCancel") else [{"x": box["x"] + x, "y": box["y"] + y}]
        )
        cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})
        page.wait_for_timeout(60)


@pytest.mark.parametrize(
    "event, expected",
    [
        ({"w": 360, "h": 595}, (360, 595)),
        ({"w": 1280, "h": 800}, (1280, 800)),
        ({"w": 319, "h": 595}, (1280, 800)),
        ({"w": 360, "h": 90_000}, (1280, 800)),
        ({"w": 0, "h": 0}, (1280, 800)),
    ],
)
def test_only_a_screen_within_the_bounds_is_accepted(event, expected):
    assert parse_input({"t": "size", **event}, 1280, 800) == ("size", *expected)


def test_a_phone_gets_a_page_of_its_own_width_and_can_log_in(rig):  # noqa: F811
    with client(rig, 360, 640) as (page, session, _):
        width, height = size(session)
        assert width == 360 and 500 < height < 640
        box = page.locator("#screen").bounding_box()
        assert (round(box["width"]), round(box["height"])) == (width, height)  # nothing is shrunk
        assert page.evaluate("document.documentElement.scrollWidth") <= 360
        if out := os.environ.get("CHAJA_VIEWER_SCREENSHOT"):
            page.screenshot(path=out)
        tap(page, 200, 120)
        page.keyboard.insert_text(USER)
        tap(page, 200, 180)
        page.keyboard.insert_text(PASSWORD)
        tap(page, 200, 240)
        assert wait(lambda: rig.access().login_required is Tri.NO)
        rig.viewer.revoke(ANA, WORK)
        page.get_by_text(
            "로그인 화면이 끝났습니다. 작업 화면에서 진행 상태를 확인해 주세요."
        ).wait_for(timeout=5_000)


def test_the_on_screen_keyboard_can_delete_enter_and_leave_a_word_unfinished(rig):  # noqa: F811
    with client(rig, 360, 640) as (page, session, context):
        tap(page, 200, 120)
        page.keyboard.insert_text("abc")
        page.evaluate("document.execCommand('delete')")  # as a phone does: no key name at all
        assert wait(lambda: on_page(session, VALUES)[0] == "ab")
        page.evaluate("document.execCommand('delete'); document.execCommand('delete')")
        assert wait(lambda: on_page(session, VALUES)[0] == "")
        page.evaluate("document.execCommand('delete')")  # nothing left to delete is fine
        page.keyboard.insert_text(USER)
        tap(page, 200, 180)
        keyboard = context.new_cdp_session(page)
        keyboard.send(
            "Input.imeSetComposition",
            {"text": PASSWORD, "selectionStart": len(PASSWORD), "selectionEnd": len(PASSWORD)},
        )
        page.wait_for_timeout(200)
        assert on_page(session, VALUES)[1] == ""  # the keyboard still holds the word
        tap(page, 200, 120)  # touching elsewhere hands it over to the field it was typed for
        assert wait(lambda: on_page(session, VALUES) == [USER, PASSWORD])
        page.evaluate("document.execCommand('insertLineBreak')")
        assert wait(lambda: rig.access().login_required is Tri.NO)


def test_a_swipe_scrolls_and_never_presses(rig):  # noqa: F811
    with client(rig, 360, 640) as (page, session, _):
        on_page(
            session,
            "(() => { document.body.style.height = '3000px'; window.downs = 0;"
            " addEventListener('mousedown', () => downs++, true) })()",
        )
        touch(
            page,
            ("touchStart", 200, 400),
            ("touchMove", 200, 330),
            ("touchMove", 200, 230),
            ("touchEnd", 0, 0),
        )
        assert wait(lambda: on_page(session, "scrollY") >= 160)
        assert on_page(session, "downs") == 0
        touch(page, ("touchStart", 200, 300), ("touchMove", 200, 302), ("touchCancel", 0, 0))
        page.wait_for_timeout(200)
        assert on_page(session, "downs") == 0


def test_a_mouse_taken_away_by_the_system_does_not_stay_pressed(rig):  # noqa: F811
    with client(rig, 1300, 900, phone=False) as (page, session, _):
        assert size(session) == [1280, 800]
        on_page(
            session,
            "(() => { window.seen = []; for (const t of ['mousedown', 'mouseup'])"
            " addEventListener(t, () => seen.push(t), true) })()",
        )
        box = page.locator("#screen").bounding_box()
        page.mouse.move(box["x"] + 600, box["y"] + 500)
        page.mouse.down()
        assert wait(lambda: on_page(session, "seen") == ["mousedown"])
        page.evaluate(
            "document.querySelector('#screen').dispatchEvent("
            "new PointerEvent('pointercancel', {pointerId: 1, pointerType: 'mouse'}))"
        )
        assert wait(lambda: on_page(session, "seen") == ["mousedown", "mouseup"])


def test_turning_the_phone_changes_the_page_and_an_opening_keyboard_does_not(rig):  # noqa: F811
    with client(rig, 360, 640) as (page, session, _):
        before = size(session)
        tap(page, 200, 240)
        page.set_viewport_size({"width": 360, "height": 330})  # the keyboard took the lower half
        page.wait_for_timeout(700)
        assert size(session) == before
        assert page.evaluate("scrollY") > 0  # the touched place stays in sight
        page.set_viewport_size({"width": 640, "height": 360})
        assert wait(lambda: size(session)[0] == 640)
        assert wait(
            lambda: page.evaluate(
                "(s => Math.abs(s.width / s.height - s.clientWidth / s.clientHeight) < 0.05"
                " && s.width === 640)(document.querySelector('#screen'))"
            )
        )


def test_a_computer_that_reconnects_gets_the_normal_size_back(rig):  # noqa: F811
    _, session = rig.open()
    phone = Screen(session)
    phone.send({"t": "size", "w": 360, "h": 600})
    assert wait(lambda: size(session) == [360, 600])
    old = Screen(session)  # a new connection
    phone.send({"t": "size", "w": 400, "h": 600})  # the replaced one no longer decides
    old.send({"t": "size", "w": 1280, "h": 800})
    assert wait(lambda: size(session) == [1280, 800])

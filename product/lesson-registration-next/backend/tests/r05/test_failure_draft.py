"""DRAFT AttemptEvidence.failure (for R03 review): built from a real browser page, masked, bounded, read-only.

The page is served by Playwright routing for a made-up https host; nothing leaves the machine.
"""

import os
from datetime import datetime, timezone

import pytest

from app.adapters.codes import ExecutorAction
from app.adapters.failure import (
    MASK,
    FailureLimits,
    StepMismatch,
    collect_failure,
    mask_text,
    sanitize_url,
)

URL = "https://seller.example.invalid/lessons/42/edit?token=abc123&tab=basic#top"
MEMO = "내부 메모 비공개"
EMAIL, PHONE, TITLE, CSRF = (
    "hong.gildong@example.com",
    "010-1234-5678",
    "기타 입문 레슨",
    "csrf-9f8e7d",
)
EXTRA = "".join(f'<label>옵션 {i}<input type="text" name="opt{i}"></label>' for i in range(35))
PAGE = f"""<!doctype html><html><body>
<nav><a href="/me">로그아웃 {EMAIL}</a></nav>
<main><form id="lesson-edit">
  <input type="hidden" name="csrf" value="{CSRF}">
  <label for="t">제목</label><input id="t" name="title" value="{TITLE}">
  <label>연락처<input name="contact" value="{PHONE}" aria-describedby="h1"></label>
  <p id="h1">문의 {PHONE} 또는 {EMAIL}</p>
  <input name="price" placeholder="가격을 입력하세요"><textarea name="memo">{MEMO}</textarea>
  {EXTRA}
  <button type="button" data-testid="save-v2">저장하기</button>
  <button type="button" id="del" disabled>레슨 삭제</button>
  <span id="dup" class="dup">a</span><span class="dup">b</span>
  <button type="button" id="ghost" style="display:none">숨김</button>
</form></main></body></html>"""
SERVED = URL.split("#")[0]  # the request carries no fragment
NOW = datetime(2026, 12, 21, 17, 40, tzinfo=timezone.utc)


def test_sanitize_url_and_mask_text():
    assert (
        sanitize_url("https://u:p@seller.example.invalid:8443/a/b?x=1#f")
        == "https://seller.example.invalid:8443/a/b"
    )
    assert (
        mask_text(f"  문의   {PHONE} {EMAIL} {TITLE} ", [TITLE], None)
        == f"문의 {MASK} {MASK} {MASK}"
    )
    assert (
        mask_text("가격 30,000원", [], None) == "가격 30,000원"
    )  # short numbers are not personal data
    assert (
        mask_text("abcdefghij", [], 4) == "abcd"
        and mask_text("abcdefghij", [], None) == "abcdefghij"
    )


CHANNEL = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None


@pytest.fixture(scope="module")
def page():
    pytest.importorskip("playwright")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=CHANNEL, headless=True)
        except Exception:
            pytest.skip(f"browser not installed (channel={CHANNEL or 'chromium-headless-shell'})")
        page = browser.new_page()
        requests = []
        page.on("request", lambda r: requests.append((r.method, r.url)))
        page.route(
            "**/*",
            lambda route: (
                route.fulfill(status=200, content_type="text/html; charset=utf-8", body=PAGE)
                if route.request.url == SERVED
                else route.abort()
            ),
        )
        page.goto(URL)
        page.requests = requests
        yield page
        browser.close()


def _collect(page, locator="css=#save", action=ExecutorAction.CLICK, limits=FailureLimits()):
    return collect_failure(
        page,
        step_index=4,
        failed_locator=locator,
        action_type=action,
        anchor_locator="label=제목",
        observed_at=NOW,
        secret_values=[TITLE],
        limits=limits,
        evidence_refs=["EVD-1"],
    )


def test_failure_for_a_renamed_save_button(page):
    f = _collect(page)
    assert f.observed is StepMismatch.NOT_FOUND and f.match_count == 0
    assert f.page_url == "https://seller.example.invalid/lessons/42/edit"
    assert f.scope_locator == "css=#lesson-edit"  # the form of the previous step, not the nav
    assert len(f.elements) == 30 and f.elements_total > 30  # agreed N, cut reported
    labels = [e.label for e in f.elements]
    assert (
        "저장하기" in labels and "레슨 삭제" in labels
    )  # clickable kinds kept first under the cut
    assert all(not label.startswith("로그아웃") for label in labels if label)  # outside the scope
    assert [e.order for e in f.elements] == sorted(e.order for e in f.elements)
    save = next(e for e in f.elements if e.label == "저장하기")
    assert save.locator == 'css=[data-testid="save-v2"]' and save.visible and save.enabled
    assert next(e for e in f.elements if e.label == "레슨 삭제").enabled is False


def test_every_element_locator_points_at_exactly_that_element(page):
    for e in _collect(page, action=ExecutorAction.INPUT).elements:
        assert page.locator(e.locator).count() == 1, e.locator


def test_nothing_personal_or_secret_leaks(page):
    f = _collect(page, action=ExecutorAction.INPUT)
    dump = repr(f)
    for secret in (EMAIL, PHONE, TITLE, CSRF, MEMO, "abc123", "token="):
        assert secret not in dump
    title = next(e for e in f.elements if e.stable_attrs.get("name") == "title")
    assert title.filled is True and title.label == "제목"  # filled is reported, value is not
    contact = next(e for e in f.elements if e.stable_attrs.get("name") == "contact")
    assert contact.hint == f"문의 {MASK} 또는 {MASK}"
    assert all(e.stable_attrs.get("type") != "hidden" for e in f.elements)


PII_PAGE = f"""<!doctype html><html><body><main><form id="user-{PHONE}">
  <input id="mail-{EMAIL}" name="who"><input name="{TITLE}">
  <button type="button" id="ok-{PHONE}">저장</button></form></main><p id="outside">x</p></body></html>"""


def test_locators_scope_and_url_path_carry_no_personal_data(page):
    """R03 review 2026-12-22: ids, names and URL paths can hold personal data too."""
    blank = page.context.browser.new_page()
    where = f"https://seller.example.invalid/users/{EMAIL.replace('@', '%40')}/{PHONE}/lessons"
    blank.route(
        "**/*",
        lambda route: route.fulfill(
            status=200, content_type="text/html; charset=utf-8", body=PII_PAGE
        ),
    )
    blank.goto(where)
    f = collect_failure(
        blank,
        step_index=1,
        failed_locator=f"text={TITLE} 저장",
        action_type=ExecutorAction.CLICK,
        anchor_locator="css=[name=who]",
        observed_at=NOW,
        secret_values=[TITLE],
    )
    dump = repr(f)
    for secret in (EMAIL, EMAIL.replace("@", "%40"), PHONE, TITLE):
        assert secret not in dump
    assert f.page_url == f"https://seller.example.invalid/users/{MASK}/{MASK}/lessons"
    assert len(f.elements) == 3
    for e in f.elements:  # still usable: one element each
        assert blank.locator(e.locator).count() == 1, e.locator
    blank.close()


@pytest.mark.parametrize("anchor", [None, "css=#missing", "css=.dup", "css=nav a"])
def test_unknown_scope_collects_no_elements(page, anchor):
    """No previous step, not found, ambiguous, or outside any form: never fall back to the whole page."""
    f = collect_failure(
        page,
        step_index=0,
        failed_locator="css=#save",
        action_type=ExecutorAction.CLICK,
        anchor_locator=anchor,
        observed_at=NOW,
    )
    assert f.observed is StepMismatch.NOT_FOUND
    assert (f.scope_locator, f.elements, f.elements_total) == (None, (), 0)


@pytest.mark.parametrize(
    "bad",
    [
        dict(max_elements=0),
        dict(max_elements=-1),
        dict(max_elements=31),
        dict(max_elements=True),
        dict(max_elements=2.5),
        dict(max_text_length=0),
        dict(max_text_length=-5),
        dict(max_text_length=True),
    ],
)
def test_limits_are_validated(bad):
    with pytest.raises(ValueError):
        FailureLimits(**bad)


def test_text_cap_is_a_setting_and_off_by_default(page):
    assert any(e.label == "저장하기" for e in _collect(page).elements)
    capped = _collect(page, limits=FailureLimits(max_text_length=2))
    assert all(len(e.label) <= 2 for e in capped.elements if e.label)
    assert len(_collect(page, limits=FailureLimits(max_elements=5)).elements) == 5


@pytest.mark.parametrize(
    "locator, expected",
    [
        ("css=.dup", StepMismatch.NOT_UNIQUE),
        ("css=#ghost", StepMismatch.NOT_VISIBLE),
        ("css=#del", StepMismatch.NOT_ENABLED),
        ("text=저장되었습니다", StepMismatch.NOT_FOUND),
    ],
)
def test_mismatch_kinds(page, locator, expected):
    assert _collect(page, locator=locator).observed is expected


def test_matching_step_gives_no_failure(page):
    assert _collect(page, locator='css=[data-testid="save-v2"]') is None
    assert (
        _collect(page, locator="placeholder=가격을 입력하세요", action=ExecutorAction.INPUT) is None
    )


def test_builder_only_reads(page):
    before = page.evaluate("Array.from(document.querySelectorAll('input')).map(i => i.value)")
    for action in ExecutorAction:
        _collect(page, action=action)
    assert (
        page.evaluate("Array.from(document.querySelectorAll('input')).map(i => i.value)") == before
    )
    assert page.url == URL and page.requests == [("GET", SERVED)]

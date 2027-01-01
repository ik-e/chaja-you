"""Offline external deletion: exact linked ID plus authenticated owner inventory."""
from uuid import UUID

import pytest
from playwright.sync_api import sync_playwright

from app.adapters.browser.board import PLAYA, _bind
from app.adapters.browser.board_read import PLAYA_LIST
from app.adapters.browser.reader import PlaywrightReadAdapter
from app.adapters.browser.session import BrowserSettings
from app.ports.external import ObservationScope, ObservationStatus
from app.ports.types import LinkedDetail, ExternalDetail
from tests.r05.test_playa_owned_detail import PROFILE, REF
from tests.r05.test_board_normal_flow import offline_board_browser

URL = _bind(PLAYA.detail, "314")
OWN = "https://hiphopplaya.com/g2/bbs/new.php?mb_id=fixture&mode=latest_new"
LID = UUID("11111111-1111-4111-8111-111111111111")


@pytest.mark.parametrize("case,expected", [
    ("absent", ObservationStatus.NOT_FOUND),
    ("empty", ObservationStatus.NOT_FOUND),
    ("present", ObservationStatus.UNKNOWN),
    ("partial", ObservationStatus.UNKNOWN),
    ("login", ObservationStatus.AUTH_REQUIRED),
    ("blocked", ObservationStatus.UNKNOWN),
    ("external_unlinked", ObservationStatus.UNKNOWN),
    ("other_redirect", ObservationStatus.UNKNOWN),
])
def test_deleted_playa_detail_requires_complete_owner_inventory(case, expected):
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        ctx = browser.new_context(ignore_https_errors=True, service_workers="block")
        hits = []
        other = PLAYA_LIST.replace("advertise", "topicbox")

        def handle(route):
            url = route.request.url
            if route.request.method != "GET":
                route.abort()
                return
            if url == URL:
                route.fulfill(status=302, headers={"location": other if case == "other_redirect" else PLAYA_LIST})
                return
            if url == PLAYA_LIST:
                if case == "login":
                    body = '<div id="top_login"><i class="fa-power-off">Login</i></div>'
                else:
                    body = f'<button id="top_login"><i class="fa-user">Account</i></button><div id="outlogin_show"><a href="{OWN}">Own posts</a></div>'
            elif url == OWN:
                if case == "blocked":
                    route.fulfill(status=403, body="Forbidden")
                    return
                ids = [] if case == "empty" else ["999"]
                if case == "present":
                    ids.append("314")
                total = len(ids) + int(case == "partial")
                body = f'<div class="list_admin_button"><div class="float_right hidden">\ucd1d {total} \uac1c\uc758 \uae00</div></div>'
                for ident in ids:
                    href = _bind(PLAYA.detail, ident) + "&mode="
                    body += f'<div class="my_article_row"><div class="my_article_col1_row2"><a href="{href}">Owned post</a></div></div>'
            elif url == other:
                body = '<div id="top_login"><i class="fa-user">Account</i></div>'
            else:
                route.abort()
                return
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=body)

        bridge.responder = handle
        ctx.route("**/*", handle)
        try:
            page = ctx.new_page()
            page.on("request", lambda req: hits.append((req.method, req.url)))
            target = ExternalDetail(5, URL) if case == "external_unlinked" else LinkedDetail(5, LID, URL)
            reader = PlaywrightReadAdapter({5: PROFILE}, None, BrowserSettings(settle_timeout_ms=100))
            evidence = reader._observe_page(page, 7, target, ObservationScope.DETAIL, PROFILE, REF)
            assert evidence.status is expected
            if expected is ObservationStatus.NOT_FOUND:
                assert evidence.reason_code == "owner_inventory_exact_absence"
            assert not evidence.items and not evidence.fields
            assert all(method == "GET" and url in {URL, PLAYA_LIST, OWN, other} for method, url in hits)
            assert (("GET", OWN) in hits) == (case not in {"login", "external_unlinked", "other_redirect"})
        finally:
            ctx.close()

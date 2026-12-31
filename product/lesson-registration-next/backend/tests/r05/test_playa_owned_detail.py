"""HipHopPlaya detail ownership uses only reference-pinned native DOM (offline)."""
from contextlib import contextmanager
import json
from uuid import UUID

import pytest
from playwright.sync_api import sync_playwright

from app.adapters.browser.board import PLAYA, _bind
from app.adapters.browser.playa_detail import owned_playa_detail_reason
from app.adapters.browser.reader import PlaywrightReadAdapter
from app.adapters.browser.reference_profile import read_profile
from app.adapters.browser.session import BrowserSettings
from app.adapters.platform_seed import load_read_roles
from app.ports.external import ObservationScope, ObservationStatus
from app.ports.types import LinkedDetail
from app.services.external import verify_read
from app.services.lesson.playa_observation import BODY, CATEGORY, TITLE
from tests.r05.test_board_normal_flow import ROOT, offline_board_browser

PID = 5
LID = UUID("11111111-1111-4111-8111-111111111111")
URL = _bind(PLAYA.detail,"314")
EDIT = _bind(PLAYA.edit,"314")
REF = json.loads((ROOT/"hiphopplaya.json").read_text(encoding="utf8"))["reference"]
PROFILE = read_profile(PID, PLAYA.origin, REF, load_read_roles()[PLAYA.origin])

def owner_link(href=EDIT, css=""):
    return f'<a style="{css}" href="{href}">Edit</a>'


def actual_detail_html(links, *, body=None, category=None, title='Fixture title'):
    # Locators are copied from the existing V3 reference, not invented controls.
    body=body if body is not None else '<p>Freeform price 250,000 won; no structured pricing field.</p>'
    category=category if category is not None else '<a class="view_ca_link">홍보</a>'
    return f'''<!doctype html><div id="top_login"><i class="fa-user">Account</i></div>
        <div id="view_Contents"><h1 id="writeSubject">{title}</h1>
        {category}
        <div id="resContents">{body}</div>
        {links}</div>'''


@contextmanager
def fixture_page(links, **detail):
    """All DNS maps to loopback or fails; never forwards a platform request."""
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        ctx = browser.new_context(ignore_https_errors=True, service_workers="block")
        hits = []
        def handle(route):
            req = route.request
            hits.append((req.method, req.url))
            if req.method == "GET" and req.url == URL:
                route.fulfill(status=200, content_type="text/html; charset=utf-8", body=actual_detail_html(links,**detail))
            else:
                route.abort()
        ctx.route("**/*",handle)
        try:
            yield ctx.new_page(), hits
        finally:
            ctx.close()


@pytest.mark.parametrize("links,reason", [
    (owner_link(), None),
    ("", "ownership_unconfirmed"),
    (owner_link(EDIT.replace("314","315")), "ownership_unconfirmed"),
    (owner_link(EDIT.replace("advertise","hiphoptalk")), "ownership_unconfirmed"),
    (owner_link()+owner_link(), "ownership_unconfirmed"),
    (owner_link(css="display:none"), "ownership_unconfirmed"),
])
def test_native_owner_edit_control_is_exact_and_read_only(links,reason):
    with fixture_page(links) as (page,hits):
        page.goto(URL)
        assert owned_playa_detail_reason(page,REF,URL) == reason
        assert owned_playa_detail_reason(page,REF,URL.replace("314","315")) == "structure_changed"
        assert hits == [("GET",URL)]


@pytest.mark.parametrize("body,expected", [
    ("\n<!-- 내용 출력 -->\n <p>Lesson</p>\n<p>90 minutes<br>62,500 won</p>\n<p>Schedule<br>Four classes</p>\n", True),
    ("<p>Lesson</p><!-- arbitrary omitted comment -->", False),
    ("<!-- 내용 출력 --><p>Lesson<!-- 내용 출력 --></p>", False),
    ("<!-- 내용 출력 --><p style='color:red'>Lesson</p>", False),
])
def test_owned_native_output_boundary_comment_is_not_lesson_content(body,expected):
    # An observed owned public read has this output marker, text-only body,
    # and owner category button, independently shown in native detail.
    category = '<button class="button1 btn2" type="button" data-category="홍보" aria-pressed="true">홍보</button>'
    with fixture_page(owner_link(),body=body,category=category) as (page,hits):
        target=LinkedDetail(PID,LID,URL)
        reader=PlaywrightReadAdapter({PID:PROFILE},None,BrowserSettings(settle_timeout_ms=100))
        evidence=reader._observe_page(page,7,target,ObservationScope.DETAIL,PROFILE,REF)
        wire=verify_read(target,ObservationScope.DETAIL,evidence,{URL:str(LID)})
        assert wire.status is ObservationStatus.CONFIRMED
        values={row['field_id']:row['value'] for row in wire.items[0].get('platform_fields',[])}
        if expected:
            assert values=={TITLE:'Fixture title',CATEGORY:'홍보',BODY:'<p>Lesson</p>\n<p>90 minutes<br>62,500 won</p>\n<p>Schedule<br>Four classes</p>'}
        else:
            assert not values
        assert hits==[("GET",URL)]


@pytest.mark.parametrize('visible_label,pressed,expected', [
    ('카테고리 변경, 현재 홍보','홍보','홍보'),
    ('카테고리 변경, 현재 홍보','구인',None),
    ('카테고리 변경','홍보',None),
])
def test_closed_native_category_menu_requires_exact_consistent_visible_label(visible_label,pressed,expected):
    category=f'<button aria-label="{visible_label}">Current</button><div hidden><button class="button1 btn2" type="button" data-category="{pressed}" aria-pressed="true">{pressed}</button></div>'
    with fixture_page(owner_link(),category=category,body='<!-- 내용 출력 --><p>Lesson</p>',title='Fixture  title') as (page,hits):
        target=LinkedDetail(PID,LID,URL)
        reader=PlaywrightReadAdapter({PID:PROFILE},None,BrowserSettings(settle_timeout_ms=100))
        evidence=reader._observe_page(page,7,target,ObservationScope.DETAIL,PROFILE,REF)
        wire=verify_read(target,ObservationScope.DETAIL,evidence,{URL:str(LID)})
        values={row['field_id']:row['value'] for row in wire.items[0].get('platform_fields',[])}
        assert values.get(CATEGORY)==expected
        assert set(values)==({CATEGORY,TITLE,BODY} if expected else set())
        if expected: assert values[TITLE]=='Fixture  title'
        assert hits==[("GET",URL)]


@pytest.mark.parametrize("links,expected_status", [
    (owner_link(), ObservationStatus.CONFIRMED),
    ("", ObservationStatus.UNKNOWN),
    (owner_link(EDIT.replace("314","315")), ObservationStatus.UNKNOWN),
])
def test_reader_only_projects_owned_playa_detail(links,expected_status):
    with fixture_page(links) as (page,hits):
        target = LinkedDetail(PID,LID,URL)
        reader = PlaywrightReadAdapter({PID:PROFILE},None,BrowserSettings(settle_timeout_ms=100))
        evidence = reader._observe_page(page,7,target,ObservationScope.DETAIL,PROFILE,REF)
        assert evidence.status is expected_status
        if expected_status is ObservationStatus.UNKNOWN:
            assert evidence.reason_code == "ownership_unconfirmed"
            assert not evidence.fields and not evidence.items
        else:
            wire = verify_read(target,ObservationScope.DETAIL,evidence,{URL:str(LID)})
            assert wire.status is ObservationStatus.CONFIRMED
            assert {row["field_id"]:row["value"] for row in wire.items[0]["platform_fields"]} == {
                TITLE:"Fixture title",CATEGORY:"\ud64d\ubcf4",
                BODY:"<p>Freeform price 250,000 won; no structured pricing field.</p>"}
        assert hits == [("GET",URL)]

@pytest.mark.parametrize('status,redirect,login,expected,reason',[
    (404,False,False,ObservationStatus.NOT_FOUND,'exact_http_not_found'),
    (410,False,False,ObservationStatus.NOT_FOUND,'exact_http_not_found'),
    (404,False,True,ObservationStatus.AUTH_REQUIRED,None),
    (403,False,False,ObservationStatus.UNKNOWN,'http_403'),
    (429,False,False,ObservationStatus.UNKNOWN,'http_429'),
    (404,True,False,ObservationStatus.UNKNOWN,'detail_redirect_unconfirmed'),
])
def test_native_exact_absence_status_not_access_or_redirect(status,redirect,login,expected,reason):
    target=LinkedDetail(PID,LID,URL)
    other=PLAYA.origin+'/g2/bbs/board.php?bo_table=advertise'
    with sync_playwright() as pw, offline_board_browser(pw) as (browser,bridge):
        ctx=browser.new_context(ignore_https_errors=True,service_workers='block')
        hits=[]
        def handle(route):
            req=route.request
            if req.url==URL and redirect:
                route.fulfill(status=302,headers={'location':other});return
            if req.url not in (URL,other):route.abort();return
            marker='fa-power-off' if login else 'fa-user'
            route.fulfill(status=status,content_type='text/html; charset=utf-8',body=f'<div id="top_login"><i class="{marker}">Account</i></div>')
        ctx.route('**/*',handle)
        try:
            reader=PlaywrightReadAdapter({PID:PROFILE},None,BrowserSettings(settle_timeout_ms=100))
            page=ctx.new_page();page.on('request',lambda req:hits.append((req.method,req.url)))
            evidence=reader._observe_page(page,7,target,ObservationScope.DETAIL,PROFILE,REF)
            assert evidence.status is expected and evidence.reason_code==reason
            assert hits==([('GET',URL),('GET',other)] if redirect else [('GET',URL)])
        finally:ctx.close()
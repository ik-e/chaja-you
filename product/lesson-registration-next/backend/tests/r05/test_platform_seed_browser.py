"""The stored References drive the real read adapter. The pages here are small stand-ins that answer the way the six
sites answered R05 on 2026-12-22 (login redirects, status codes, element names); they do not prove the real sites."""

import json
import os
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import pytest

pytest.importorskip("playwright")
from playwright.sync_api import sync_playwright  # noqa: E402

from app.adapters.browser import BrowserSettings, PlaywrightReadAdapter, ephemeral_opener  # noqa: E402
from app.adapters.browser.reference_profile import ReferenceMismatch, read_profile, to_selector  # noqa: E402
from app.adapters.platform_seed import KEYS, load_read_roles, load_seeds  # noqa: E402
from app.ports.external import FieldState, ObservationScope, ObservationStatus, Tri  # noqa: E402
from app.ports.types import LinkedDetail, PlatformList, Purpose  # noqa: E402

CHANNEL = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
SEEDS, ROLES = {s.key: s for s in load_seeds()}, load_read_roles()
PID, GUEST, MEMBER = 1, 1, 2


def later(js):
    return f"<script>setTimeout(() => {{ {js} }}, 300)</script>"


SECTION = '<div data-testid="authenticate-section"></div>'
GUEST_PAGES = {
    "kmong": {
        "/my-gigs": (302, "/?open=login_modal&next_page=%2Fmy-gigs"),
        "/": (
            200,
            SECTION
            + later(
                "document.querySelector('[data-testid]').innerHTML = '<button>로그인</button>'"
            ),
        ),
    },
    "soomgo": {
        "/profile/services": (
            200,
            later("location.replace('/login?redirect=%2Fprofile%2Fservices')"),
        ),
        "/login": (
            200,
            later("document.body.innerHTML = '<input type=email><input type=password>'"),
        ),
    },
    "prompie": {
        "/partners/profile/me/lesson-price/": (
            302,
            "/accounts/login/?next=/partners/profile/me/lesson-price/",
        ),
        "/accounts/login/": (200, '<input id="id_login" name="login">'),
    },
    "mule": {"/bbs/info/lesson": (200, '<div class="profile-box l-login"></div><p>공개 목록</p>')},
    "hiphopplaya": {
        "/g2/bbs/board.php": (200, '<div id="top_login"><i class="fa fa-power-off"></i></div>')
    },
    "hiphople": {
        "/market/category/27718911": (
            200,
            '<a class="app-header__signup">가입</a><form class="app-login"></form>',
        )
    },
}


def kmong_row(number, title):
    return (
        '<div class="w-full"><div class="py-6"><span class="font-bold">승인 전</span><span>#%d</span>'
        '<nav aria-label="카테고리"></nav><h3>%s</h3><button>편집하기</button></div></div>'
        % (number, title)
    )


KMONG_FILTER = '<nav aria-label="내 서비스 상태별 필터"><a href="?statusType=ALL">전체<span>%d</span></a></nav>'
KMONG_LIST = (
    '<aside><a href="/@nick">내 프로필</a></aside><main>'
    + KMONG_FILTER % 2
    + kmong_row(101, "보컬 레슨")
    + kmong_row(102, "랩 레슨")
    + "</main>"
)
MEMBER_PAGES = {
    "kmong": {"/my-gigs": (200, later("document.body.innerHTML = " + json.dumps(KMONG_LIST)))},
    "soomgo": {
        "/profile/services": (
            200,
            later("document.body.innerHTML = '<button>서비스 추가</button>'"),
        )
    },
    "prompie": {"/partners/profile/me/lesson-price/": (200, '<a class="curriculum-add">+</a>')},
    "mule": {"/bbs/info/lesson": (200, "<p>공개 목록</p>")},
    "hiphopplaya": {
        "/g2/bbs/board.php": (200, '<div id="top_login"><i class="fa fa-user"></i></div>')
    },
    # the login form stays on the page after logging in, as on the real site
    "hiphople": {
        "/market/category/27718911": (
            200,
            '<a href="/index.php?mid=market&act=dispMemberLogout"></a><form class="app-login"></form>',
        )
    },
}
DETAIL = {
    "kmong": ("/gig/77", '<h1>보컬 레슨</h1><section data-testid="GigTextHTML">설명</section>'),
    "mule": (
        "/bbs/info/lesson?v=v&idx=77",
        '<div class="body-wrapper-board"><h2>보컬 레슨</h2><div id="bbsContent">설명</div></div>',
    ),
    "hiphopplaya": (
        "/g2/bbs/board.php?bo_table=advertise&wr_id=77",
        '<div id="view_Contents"><h1 id="writeSubject">보컬 레슨</h1><a class="view_ca_link">홍보</a><div id="resContents">설명</div></div>',
    ),
    "hiphople": (
        "/market/77",
        '<div class="article-header"><p class="ah-category">레슨</p><h1 class="ah-title">보컬 레슨</h1></div>'
        '<div class="article-extra-value"><table><tr><td>50,000원</td></tr></table></div>'
        '<article id="flagArticle"><div class="rhymix_content">설명</div></article>',
    ),
}
GONE = {
    "kmong": 404,
    "mule": 410,
    "hiphople": 404,
    "hiphopplaya": "<script>alert('글이 존재하지 않습니다.');</script>"
    "<script>location.replace('./board.php?bo_table=advertise');</script>",
}


class Stand:
    """One platform's stand-in; `state` changes what a listing address answers."""

    def __init__(self, key):
        self.key, self.state, stand = key, "there", self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                path, member = (
                    urlsplit(self.path).path,
                    "sid=member" in self.headers.get("Cookie", ""),
                )
                detail = DETAIL.get(key)
                if detail and self.path == detail[0]:
                    gone = GONE[key]
                    if stand.state == "gone":
                        return (
                            self.answer(gone, "없음")
                            if isinstance(gone, int)
                            else self.answer(200, gone)
                        )
                    return self.answer(
                        200, detail[1] if stand.state == "there" else "<div>새 화면</div>"
                    )
                pages = {**GUEST_PAGES[key], **(MEMBER_PAGES[key] if member else {})}
                self.answer(*pages.get(path, (200, "<p>목록</p>")))

            def answer(self, status, body):
                self.send_response(status)
                if status == 302:
                    self.send_header("Location", body)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(f"<!doctype html><html><body>{body}</body></html>".encode())

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.origin = f"http://127.0.0.1:{self.server.server_address[1]}"

    def adapter(self):
        """The shipped Reference and roles, unchanged except for the host."""
        seed = SEEDS[self.key]

        def here(value):
            return json.loads(
                json.dumps(value, ensure_ascii=False).replace(seed.homepage_url, self.origin)
            )

        profile = read_profile(
            PID, self.origin, here(seed.reference), here(ROLES[seed.homepage_url])
        )
        settings = BrowserSettings(channel=CHANNEL, settle_timeout_ms=3_000)

        def cookies(context, account_id, platform_id):
            if account_id == MEMBER:
                context.add_cookies([{"name": "sid", "value": "member", "url": self.origin}])

        return PlaywrightReadAdapter({PID: profile}, ephemeral_opener(settings, cookies), settings)

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture(scope="module")
def browser():
    try:
        with sync_playwright() as pw:
            pw.chromium.launch(channel=CHANNEL, headless=True).close()
    except Exception:
        pytest.skip(f"browser not installed (channel={CHANNEL or 'chromium-headless-shell'})")


@pytest.mark.parametrize("key", KEYS)
def test_login_state_is_recognised_on_every_platform(browser, key):
    with Stand(key) as stand:
        adapter = stand.adapter()
        guest = adapter.observe_access(GUEST, PlatformList(PID), Purpose.READ)
        member = adapter.observe_access(MEMBER, PlatformList(PID), Purpose.READ)
    assert (guest.login_required, guest.login_reachable, guest.reason_code) == (
        Tri.YES,
        Tri.YES,
        "login_required",
    )
    if key == "mule":  # how a logged-in Mule page looks is not recorded yet
        assert member.login_required is Tri.UNKNOWN and member.reason_code == "login_state_unclear"
        return
    assert member.login_required is Tri.NO
    assert member.account_matches is Tri.UNKNOWN  # no recorded mark says whose account it is


@pytest.mark.parametrize("key", sorted(DETAIL))
def test_listing_is_read_gone_or_unclear(browser, key):
    with Stand(key) as stand:
        adapter = stand.adapter()
        target = LinkedDetail(PID, uuid.uuid4(), stand.origin + DETAIL[key][0])

        def read():
            return adapter.observe(MEMBER, target, ObservationScope.DETAIL, {})

        there = read()
        assert there.status is ObservationStatus.CONFIRMED and there.items == [
            {"url": target.url, "title": "보컬 레슨"}
        ]
        values = {f.field_id: f.value for f in there.fields if f.state is FieldState.PRESENT}
        assert values["description"] == "설명" and values.get("price", "50,000원") == "50,000원"
        stand.state = "gone"
        assert read().status is ObservationStatus.NOT_FOUND
        stand.state = "changed"  # a redesigned page is not a removed listing
        changed = read()
        assert (
            changed.status is ObservationStatus.UNKNOWN
            and changed.reason_code == "structure_changed"
        )


def test_own_listings_are_not_guessed_from_a_public_board(browser):
    with Stand("mule") as stand:
        seen = stand.adapter().observe(MEMBER, PlatformList(PID), ObservationScope.LIST, {})
    assert (
        seen.status is ObservationStatus.UNKNOWN
        and seen.reason_code == "unsupported_target"
        and not seen.items
    )


def test_kmong_own_list_is_complete_or_says_so(browser):
    with Stand("kmong") as stand:
        adapter, pages = stand.adapter(), MEMBER_PAGES["kmong"]
        real = pages["/my-gigs"]

        def read(body=None):
            pages["/my-gigs"] = real if body is None else (200, body)
            try:
                return adapter.observe(MEMBER, PlatformList(PID), ObservationScope.LIST, {})
            finally:
                pages["/my-gigs"] = real

        seen = read()
        assert seen.status is ObservationStatus.CONFIRMED
        assert [(i["url"], i["title"]) for i in seen.items] == [
            (f"{stand.origin}/gig/101", "보컬 레슨"),
            (f"{stand.origin}/gig/102", "랩 레슨"),
        ]
        assert seen.items[0]["observation"]["registration_status"]["value"] == "승인 전"
        more = read("<main>" + KMONG_FILTER % 5 + kmong_row(101, "보컬 레슨") + "</main>")
        assert more.status is ObservationStatus.PARTIAL and len(more.items) == 1
        assert read("<main>" + KMONG_FILTER % 0 + "</main>").status is ObservationStatus.CONFIRMED
        changed = read("<main>새 화면</main>")  # never "the user has no listings"
        assert (
            changed.status is ObservationStatus.UNKNOWN
            and changed.reason_code == "structure_changed"
        )
        assert (
            adapter.observe(GUEST, PlatformList(PID), ObservationScope.LIST, {}).status
            is ObservationStatus.AUTH_REQUIRED
        )


def test_a_list_field_outside_the_row_is_refused():
    """A title found elsewhere on the page would be given to every listing."""
    seed = SEEDS["kmong"]
    roles = json.loads(json.dumps(ROLES[seed.homepage_url]))
    roles["list"]["title"] = roles["list"]["total"]
    with pytest.raises(ReferenceMismatch):
        read_profile(PID, seed.homepage_url, seed.reference, roles)


def test_login_is_never_checked_on_the_address_mule_treats_as_an_attack():
    """Opening the write page without a login shows "불법적인 접근(해킹시도) 발견" (seen 2026-12-22)."""
    seed = SEEDS["mule"]
    profile = read_profile(PID, seed.homepage_url, seed.reference, ROLES[seed.homepage_url])
    assert "v=w" not in profile.url(profile.account_path) and "v=w" not in profile.login_start
    write = [
        a
        for p in seed.reference["pages"]
        for i in p["items"]
        for a in i.get("actions") or []
        if a.get("to", "").endswith("v=w")
    ]
    assert write and all(a.get("requires") for a in write)


# ---------------------------------------------------------------- Reference -> profile
@pytest.mark.parametrize("key", KEYS)
def test_a_changed_reference_is_refused_instead_of_read_with_old_locations(key):
    seed = SEEDS[key]
    roles = ROLES[seed.homepage_url]
    assert read_profile(PID, seed.homepage_url, seed.reference, roles).allowed_hosts >= {
        urlsplit(seed.homepage_url).hostname
    }
    listing = roles.get("list", {})
    used = [
        w
        for w in (
            roles["login_form"],
            roles.get("logged_in"),
            *roles["detail"].values(),
            *(listing.get(k) for k in ("item", "title", "number", "total", "registration_status")),
        )
        if w
    ]
    for page_url, locator in used:
        changed = json.loads(json.dumps(seed.reference))
        page = next(p for p in changed["pages"] if p["page_url"] == page_url)
        page["items"] = [i for i in page["items"] if i["locator"].get("fixed") != locator]
        with pytest.raises(ReferenceMismatch):
            read_profile(PID, seed.homepage_url, changed, roles)


def test_locators_the_browser_can_query():
    assert (
        to_selector("css=#a") == "css=#a"
        and to_selector('role=button[name="네"]') == 'role=button[name="네"]'
    )
    assert to_selector('placeholder=예) "1"') == 'css=[placeholder="예) \\"1\\""]'
    for bad in ("dialog=confirm", "label=이름", "css=", "goto=x"):
        with pytest.raises(ReferenceMismatch):
            to_selector(bad)

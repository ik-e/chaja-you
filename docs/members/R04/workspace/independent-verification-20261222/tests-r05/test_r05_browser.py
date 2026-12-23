"""로컬 시험 페이지만 여는 읽기 어댑터·원격 뷰어 시험. IV_CHROME: 이미 설치된 브라우저 실행 파일."""
import http.server, json, os, threading, time, uuid
from datetime import UTC, datetime, timedelta
import pytest
from common import *
from app.adapters.browser.profile import ReadProfile
from app.adapters.browser.reader import PlaywrightReadAdapter
from app.adapters.browser.session import BrowserSettings, browser_context, ephemeral_opener, profile_opener
from app.adapters.browser.viewer import InvalidInput, PlaywrightRemoteViewer, ViewerSettings, ViewerUnavailable, parse_input
from app.adapters.browser.viewer_http import PROTOCOL, viewer_routes
from app.adapters.profile_store import FileSystemProfileStore
from app.ports.external import ObservationScope as S, ObservationStatus as O, Tri
from app.ports.types import ExternalDetail, PlatformList, Purpose

BS = BrowserSettings(executable_path=os.environ["IV_CHROME"], navigation_timeout_ms=5000, settle_timeout_ms=1200)


class Site(http.server.BaseHTTPRequestHandler):
    hits, flags = [], {}
    def log_message(self, *a): pass
    def page(self, body, st=200, hdr=()):
        b = ("<!doctype html><meta charset=utf-8>" + body).encode(); self.send_response(st); self.send_header("Content-Type", "text/html")
        for k, v in hdr: self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)
    def handle_any(self):
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n).decode() if n else ""
        Site.hits.append((self.command, self.path, self.headers.get("Host"), body)); lo = f"http://localhost:{self.server.server_address[1]}"
        ok = "sid=1" in (self.headers.get("Cookie") or "")
        if self.path == "/me": return self.page("<div id=me data-h=kim>me</div>" if ok else "<form id=login method=post action=/login style='position:absolute;left:0;top:0'><input name=pw style='position:absolute;left:0;top:0;width:300px;height:100px'><button style='position:absolute;left:0;top:200px;width:300px;height:100px'>go</button></form>")
        if self.path == "/login": return self.page("ok", 303, [("Location", "/me"), ("Set-Cookie", "sid=1; Max-Age=9999; Path=/")])
        if self.path == "/list": return self.page("<b id=total>전체 2</b>" + "".join(f"<li><a href=/item/{i}>t</a><i class=title>제목{i}</i><u class=req>3</u></li>" for i in range(Site.flags.get("n", 2))))
        if self.path == "/item/1": return self.page(f"<h1>제목1</h1><u class=req>3</u><script>fetch('/write',{{method:'POST',body:'x'}});fetch('{lo}/leak');navigator.sendBeacon('/beacon','x')</script><img src='{lo}/img'>")
        if self.path == "/item/500": return self.page("err", 500)
        if self.path == "/item/changed": return self.page("<p>다른 구조</p>")
        return self.page("none", 404)
    do_GET = do_POST = do_PUT = handle_any


@pytest.fixture(scope="module")
def site():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site); threading.Thread(target=s.serve_forever, daemon=True).start(); yield s.server_address[1]; s.shutdown()


@pytest.fixture(autouse=True)
def clean(): Site.hits.clear(); Site.flags.clear()


def prof(port): return ReadProfile(1, f"http://127.0.0.1:{port}", "/me", "#me", "#login", list_path="/list", list_item_selector="li", item_link_selector="a", item_title_selector=".title",
                                   list_total_selector="#total", detail_fields={"title": "h1"}, status_selectors={"student_requests": ".req"}, account_handle_attr="data-h")


def reader(port, cookie=True, **k):
    def prep(ctx, a, p):
        if cookie: ctx.add_cookies([{"name": "sid", "value": "1", "url": f"http://127.0.0.1:{port}"}])
    return PlaywrightReadAdapter({1: prof(port)}, ephemeral_opener(BS, prep), BS, **k)


def test_read_only_and_host_lock(site):
    r = reader(site); e = r.observe(1, ExternalDetail(1, f"http://127.0.0.1:{site}/item/1"), S.DETAIL, {}); time.sleep(.5)
    print(e.status, [(f.field_id, f.state.value, f.value) for f in e.fields], r.last_guard, [h[:3] for h in Site.hits])
    assert e.status is O.CONFIRMED and all(h[0] == "GET" for h in Site.hits) and not any("localhost" in h[2] for h in Site.hits) and r.last_guard.blocked_methods


def test_uncertain_reads(site):
    r = reader(site); d = lambda p: r.observe(1, ExternalDetail(1, f"http://127.0.0.1:{site}{p}"), S.DETAIL, {})
    assert d("/item/500").status is O.UNKNOWN and d("/item/changed").status is O.UNKNOWN and d("/gone").status is O.NOT_FOUND
    assert r.observe(1, ExternalDetail(1, "http://localhost:%d/item/1" % site), S.DETAIL, {}).reason_code == "url_outside_platform"
    Site.flags["n"] = 1; assert r.observe(1, PlatformList(1), S.LIST, {}).status is O.PARTIAL
    a = reader(site, cookie=False).observe_access(1, PlatformList(1), Purpose.READ); assert a.login_required is Tri.YES
    b = r.observe_access(1, PlatformList(1), Purpose.READ); assert b.login_required is Tri.NO and b.account_matches is Tri.UNKNOWN
    assert reader(site, expected_handle=lambda a, p: "lee").observe_access(1, PlatformList(1), Purpose.READ).account_matches is Tri.NO


def test_student_request_type_reaches_wire(site):
    from app.services.external import verify_read
    e = reader(site).observe(1, PlatformList(1), S.LIST, {}); w = verify_read(PlatformList(1), S.LIST, e, {})
    print("어댑터 값:", e.items[0]["observation"]["student_requests"], "→ 공개 결과:", w.status, w.items[0]["observation"]["student_requests"])
    assert w.items[0]["observation"]["student_requests"].get("value") == 3


def test_profile_plain_cookie_on_disk(site, tmp_path):
    s = FileSystemProfileStore(tmp_path / "r")
    with browser_context(profile_opener(s, BS), 1, 1, 5, BS, frozenset({"127.0.0.1"})) as c:
        p = c.new_page(); p.goto(f"http://127.0.0.1:{site}/me"); p.fill("input", "x"); p.click("button"); p.wait_for_selector("#me"); time.sleep(1)
    names = [f for f in (tmp_path / "r").rglob("*") if f.is_file() and b"sid" in f.read_bytes()]
    print("쿠키 이름이 그대로 보이는 파일:", [str(f.relative_to(tmp_path)) for f in names])
    import sqlite3
    db = next(f for f in (tmp_path / "r").rglob("Cookies")); row = sqlite3.connect(f"file:{db}?mode=ro", uri=True).execute("SELECT name,length(value),substr(hex(encrypted_value),1,6) FROM cookies").fetchall(); print("쿠키 저장 형태(이름, 평문 길이, 암호문 앞 3바이트):", row)
    with s.using(1, 1): pass


def test_opener_failure_releases_lock(tmp_path):
    s = FileSystemProfileStore(tmp_path / "r", lock_wait_s=.3)
    with pytest.raises(Exception):
        with browser_context(profile_opener(s, BrowserSettings(executable_path="/nonexistent")), 1, 1, 5, BS, frozenset()): pass
    with s.using(1, 1): pass


def test_context_setup_failure_closes_session():
    """브라우저를 연 직후의 설정 호출이 실패해도 세션(과 프로필 잠금)이 닫히는지. 대역으로 오류를 주입한다."""
    closed = []
    class Ctx:
        def __getattr__(self, n):
            def f(*a, **k): raise RuntimeError("target closed")
            return f
    class Sess:
        context = Ctx()
        def close(self): closed.append(1)
    with pytest.raises(Exception):
        with browser_context(lambda *a: Sess(), 1, 1, 5, BS, frozenset()): pass
    print("세션 닫힘:", bool(closed)); assert closed


def test_parse_input_closed():
    for ev in ({"t": "goto", "u": "x"}, {"t": "key", "k": "Control+V"}, {"t": "text", "v": "a\n"}, {"t": "text", "v": "a" * 201}, {"t": "mouse", "a": "down", "x": -1, "y": 0}, {"t": "mouse", "a": "down", "x": float("nan"), "y": 0}, {"t": "key", "k": ["a"]}, [], None, {"t": "mouse", "a": "down", "x": 1, "y": 1, "z": 1}):
        with pytest.raises(InvalidInput): parse_input(ev, 100, 100)


@pytest.fixture
def web(site, tmp_path):
    import uvicorn, socket
    from starlette.applications import Starlette
    store = FileSystemProfileStore(tmp_path / "p", lock_wait_s=2); v = PlaywrightRemoteViewer({1: prof(site)}, profile_opener(store, BS), ViewerSettings("https://app.example", recheck_s=.5, min_recheck_s=.2), BS)
    who = {"a": 1, "b": 2}; app = Starlette(routes=viewer_routes(v, lambda c: who.get(c), (ORIGIN,)))
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close(); srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")); t = threading.Thread(target=srv.run, daemon=True); t.start()
    while not srv.started: time.sleep(.02)
    yield v, port, store, who
    for a in (1, 2): v.revoke(a)
    srv.should_exit = True; t.join(5)


def ws(port, path, permit, origin=ORIGIN, cookie="a"):
    from websockets.sync.client import connect
    return connect(f"ws://127.0.0.1:{port}{path}/stream", origin=origin, subprotocols=[PROTOCOL, permit], additional_headers={"Cookie": f"session={cookie}"}, max_size=None, open_timeout=5)


def permit(port, path, cookie="a"):
    import httpx, re
    r = httpx.get(f"http://127.0.0.1:{port}{path}", cookies={"session": cookie}); return r, (re.search(r'PERMIT = "([^"]+)"', r.text) or [None, None])[1]


def test_viewer_transport_and_login(web, site):
    v, port, store, who = web; g = v.open(1, 9, 1, f"http://127.0.0.1:{site}/me", datetime.now(UTC) + timedelta(seconds=40)); path = g.viewer_url.removeprefix("https://app.example")
    r, p = permit(port, path); assert r.status_code == 200 and r.headers["cache-control"] == "no-store" and p not in g.viewer_url
    r2, _ = permit(port, path, "b"); r3, _ = permit(port, "/viewer/none"); assert r2.status_code == r3.status_code == 404 and r2.text == r3.text
    for kw in (dict(origin="https://evil.example"), dict(origin=None), dict(cookie="b"), dict(cookie="zz")):
        with pytest.raises(Exception): ws(port, path, p, **kw)
    with pytest.raises(Exception): ws(port, path, "wrong")
    c = ws(port, path, p); assert isinstance(c.recv(timeout=5), bytes)
    with pytest.raises(Exception): ws(port, path, p)                                     # 재사용
    r, p2 = permit(port, path); c2 = ws(port, path, p2); assert isinstance(c2.recv(timeout=5), bytes)     # 재접속은 새 허가, 이전 연결은 끊김
    with pytest.raises(Exception):
        for _ in range(200): c.recv(timeout=2)
    ad = PlaywrightReadAdapter({1: prof(site)}, None, BS, live=v)
    assert ad.observe_access(1, PlatformList(1), Purpose.READ, 9).login_required is Tri.YES
    send = lambda **k: c2.send(json.dumps(k))
    def click(x, y): send(t="mouse", a="down", x=x, y=y); send(t="mouse", a="up", x=x, y=y)
    click(50, 50); send(t="text", v="pw1"); time.sleep(.5); click(50, 250); t0 = time.time()
    while (o := ad.observe_access(1, PlatformList(1), Purpose.READ, 9)).login_required is not Tri.NO and time.time() - t0 < 10: time.sleep(.1)
    assert o.login_required is Tri.NO and any(h[0] == "POST" and "pw1" in h[3] for h in Site.hits); n = len(Site.hits)
    click(50, 250); send(t="text", v="late"); time.sleep(.5); assert len(Site.hits) == n                    # 로그인 확인 뒤 입력 차단
    v.revoke(1, 9); assert permit(port, path)[0].status_code == 404
    with store.using(1, 1): pass


def test_viewer_expiry_capacity_and_foreign_revoke(web, site):
    v, port, store, who = web; u = f"http://127.0.0.1:{site}/me"
    g = v.open(1, 1, 1, u, datetime.now(UTC) + timedelta(seconds=4)); path = g.viewer_url.removeprefix("https://app.example"); _, p = permit(port, path); c = ws(port, path, p)
    v.revoke(2); assert permit(port, path)[0].status_code == 200
    r, p = permit(port, path); time.sleep(4.5); assert permit(port, path)[0].status_code == 404
    with pytest.raises(Exception): ws(port, path, p)
    with store.using(1, 1): pass
    with pytest.raises(ViewerUnavailable): v.open(1, 2, 1, "https://evil.example/", datetime.now(UTC) + timedelta(seconds=9))
    with pytest.raises(ViewerUnavailable): v.open(1, 2, 1, u, datetime.now(UTC) - timedelta(seconds=9))


def test_viewer_socket_after_account_loses_access(web, site):
    """열린 연결은 세션을 다시 확인하지 않는다. 로그아웃·탈퇴는 revoke로만 끊긴다."""
    v, port, store, who = web; g = v.open(1, 1, 1, f"http://127.0.0.1:{site}/me", datetime.now(UTC) + timedelta(seconds=20)); path = g.viewer_url.removeprefix("https://app.example"); _, p = permit(port, path); c = ws(port, path, p); c.recv(timeout=5)
    who.pop("a"); assert permit(port, path)[0].status_code == 404
    c.send(json.dumps({"t": "mouse", "a": "move", "x": 1, "y": 1})); time.sleep(.3); print("세션 무효 뒤 연결 상태:", c.state.name)
    v.revoke(1)
    with pytest.raises(Exception):
        for _ in range(200): c.recv(timeout=2)


def test_context_setup_failure_profile_lock_real_browser(tmp_path):
    """실제 브라우저를 연 뒤 설정 단계가 실패하면 프로필 잠금이 남는지."""
    class Broken:
        @property
        def navigation_timeout_ms(self): raise RuntimeError("setup")
    s = FileSystemProfileStore(tmp_path / "r", lock_wait_s=1)
    with pytest.raises(RuntimeError):
        with browser_context(profile_opener(s, BS), 1, 1, 5, Broken(), frozenset({"127.0.0.1"})): pass
    from app.adapters.profile_store import ProfileBusy
    try:
        with s.using(1, 1): leaked = False
    except ProfileBusy: leaked = True
    print("잠금 누수:", leaked); assert not leaked

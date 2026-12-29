"""Local reproduction: what the unmodified reader and R03 verification return when a value does not exist.

    python read_contract_absence.py <baseline backend dir> <output.json>      (local pages only, no real site)
"""

import json
import sys
import threading
from dataclasses import replace
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, sys.argv[1])
from app.adapters.browser.profile import ReadProfile  # noqa: E402
from app.adapters.browser.reader import PlaywrightReadAdapter  # noqa: E402
from app.adapters.browser.reference_profile import read_profile, read_profiles  # noqa: E402
from app.adapters.browser.session import BrowserSettings, ephemeral_opener  # noqa: E402
from app.adapters.platform_seed import load_read_roles, load_seeds  # noqa: E402
from app.ports.external import ObservationScope  # noqa: E402
from app.ports.types import ExternalDetail, PlatformList, PlatformRow  # noqa: E402
from app.services.external import verify_read  # noqa: E402

HEAD = '<h1 class="t">보컬 레슨</h1><p class="d">본문</p>'
ROW = '<li><a href="/market/{0}">레슨 {0}</a></li>'
PAGES = {
    "/priced": HEAD + '<table class="p"><td>50,000</td></table>',
    "/no_price": HEAD,
    "/empty_price": HEAD + '<table class="p"><td></td></table>',
    "/price_moved": HEAD + '<div class="new-price">50,000</div>',
    "/public_with_signup": HEAD + '<a class="signup" style="display:none">회원가입</a>',
    "/mine": "<ul>" + ROW.format(1) + ROW.format(2) + '</ul><a href="?page=2">2</a>',
    "/confirm": """<button onclick="document.querySelector('#result').textContent =
        confirm('삭제할까요?') ? 'accepted' : 'dismissed'">삭제</button><p id="result">none</p>""",
    "/mine_changed": "<p>새 화면</p>",
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGES.get(self.path)
        self.send_response(404 if body is None else 200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write((body or "").encode())

    def log_message(self, *_):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = f"http://127.0.0.1:{server.server_port}"
base = ReadProfile(
    platform_id=1, origin=origin, account_path="/", logged_in_selector=None, login_form_selector="css=a.signup",
    detail_fields={"title": "css=h1.t", "description": "css=p.d", "price": "css=table.p td"},
)
mine = replace(base, list_path="/mine", list_item_selector="css=li", item_link_selector="css=a",
               item_title_selector="css=a")
settings = BrowserSettings(settle_timeout_ms=1000)
out = {"detail": {}, "list_without_total_number_status": {}, "roles": {}}


def observe(profile, target, scope):
    adapter = PlaywrightReadAdapter({1: profile}, ephemeral_opener(settings), settings)
    e = adapter.observe(1, target, scope, {})
    # The R03 contract only accepts public https addresses, so the local origin is renamed before verification.
    public = json.loads(json.dumps(list(e.items)).replace(origin, "https://hiphople.com"))
    t = target if isinstance(target, PlatformList) else ExternalDetail(1, target.url.replace(origin, "https://hiphople.com"))
    v = verify_read(t, scope, replace(e, target=t, items=public), {})
    return {
        "reader": e.status.name, "reason": e.reason_code,
        "reader_fields": {f.field_id: [f.state.name, f.value] for f in e.fields}, "reader_items": len(e.items),
        "r03": v.status.name, "r03_items": [i["observation"] for i in v.items],
    }


for path in ("/priced", "/no_price", "/empty_price", "/price_moved", "/public_with_signup"):
    out["detail"][path] = observe(base, ExternalDetail(1, origin + path), ObservationScope.DETAIL)
for path in ("/mine", "/mine_changed"):
    out["list_without_total_number_status"][path] = observe(
        replace(mine, list_path=path), PlatformList(1), ObservationScope.LIST)

NOW = datetime.now(UTC)
seeds, roles = {s.key: s for s in load_seeds()}, load_read_roles()
kmong = seeds["kmong"]


def attempt(call):
    try:
        r = call()
        return f"ok ({len(r)} profiles)" if isinstance(r, dict) else "ok"
    except Exception as exc:
        return f"{type(exc).__name__}: {exc}"


rows = [PlatformRow(**{"id": i, "homepage_url": s.homepage_url, "name": s.name, "reference": s.reference,
                       "is_supported": False,
                       "version": 1, "created_at": NOW, "updated_at": NOW}) for i, s in enumerate(seeds.values(), 1)]
out["roles"]["unchanged, all platforms"] = attempt(lambda: read_profiles(rows, roles))
for name in ("number", "total", "registration_status"):
    for how in ("missing", "null"):
        changed = json.loads(json.dumps(roles))
        listing = changed[kmong.homepage_url]["list"]
        if how == "missing":
            del listing[name]
        else:
            listing[name] = None
        out["roles"][f"kmong list.{name} {how}"] = {
            "read_profile": attempt(lambda: read_profile(1, kmong.homepage_url, kmong.reference, changed[kmong.homepage_url])),
            "read_profiles, all platforms": attempt(lambda: read_profiles(rows, changed)),
        }
# A browser confirm() while nobody listens for it, as in the current adapters: which answer does the page get?
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.goto(origin + "/confirm")
    page.click("button")
    out["browser_confirm_without_listener"] = page.inner_text("#result")
    browser.close()
server.shutdown()
text = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
Path(sys.argv[2]).write_text(text, encoding="utf-8")
print(text)

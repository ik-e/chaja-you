"""Read-only adapter runs with a session the user opened by hand.

    python authenticated_read.py <baseline backend dir> <output.json> [--dry]

A Chrome window opens; the user logs in there. This script never fills in or reads the login form. The session cookies
stay in this process's memory and are handed to fresh contexts of the unmodified PlaywrightReadAdapter, whose GET/HEAD
guard stays on. The output has no cookies, account names, post ids, titles or text. --dry: no login, one public page.
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import Error, sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("backend")
ap.add_argument("output")
ap.add_argument("--dry", action="store_true")
ap.add_argument("--wait", type=int, default=1500)
args = ap.parse_args()
sys.path.insert(0, args.backend)

from app.adapters.browser.reader import PlaywrightReadAdapter  # noqa: E402
from app.adapters.browser.reference_profile import read_profile  # noqa: E402
from app.adapters.browser.session import BrowserSettings, ephemeral_opener  # noqa: E402
from app.adapters.platform_seed import load_read_roles, load_seeds  # noqa: E402
from app.ports.external import ObservationScope  # noqa: E402
from app.ports.types import ExternalDetail, Purpose  # noqa: E402
from app.services.external import access_decision, verify_read  # noqa: E402

SITES = {
    "hiphople": {
        "public": "https://hiphople.com/market/33861886",
        "mine": "https://hiphople.com/index.php?mid=main&act=dispMemberOwnDocument",
        "links": ".my_cnts ol.bd_lst > li a.hx",
        "id": r"(?:/market/|mid=market.*document_srl=)(\d+)",
        "url": "https://hiphople.com/market/{}",
    },
    "hiphopplaya": {
        "public": "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id=177221",
        "mine": None,  # the address holds the member id; taken from the menu link
        "links": '.my_article_row a[href*="wr_id="]',
        "id": r"bo_table=advertise.*wr_id=(\d+)",
        "url": "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={}",
    },
}
SEEDS, ROLES = {s.key: s for s in load_seeds()}, load_read_roles()
PROFILES = {k: read_profile(1, SEEDS[k].homepage_url, SEEDS[k].reference, ROLES[SEEDS[k].homepage_url]) for k in SITES}
CHROME = {"channel": "chrome"}


def say(text):
    print(text, flush=True)


def user_login():
    """Wait for the logged-in mark of each site, then find one own post per site. Returns (cookies, own urls, seen)."""
    cookies, own, seen = [], {}, set()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False, **CHROME)
        context = browser.new_context(locale="ko-KR", no_viewport=True)
        for key in SITES:
            context.new_page().goto(PROFILES[key].login_start, wait_until="domcontentloaded")
        say("WINDOW_OPEN")
        end = time.monotonic() + args.wait
        while time.monotonic() < end and len(seen) < len(SITES):
            try:
                if not context.pages:
                    break
                for page in context.pages:
                    for key in SITES:
                        if key not in seen and PROFILES[key].owns_url(page.url):
                            if page.query_selector(PROFILES[key].logged_in_selector):
                                seen.add(key)
                                say(f"LOGGED_IN {key}")
                cookies = context.cookies()
                context.pages[0].wait_for_timeout(1500)
            except Error:  # a page is being replaced or closed
                time.sleep(1)
        for key in sorted(seen):
            site = SITES[key]
            try:
                page = context.new_page()
                mine = site["mine"]
                if mine is None:
                    page.goto(PROFILES[key].url(PROFILES[key].account_path), wait_until="domcontentloaded")
                    link = page.query_selector('a[href*="mode=latest_new"]')
                    mine = urljoin(page.url, link.get_attribute("href")) if link else page.url
                page.goto(mine, wait_until="domcontentloaded")
                page.wait_for_timeout(1500)
                for link in page.query_selector_all(site["links"]):
                    found = re.search(site["id"], urljoin(page.url, link.get_attribute("href") or ""))
                    if found:
                        own[key] = site["url"].format(found.group(1))
                        break
            except Error as exc:
                say(f"OWN_POST_FAILED {key} {type(exc).__name__}")
            say(f"OWN_POST {key} {'found' if key in own else 'none'}")
        try:
            cookies = context.cookies()
            browser.close()
        except Error:
            pass
    return cookies, own, seen


def run(key, sample, url, headless, cookies):
    profile, documents, probe = PROFILES[key], [], {}

    class Probe(PlaywrightReadAdapter):
        def _needs_login(self, page, p):
            probe.update(
                login_form=len(page.query_selector_all(p.login_form_selector)),
                logged_in=len(page.query_selector_all(p.logged_in_selector)),
            )
            return super()._needs_login(page, p)

    def prepare(context, *_):
        if cookies:
            context.add_cookies(cookies)
        context.on("response", lambda r: documents.append(r.status)
                   if r.request.is_navigation_request() and r.frame.parent_frame is None else None)

    settings = BrowserSettings(headless=headless, **CHROME)
    adapter = Probe({1: profile}, ephemeral_opener(settings, prepare), settings)
    row = {"platform": key, "sample": sample, "headless": headless}
    target = ExternalDetail(1, url)
    try:
        if sample == "access":
            a = adapter.observe_access(1, target, Purpose.READ)
            row |= {"login_required": a.login_required.name, "account_matches": a.account_matches.name,
                    "permission": a.permission.name, "reason": a.reason_code, "r03_decision": access_decision(a).name}
        else:
            e = adapter.observe(1, target, ObservationScope.DETAIL, SEEDS[key].reference)
            row |= {"reader": e.status.name, "reason": e.reason_code,
                    "fields": {f.field_id: f.state.name for f in e.fields},
                    "r03": verify_read(target, ObservationScope.DETAIL, e, {}).status.name}
    except Exception as exc:
        row["error"] = type(exc).__name__
    return row | {"documents": documents, "at_login_check": probe}


if args.dry:
    cookies, own, seen = [], {}, set()
    plan = [("hiphople", "public", SITES["hiphople"]["public"], False)]
else:
    cookies, own, seen = user_login()
    plan = []
    for headless in (False, True):  # headless last: a site may end a session whose browser changes
        for key in SITES:
            if key in seen:
                plan.append((key, "access", SITES[key]["public"], headless))
                plan.append((key, "public", SITES[key]["public"], headless))
                if key in own:
                    plan.append((key, "own", own[key], headless))
rows = []
for i, step in enumerate(plan):
    time.sleep(5 if i else 0)
    rows.append(run(*step, cookies))
    say(json.dumps(rows[-1], ensure_ascii=False))
result = {"id": "R03-HIPHOP-AUTHENTICATED-READ-20261223", "reader_revision": "21f1079f3530804a9bba94847d5a9239ddd36ae1",
          "browser": "installed Chrome", "session": "opened by the user, cookies in memory only", "runs": rows}
Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
say("DONE")

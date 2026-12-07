"""The write guard against a local fake edit page (no real site). Needs Playwright Chromium."""
import asyncio
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from playwright.async_api import async_playwright

from live_guard import WriteGuard, kmong_host, listing_id

PAGE = b"""<!doctype html><meta charset=utf-8><title>edit</title>
<form id=f method=post action=/api/gigs/123/submit><input name=title value=x></form>
<a id=other href=/my-gigs/edit/999>other</a>"""


class Site:
    def __init__(self):
        self.writes = []
        site = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(PAGE)

            def _write(self):
                site.writes.append((self.command, self.path))
                self.rfile.read(int(self.headers.get("Content-Length") or 0))
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(b"saved")

            do_POST = do_PUT = do_PATCH = do_DELETE = _write

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"


@pytest.fixture()
def site():
    s = Site()
    yield s
    s.server.shutdown()


def local(host):
    return host == "127.0.0.1"


async def open_guarded(p, site):
    browser = await p.chromium.launch()
    context = await browser.new_context()
    page = await context.new_page()
    await page.goto(site.base + "/my-gigs/edit/123")
    guard = WriteGuard(listing_id(page.url, local, "http"), local, "http")
    await guard.install(context, page)
    return browser, page, guard


async def fetch(page, method, path):
    return await page.evaluate(
        "async ([m, u]) => { try { const r = await fetch(u, {method: m, body: ['POST', 'PUT', 'PATCH'].includes(m) ? 'a=1' : null});"
        " return r.status } catch (e) { return 'blocked' } }", [method, path])


def test_listing_id_only_for_https_kmong_edit_pages():
    assert listing_id("https://kmong.com/my-gigs/edit/123") == "123"
    assert listing_id("https://kmong.com.evil.test/my-gigs/edit/123") is None
    assert listing_id("http://kmong.com/my-gigs/edit/123") is None
    assert listing_id("https://kmong.com/my-gigs/edit/") is None
    assert listing_id("https://kmong.com/my-gigs/edit/1/2") is None
    assert kmong_host("api.kmong.com") and not kmong_host("evilkmong.com")


def test_locked_guard_blocks_every_write_and_allows_reads(site):
    async def run():
        async with async_playwright() as p:
            browser, page, guard = await open_guarded(p, site)
            results = [await fetch(page, m, "/api/gigs/123") for m in ("POST", "PUT", "PATCH", "DELETE")]
            read = await fetch(page, "GET", "/my-gigs/edit/123")
            await page.evaluate("document.getElementById('f').submit()")
            await page.wait_for_timeout(500)
            await browser.close()
            return results, read, guard
    results, read, guard = asyncio.run(run())
    assert results == ["blocked"] * 4 and read == 200
    assert site.writes == []
    assert [m for m, _ in guard.blocked] == ["POST", "PUT", "PATCH", "DELETE", "POST"]


def test_unlock_lets_exactly_the_owner_action_through(site):
    async def run():
        async with async_playwright() as p:
            browser, page, guard = await open_guarded(p, site)
            before = await fetch(page, "POST", "/api/gigs/123/submit")
            guard.unlock()
            after = await fetch(page, "POST", "/api/gigs/123/submit")
            await browser.close()
            return before, after
    before, after = asyncio.run(run())
    assert (before, after) == ("blocked", 200)
    assert site.writes == [("POST", "/api/gigs/123/submit")]


def test_leaving_the_pinned_listing_stops_the_run(site):
    async def run():
        async with async_playwright() as p:
            browser, page, guard = await open_guarded(p, site)
            guard.check()
            await page.click("#other")
            await page.wait_for_url("**/my-gigs/edit/999")
            await browser.close()
            return guard
    guard = asyncio.run(run())
    with pytest.raises(RuntimeError):
        guard.check()
    with pytest.raises(RuntimeError):
        guard.unlock()
    assert guard.locked is True


def test_new_tab_is_guarded_too(site):
    async def run():
        async with async_playwright() as p:
            browser, page, guard = await open_guarded(p, site)
            tab = await page.context.new_page()
            await tab.goto(site.base + "/my-gigs/edit/123")
            result = await fetch(tab, "POST", "/api/gigs/123")
            await browser.close()
            return result
    assert asyncio.run(run()) == "blocked"
    assert site.writes == []


class Tab:
    def __init__(self, url):
        self.url = url


def test_pick_edit_tab_finds_the_edit_page_in_a_new_tab():
    from live_guard import pick_edit_tab
    home = Tab("https://kmong.com/")
    edit = Tab("https://kmong.com/my-gigs/edit/892541?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150702")
    assert pick_edit_tab([home, edit]) is edit
    with pytest.raises(RuntimeError, match="편집 화면"):
        pick_edit_tab([home])
    with pytest.raises(RuntimeError, match="여러 개"):
        pick_edit_tab([edit, Tab("https://kmong.com/my-gigs/edit/999")])
    with pytest.raises(RuntimeError):
        pick_edit_tab([Tab("https://kmong.com.evil.test/my-gigs/edit/892541")])


def test_other_tabs_navigating_do_not_stop_the_run(site):
    async def run():
        async with async_playwright() as p:
            browser, page, guard = await open_guarded(p, site)
            home = await page.context.new_page()
            await home.goto(site.base + "/")
            await home.goto(site.base + "/somewhere-else")
            blocked = await fetch(home, "POST", "/api/gigs/123")
            await browser.close()
            return guard, blocked
    guard, blocked = asyncio.run(run())
    guard.check()
    assert blocked == "blocked" and site.writes == []


def test_open_edit_url_does_not_wait_for_a_page_that_never_finishes_loading():
    import time
    from live_kmong import open_edit_url

    class Hanging(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            if self.path.startswith("/slow"):
                time.sleep(60)  # a resource that never finishes, so 'load' never fires
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"<!doctype html><p>edit</p><img src=/slow.png>")

    server = ThreadingHTTPServer(("127.0.0.1", 0), Hanging)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/my-gigs/edit/892541?x=1"

    async def run():
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            started = time.monotonic()
            import live_kmong
            original = live_kmong.listing_id
            live_kmong.listing_id = lambda u: listing_id(u, local, "http")
            try:
                final = await open_edit_url(page, url, wait_s=5)
            finally:
                live_kmong.listing_id = original
            took = time.monotonic() - started
            await browser.close()
            return final, took
    final, took = asyncio.run(run())
    server.shutdown()
    assert final == url and took < 15

"""Synthetic-only test of six-platform fixture; not actual external CRUD."""
import ast
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def test_fixture_six_independent_platforms():
    runner = Path(__file__).parents[1] / "tools" / "local_demo_runner.py"
    tree = ast.parse(runner.read_text(encoding="utf-8"))
    fixture = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                   and any(isinstance(x, ast.Name) and x.id == "FIXTURE" for x in n.targets))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome" if sys.platform == "win32" else None, headless=True,
          args=["--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND"])
        try:
            ctx = browser.new_context(service_workers="block", viewport={"width":640,"height":400})
            requests = []
            ctx.route("**/*", lambda route: (requests.append(route.request.url), route.abort()))
            p = ctx.new_page()
            p.set_content(fixture)
            names = p.locator("#p option").all_text_contents()
            assert names == ["크몽","숨고","프람피","힙합플레이야","뮬","힙합LE"]
            ids = set()
            for platform in names:
                p.select_option("#p",label=platform)
                p.fill("#t","mock "+platform)
                p.click("#c")
                result=p.locator("#result").inner_text()
                assert '"id":"MOCK-' in result and "mock "+platform in result
                import json
                rid = json.loads(result.split(" — ",1)[1])["id"]
                assert rid not in ids;ids.add(rid)
                p.click("#r")
                assert rid in p.locator("#result").inner_text()
                p.fill("#t","modified "+platform);p.click("#u");p.click("#r")
                changed=p.locator("#result").inner_text()
                assert rid in changed and "modified "+platform in changed
            # Confirm that deletion is independent: all other records persist.
            for platform in names:
                p.select_option("#p",label=platform)
                p.click("#r"); assert "modified "+platform in p.locator("#result").inner_text()
                p.click("#d");p.click("#r");assert "등록물 없음" in p.locator("#result").inner_text()
            assert len(ids)==6 and requests==[]
        finally:
            browser.close()

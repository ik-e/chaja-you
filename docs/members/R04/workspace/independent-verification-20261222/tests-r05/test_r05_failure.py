"""실패 정보 수집의 마스킹: 로컬 문자열 페이지(네트워크 없음)."""
import os
from datetime import UTC, datetime
from playwright.sync_api import sync_playwright
import common
from app.adapters.codes import ExecutorAction
from app.adapters.failure import collect_failure

HTML = """<form id=f><label for=a>연락처 010-1234-5678 kim@example.com</label><input id=a value="VALUE-SECRET"><input type=password id=p value="PW-SECRET">
<input type=hidden id=h value="HIDDEN-SECRET"><input id=b placeholder="승인값 피아노레슨"><button id=s disabled>저장</button></form><div id=out>OUTSIDE-SECRET <button>밖</button></div>"""


def test_masking_and_scope():
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ["IV_CHROME"]); c = b.new_context(); p = c.new_page()
        c.route("**/*", lambda r: r.fulfill(body="<meta charset=utf-8>" + HTML, content_type="text/html"))
        p.goto("http://u:pw@local.invalid/users/kim%40example.com/x?token=TOK-SECRET#frag")
        k = dict(step_index=1, action_type=ExecutorAction.CLICK, observed_at=datetime.now(UTC), secret_values=["피아노레슨"])
        r = collect_failure(p, failed_locator="css=#none", anchor_locator="css=#a", **k); t = repr(r); print(t[:900])
        n = collect_failure(p, failed_locator="css=#none", anchor_locator="css=#gone", **k)
        d = collect_failure(p, failed_locator="css=#s", anchor_locator="css=#a", **k); b.close()
    for s in ("SECRET", "kim", "010-1234", "피아노레슨", "u:pw", "frag"): assert s not in t, s
    assert n.elements == () and d.observed.value == "not_enabled" and len(r.elements) == 4

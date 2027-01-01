"""Passive autosave markers must not block the exact public-post workflow."""
import html
from types import SimpleNamespace
from urllib.parse import parse_qs

import pytest
from playwright.sync_api import sync_playwright

from app.adapters.browser.board import PLAYA, _bind, compile_board_plan, execute_board_page
from app.ports.external import EffectState
from app.ports.types import CreateTarget, LinkedDetail, Purpose
from tests.r05.test_board_normal_flow import LID, command, inputs, offline_board_browser
from tests.r05.test_playa_owned_detail import REF

URL = _bind(PLAYA.detail, "314")
EDIT = _bind(PLAYA.edit, "314")
WRITE = PLAYA.origin + "/g2/bbs/write_update.php"
CAT = "\ud64d\ubcf4"
MARKER = "2026-12-31 12:34:56 \uc784\uc2dc \uc800\uc7a5\ud55c \uae00\uc774 \uc788\uc2b5\ub2c8\ub2e4."


@pytest.mark.parametrize("purpose,mode", [
    (Purpose.CREATE, "passive"),
    (Purpose.CREATE, "hidden"),
    (Purpose.CREATE, "restored"),
    (Purpose.UPDATE, "passive"),
    (Purpose.UPDATE, "hidden"),
    (Purpose.UPDATE, "native_menu"),
    (Purpose.UPDATE, "restored"),
])
def test_draft_marker_does_not_override_real_form(purpose, mode):
    is_update = purpose is Purpose.UPDATE
    target = LinkedDetail(5, LID, URL) if is_update else CreateTarget(5, LID)
    previous_title, previous_body = "Published title", "<p>Published body</p>"
    state = {"title": previous_title if is_update else "", "body": previous_body if is_update else "", "saved": False}
    pairs = [(PLAYA.title, "New title")] if is_update else [(PLAYA.title, "New title"), (PLAYA.body, "<p>New body</p>"), (PLAYA.category, CAT)]
    rows = inputs(PLAYA, PLAYA.edit if is_update else PLAYA.create, pairs)
    if is_update:
        rows = tuple({**row, "expected_previous": previous_title} for row in rows)
    cmd = command(5, target, purpose, REF, rows)
    writes = []

    def form():
        title, body = state["title"], state["body"]
        if mode == "restored" and not state["saved"]:
            # Same title on UPDATE intentionally: the changed body is NOT in the delta.
            title = title if is_update else "Restored draft"
            body = "<p>Unrelated restored draft</p>"
        hidden = ' style="display:none"' if mode == "hidden" else ""
        return f'''<div{hidden}>{MARKER}<button type="button" aria-label="\uc784\uc2dc \uc800\uc7a5\ub41c \uae00 \uc0ad\uc81c">Delete draft</button></div>
          <form name="fwrite" method="post" action="{WRITE}" onsubmit="return fwrite_submit(this);">
            <input name="wr_subject" value="{html.escape(title, quote=True)}"><textarea id="editor" name="body" hidden></textarea>
            <input name="ca_name" type="radio" value="{CAT}" checked>
            <iframe id="editor_ifr" srcdoc="{html.escape('<body contenteditable=true>'+body+'</body>', quote=True)}"></iframe>
            <button type="submit" id="submit_button">Save</button>
          </form><script>
            window.tinymce={{get(id){{return id==='editor'?{{getBody(){{return document.querySelector('#editor_ifr').contentDocument.body}},setContent(h){{this.getBody().innerHTML=h;fetch('/g2/bbs/ajax.autosave.php',{{method:'POST'}}).catch(()=>{{}})}},save(){{}}}}:null}}}};
            document.addEventListener('input',()=>fetch('/g2/bbs/ajax.autosave.php',{{method:'POST'}}).catch(()=>{{}}));
            document.querySelector('[aria-label]').addEventListener('click',()=>fetch('/g2/bbs/ajax.autosave_delete.php',{{method:'POST'}}));
            function fwrite_submit(f){{f.querySelector('#editor').value=document.querySelector('iframe').contentDocument.body.innerHTML;return true;}}
          </script>'''

    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        ctx = browser.new_context(ignore_https_errors=True, service_workers="block")
        def handle(r):
            req = r.request
            if req.method == "POST":
                writes.append(req.url)
                if req.url != WRITE:
                    r.abort(); return
                data = parse_qs(req.post_data)
                state.update(title=data["wr_subject"][0], body=data["body"][0], saved=True)
                r.fulfill(status=303, headers={"Location": URL}); return
            if req.url in {EDIT, PLAYA.create}:
                body = form()
            elif req.url == URL:
                cat = (f'<div class="view_ca_slot"><button class="category-admin__current" aria-label="\uce74\ud14c\uace0\ub9ac \ubcc0\uacbd, \ud604\uc7ac {CAT}">{CAT}</button><div hidden><button class="button1 btn2" type="button" data-category="{CAT}" aria-pressed="true">{CAT}</button></div></div>' if mode == "native_menu" else f'<a class="view_ca_link">{CAT}</a>')
                public_body = ('\n\t<!-- \ub0b4\uc6a9 \ucd9c\ub825 -->\n\t' + state["body"] + '\n\t') if mode == "native_menu" else state["body"]
                body = f'<div id="view_Contents"><h1 id="writeSubject">{html.escape(state["title"])}</h1>{cat}<div id="resContents">{public_body}</div><a href="{EDIT}">Edit</a></div>'
            else:
                r.abort(); return
            r.fulfill(status=200, content_type="text/html; charset=utf-8", body=body)
        bridge.responder = handle
        ctx.route("**/*", handle)
        try:
            page = ctx.new_page(); page.set_default_timeout(3000)
            result = execute_board_page(page, compile_board_plan(cmd, REF, PLAYA.origin), cmd, REF, SimpleNamespace(navigation_timeout_ms=3000))
            if mode == "restored":
                assert result.effect == EffectState.NOT_REACHED and result.reason_code == "precondition_failed", result
                assert not state["saved"] and not writes
                assert state["title"] == (previous_title if is_update else "")
            else:
                assert result.effect == EffectState.CONFIRMED, result
                assert writes == [WRITE] and state["title"] == "New title"
                assert state["body"] == (previous_body if is_update else "<p>New body</p>")
        finally:
            ctx.close()

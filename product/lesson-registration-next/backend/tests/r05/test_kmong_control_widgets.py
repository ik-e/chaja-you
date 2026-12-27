
"""Regression of real Kmong control shapes; no network."""
import os
import pytest
from playwright.sync_api import Error, sync_playwright
from app.adapters.browser.writer import _apply_input, _verify_saved_input, _add_input_row
from app.adapters.browser.write_plan import PlannedInput

def test_kmong_readonly_combo_currency_native_label_and_exact_add():
    channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try: browser=pw.chromium.launch(channel=channel,headless=True)
        except Error: pytest.skip("test browser unavailable")
        p=browser.new_page()
        p.set_content("""<div id="combo" style="width:150px;height:30px;border:1px solid"><input role="combobox" aria-readonly="true" aria-expanded="false" style="position:absolute;left:-8000px" /></div>
        <div id="opts" hidden><button role="option">60분</button><button role="option">90분</button></div>
        <input id="amount" type="text"><label><input id="radio" type="radio" style="position:absolute;left:-8000px">오프라인</label>
        <label><input id="check" type="checkbox" style="position:absolute;left:-8000px">강의실 제공 포함</label>
        <section id="CURRICULUM"><button id="row-add">추가</button><button id="image-add">이미지 추가</button></section>
        <script>
          document.querySelector('#combo').onclick=()=>document.querySelector('#opts').hidden=false;
          for(const b of document.querySelectorAll('#opts button'))b.onclick=()=>{let v=document.createElement('div');v.className='fixture-singleValue';v.innerText=b.innerText;document.querySelector('#combo').prepend(v);document.querySelector('#opts').hidden=true;};
          document.querySelector('#amount').oninput=e=>e.target.value=Number(e.target.value.replaceAll(',','')).toLocaleString('en-US');
          window.rowAdds=0;window.imageAdds=0;document.querySelector('#row-add').onclick=()=>window.rowAdds++;document.querySelector('#image-add').onclick=()=>window.imageAdds++;
        </script>""")
        for i in [
            PlannedInput("css=#combo input",60,"KMONG-P08.3.1-F07",kind="int"),
            PlannedInput("css=#amount",150000,"KMONG-P08.3.1-F04",kind="int"),
            PlannedInput("css=#radio",True,"KMONG-P08.2.1-F01",kind="bool"),
            PlannedInput("css=#check",True,"KMONG-P08.3.1-F10",kind="bool"),
        ]:
            assert _apply_input(p,i,None),i.field_id
            assert _verify_saved_input(p,i.selector,i.value,{},field_id=i.field_id)
        assert _add_input_row(p,'css=#CURRICULUM button:has-text("추가")')
        assert p.evaluate("window.rowAdds===1&&window.imageAdds===0")
        browser.close()

def test_kmong_prosemirror_plain_text_preserves_paragraphs_and_blank_lines():
    from app.adapters.browser.writer import _value
    channel = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=channel, headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        page = browser.new_page()
        page.set_content('''<div class="tiptap ProseMirror" contenteditable="true">
            <p>first <strong>line</strong></p><p><br class="ProseMirror-trailingBreak"></p><p>last<br>soft</p></div>''')
        selector = ".tiptap.ProseMirror"
        expected = "first line\n\nlast\nsoft"
        assert _value(page.locator(selector)) == expected
        assert _verify_saved_input(page, selector, expected, {})
        assert not _verify_saved_input(page, selector, "first line\nlast\nsoft", {})
        page.set_content('<div class="tiptap ProseMirror" contenteditable="true"><p>first</p><p>second</p></div>')
        assert _verify_saved_input(page, selector, "first\nsecond", {})
        page.set_content('<div class="tiptap ProseMirror" contenteditable="true"><ul><li>one</li></ul></div>')
        assert _value(page.locator(selector)) is None
        browser.close()

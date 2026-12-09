"""The inspector's page snapshot on a local fake form: labels and context are read, values never are."""
import asyncio
import json

from playwright.async_api import async_playwright

from kmong_inspect import SNAPSHOT_JS

FORM = """<!doctype html><meta charset=utf-8>
<div><p>제목*</p><textarea id=t maxlength=20>비밀 제목 값</textarea></div>
<div><span>금액(VAT 포함)*</span><div><input name=price value=150000></div></div>
<label for=c>강의실 제공 포함</label><input type=checkbox id=c checked>
<div contenteditable=true>본문 비밀 내용</div>
<select name=days><option>7일</option><option>30일</option></select>
<button type=button>임시저장</button>
<label>설명 <textarea>라벨 안 비밀</textarea></label>"""


def test_snapshot_reads_labels_but_not_values():
    async def run():
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.set_content(FORM)
            controls = await page.evaluate(SNAPSHOT_JS)
            await browser.close()
            return controls
    controls = asyncio.run(run())
    dump = json.dumps(controls, ensure_ascii=False)
    assert "라벨 안 비밀" not in dump and "비밀 제목 값" not in dump and "150000" not in dump and "본문 비밀 내용" not in dump
    by_tag = {c["tag"] + c["type"]: c for c in controls}
    by_tag["textarea"] = next(c for c in controls if c["id"] == "t")
    assert by_tag["textarea"]["context"] == "제목*" and by_tag["textarea"]["maxlength"] == "20"
    assert by_tag["textarea"]["filled_length"] == len("비밀 제목 값")
    assert by_tag["input"]["context"] == "금액(VAT 포함)*" and by_tag["input"]["name"] == "price"
    assert by_tag["inputcheckbox"]["labels"] == ["강의실 제공 포함"] and by_tag["inputcheckbox"]["checked"] is True
    assert by_tag["select"]["options"] == ["7일", "30일"]
    assert by_tag["buttonbutton"]["text"] == "임시저장"
    wrapped = [c for c in controls if c["tag"] == "textarea" and c["id"] != "t"][0]
    assert wrapped["labels"] == ["설명"]


def test_snapshot_saves_html_screenshot_and_map(tmp_path, monkeypatch):
    import kmong_inspect
    monkeypatch.setattr(kmong_inspect, "DATA", tmp_path)

    async def run():
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.set_content(FORM)
            section = await kmong_inspect.snapshot(page, "가격정보", 1)
            await browser.close()
            return section
    section = asyncio.run(run())
    assert section["label"] == "가격정보" and section["html"] == "inspect_01.html"
    assert (tmp_path / "inspect_01.png").stat().st_size > 0
    assert "금액(VAT 포함)" in (tmp_path / "inspect_01.html").read_text(encoding="utf-8")

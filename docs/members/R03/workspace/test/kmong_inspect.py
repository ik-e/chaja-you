"""Read the structure of the Kmong edit form (no AI, no values) so a plain Playwright filler can target each field.

    python kmong_inspect.py

The browser profile lives in data/browser-profile (git-ignored), so a login survives between runs. While inspecting,
every save/submit request to Kmong is blocked (live_guard.WriteGuard). The structured map never records field values:
only the kind, names, labels, nearby text and position of each control. For writing exact selectors, each step also
saves the page HTML and a screenshot; those can contain the draft's own text, so they stay under data/ (git-ignored).
"""
import asyncio
import json
from datetime import datetime
from pathlib import Path

from live_guard import WriteGuard, listing_id
from live_kmong import ask, wait_for_edit_tab

STEPS = ["기본정보", "가격정보", "상세정보", "드롭다운 펼침(예: 작업 기간 목록을 열어 둔 상태)"]

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
PROFILE = DATA / "browser-profile"
OUT = DATA / "kmong_form_map.json"

# Runs in the page. Collects form controls with their labels and context, never their values.
SNAPSHOT_JS = r"""
() => {
  const HOLDER_SEL = 'input, textarea, select, [contenteditable="true"], [role="textbox"], [role="combobox"]';
  const SEL = 'input, textarea, select, button, [contenteditable="true"], [role="combobox"], [role="listbox"], ' +
              '[role="option"], [role="checkbox"], [role="radio"], [role="textbox"], [role="tab"], [role="button"], ' +
              '[role="switch"]';
  const clean = (s, n = 80) => (s || '').replace(/\s+/g, ' ').trim().slice(0, n);
  const bare = (e) => { const c = e.cloneNode(true);   // text with every input-holding element removed
    c.querySelectorAll(HOLDER_SEL).forEach(x => x.remove()); return c.textContent; };
  const visible = (el) => { const r = el.getBoundingClientRect(); const st = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && st.visibility !== 'hidden' && st.display !== 'none'; };
  const cssPath = (el) => { const parts = []; let e = el;
    while (e && e.nodeType === 1 && parts.length < 6) {
      let p = e.tagName.toLowerCase();
      if (e.id) { p += '#' + CSS.escape(e.id); parts.unshift(p); break; }
      const sib = e.parentElement ? [...e.parentElement.children].filter(c => c.tagName === e.tagName) : [];
      if (sib.length > 1) p += `:nth-of-type(${sib.indexOf(e) + 1})`;
      parts.unshift(p); e = e.parentElement; }
    return parts.join(' > '); };
  const labelOf = (el) => {
    const out = [];
    if (el.id) document.querySelectorAll(`label[for="${CSS.escape(el.id)}"]`).forEach(l => out.push(clean(bare(l))));
    const wrap = el.closest('label'); if (wrap) out.push(clean(bare(wrap)));
    const lb = el.getAttribute('aria-labelledby');
    if (lb) lb.split(/\s+/).forEach(id => { const t = document.getElementById(id); if (t) out.push(clean(bare(t))); });
    return [...new Set(out.filter(Boolean))];
  };
  // An element holding user input (or containing one) is never used as text, so no value can leak.
  const holds = (e) => e.matches(HOLDER_SEL) || !!e.querySelector(HOLDER_SEL);
  const contextOf = (el) => {           // nearest short text above the control, e.g. '제목*', '작업 기간 *'
    let e = el;
    for (let i = 0; i < 6 && e; i++, e = e.parentElement) {
      let s = e.previousElementSibling;
      for (let j = 0; j < 3 && s; j++, s = s.previousElementSibling) {
        if (holds(s)) continue;
        const t = clean(s.innerText, 60);
        if (t && t.length <= 60) return t;
      }
    }
    return '';
  };
  const isValueHolder = (el) => ['INPUT', 'TEXTAREA'].includes(el.tagName) || el.isContentEditable ||
                                ['textbox', 'combobox'].includes(el.getAttribute('role'));
  return [...document.querySelectorAll(SEL)].map((el, i) => {
    const r = el.getBoundingClientRect();
    const text = isValueHolder(el) ? '' : clean(bare(el), 60);
    return {
      i, tag: el.tagName.toLowerCase(), type: el.getAttribute('type') || '', role: el.getAttribute('role') || '',
      name: el.getAttribute('name') || '', id: el.id || '', placeholder: clean(el.getAttribute('placeholder')),
      aria_label: clean(el.getAttribute('aria-label')), labels: labelOf(el), context: contextOf(el), text,
      classes: clean(el.className && typeof el.className === 'string' ? el.className : '', 120),
      maxlength: el.getAttribute('maxlength') || '', checked: el.type === 'checkbox' || el.type === 'radio' ? el.checked : null,
      filled_length: isValueHolder(el) ? ((el.value ?? el.innerText) || '').length : null,
      options: el.tagName === 'SELECT' ? [...el.options].map(o => clean(o.text, 30)) : [],
      visible: visible(el), box: [Math.round(r.x), Math.round(r.y + window.scrollY), Math.round(r.width), Math.round(r.height)],
      path: cssPath(el),
    };
  });
}
"""


async def snapshot(page, label, n):
    frames = []
    for frame in page.frames:
        try:
            controls = await frame.evaluate(SNAPSHOT_JS)
        except Exception as exc:  # cross-origin or detached frames
            controls = {"error": type(exc).__name__}
        frames.append({"frame_url": frame.url.split("?")[0], "is_main": frame == page.main_frame, "controls": controls})
    shot = DATA / f"inspect_{n:02d}.png"
    await page.screenshot(path=str(shot), full_page=True)
    html = DATA / f"inspect_{n:02d}.html"
    parts = []
    for i, frame in enumerate(page.frames):
        try:
            parts.append(f"<!-- frame {i}: {frame.url.split('?')[0]} -->\n" + await frame.content())
        except Exception as exc:
            parts.append(f"<!-- frame {i}: {type(exc).__name__} -->")
    html.write_text("\n".join(parts), encoding="utf-8")
    count = sum(len(f["controls"]) for f in frames if isinstance(f["controls"], list))
    print(f"  '{label}' 저장: 컨트롤 {count}개, 화면 {shot.name}, HTML {html.name}", flush=True)
    return {"label": label, "url": page.url.split("?")[0], "screenshot": shot.name, "html": html.name, "frames": frames}


async def main():
    from playwright.async_api import async_playwright
    DATA.mkdir(exist_ok=True)
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(str(PROFILE), headless=False, locale="ko-KR",
                                                             viewport={"width": 1400, "height": 900},
                                                             service_workers="block")  # bypasses the write guard
        try:
            page = context.pages[0] if context.pages else await context.new_page()
            await page.goto("https://kmong.com/")
            print("열린 브라우저에서 로그인하고 등록할 상품의 편집 화면을 여세요. 편집 화면이 보이면 자동으로 시작합니다(최대 15분).", flush=True)
            page = await wait_for_edit_tab(page)
            if page is None:
                raise RuntimeError("15분 안에 편집 화면을 찾지 못했습니다. 이 브라우저 창에서 편집 화면을 열었는지 확인하세요.")
            await page.bring_to_front()
            guard = WriteGuard(listing_id(page.url))
            await guard.install(context, page)
            print(f"상품 {guard.pinned_id} 고정, 저장·변경 요청 차단 중. 값은 기록하지 않습니다.")
            sections = []
            for step, label in enumerate(STEPS, 1):
                guard.check()
                answer = ask(f"[{step}/{len(STEPS)}] 화면에 '{label}' 부분이 보이게 한 뒤 Enter (건너뛰려면 s, 끝내려면 q)")
                if answer.strip().lower() == "q":
                    break
                if answer.strip().lower() == "s":
                    continue
                sections.append(await snapshot(page, label, len(sections) + 1))
            while True:
                extra = ask("더 저장할 화면이 있으면 그 화면을 띄우고 이름을 입력한 뒤 Enter, 없으면 그냥 Enter").strip()
                if not extra:
                    break
                guard.check()
                sections.append(await snapshot(page, extra, len(sections) + 1))
            OUT.write_text(json.dumps({"captured_at": datetime.now().isoformat(timespec="seconds"),
                                       "listing_id": guard.pinned_id, "blocked_writes": guard.blocked,
                                       "sections": sections}, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"저장: {OUT} (탭 {len(sections)}개, 차단한 저장·변경 요청 {len(guard.blocked)}건)")
        finally:
            await context.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as exc:
        raise SystemExit(f"오류: {exc}")

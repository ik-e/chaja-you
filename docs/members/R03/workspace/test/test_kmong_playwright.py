"""The Playwright filler against a local page built like the inspected Kmong edit form (no real site)."""
import asyncio

from playwright.async_api import async_playwright

from kmong_playwright import PlaywrightKmongAdapter
from live_guard import WriteGuard
from test_live_kmong import fixture

SELECT_JS = """
function makeSelect(host, id, options, onPick, disabled) {
  host.insertAdjacentHTML('beforeend', `<div class="css-x-container"><div class="abc css-y-control">
    <span class="shown"></span><input id="${id}" role="combobox" ${disabled ? 'disabled' : ''} style="width:0;height:0"></div></div>`);
  const control = host.lastElementChild.querySelector('.css-y-control');
  control.addEventListener('click', () => {
    if (control.querySelector('input').disabled) return;
    document.querySelectorAll('[id$="-listbox"]').forEach(l => l.remove());
    const list = document.createElement('div'); list.id = id.replace('-input', '') + '-listbox';
    options.forEach(o => { const d = document.createElement('div'); d.setAttribute('role', 'option'); d.textContent = o;
      d.addEventListener('click', (e) => { e.stopPropagation(); control.querySelector('.shown').textContent = o; list.remove();
        if (onPick) onPick(o); });
      list.appendChild(d); });
    control.parentElement.appendChild(list);
  });
}
// Like Kmong's editor: keystrokes stop reaching it after 100 characters (focus is lost), but a paste works.
function makeEditor(el) {
  el.addEventListener('paste', (e) => { e.preventDefault(); el.innerHTML = e.clipboardData.getData('text/html'); });
  el.addEventListener('input', () => { if (el.innerText.length > 100) el.blur(); });
  el.addEventListener('focus', () => { if (el.innerText.length > 100) el.blur(); });
}
"""

PAGE = """<!doctype html><meta charset=utf-8><body>
<h1>실제 랩 레슨 서비스 제목입니다</h1><p>취미 레슨 > 보컬·랩 레슨 > 랩 레슨</p>
<div class="tiptap ProseMirror" contenteditable="true"></div>
<div id=gig></div>
<div class="tiptap ProseMirror" contenteditable="true"></div>
<div class="tiptap ProseMirror" contenteditable="true"></div>
<div role=radio aria-checked=false aria-label="온라인" onclick="pick(this)">온라인</div>
<div role=radio aria-checked=false aria-label="오프라인" onclick="pick(this)">오프라인</div>
<div id=PACKAGE_OPTION_GROUP></div>
<div style="position:fixed;left:0;right:0;bottom:0;height:140px;background:#fff">임시 저장하기 제출하기</div>
<script>
%s
document.querySelectorAll('.ProseMirror').forEach(makeEditor);
function pick(el){document.querySelectorAll('[role=radio]').forEach(r=>r.setAttribute('aria-checked','false'));el.setAttribute('aria-checked','true');
  if (el.getAttribute('aria-label') === '오프라인' && !document.getElementById('place')) {
    el.insertAdjacentHTML('afterend', '<div id=place><p>오프라인 미팅 장소</p></div>');
    const place = document.getElementById('place');
    // The real Kmong list (2026-12-09): Seoul is grouped by districts.
    makeSelect(place, 'react-select-14-input', ['서대문/마포/은평', '성북/동대문', '강남/서초', '관악/동작',
               '종로/중구/용산', '중랑/광진/성동', '송파/강동', '구로/금천', '영등포', '강서/양천', '강북/도봉/노원',
               '경기도', '인천', '부산/대구/울산', '대전/충청', '광주/전라', '강원/제주'],
               () => { document.getElementById('react-select-15-input').disabled = false; });
    makeSelect(place, 'react-select-15-input', window.DETAIL_OPTIONS || ['관악구', '동작구'], null, true);
    place.insertAdjacentHTML('beforeend', '<div><label>상세주소<span>*</span></label><input type="text" id=addr></div>');
  }}
makeSelect(document.getElementById('gig'), 'react-select-gig-metadata-0-input', ['개인 수업', '그룹 수업', '기업 강의']);
const g = document.getElementById('PACKAGE_OPTION_GROUP');
for (const row of [0, 1]) for (const col of [0, 1, 2])
  g.insertAdjacentHTML('beforeend', `<textarea name="PACKAGE_OPTION_GROUP.valueData.packages.${row}.values.${col}.packageValue"></textarea>`);
for (const col of [0, 1, 2]) g.insertAdjacentHTML('beforeend', '<input inputmode="numeric" type="text">');
const rows = [[...Array(30)].map((_, i) => (i + 1) + '일'), [0, 1, 2, 3].map(n => n + '회'),
              [30, 60, 90, 120, 180].map(n => n + '분'), [1, 2, 4, 8].map(n => n + '회')];
let n = 2;
rows.forEach(opts => [0, 1, 2].forEach(() => makeSelect(g, `react-select-${n++}-input`, opts)));
for (const text of ['준비물 제공 포함', '강의실 제공 포함'])
  for (const col of [0, 1, 2]) g.insertAdjacentHTML('beforeend', `<label><input type=checkbox>${text}</label>`);
</script>""" % SELECT_JS


def fill(data, image, page_html=PAGE, report_dir=None):
    async def run():
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.set_content(page_html)
            adapter = PlaywrightKmongAdapter(page, WriteGuard("123"), report_dir=report_dir)
            missed = await adapter.fill_and_review(data, image)
            state = await page.evaluate("""() => ({
              editors: [...document.querySelectorAll('.ProseMirror')].map(e => e.innerText),
              shown: [...document.querySelectorAll('.shown')].map(e => e.textContent),
              areas: [...document.querySelectorAll('textarea')].map(e => e.value),
              prices: [...document.querySelectorAll('input[inputmode=numeric]')].map(e => e.value),
              checks: [...document.querySelectorAll('input[type=checkbox]')].map(e => e.checked),
              radio: document.querySelector('[role=radio][aria-checked=true]')?.getAttribute('aria-label')})""")
            await browser.close()
            return adapter, missed, state
    return asyncio.run(run())


def test_fills_every_field_on_a_kmong_like_form(tmp_path):
    data, image = fixture(tmp_path)
    data["packages"]["DELUXE"].update(work_days=7, revision_count=2, minutes_per_session=120, sessions=8,
                                      classroom_included=True)
    adapter, missed, state = fill(data, image)
    assert missed == []
    from kmong_playwright import same_text
    assert all(same_text(shown, data[k]) for shown, k in
               zip(state["editors"], ("service_description", "process", "requirements")))
    assert state["shown"][0] == "개인 수업"
    assert state["shown"][1:] == ["4일", "7일", "4일", "0회", "2회", "0회", "90분", "120분", "90분", "4회", "8회", "4회"]
    assert state["areas"] == ["랩 레슨 과정"] * 3 + ["수업 4회 제공"] * 3
    assert state["prices"] == ["100000"] * 3
    assert state["checks"] == [False, False, False, False, True, False]
    assert state["radio"] == data["delivery_mode"]


def test_never_guesses_a_missing_option_and_reports_header_mismatch(tmp_path):
    data, image = fixture(tmp_path)
    data["recruitment_type"] = "1:1 레슨"
    data["packages"]["PREMIUM"]["minutes_per_session"] = 75
    data["service_title"] = "다른 제목으로 바뀐 서비스 제목"
    adapter, missed, state = fill(data, image)
    labels = [label for label, _ in missed]
    assert "주요 특징 > 모집 형태" in labels and "PREMIUM 1회당 레슨시간 (분)" in labels
    assert any(label.startswith("서비스 제목") for label in labels)
    assert state["shown"][0] == "" and state["shown"][9] == ""  # nothing was picked for them
    assert len(adapter.done) == 30  # 33 fields, 3 left for the owner


def test_report_and_page_state_are_saved(tmp_path):
    data, image = fixture(tmp_path)
    data["recruitment_type"] = "없는 선택지"
    fill(data, image, report_dir=tmp_path / "out")
    report = (tmp_path / "out" / "fill_report.txt").read_text(encoding="utf-8")
    assert "주요 특징 > 모집 형태" in report and "선택지에 없음: 개인 수업, 그룹 수업, 기업 강의" in report
    assert (tmp_path / "out" / "fill_after.html").exists() and (tmp_path / "out" / "fill_after.png").exists()


def test_long_text_is_pasted_and_the_offline_place_is_filled(tmp_path):
    data, image = fixture(tmp_path)
    data["service_description"] = "\n".join(f"{n}번째 줄 설명입니다. 작업실에서 녹음합니다." for n in range(40))
    data.update(delivery_mode="오프라인", region_option="서울 관악구", detail_address="서울대입구역 인근 작업실")
    adapter, missed, state = fill(data, image)
    assert missed == [], missed
    from kmong_playwright import same_text
    assert same_text(state["editors"][0], data["service_description"])  # longer than the 100-character focus loss
    assert state["radio"] == "오프라인"
    assert "지역 > 지역" in adapter.done and "지역 > 상세 지역" in adapter.done and "지역 > 상세주소" in adapter.done


def test_offline_without_detail_address_is_left_for_the_owner(tmp_path):
    data, image = fixture(tmp_path)
    data.update(delivery_mode="오프라인", region_option="서울 관악구")
    data.pop("detail_address", None)
    adapter, missed, state = fill(data, image)
    assert [label for label, _ in missed] == ["지역 > 상세주소"]


def test_region_group_and_detail_area_follow_the_real_kmong_options(tmp_path):
    data, image = fixture(tmp_path)
    data.update(delivery_mode="오프라인", region_option="서울 관악구", detail_address="서울대입구역 인근 작업실")
    real_areas = PAGE.replace("<script>", "<script>window.DETAIL_OPTIONS = "
                              "['서울대', '사당', '흑석', '신림', '동작', '노량진'];", 1)
    data["region_detail"] = "서울대"
    adapter, missed, state = fill(data, image, page_html=real_areas)
    assert missed == [], missed
    assert "관악/동작" in state["shown"] and "서울대" in state["shown"]
    data.pop("region_detail")  # 상세 지역 is required once a 지역 is picked: never left silently empty
    adapter, missed, state = fill(data, image, page_html=real_areas)
    assert [label for label, _ in missed] == ["지역 > 상세 지역"]


def test_dropdown_verification_is_exact_not_a_substring(tmp_path):
    """'0회' must not be accepted because the control still shows '10회'."""
    data, image = fixture(tmp_path)
    data["packages"]["STANDARD"]["revision_count"] = 0
    stuck = PAGE.replace("<script>", "<script>window.STUCK = {'react-select-5-input': '10회'};", 1)
    stuck = stuck.replace("control.querySelector('.shown').textContent = o;",
                          "control.querySelector('.shown').textContent = (window.STUCK||{})[id] || o;")
    adapter, missed, state = fill(data, image, page_html=stuck)
    assert ("STANDARD 수정 횟수", "0회") in missed, missed


def test_dropdown_preserves_existing_values_and_waits_for_delayed_selection(tmp_path):
    data, image = fixture(tmp_path)
    data["packages"]["DELUXE"]["minutes_per_session"] = 120
    existing = PAGE.replace(
        "<span class=\"shown\"></span>",
        """<span class="shown">${({
          'react-select-gig-metadata-0-input': '개인 수업',
          'react-select-2-input': '4일', 'react-select-5-input': '0회',
          'react-select-8-input': '90분', 'react-select-11-input': '4회'
        })[id] || ''}</span>""",
    )
    existing = existing.replace(
        "control.querySelector('.shown').textContent = o;",
        """const shown = control.querySelector('.shown');
        const next = shown.textContent === o ? '' : o;
        if (id === 'react-select-9-input') setTimeout(() => { shown.textContent = next; }, 300);
        else shown.textContent = next;""",
    )
    _, missed, state = fill(data, image, page_html=existing)
    assert missed == []
    assert [state["shown"][i] for i in (0, 1, 4, 7, 8, 10)] == [
        "개인 수업", "4일", "0회", "90분", "120분", "4회",
    ]


def test_attached_image_name_is_checked_against_the_validated_file(tmp_path):
    from kmong_playwright import attached_image_names
    page_html = """<!doctype html><meta charset=utf-8>
    <input accept="image/png, image/jpeg" multiple type=file id=main style="display:none">
    <input accept="video/mp4" multiple type=file style="display:none">"""

    async def run(name):
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.set_content(page_html)
            picked = tmp_path / name
            from PIL import Image as PILImage
            PILImage.new("RGB", (652, 488), "blue").save(picked)
            await page.locator("#main").set_input_files(str(picked))
            names = await attached_image_names(page)
            await browser.close()
            return names
    assert asyncio.run(run("cover_rap.png")) == ["cover_rap.png"]
    assert asyncio.run(run("other.png")) == ["other.png"]

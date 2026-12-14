"""Fill the Kmong listing edit form with plain Playwright, no AI.

Selectors come from the inspected edit page (kmong_inspect.py, 2026-12-09, listing 892541):

- service description / process / requirements: the 1st/2nd/3rd ``div.tiptap.ProseMirror[contenteditable]`` editors
- recruitment type: react-select ``#react-select-gig-metadata-0-input``
- delivery: ``[role=radio][aria-label=온라인|오프라인]``
- package title / description: ``textarea[name=PACKAGE_OPTION_GROUP.valueData.packages.{0|1}.values.{column}.packageValue]``
- package price: the 3 ``input[inputmode=numeric]`` in column order
- work days, revisions, minutes per session, sessions: the 12 react-select comboboxes inside ``#PACKAGE_OPTION_GROUP``,
  row by row (rows in that order), columns STANDARD, DELUXE, PREMIUM
- materials / classroom: the checkbox labelled '준비물 제공 포함' / '강의실 제공 포함', nth = column

Every value is read back after it is entered. A dropdown without the exact option is never guessed: it is left for the
account owner, with the options that were offered. The final submit stays a human click (inherited from the runner).
"""
import re
from datetime import datetime
from html import escape
from pathlib import Path

from playwright.async_api import expect

from live_kmong import LEVELS, SkyvernLiveAdapter

EDITOR = "div.tiptap.ProseMirror[contenteditable='true']"
TEXTAREA = "textarea[name='PACKAGE_OPTION_GROUP.valueData.packages.{row}.values.{col}.packageValue']"
PRICE = "input[inputmode='numeric']"
PACKAGE_COMBOS = "#PACKAGE_OPTION_GROUP input[role='combobox']"
RECRUITMENT = "#react-select-gig-metadata-0-input"
# Shown after choosing offline: '오프라인 미팅 장소' with 지역 and 상세 지역 react-selects and a required 상세주소 input.
REGION_COMBOS = "xpath=//p[normalize-space()='오프라인 미팅 장소']/following::input[@role='combobox']"
DETAIL_ADDRESS = "xpath=//label[starts-with(normalize-space(),'상세주소')]/following-sibling::input[1]"

PASTE_JS = """(el, html) => {
  el.focus();
  const data = new DataTransfer();
  data.setData('text/html', html);
  data.setData('text/plain', html.replace(/<\\/p>/g, '\\n').replace(/<[^>]+>/g, ''));
  el.dispatchEvent(new ClipboardEvent('paste', {clipboardData: data, bubbles: true, cancelable: true}));
}"""
DROPDOWN_ROWS = (("work_days", "작업 기간", "일"), ("revision_count", "수정 횟수", "회"),
                 ("minutes_per_session", "1회당 레슨시간 (분)", "분"), ("sessions", "레슨 횟수", "회"))
CATEGORY = ("취미 레슨", "보컬·랩 레슨", "랩 레슨")
REPORT_DIR = Path(__file__).resolve().parent / "data"


async def attached_image_names(page):
    """File names currently selected in the page's image upload inputs, so a hand-attached image can be checked
    against the one that was validated and fingerprinted."""
    return await page.evaluate(
        """() => [...document.querySelectorAll("input[type=file]")]
             .filter(i => (i.accept || "").includes("image/"))
             .flatMap(i => [...(i.files || [])].map(f => f.name))""")


def same_text(a, b):
    return re.sub(r"[\s ]+", "", a or "") == re.sub(r"[\s ]+", "", b or "")


class PlaywrightKmongAdapter(SkyvernLiveAdapter):
    """Same interface as the Skyvern adapter; ``page`` is a Playwright page."""

    def __init__(self, page, guard=None, report_dir=REPORT_DIR):
        super().__init__(page, guard)
        self.missed, self.done, self.lines, self.report_dir = [], [], [], report_dir

    def _say(self, line):
        self.lines.append(line)
        print(line, flush=True)

    def _miss(self, label, value, why):
        self.missed.append((label, value))
        self._say(f"  직접 입력 필요: {label} → '{value}' ({why})")

    def _ok(self, label):
        self.done.append(label)
        self._say(f"  입력 완료: {label}")

    async def _save(self, name):
        """Keep the page state for diagnosis (git-ignored data/; it holds the draft's own text)."""
        if self.report_dir is None:
            return
        try:
            self.report_dir.mkdir(parents=True, exist_ok=True)
            (self.report_dir / f"{name}.html").write_text(await self.page.content(), encoding="utf-8")
            await self.page.screenshot(path=str(self.report_dir / f"{name}.png"), full_page=True)
        except Exception as exc:
            self._say(f"  (상태 저장 실패: {type(exc).__name__})")

    async def _editor(self, index, label, value):
        """Paste the whole text as paragraphs (one keystroke run can lose focus mid-way on Kmong's editor);
        fall back to typing line by line, putting the caret back at the end before each line."""
        editor = self.page.locator(EDITOR).nth(index)
        html = "".join(f"<p>{escape(line)}</p>" if line else "<p></p>" for line in value.split("\n"))
        try:
            await self._center(editor)
            await self._click(editor)
            await self.page.keyboard.press("Control+A")
            await self.page.keyboard.press("Delete")
            await editor.evaluate(PASTE_JS, html)
            await self.page.wait_for_timeout(300)
            if not same_text(await editor.inner_text(), value):
                await self._click(editor)
                await self.page.keyboard.press("Control+A")
                await self.page.keyboard.press("Delete")
                for n, line in enumerate(value.split("\n")):
                    if not await editor.evaluate("el => el.contains(document.activeElement) || el === document.activeElement"):
                        await self._click(editor)
                        await self.page.keyboard.press("Control+End")
                    if n:
                        await self.page.keyboard.press("Enter")
                    if line:
                        await self.page.keyboard.insert_text(line)
            shown = await editor.inner_text()
        except Exception as exc:
            return self._miss(label, value[:20] + "…", type(exc).__name__)
        if same_text(shown, value):
            self._ok(label)
        else:
            self._miss(label, value[:20] + "…", f"화면 글자 수 {len(shown)} / 입력 {len(value)}")

    async def _text(self, locator, label, value, digits=False):
        try:
            await self._center(locator)
            await locator.fill(value)
            await locator.press("Tab")
            shown = await locator.input_value()
        except Exception as exc:
            return self._miss(label, value, type(exc).__name__)
        if (re.sub(r"\D", "", shown) == value) if digits else (shown == value):
            self._ok(label)
        else:
            self._miss(label, value, f"화면 값 '{shown}'")

    @staticmethod
    async def _center(locator):
        """Scroll the element to the middle of the viewport. Kmong keeps a fixed save/submit bar at the bottom; an
        element hidden behind it made Playwright scroll back and forth while retrying a click."""
        await locator.evaluate("e => e.scrollIntoView({block: 'center', inline: 'nearest'})")

    async def _click(self, locator):
        """Click the element itself. When something on top (the fixed bottom bar) still covers it after centering,
        fire the mouse events on the element directly instead of retrying a covered click."""
        await self._center(locator)
        try:
            await locator.click(timeout=1200)
        except Exception:
            await locator.evaluate("""e => { for (const type of ['mousedown', 'mouseup', 'click'])
                e.dispatchEvent(new MouseEvent(type, {bubbles: true, cancelable: true, view: window})); }""")

    async def _select(self, combobox, label, value, prefix=False, tokens=None, optional=False):
        """Open a react-select and click the option whose text is exactly ``value``. Never guess:

        - ``prefix``: an option that starts with ``value`` is taken only when it is the only one.
        - ``tokens``: for grouped options such as '관악/동작', an option is taken when one of its '/' parts starts a
          token (관악 → 관악구) or equals it, and only when exactly one option matches.
        - ``optional``: when nothing matches, leave the field empty and note it instead of asking the owner."""
        try:
            control = combobox.locator("xpath=ancestor::div[contains(@class,'-control')][1]")
            if same_text(await control.inner_text(timeout=5000), value):
                self._ok(label)
                return
            if await combobox.is_disabled():
                raise RuntimeError("선택 칸이 잠겨 있음")
            await self._click(control)
            listbox = self.page.locator("[id$='-listbox']").last
            await listbox.wait_for(state="visible", timeout=5000)
            options = [t.strip() for t in await listbox.locator("[role='option']").all_inner_texts()]
            if value not in options and prefix:
                starts = [o for o in options if o.startswith(value)]
                value = starts[0] if len(starts) == 1 else value
            if value not in options and tokens:
                hits = [o for o in options if any(t == part or t.startswith(part)
                                                  for part in o.split("/") if part for t in tokens)]
                value = hits[0] if len(hits) == 1 else value
            if value not in options:
                await self.page.keyboard.press("Escape")
                if optional:
                    return self._say(f"  선택 안 함(선택 항목): {label} → '{value}' (선택지: {', '.join(options[:20])})")
                return self._miss(label, value, "선택지에 없음: " + ", ".join(options[:20]))
            await self._click(listbox.locator("[role='option']").filter(has_text=re.compile(f"^{re.escape(value)}$")).first)
            # React can update the displayed value after the option click returns.
            expected_text = re.compile(r"^\s*" + r"\s*".join(map(re.escape, re.sub(r"\s+", "", value))) + r"\s*$")
            try:
                await expect(control).to_have_text(expected_text, use_inner_text=True, timeout=1500)
            except AssertionError:
                pass  # Read the actual value below for the manual-input report.
            shown = await control.inner_text()
        except Exception as exc:
            await self.page.keyboard.press("Escape")
            if optional:
                return self._say(f"  선택 안 함(선택 항목): {label} → '{value}' ({type(exc).__name__}: {str(exc)[:60]})")
            return self._miss(label, value, f"{type(exc).__name__}: {str(exc)[:60]}")
        # Exact match only: '0회' must not count as filled while the control still shows '10회'.
        if same_text(shown, value):
            self._ok(label)
        else:
            self._miss(label, value, f"화면 표시 '{shown.strip()}'")

    async def _checkbox(self, text, column, label, want):
        try:
            box = self.page.get_by_label(text).nth(column)
            if await box.is_checked() != want:
                await self._click(self.page.locator("label").filter(has_text=text).nth(column))
            ok = await box.is_checked() == want
        except Exception as exc:
            return self._miss(label, "체크" if want else "해제", type(exc).__name__)
        (self._ok if ok else lambda l: self._miss(l, "체크" if want else "해제", "상태 불일치"))(label)

    async def _radio(self, value, label):
        try:
            radio = self.page.locator(f"[role='radio'][aria-label='{value}']")
            await self._click(radio)
            ok = await radio.get_attribute("aria-checked") == "true"
        except Exception as exc:
            return self._miss(label, value, type(exc).__name__)
        (self._ok if ok else lambda l: self._miss(l, value, "선택되지 않음"))(label)

    async def _offline_place(self, data):
        """'오프라인 미팅 장소': 지역 → 상세 지역 (enabled after 지역) → required 상세주소."""
        parts = data["region_option"].split()
        combos = self.page.locator(REGION_COMBOS)
        try:
            await combos.first.wait_for(state="attached", timeout=5000)
        except Exception as exc:
            return self._miss("지역 > 오프라인 미팅 장소", data["region_option"], type(exc).__name__)
        # Kmong groups Seoul by districts ('관악/동작'), so '서울 관악구' matches by its tokens.
        await self._select(combos.nth(0), "지역 > 지역", parts[0], prefix=True, tokens=parts)
        self._check()
        if len(parts) > 1:
            try:
                await self.page.wait_for_function(
                    "el => !el.disabled", arg=await combos.nth(1).element_handle(), timeout=5000)
            except Exception:
                pass
            # 상세 지역 becomes required ('*', '상세 지역을 선택해주세요') once a 지역 is picked. Its options are areas
            # inside the group (e.g. 서울대, 사당, 흑석, 신림, 동작, 노량진), so the listing names one in region_detail.
            detail = (data.get("region_detail") or "").strip()
            await self._select(combos.nth(1), "지역 > 상세 지역", detail or parts[-1], prefix=True,
                               tokens=[detail] if detail else parts[1:])
            self._check()
        address = (data.get("detail_address") or "").strip()
        if address:
            await self._text(self.page.locator(DETAIL_ADDRESS), "지역 > 상세주소", address)
        else:
            self._miss("지역 > 상세주소", "(입력 파일에 detail_address 없음)", "필수 항목")
        self._check()

    async def _check_header(self, data):
        """Title and category are set elsewhere on the page; only confirm them."""
        body = await self.page.locator("body").inner_text()
        if data["service_title"] not in body:
            self._miss("서비스 제목(상단 '편집'으로 변경)", data["service_title"], "화면 제목과 다름")
        if not all(crumb in body for crumb in CATEGORY):
            self._miss("카테고리(상단 '변경하기')", " > ".join(CATEGORY), "화면 카테고리와 다름")

    async def fill_and_review(self, data, image_path):
        self.missed, self.done = [], []
        await self._check_header(data)
        self._check()
        for index, (key, label) in enumerate((("service_description", "서비스 설명"), ("process", "서비스 제공 절차"),
                                              ("requirements", "의뢰인 준비사항"))):
            await self._editor(index, label, data[key])
            self._check()
        await self._select(self.page.locator(RECRUITMENT), "주요 특징 > 모집 형태", data["recruitment_type"])
        self._check()
        await self._radio(data["delivery_mode"], "지역 > 진행 방식")
        self._check()
        if data["delivery_mode"] == "오프라인":
            await self._offline_place(data)
        combos = self.page.locator(PACKAGE_COMBOS)
        for col, level in enumerate(LEVELS):
            p = data["packages"][level]
            await self._text(self.page.locator(TEXTAREA.format(row=0, col=col)), f"{level} 제목", p["title"])
            await self._text(self.page.locator(TEXTAREA.format(row=1, col=col)), f"{level} 설명", p["description"])
            await self._text(self.page.locator(PRICE).nth(col), f"{level} 금액", str(p["price_krw_vat_included"]),
                             digits=True)
            self._check()
            for row, (key, label, unit) in enumerate(DROPDOWN_ROWS):
                await self._select(combos.nth(row * 3 + col), f"{level} {label}", f"{p[key]}{unit}")
                self._check()
            await self._checkbox("준비물 제공 포함", col, f"{level} 준비물 제공", p["materials_included"])
            await self._checkbox("강의실 제공 포함", col, f"{level} 강의실 제공", p["classroom_included"])
            self._check()
        self._say(f"값 입력을 마쳤습니다(저장·변경 요청 차단 중). 완료 {len(self.done)}개, 직접 입력 필요 {len(self.missed)}개.")
        for label, value in self.missed:
            self._say(f"  - {label}: '{value}'")
        await self._save("fill_after")
        if self.report_dir is not None:
            (self.report_dir / "fill_report.txt").write_text(
                f"{datetime.now().isoformat(timespec='seconds')}\n" + "\n".join(self.lines) + "\n", encoding="utf-8")
            self._say(f"결과 저장: {self.report_dir / 'fill_report.txt'}")
        return self.missed

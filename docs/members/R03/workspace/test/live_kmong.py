"""Experimental, operator supervised Kmong form runner.

This module never reuses the mock approval endpoint or its fixed prices.
Live execution is disabled unless explicitly enabled by the operator.
"""
import argparse
import asyncio
import hashlib
import json
import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image

from live_guard import WriteGuard, listing_id, pick_edit_tab

LEVELS = ("STANDARD", "DELUXE", "PREMIUM")
REQUIRED_TEXT = ("service_title", "service_description", "process", "requirements")
PACKAGE_TEXT = ("title", "description")
PACKAGE_NUMBERS = ("price_krw_vat_included", "work_days", "revision_count", "minutes_per_session", "sessions")
PACKAGE_FLAGS = ("materials_included", "classroom_included")
# R05 DEC2-K (12/2 live PC screen): the title hint lists 10~30 chars and ': + - # / . ( )'.
# Only the hint was observed; whether a colon is accepted on save/submit is still unverified.
TITLE_CHARS = re.compile(r"^[0-9A-Za-z가-힣ㄱ-ㅎㅏ-ㅣ :+\-#/.()]+$")
PLACEHOLDER_WORDS = ("교체", "실제 화면")


def digest_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def validate(data, image_path):
    """Return errors without inventing any real sale terms or option values."""
    errors = []
    for key in REQUIRED_TEXT:
        if not isinstance(data.get(key), str) or not data[key].strip():
            errors.append(key)
        elif any(word in data[key] for word in PLACEHOLDER_WORDS):
            errors.append(key + "_placeholder")
    if isinstance(data.get("service_title"), str) and not TITLE_CHARS.fullmatch(data["service_title"]):
        errors.append("service_title_characters")
    if len(data.get("service_title", "")) < 10 or len(data.get("service_title", "")) > 30:
        errors.append("service_title_length")
    if len(data.get("service_description", "")) < 100:
        errors.append("service_description_length")
    for key in ("process", "requirements"):
        if len(data.get(key, "")) < 50:
            errors.append(key + "_length")
    if data.get("category") != ["취미 레슨", "보컬·랩 레슨", "랩 레슨"]:
        errors.append("category")
    if data.get("delivery_mode") not in ("온라인", "오프라인"):
        errors.append("delivery_mode")
    elif data["delivery_mode"] == "오프라인":  # Kmong requires 상세주소 for an offline meeting place
        address = data.get("detail_address")
        if not isinstance(address, str) or not address.strip():
            errors.append("detail_address")
        elif any(word in address for word in PLACEHOLDER_WORDS):
            errors.append("detail_address_placeholder")
    for key in ("region_option", "recruitment_type", "expected_account"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            errors.append(key)
        elif any(word in data[key] for word in PLACEHOLDER_WORDS):
            errors.append(key + "_placeholder")
    if data.get("content_approved") is not True or data.get("image_rights_confirmed") is not True:
        errors.append("content_or_image_approval")
    packages = data.get("packages")
    if not isinstance(packages, dict) or set(packages) != set(LEVELS):
        errors.append("packages")
    else:
        for level, package in packages.items():
            if not isinstance(package, dict):
                errors.append(level)
                continue
            for key in PACKAGE_TEXT:
                value = package.get(key)
                if not isinstance(value, str) or not value.strip():
                    errors.append(level + "." + key)
                elif "실제" in value and ("과정명" in value or "제공 조건" in value):
                    errors.append(level + "." + key + "_placeholder")
            if len(str(package.get("title", ""))) > 20 or len(str(package.get("description", ""))) > 60:
                errors.append(level + ".text_length")
            for key in PACKAGE_NUMBERS:
                value = package.get(key)
                minimum = 0 if key == "revision_count" else 1
                if type(value) is not int or value < minimum:
                    errors.append(level + "." + key)
                elif key == "price_krw_vat_included" and (value < 5000 or value % 1000):
                    errors.append(level + "." + key)  # R05: VAT included, >= 5,000 won, 1,000 won steps
            for key in PACKAGE_FLAGS:
                if type(package.get(key)) is not bool:
                    errors.append(level + "." + key)
    if not image_path.is_file():
        errors.append("cover_image")
    else:
        try:
            with Image.open(image_path) as img:
                if img.format not in ("PNG", "JPEG") or img.width < 652 or img.height < 488:
                    errors.append("cover_image_format_or_size")
                img.verify()
        except Exception:
            errors.append("cover_image_invalid")
    return errors


def safe_kmong_page(url):
    """One rule for 'is this a listing edit page', shared with the write guard's listing pin."""
    return listing_id(url) is not None


def fingerprint(data, image_path):
    payload = {"listing": data, "image_sha256": digest_file(image_path)}
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


async def verified_submit(adapter, data, image_path, approval, journal):
    """One attempt only. An uncertain result stays unknown and cannot auto retry."""
    if journal.exists():
        raise RuntimeError("이 공고에 대한 제출 시도 기록이 있습니다. 크몽에서 상태를 직접 확인하세요.")
    token = fingerprint(data, image_path)
    if approval != "제출 " + token[:12]:
        raise ValueError("최종 제출 승인 문구가 현재 내용 및 이미지와 일치하지 않습니다.")
    journal.parent.mkdir(parents=True, exist_ok=True)
    with journal.open("x", encoding="utf-8") as out:
        json.dump({"status": "submitting", "fingerprint": token}, out)
    try:
        await adapter.click_submit_once()
    except Exception:
        # The owner says they did not press submit, so nothing was sent: remove the record rather than leave an
        # 'unknown' attempt that would block every later run.
        journal.unlink(missing_ok=True)
        raise RuntimeError("최종 제출을 누르지 않았습니다. 시도 기록을 남기지 않았으니 다시 실행할 수 있습니다.") from None
    try:
        result = await adapter.check_receipt()
        status = "review_pending" if result is True else "unknown"
    except Exception:
        status = "unknown"
    journal.write_text(json.dumps({"status": status, "fingerprint": token}), encoding="utf-8")
    return status


class SkyvernLiveAdapter:
    def __init__(self, page, guard=None):
        self.page = page
        self.guard = guard

    def _check(self):
        if self.guard is not None:
            self.guard.check()

    async def _select(self, prompt, value, missed):
        """Pick a dropdown option with Skyvern's dropdown action; on failure keep going and list it for the owner."""
        try:
            await self.page.select_option(prompt=prompt, value=value)
        except Exception as exc:
            missed.append((prompt, value))
            print(f"  선택하지 못했습니다({type(exc).__name__}): {prompt} → '{value}'")
        self._check()

    async def fill_and_review(self, data, image_path):
        page = self.page
        # Skyvern prompts target visible labels; each operation is followed by a
        # full manual review because the site's actual DOM is not a stable API.
        await page.fill(prompt="기본 정보의 제목 입력칸", value=data["service_title"])
        self._check()
        for key, label in (("service_description", "서비스 설명"), ("process", "서비스 제공 절차"), ("requirements", "의뢰인 준비사항")):
            await page.fill(prompt=label + " 리치 텍스트 입력 영역", value=data[key])
            self._check()
        missed = []
        await self._select("주요 특징의 모집 형태 드롭다운", data["recruitment_type"], missed)
        self._check()
        await self._select("지역의 진행 방식(온라인/오프라인) 선택", data["delivery_mode"], missed)
        await self._select("지역 목록 드롭다운", data["region_option"], missed)
        self._check()
        await page.act(prompt="가격 정보 탭을 열고 패키지로 설정이 켜져 있는지 확인하세요. 제출이나 저장은 하지 마세요.")
        self._check()
        for level in LEVELS:
            p = data["packages"][level]
            for key, label in (("title", "제목"), ("description", "설명"), ("price_krw_vat_included", "금액(VAT 포함)")):
                await page.fill(prompt=f"가격 정보의 {level} 패키지 {label} 입력칸", value=str(p[key]))
                self._check()
            # The options read with units on screen ('30일', '0회', '120분', '4회').
            for key, label, unit in (("work_days", "작업 기간", "일"), ("revision_count", "수정 횟수", "회"),
                                     ("minutes_per_session", "1회당 레슨시간 (분)", "분"), ("sessions", "레슨 횟수", "회")):
                await self._select(f"가격 정보 {level} 패키지 열의 '{label}' 드롭다운", f"{p[key]}{unit}", missed)
                self._check()
            for key, label in (("materials_included", "준비물 제공 포함"), ("classroom_included", "강의실 제공 포함")):
                await page.act(prompt=f"{level} 패키지의 '{label}' 체크박스를 {'체크' if p[key] else '체크 해제'}하세요.")
                self._check()
        await page.act(prompt="상세 정보 탭으로 이동하세요. 저장 또는 제출은 하지 마세요.")
        self._check()
        # The main image is attached by the account owner after unlocking: Kmong may upload a picked file at once,
        # and that upload is a write the locked guard blocks.
        print("값 입력을 마쳤습니다(저장·변경 요청 차단 중). 화면의 모든 항목, 계정, 카테고리와 오류 표시를 직접 대조하세요.")
        if missed:
            print(f"직접 선택해야 하는 칸 {len(missed)}개:")
            for prompt, value in missed:
                print(f"  - {prompt}: '{value}'")
        return missed

    async def click_submit_once(self):
        # The final submission is a human action: the program never clicks it, so an automated
        # agent cannot submit by mistake. The prompt only records that the person clicked once.
        answer = ask("브라우저에서 직접 최종 '제출하기' 버튼을 한 번만 누른 뒤 '클릭함' 입력 (누르지 않았으면 다른 값): ")
        if answer.strip() != "클릭함":
            raise RuntimeError("최종 제출을 누르지 않았습니다.")

    async def check_receipt(self):
        # A browser click or Skyvern completion is never evidence of acceptance. R05: draft listings
        # also appear in the '승인 전' tab, so that tab alone does not prove a review submission.
        answer = ask("크몽 서비스 관리 화면에서 이 공고의 상태가 '심사중'(임시저장 아님)인지 직접 확인했나요? "
                       "'승인 전' 탭에 보이는 것만으로는 부족합니다. 확인했으면 '심사중 확인' 입력: ")
        return answer.strip() == "심사중 확인"


async def open_edit_url(pw_page, url, wait_s=20):
    """Go to a listing edit URL without waiting for the full 'load' event, which Kmong may never fire."""
    try:
        await pw_page.goto(url, wait_until="domcontentloaded", timeout=30000)
    except Exception as exc:  # a redirect or a slow page; the URL check below decides
        print("  이동 중 알림:", type(exc).__name__)
    target = listing_id(url)
    for _ in range(wait_s * 2):
        if listing_id(pw_page.url) == target:
            return pw_page.url
        await asyncio.sleep(0.5)
    return pw_page.url


def all_tabs(pw_page):
    """Every open tab in every window of the browser the tool launched."""
    browser = pw_page.context.browser
    contexts = browser.contexts if browser is not None else [pw_page.context]
    return [tab for context in contexts for tab in context.pages]


async def browser_page_targets(pw_page):
    """URLs of every page target in the browser, including ones Playwright does not control (diagnostics only)."""
    try:
        cdp = await pw_page.context.browser.new_browser_cdp_session()
        infos = (await cdp.send("Target.getTargets"))["targetInfos"]
        await cdp.detach()
        return [t["url"] for t in infos if t.get("type") == "page"]
    except Exception:
        return []


async def wait_for_edit_tab(pw_page, timeout_s=900, poll_s=1.0, tabs_of=None, targets_of=None):
    """Watch every tab of the launched browser and return the listing edit tab as soon as one appears.

    Prints the tabs the tool can see whenever they change, plus browser tabs it cannot control, so a window the
    tool does not own is visible at once instead of failing silently. Returns None on timeout."""
    tabs_of = tabs_of or all_tabs
    targets_of = targets_of or browser_page_targets
    seen = None
    for _ in range(int(timeout_s / poll_s)):
        tabs = tabs_of(pw_page)
        urls = [t.url for t in tabs]
        if urls != seen:
            seen = urls
            print("  도구가 보는 탭:", ", ".join(u.split("?")[0] for u in urls) or "(없음)")
            hidden = [u for u in await targets_of(pw_page) if u not in urls]
            if hidden:
                print("  도구가 조작할 수 없는 탭:", ", ".join(u.split("?")[0] for u in hidden))
        try:
            return pick_edit_tab(tabs)
        except RuntimeError as problem:
            if "여러 개" in str(problem):
                print(" ", problem)
        await asyncio.sleep(poll_s)
    return None


def ask(prompt):
    """input() whose question is printed on its own line first, so it shows even when output goes through Tee-Object."""
    print(prompt.rstrip(), flush=True)
    return input("> ")


def explain_failure(exc):
    """A Korean, actionable message for an error raised while Skyvern drives the page."""
    text = f"{type(exc).__name__}: {exc}"
    low = text.lower()
    if "expired" in low or "invalid_api_key" in low or "incorrect api key" in low or "401" in low             or "authenticationerror" in low:
        return ("AI 키 문제입니다. OpenAI/Anthropic 키가 만료됐거나 올바르지 않습니다. 새 키를 만들어 "
                "~/.env의 OPENAI_API_KEY(또는 ANTHROPIC_API_KEY)를 바꾼 뒤 다시 실행하세요.")
    if "insufficient_quota" in low or "billing" in low or "429" in low or "ratelimit" in low:
        return "AI 사용량이나 결제 한도 문제입니다. AI 서비스의 결제 수단·크레딧·사용 한도를 확인한 뒤 다시 실행하세요."
    if "timeout" in low or "connecterror" in low or "connection" in low:
        return "네트워크 또는 응답 지연 문제입니다. 인터넷 연결을 확인하고 다시 실행하세요."
    return f"자동 입력 중 오류가 났습니다({text[:200]}). 화면과 data/fill_run.log를 확인하세요."


def check_llm_key(settings, get=None):
    """Ask the AI provider whether the key works before opening the browser, so an expired key fails before login."""
    if get is None:
        import httpx
        get = lambda url, headers: httpx.get(url, headers=headers, timeout=20)  # noqa: E731
    if settings.get("ENABLE_OPENAI"):
        url, headers = "https://api.openai.com/v1/models", {"Authorization": f"Bearer {settings['OPENAI_API_KEY']}"}
    else:
        url, headers = "https://api.anthropic.com/v1/models", {"x-api-key": settings["ANTHROPIC_API_KEY"],
                                                             "anthropic-version": "2023-06-01"}
    try:
        response = get(url, headers)
    except Exception as exc:
        raise RuntimeError(explain_failure(exc)) from None
    if response.status_code in (401, 403):
        raise RuntimeError(explain_failure(Exception(f"401 {response.text[:200]}")))
    if response.status_code == 429:
        raise RuntimeError(explain_failure(Exception("429 rate limit / quota")))
    if response.status_code >= 400:
        raise RuntimeError(f"AI 서비스가 키 확인 요청을 거절했습니다(HTTP {response.status_code}).")
    print("AI 키 확인 완료.")


def confirm_missed(missed, command, asker=None):
    """Never let fields the tool could not fill slip past unnoticed into a submission."""
    if not missed:
        return
    asker = asker or ask
    print(f"자동으로 채우지 못한 칸 {len(missed)}개:", flush=True)
    for label, value in missed:
        print(f"  - {label}: '{value}'", flush=True)
    if command != "submit":
        return
    answer = asker("위 칸을 계정 소유자가 화면에서 직접 입력·선택해 모두 채웠으면 '확인함' 입력").strip()
    if answer != "확인함":
        raise RuntimeError(f"직접 입력이 필요한 칸 {len(missed)}개가 남아 제출을 중단했습니다.")


def read_account_name(html):
    """The signed-in Kmong username, read from the ``"user":{...}`` object of the page's own state.

    Any other username on the page (a reviewer, another seller) is ignored: only the username inside the signed-in
    user object counts, so the account check cannot be satisfied by whichever name appears first.
    """
    match = re.search(r'\\?"user\\?"\s*:\s*\{(?:(?!\}).){0,400}?\\?"username\\?"\s*:\s*\\?"([^"\\]{1,40})\\?"',
                      html or "", re.S)
    return match.group(1) if match else None


def needs_detail_address(data):
    """True when the lesson is offline and no real 상세주소 is in the listing."""
    address = data.get("detail_address")
    return data.get("delivery_mode") == "오프라인" and (
        not isinstance(address, str) or not address.strip() or any(w in address for w in PLACEHOLDER_WORDS))


def collect_detail_address(data, asker=None):
    """Ask the account owner for the offline 상세주소 (shown publicly on Kmong) when the listing has none."""
    if not needs_detail_address(data):
        return
    asker = asker or ask
    for _ in range(3):
        address = asker("오프라인 수업의 상세주소를 입력하세요(크몽 상품 화면에 공개됩니다. "
                        "예: 서울대입구역 인근 작업실, 정확한 위치는 예약 후 안내)").strip()
        if address and not any(w in address for w in PLACEHOLDER_WORDS) and len(address) <= 200:
            data["detail_address"] = address
            print("상세주소:", address)
            return
        print("상세주소를 1~200자로 입력해 주세요.")
    raise ValueError("상세주소를 입력받지 못했습니다.")


BROWSER_PROFILE = Path(__file__).resolve().parent / "data" / "browser-profile"


class _PlainPage:
    """A Playwright page with the few members the runner uses from Skyvern's page."""

    def __init__(self, page):
        self.page = page

    @property
    def url(self):
        return self.page.url

    async def goto(self, url):
        await self.page.goto(url, wait_until="domcontentloaded")


SKYVERN_DB = Path(__file__).resolve().parent / "data" / "skyvern.db"
LLM_PROVIDERS = {"ANTHROPIC_": ("ENABLE_ANTHROPIC", "ANTHROPIC_API_KEY"), "OPENAI_": ("ENABLE_OPENAI", "OPENAI_API_KEY")}


def skyvern_settings(env, db_path=SKYVERN_DB, seed=Path.home() / ".skyvern" / "data.db"):
    """Settings for Skyvern's local mode that avoid its in-memory database.

    In-memory mode shares one SQLite connection between concurrent tasks, so another task's rollback can wipe an
    uncommitted insert ('Could not refresh instance <WorkflowRunBlockModel>'). A file database gives each session its
    own connection. The file starts as a copy of the database `skyvern init` made, whose org matches SKYVERN_API_KEY.
    """
    llm_key = env.get("LLM_KEY", "")
    provider = next((v for k, v in LLM_PROVIDERS.items() if llm_key.startswith(k)), None)
    if provider is None or not env.get(provider[1]):
        raise RuntimeError("Skyvern이 화면을 읽을 AI 모델 설정이 없습니다. 예: $env:LLM_KEY='ANTHROPIC_CLAUDE5.5_SONNET'; "
                           "$env:ANTHROPIC_API_KEY='sk-ant-...' (또는 LLM_KEY='OPENAI_GPT5_5'와 OPENAI_API_KEY).")
    if not env.get("SKYVERN_API_KEY"):
        raise RuntimeError("SKYVERN_API_KEY가 없습니다. skyvern init으로 만든 키를 환경 변수나 ~/.env에 두세요.")
    if not db_path.exists():
        if not seed.exists():
            raise RuntimeError(f"Skyvern 기본 데이터베이스가 없습니다: {seed}. skyvern init을 먼저 실행하세요.")
        db_path.parent.mkdir(parents=True, exist_ok=True)
        for suffix in ("", "-wal", "-shm"):
            if Path(str(seed) + suffix).exists():
                shutil.copyfile(str(seed) + suffix, str(db_path) + suffix)
    return {"DATABASE_STRING": "sqlite+aiosqlite:///" + db_path.as_posix(), "LLM_KEY": llm_key, provider[0]: True,
            provider[1]: env[provider[1]], "SKYVERN_API_KEY": env["SKYVERN_API_KEY"]}


async def run(args):
    listing_path = Path(args.listing)
    if not listing_path.is_file():
        raise ValueError(
            f"입력 파일이 없습니다: {listing_path}. "
            "먼저 Copy-Item .\\live_listing.example.json .\\data\\live_listing.json 으로 예시를 복사하고 실제 값으로 수정하세요."
        )
    data = json.loads(listing_path.read_text(encoding="utf-8"))
    image_path = Path(args.image).resolve()
    if args.command != "validate":
        collect_detail_address(data)  # asked from the account owner at run time, before the fingerprint
    errors = validate(data, image_path)
    if args.command == "validate" and needs_detail_address(data):
        errors = [e for e in errors if not e.startswith("detail_address")]
        print("오프라인 상세주소는 fill/submit 실행 때 입력받습니다.")
    if errors:
        raise ValueError("입력 검증 실패: " + ", ".join(errors))
    token = fingerprint(data, image_path)
    print("검증 통과. 내용/이미지 지문:", token[:12])
    if args.command == "validate":
        return
    if os.environ.get("KMONG_LIVE_ENABLED") != "1":
        raise RuntimeError("실제 사이트 실행이 꺼져 있습니다. 팀 실험 범위와 플랫폼 허용 경로를 확인한 뒤 KMONG_LIVE_ENABLED=1로 설정하세요.")
    if args.command == "submit" and os.environ.get("KMONG_SUBMIT_ENABLED") != "1":
        raise RuntimeError("최종 제출 기능이 꺼져 있습니다.")
    journal = Path(args.journal).resolve()
    if args.command == "submit" and journal.exists():
        raise RuntimeError("기존 제출 시도가 있습니다. 먼저 크몽에서 실제 상태를 확인하세요.")
    closers = []
    try:
        if args.engine == "skyvern":
            from dotenv import dotenv_values
            env = {**dotenv_values(Path.home() / ".env"), **os.environ}
            settings = skyvern_settings(env)
            check_llm_key(settings)
            # Skyvern registers its LLM models when it is first imported, from the environment, so the provider switch
            # and key must be in os.environ before the import; passing them only as settings leaves them unregistered.
            os.environ.update({k: ("true" if v is True else str(v)) for k, v in settings.items() if k != "DATABASE_STRING"})
            from skyvern import Skyvern
            from skyvern.library.skyvern_browser_page import SkyvernBrowserPage
            client = Skyvern.local(use_in_memory_db=False, settings=settings)
            closers.append(client.aclose)
            browser = await client.launch_local_browser(headless=False)
            page = await browser.new_page()
            wrap = lambda tab: SkyvernBrowserPage(browser, tab)  # noqa: E731
        else:  # default: plain Playwright with the selectors read from the edit page, no AI
            from playwright.async_api import async_playwright
            driver = await async_playwright().start()
            closers.append(driver.stop)
            context = await driver.chromium.launch_persistent_context(
                str(BROWSER_PROFILE), headless=False, locale="ko-KR", viewport={"width": 1400, "height": 900},
                service_workers="block")  # a service worker's requests bypass the write guard's routing
            closers.insert(0, context.close)
            page = _PlainPage(context.pages[0] if context.pages else await context.new_page())
            wrap = _PlainPage
        await page.goto("https://kmong.com/")
        print("방금 열린 브라우저 창에서 로그인하고 상품 편집 화면을 여세요. 편집 화면이 보이면 자동으로 시작합니다(최대 15분).")
        tab = await wait_for_edit_tab(page.page)
        if tab is None:
            # The edit page never appeared in this browser. Go there in this window instead.
            typed = ask("이 브라우저에서 편집 화면을 찾지 못했습니다. 크몽 공고 편집 주소"
                          "(https://kmong.com/my-gigs/edit/번호...)를 붙여넣고 Enter: ").strip()
            if not listing_id(typed):
                raise RuntimeError(f"크몽 공고 편집 주소가 아닙니다: {typed}") from None
            print("  편집 화면으로 이동하는 중입니다(최대 50초)...")
            await open_edit_url(page.page, typed)
            if listing_id(page.url) != listing_id(typed):
                raise RuntimeError(f"편집 화면으로 이동하지 못하고 {page.url} 로 돌아왔습니다. "
                                   "도구가 띄운 브라우저 창에서 이 상품을 가진 계정으로 로그인했는지 확인하세요"
                                   "(평소 쓰는 크롬과 로그인이 따로입니다).") from None
            tab = page.page
        if tab is not page.page:
            await tab.bring_to_front()
            page = wrap(tab)
            print("새 탭의 편집 화면을 사용합니다:", tab.url)
        if not safe_kmong_page(page.url) or not listing_id(page.url):
            raise RuntimeError(f"예상한 크몽 공고 편집 화면이 아닙니다(현재 주소: {page.url}).")
        guard = WriteGuard(listing_id(page.url))
        await guard.install(page.page.context, page.page)  # from here every save/submit request is aborted until unlock
        print("상품", guard.pinned_id, "고정, 저장·변경 요청 차단을 시작했습니다.")
        account = read_account_name(await page.page.content())
        if account is None:
            account = ask("화면에서 계정 이름을 찾지 못했습니다. 현재 화면의 계정 표시명을 입력하세요: ").strip()
        if account != data["expected_account"]:
            raise RuntimeError(f"승인된 계정({data['expected_account']})과 현재 로그인 계정({account})이 다릅니다.")
        print("계정 확인:", account)
        if args.engine == "skyvern":  # the Playwright adapter checks the category on the page itself
            category = ask("현재 화면에 '취미 레슨 > 보컬·랩 레슨 > 랩 레슨'이 표시되면 동일 문구를 입력하세요: ").strip()
            if category != "취미 레슨 > 보컬·랩 레슨 > 랩 레슨":
                raise RuntimeError("승인된 카테고리와 다릅니다.")
        if args.engine == "skyvern":
            adapter = SkyvernLiveAdapter(page, guard)
        else:
            from kmong_playwright import PlaywrightKmongAdapter
            adapter = PlaywrightKmongAdapter(page.page, guard)
        try:
            missed = await adapter.fill_and_review(data, image_path)
        except RuntimeError:
            raise
        except Exception as exc:
            message = explain_failure(exc)
            print("오류:", message, flush=True)
            ask("브라우저 화면을 확인한 뒤 Enter를 누르면 닫힙니다(저장·제출 요청은 차단 중이었습니다).")
            raise RuntimeError(message) from None
        guard.check()
        print("차단한 저장·변경 요청:", len(guard.blocked), "건", guard.blocked[:10])
        confirm_missed(missed or [], args.command)
        if args.command == "fill":
            ask("검토 후 Enter를 누르면 브라우저가 닫힙니다. 저장·제출 요청은 모두 차단했습니다: ")
            return
        review = ask("계정 소유자가 모든 필드·선택값·가격을 화면에서 대조했고 오류가 없으면 '화면 확인' 입력: ")
        if review != "화면 확인":
            raise RuntimeError("화면 대조가 완료되지 않아 제출을 중단했습니다.")
        guard.unlock()
        print("차단을 해제했습니다. 이제부터의 저장·제출은 계정 소유자의 직접 조작입니다.")
        image = ask(f"계정 소유자가 대표 이미지 {image_path.name}을(를) 직접 첨부하고 썸네일을 확인했으면 '이미지 확인' 입력: ")
        if image.strip() != "이미지 확인":
            raise RuntimeError("대표 이미지 확인이 완료되지 않아 제출을 중단했습니다.")
        # The approval phrase's fingerprint covers --image, so the attached file must be that same file.
        from kmong_playwright import attached_image_names
        attached = await attached_image_names(page.page)
        if attached and image_path.name not in attached:
            raise RuntimeError(f"첨부된 이미지({', '.join(attached)})가 검증·지문 대상인 {image_path.name}과 "
                               "다릅니다. 같은 파일을 첨부한 뒤 다시 실행하세요.")
        if not attached:
            print(f"알림: 첨부 파일명을 화면에서 읽지 못했습니다. 승인 문구의 지문은 {image_path.name}을 가리키므로, "
                  "실제 첨부된 이미지가 같은 파일인지 계정 소유자가 직접 확인해야 합니다.", flush=True)
        guard.check()
        confirmation = ask("이 공고를 지금 심사 접수하려면 '제출 " + token[:12] + "' 입력: ")
        print("결과:", await verified_submit(adapter, data, image_path, confirmation, journal))
        ask("상태 확인 후 Enter를 누르면 브라우저가 닫힙니다: ")
    finally:
        for close in closers:
            try:
                await close()
            except Exception:
                pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("validate", "fill", "submit"))
    parser.add_argument("--listing", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--journal", default="data/live_submit_attempt.json")
    parser.add_argument("--engine", choices=("playwright", "skyvern"), default="playwright",
                        help="playwright: 읽어 둔 화면 구조로 직접 입력(기본, AI 없음) / skyvern: AI가 화면을 보고 입력")
    try:
        asyncio.run(run(parser.parse_args()))
    except (ValueError, RuntimeError) as exc:
        parser.exit(2, f"오류: {exc}\n")

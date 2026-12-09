import asyncio
import json
from pathlib import Path

from PIL import Image

from live_kmong import fingerprint, safe_kmong_page, validate, verified_submit


def fixture(tmp_path):
    data = json.loads(Path(__file__).with_name("live_listing.example.json").read_text(encoding="utf-8"))
    data.update(expected_account="강사", content_approved=True, image_rights_confirmed=True,
                service_title="실제 랩 레슨 서비스 제목입니다", service_description="실제 수업 내용입니다. " * 12,
                process="실제 수업 절차입니다. " * 8, requirements="실제 수업 준비사항입니다. " * 8,
                recruitment_type="개인 수업")
    for p in data["packages"].values():
        p.update(title="랩 레슨 과정", description="수업 4회 제공", price_krw_vat_included=100000, work_days=4, minutes_per_session=90, sessions=4)
    image = tmp_path / "cover.png"
    Image.new("RGB", (652, 488), "blue").save(image)
    return data, image


def test_validate_requires_complete_real_values(tmp_path):
    data, image = fixture(tmp_path)
    assert validate(data, image) == []
    data["packages"]["STANDARD"]["price_krw_vat_included"] = 0
    data["image_rights_confirmed"] = False
    assert "STANDARD.price_krw_vat_included" in validate(data, image)
    assert "content_or_image_approval" in validate(data, image)


def test_host_and_edit_path_only():
    assert safe_kmong_page("https://kmong.com/my-gigs/edit/123")
    assert not safe_kmong_page("https://kmong.com.evil.test/my-gigs/edit/123")
    assert not safe_kmong_page("http://kmong.com/my-gigs/edit/123")
    assert not safe_kmong_page("https://kmong.com/")


class Adapter:
    def __init__(self, receipt):
        self.calls = 0
        self.receipt = receipt

    async def click_submit_once(self):
        self.calls += 1

    async def check_receipt(self):
        if isinstance(self.receipt, Exception):
            raise self.receipt
        return self.receipt


def test_submit_requires_current_approval_and_no_retry(tmp_path):
    data, image = fixture(tmp_path)
    adapter = Adapter(True)
    journal = tmp_path / "attempt.json"
    token = fingerprint(data, image)
    try:
        asyncio.run(verified_submit(adapter, data, image, "제출 wrong", journal))
    except ValueError:
        pass
    else:
        assert False
    assert adapter.calls == 0
    status = asyncio.run(verified_submit(adapter, data, image, "제출 " + token[:12], journal))
    assert status == "review_pending" and adapter.calls == 1
    try:
        asyncio.run(verified_submit(adapter, data, image, "제출 " + token[:12], journal))
    except RuntimeError:
        pass
    else:
        assert False
    assert adapter.calls == 1


def test_uncertain_receipt_stays_unknown(tmp_path):
    data, image = fixture(tmp_path)
    adapter = Adapter(TimeoutError())
    journal = tmp_path / "attempt.json"
    status = asyncio.run(verified_submit(adapter, data, image, "제출 " + fingerprint(data, image)[:12], journal))
    assert status == "unknown" and adapter.calls == 1
    assert json.loads(journal.read_text())["status"] == "unknown"


def test_placeholder_text_is_rejected(tmp_path):
    data, image = fixture(tmp_path)
    data["service_title"] = "실제 제공하는 랩 레슨 제목으로 교체"
    data["process"] = "강사가 확인한 실제 수업 절차로 교체하세요. " * 4
    errors = validate(data, image)
    assert "service_title_placeholder" in errors and "process_placeholder" in errors


def test_title_characters_follow_observed_hint(tmp_path):
    # R05 DEC2-K: the live title hint lists ': + - # / . ( )'; saving a colon is still unverified.
    data, image = fixture(tmp_path)
    data["service_title"] = "처음 시작하는 랩 1:1 레슨 (온라인)"
    assert validate(data, image) == []
    data["service_title"] = "처음 시작하는 랩 레슨입니다!"
    assert "service_title_characters" in validate(data, image)


def test_package_price_minimum_and_unit(tmp_path):
    # R05: VAT included, at least 5,000 won, in 1,000 won steps.
    data, image = fixture(tmp_path)
    data["packages"]["STANDARD"]["price_krw_vat_included"] = 4000
    data["packages"]["DELUXE"]["price_krw_vat_included"] = 100500
    errors = validate(data, image)
    assert "STANDARD.price_krw_vat_included" in errors and "DELUXE.price_krw_vat_included" in errors


def test_final_submit_is_clicked_by_the_human(monkeypatch):
    from live_kmong import SkyvernLiveAdapter

    class Page:
        clicked = False

        async def click(self, **_):
            Page.clicked = True

    answers = iter(["클릭함", "아니오"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))
    adapter = SkyvernLiveAdapter(Page())
    asyncio.run(adapter.click_submit_once())
    assert Page.clicked is False
    monkeypatch.setattr("builtins.input", lambda _prompt: "아니오")
    try:
        asyncio.run(adapter.click_submit_once())
    except RuntimeError:
        pass
    else:
        assert False


def test_receipt_needs_review_status_not_only_the_before_approval_tab(monkeypatch):
    from live_kmong import SkyvernLiveAdapter
    monkeypatch.setattr("builtins.input", lambda _prompt: "승인 전")
    assert asyncio.run(SkyvernLiveAdapter(object()).check_receipt()) is False
    monkeypatch.setattr("builtins.input", lambda _prompt: "심사중 확인")
    assert asyncio.run(SkyvernLiveAdapter(object()).check_receipt()) is True


def test_fill_stops_at_the_first_step_after_leaving_the_listing(tmp_path):
    from live_guard import WriteGuard
    from live_kmong import SkyvernLiveAdapter
    data, image = fixture(tmp_path)

    class Page:
        steps = 0

        async def fill(self, **_):
            Page.steps += 1

        async def act(self, **_):
            Page.steps += 1

    guard = WriteGuard("123")
    guard.violation = "https://kmong.com/my-gigs/edit/999"
    try:
        asyncio.run(SkyvernLiveAdapter(Page(), guard).fill_and_review(data, image))
    except RuntimeError:
        pass
    else:
        assert False
    assert Page.steps == 1


def test_skyvern_settings_use_a_file_db_and_require_an_llm_key(tmp_path):
    from live_kmong import skyvern_settings
    seed = tmp_path / "seed.db"
    seed.write_bytes(b"seed")
    db = tmp_path / "data" / "skyvern.db"
    base = {"SKYVERN_API_KEY": "k"}
    for env in (base, {**base, "LLM_KEY": "ANTHROPIC_CLAUDE5.5_SONNET"}, {**base, "LLM_KEY": "X", "OPENAI_API_KEY": "o"}):
        try:
            skyvern_settings(env, db, seed)
        except RuntimeError:
            pass
        else:
            assert False, env
    s = skyvern_settings({**base, "LLM_KEY": "ANTHROPIC_CLAUDE5.5_SONNET", "ANTHROPIC_API_KEY": "a"}, db, seed)
    assert s["DATABASE_STRING"].startswith("sqlite+aiosqlite:///") and s["DATABASE_STRING"].endswith("data/skyvern.db")
    assert s["ENABLE_ANTHROPIC"] is True and db.read_bytes() == b"seed"
    db.write_bytes(b"used")
    skyvern_settings({**base, "LLM_KEY": "OPENAI_GPT5_5", "OPENAI_API_KEY": "o"}, db, seed)
    assert db.read_bytes() == b"used"  # an existing file database is kept


def test_dropdowns_use_units_and_a_failed_one_does_not_stop_the_fill(tmp_path):
    from live_guard import WriteGuard
    from live_kmong import SkyvernLiveAdapter
    data, image = fixture(tmp_path)

    class Page:
        selected = []

        async def fill(self, **_):
            pass

        async def act(self, **_):
            pass

        async def select_option(self, prompt, value):
            if "DELUXE" in prompt and "작업 기간" in prompt:
                raise TimeoutError("not found")
            Page.selected.append((prompt, value))

    missed = asyncio.run(SkyvernLiveAdapter(Page(), WriteGuard("123")).fill_and_review(data, image))
    assert len(Page.selected) + len(missed) == 3 + 3 * 4
    assert missed == [("가격 정보 DELUXE 패키지 열의 '작업 기간' 드롭다운", "4일")]
    values = [v for _, v in Page.selected]
    assert "90분" in values and "4회" in values and "개인 수업" in values


def test_wait_for_edit_tab_starts_when_the_edit_page_appears(capsys):
    from live_kmong import wait_for_edit_tab

    class Tab:
        def __init__(self, url):
            self.url = url

    frames = iter([[Tab("about:blank")], [Tab("https://kmong.com/")],
                   [Tab("https://kmong.com/"), Tab("https://kmong.com/my-gigs/edit/892541?rootCategoryId=15")]])
    state = {"tabs": None}

    def tabs_of(_):
        state["tabs"] = next(frames, state["tabs"])
        return state["tabs"]

    async def targets_of(_):
        return [t.url for t in state["tabs"]] + ["https://kmong.com/other-window"]

    tab = asyncio.run(wait_for_edit_tab(None, timeout_s=5, poll_s=0.01, tabs_of=tabs_of, targets_of=targets_of))
    assert tab.url.startswith("https://kmong.com/my-gigs/edit/892541")
    out = capsys.readouterr().out
    assert "도구가 보는 탭: about:blank" in out and "도구가 조작할 수 없는 탭: https://kmong.com/other-window" in out


def test_wait_for_edit_tab_times_out_without_an_edit_page():
    from live_kmong import wait_for_edit_tab

    class Tab:
        url = "https://kmong.com/"

    async def none(_):
        return []
    assert asyncio.run(wait_for_edit_tab(None, timeout_s=0.05, poll_s=0.01, tabs_of=lambda _: [Tab()], targets_of=none)) is None


def test_explain_failure_names_the_ai_key_problem():
    from live_kmong import explain_failure
    expired = Exception("litellm.BadRequestError: OpenAIException - Your API key has expired. Create a new API key")
    assert explain_failure(expired).startswith("AI 키 문제")
    assert explain_failure(Exception("Error code: 429 insufficient_quota")).startswith("AI 사용량")
    assert explain_failure(TimeoutError("timed out")).startswith("네트워크")
    assert explain_failure(ValueError("something else")).startswith("자동 입력 중 오류")


def test_check_llm_key_stops_before_the_browser_on_an_expired_key():
    from live_kmong import check_llm_key

    class R:
        def __init__(self, code):
            self.status_code, self.text = code, '{"error": {"message": "Your API key has expired."}}'

    calls = []
    settings = {"ENABLE_OPENAI": True, "OPENAI_API_KEY": "sk-test"}
    check_llm_key(settings, get=lambda url, headers: calls.append((url, headers)) or R(200))
    assert calls[0][0] == "https://api.openai.com/v1/models" and calls[0][1]["Authorization"] == "Bearer sk-test"
    for code, start in ((401, "AI 키 문제"), (429, "AI 사용량")):
        try:
            check_llm_key(settings, get=lambda url, headers: R(code))
        except RuntimeError as exc:
            assert str(exc).startswith(start)
        else:
            assert False
    anthropic = []
    check_llm_key({"ENABLE_ANTHROPIC": True, "ANTHROPIC_API_KEY": "a"}, get=lambda u, h: anthropic.append(h) or R(200))
    assert anthropic[0]["x-api-key"] == "a"


def test_ask_prints_the_question_on_its_own_line(monkeypatch, capsys):
    from live_kmong import ask
    monkeypatch.setattr("builtins.input", lambda prompt="": "제이슨옥")
    assert ask("현재 화면의 계정 표시명을 입력하세요: ") == "제이슨옥"
    assert capsys.readouterr().out == "현재 화면의 계정 표시명을 입력하세요:\n"


def test_offline_requires_a_real_detail_address(tmp_path):
    data, image = fixture(tmp_path)
    data.update(delivery_mode="오프라인", region_option="서울 관악구")
    data.pop("detail_address", None)
    assert "detail_address" in validate(data, image)
    data["detail_address"] = "실제 상세주소로 교체"
    assert "detail_address_placeholder" in validate(data, image)
    data["detail_address"] = "서울대입구역 인근 작업실"
    assert validate(data, image) == []


def test_detail_address_is_asked_from_the_owner_when_missing(tmp_path):
    from live_kmong import collect_detail_address, fingerprint
    data, image = fixture(tmp_path)
    data.update(delivery_mode="오프라인", region_option="서울 관악구")
    before = fingerprint(data, image)
    answers = iter(["", "실제 상세주소로 교체", "서울대입구역 인근 작업실"])
    collect_detail_address(data, asker=lambda _q: next(answers))
    assert data["detail_address"] == "서울대입구역 인근 작업실"
    assert validate(data, image) == [] and fingerprint(data, image) != before  # the address is covered
    online, _ = fixture(tmp_path)
    collect_detail_address(online, asker=lambda _q: (_ for _ in ()).throw(AssertionError("asked")))
    try:
        collect_detail_address({"delivery_mode": "오프라인"}, asker=lambda _q: "")
    except ValueError:
        pass
    else:
        assert False


def test_read_account_name_from_the_embedded_page_data():
    from live_kmong import read_account_name
    escaped = r'{\"isSeller\":true,\"user\":{\"USERID\":1,\"email\":\"a@b.c\",\"username\":\"제이슨옥\",\"fullname\":\"x\"}}'
    assert read_account_name(escaped) == "제이슨옥"
    assert read_account_name('{"user": {"username": "강사A"}}') == "강사A"
    assert read_account_name("<html>no user</html>") is None


def test_title_with_a_trailing_newline_is_rejected(tmp_path):
    data, image = fixture(tmp_path)
    data["service_title"] = "처음 시작하는 랩 레슨 기초반\n"
    assert "service_title_characters" in validate(data, image)


def test_account_name_comes_from_the_signed_in_user_not_any_username():
    from live_kmong import read_account_name
    page = (r'{\"reviews\":[{\"username\":\"다른사람\"}],'
            r'\"isSeller\":true,\"user\":{\"USERID\":1,\"username\":\"제이슨옥\",\"fullname\":\"x\"}}')
    assert read_account_name(page) == "제이슨옥"
    assert read_account_name('{"user": {"username": "강사A"}}') == "강사A"
    assert read_account_name('{"reviews":[{"username":"남"}]}') is None


def test_not_clicking_submit_does_not_block_later_attempts(tmp_path):
    from live_kmong import SkyvernLiveAdapter, verified_submit, fingerprint
    data, image = fixture(tmp_path)
    journal = tmp_path / "attempt.json"
    token = "제출 " + fingerprint(data, image)[:12]

    class Page:
        clicked = False

        async def click(self, **_):
            Page.clicked = True

    adapter = SkyvernLiveAdapter(Page())
    import live_kmong
    live_kmong.ask = lambda _p: "아직"
    try:
        asyncio.run(verified_submit(adapter, data, image, token, journal))
    except RuntimeError as exc:
        assert "누르지 않" in str(exc)
    else:
        assert False, "제출하지 않았는데 통과"
    assert not journal.exists(), "제출하지 않았는데 시도 기록이 남음"
    live_kmong.ask = lambda _p: "클릭함"
    assert asyncio.run(verified_submit(adapter, data, image, token, journal)) in ("review_pending", "unknown")


def test_edit_page_check_matches_the_listing_id_rule():
    from live_guard import listing_id
    from live_kmong import safe_kmong_page
    for url in ("https://kmong.com/my-gigs/edit/892541?a=1", "https://www.kmong.com/my-gigs/edit/892541"):
        assert bool(safe_kmong_page(url)) == bool(listing_id(url)), url
    for bad in ("http://kmong.com/my-gigs/edit/1", "https://kmong.com.evil.test/my-gigs/edit/1",
                "https://kmong.com/my-gigs"):
        assert not safe_kmong_page(bad) and not listing_id(bad), bad


def test_submit_is_blocked_when_fields_were_left_unfilled():
    from live_kmong import confirm_missed
    import live_kmong
    live_kmong.ask = lambda _p: "그래도 제출"
    try:
        confirm_missed([("지역 > 상세 지역", "서울대")], "submit")
    except RuntimeError as exc:
        assert "직접 입력" in str(exc)
    else:
        assert False, "미처리 칸이 있는데 제출로 넘어감"
    confirm_missed([], "submit")  # nothing missed: no question, no error
    live_kmong.ask = lambda _p: "확인함"
    confirm_missed([("지역 > 상세 지역", "서울대")], "submit")  # explicit confirmation continues


def test_browser_blocks_service_workers():
    import inspect
    import live_kmong
    import kmong_inspect
    for module in (live_kmong, kmong_inspect):
        source = inspect.getsource(module)
        start = source.index("launch_persistent_context")
        assert 'service_workers="block"' in source[start:start + 400], module.__name__

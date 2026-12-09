"""R04 실서버 대조 시험 (TASK-062 F3·F1): 강사가 승인하는 값과 실제 제출값이 같은지, 거부 사유 코드가 보이는지.

실제 내부 모듈(R03 서버 · R02 준비 · R05 Viewer/Runtime/Adapter)과 합성 크몽을 쓰며 MOCK 전용이다. R03 하네스
(tests/modules/app/e2e_kmong_scenarios.py)의 서버 기동·화면 조작 도우미를 그대로 쓰므로, 그 파일이 있는 R03 후보
체크아웃에 이 web/을 얹어 실행한다.

    cd product/lesson-registration
    uv run --locked --python 3.12 --group app --group remote --group verification --with jsonschema \
        python web/dev/e2e_review_values_r03.py

확인하는 것(화면 쪽만. 준비값·승인 기록·합성 접수값 사이의 일치 자체는 R03 KM-T05가 확인한다):
  F3-1 승인할 값 표와 요금제 표가 HTTP review.values와 같다(서버 순서, 출처 표시, 기간 '월'을 추정하지 않음)
  F3-2 서버 검토값이 없는 항목은 '입력값'으로 구분하고 경고한다(D1 안 A)
  F3-3 검토 뒤 다른 탭에서 준비값이 바뀌면 승인이 REVIEW_CHANGED로 막히고, 화면이 서버 값을 다시 읽어 바뀐 값과
       차이를 보여 주며 동의가 풀린다. 그동안 아무것도 실행·제출되지 않는다
  F3-4 다시 동의해 보낸 승인 요청의 digest·prep_token이 직전 서버 basis와 같다
  F3-5 승인 기록의 values·info_digest가 화면이 마지막으로 보여 준 검토값과 같고, 합성 크몽이 받은 요금제 금액이
       화면에 보인 금액과 같다
  F1   크몽 명시 거부: 결과 화면 사유 상자에 VALIDATION_FAILED 코드와 문구가 보인다(낱말 검사가 아니라 코드 확인)
"""
import copy
import json
import os
from pathlib import Path
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "modules" / "app"))

RESULTS = []


def won(n):
    return f"{n:,}원"


def screen(page, V):
    """미리보기 카드에서 대조에 쓰는 값만 읽는다."""
    return page.evaluate("""(V) => {
      const q = (s) => document.querySelector(V + s);
      const rows = (s) => [...document.querySelectorAll(V + s)].map((tr) => [...tr.children].map((td) => td.textContent.trim()));
      return {
        pkgHead: q('[data-pkgs] thead')?.textContent || '',
        pkgs: rows('[data-pkgs] tbody tr'),
        pkgSrc: q('[data-pkg-src]')?.dataset.pkgSrc || null,
        valueRows: [...document.querySelectorAll(V + '[data-review-values] tbody tr')].map((tr) => [tr.dataset.src, tr.children[0].textContent.trim()]),
        gap: q('[data-review-gap]')?.textContent || '',
        diff: q('[data-review-diff]')?.textContent || '',
        notAccepted: q('[data-not-accepted]')?.dataset.notAccepted ?? null,
        agreed: !!q('[data-agree]')?.checked,
      };
    }""", V)


def packages_match(shown, packages):
    """화면 요금제 표(요금제·제목·총액·시간) = 서버 platform.packages (순서 그대로)."""
    if len(shown) != len(packages):
        return False
    for cells, p in zip(shown, packages):
        price = p["price"]
        if (cells[1] != p["title"] or not cells[2].startswith(won(price["amount"]))
                or cells[3] != f"{price['minutes_per_session']}분 × {price['sessions']}회"):
            return False
    return True


def wait_review(sc, stack, work_id, not_digest, timeout=30):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        status, work = sc.api(stack, "GET", f"/v1/works/{work_id}")
        goal = work["goals"][0]
        basis = goal["review"].get("basis") or {}
        if status == 200 and goal["review"].get("ready") and basis.get("info_digest") != not_digest:
            return work
        time.sleep(0.5)
    raise AssertionError("서버 검토값이 바뀌지 않았습니다")


def f3(sc, browser, stack, pos):
    V = sc.V
    sent, answered = [], []
    page = sc.new_page(browser, stack, [])
    page.on("request", lambda r: sent.append(json.loads(r.post_data))
            if r.method == "POST" and r.url.endswith("/acceptance") else None)
    page.on("response", lambda r: answered.append(r.status)
            if r.request.method == "POST" and r.url.endswith("/acceptance") else None)
    before = stack.site.submissions
    old_receipts = {r["id"] for group in stack.site.receipts.values() for r in group}
    sc.reach_review(page, stack, pos, retain_auth=True)
    work_id, _ = sc.latest_goal()
    status, work = sc.api(stack, "GET", f"/v1/works/{work_id}")
    goal = work["goals"][0]
    goal_id, review1 = goal["item"]["goal_id"], goal["review"]
    page.wait_for_selector(V + "[data-review-values]")
    s1 = screen(page, V)
    packages1 = next(v for v in review1["values"] if v["field_key"] == "platform.packages")["value"]
    server_rows = [r for r in s1["valueRows"] if r[0] == "server"]
    input_rows = [r for r in s1["valueRows"] if r[0] == "input"]
    c1 = (packages_match(s1["pkgs"], packages1) and s1["pkgSrc"] == "server" and "월" not in s1["pkgHead"]
          and len(server_rows) == len(review1["values"]))
    c2 = bool(input_rows) and all(label in s1["gap"] for _, label in input_rows)

    # 다른 탭에서 첫 요금제 금액을 바꾼다(R04 화면과 같은 PATCH 형식, 바꾼 항목만 보냄).
    selection = sc.db("SELECT selection FROM works WHERE work_id=%s", (work_id,))[0][0]
    answers = next(g for g in selection["goals"] if g["goal_id"] == goal_id)["prep"]["answers"]
    changed = copy.deepcopy(answers["platform.packages"]["value"])
    changed[0]["amount_vat_included_krw"] += 10000
    new_amount = changed[0]["amount_vat_included_krw"]
    status, _ = sc.api(stack, "PATCH", f"/v1/works/{work_id}", body={
        "expected_selection_change_no": work["selection_change_no"], "request_key": "r04-f3-other-tab",
        "edits": [{"action": "CHANGE", "goal_id": goal_id, "prep_token": goal["prep_token"],
                   "answers": {"platform.packages": {"presence": "VALUE", "value": changed}}}]})
    assert status == 200, f"다른 탭 수정 PATCH 실패: {status}"
    work2 = wait_review(sc, stack, work_id, review1["basis"]["info_digest"])

    # 낡은 화면에서 승인 → 서버가 거절하고(선택 번호가 바뀌었으면 409 STALE_REVISION, 같으면 REVIEW_CHANGED)
    # 화면은 서버 값을 다시 읽어야 한다. 어느 쪽이든 승인되면 안 된다.
    page.click(V + "[data-agree]")
    page.click(V + '[data-act="submit"]')
    page.wait_for_selector(V + "[data-not-accepted]", timeout=20000)
    page.wait_for_function("(a) => [...document.querySelectorAll(a)].some((td) => td.textContent.startsWith(%s))"
                           % json.dumps(won(new_amount)), arg=V + "[data-pkgs] tbody td", timeout=10000)
    s2 = screen(page, V)
    _, nothing = sc.latest_goal()
    stale_body = sent[0]["goals"][0]
    c3 = (s2["notAccepted"] in ("STALE_REVISION", "REVIEW_CHANGED") and not s2["agreed"] and not nothing
          and stack.site.submissions == before and s2["pkgs"][0][2].startswith(won(new_amount))
          and won(new_amount).replace("원", "") .replace(",", "") in s2["diff"].replace(",", "")
          and stale_body["review_info_digest"] == review1["basis"]["info_digest"])

    # 바뀐 값을 확인하고 다시 동의 → 승인 요청은 직전 서버 basis를 그대로 실어야 한다.
    status, work3 = sc.api(stack, "GET", f"/v1/works/{work_id}")
    review3 = work3["goals"][0]["review"]
    shown_at_approval = screen(page, V)["pkgs"]
    # Pause periodic worker dispatch before accepting so the candidate server can restart between durable
    # acceptance and the first worker attempt. The same DPAPI directory and PostgreSQL state survive it.
    stack.stop()
    stack.start(interval=300)
    sc.approve_submit(page)
    stack.stop()
    stack.start(interval=0.5)
    body = sent[-1]["goals"][0]
    basis = review3["basis"]
    c4 = (len(sent) == 2 and body["review_scope_digest"] == basis["scope_digest"]
          and body.get("review_info_digest") == basis["info_digest"] and body.get("prep_token") == basis["prep_token"])

    ended = sc.wait_ended()
    approval = sc.db("SELECT accepted_inputs FROM works WHERE work_id=%s", (work_id,))[0][0][goal_id]
    receipts = [r for group in stack.site.receipts.values() for r in group if r["id"] not in old_receipts]
    got = {p["tier"]: p["amount_vat_included_krw"] for p in receipts[0]["values"]["packages"]} if len(receipts) == 1 else {}
    packages3 = next(v for v in review3["values"] if v["field_key"] == "platform.packages")["value"]
    c5 = (approval["values"] == review3["values"] and approval["info_digest"] == basis["info_digest"]
          and packages_match(shown_at_approval, packages3) and got.get(packages3[0]["key"]) == new_amount
          and ended.get("result") == "CONFIRMED" and stack.site.submissions - before == 1)
    note = (f"acceptance_http={answered} F3-1 table=server_values={c1} rows={s1['valueRows'][:1]}+{len(input_rows)} input | F3-2 gap_lists_inputs={c2} | "
            f"F3-3 not_accepted={s2['notAccepted']} agree_reset={not s2['agreed']} reloaded_amount={s2['pkgs'][0][2]} "
            f"diff_shown={bool(s2['diff'])} executed_before={bool(nothing)} | F3-4 digest_prep_token_equal={c4} | "
            f"F3-5 approval_values_equal={approval['values'] == review3['values']} receipt_amount={got.get(packages3[0]['key'])} "
            f"result={ended.get('result')} submitted={stack.site.submissions - before}")
    page.context.close()
    return ("PASS" if all((c1, c2, c3, c4, c5)) else "FAIL"), note


def f1(sc, browser, stack, pos):
    T = sc.T
    stack.site.faults["submit"] = "reject_validation"
    try:
        page = sc.new_page(browser, stack, [])
        # 앞 시나리오가 보존한 합성 인증은 새 업무에서 재사용된다(TASK-068). 로그인 창부터 시작하도록 만료시킨다.
        sc.db("UPDATE access_contexts SET expires_at=CURRENT_TIMESTAMP WHERE scope->>'retained_auth_status'='RETAINED' RETURNING access_id")
        sc.reach_review(page, stack, pos)
        sc.approve_submit(page)
        ended = sc.wait_ended()
        page.wait_for_selector(T + "[data-reason]", timeout=30000)
        code = page.get_attribute(T + "[data-reason]", "data-reason-code")
        text = " ".join(page.inner_text(T + "[data-reason]").split())
        page.context.close()
    finally:
        stack.site.faults.clear()
    ok = (ended.get("result") == "FAILED" and code == "VALIDATION_FAILED" and "크몽 입력 규격에 맞지 않는 값" in text
          and "사유 코드: VALIDATION_FAILED" in text)
    return ("PASS" if ok else "FAIL"), f"result={ended.get('result')} screen_reason_code={code!r} box='{text[:80]}'"


SCENARIOS = [("R04-F3", "approved values equal submitted values; a changed review blocks approval and reloads", f3),
             ("R04-F1", "explicit rejection: the result screen shows reason_code VALIDATION_FAILED", f1)]


def main(only=None):
    import e2e_kmong_scenarios as sc  # R03 하네스: 없으면 R03 후보 체크아웃에서 실행해야 한다
    import psycopg
    from playwright.sync_api import sync_playwright

    os.environ["LR_ENVIRONMENT"] = "mock"
    sc.base.FoundationTests.setUpClass.__func__(sc.Holder)
    stack = sc.Stack()
    with psycopg.connect(sc.Holder.dsn, autocommit=True) as conn:
        conn.execute((ROOT / "web" / "dev" / "seed-local-owner.sql").read_text(encoding="utf-8"))
    stack.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                pos = sc.base.login_positions(browser, stack.site)
                for sid, title, fn in SCENARIOS:
                    if only and sid not in only:
                        continue
                    started = time.monotonic()
                    try:
                        verdict, note = fn(sc, browser, stack, pos)
                    except Exception as exc:  # 돌리지 못한 시험도 숨기지 않고 FAIL로 남긴다
                        verdict, note = "FAIL", f"{type(exc).__name__}: {str(exc)[:300]}"
                        traceback.print_exc(limit=3)
                    RESULTS.append((sid, verdict))
                    print(f"{verdict:5} {sid:7} {title}  ({time.monotonic() - started:.0f}s)\n      {note}", flush=True)
            finally:
                browser.close()
    finally:
        stack.stop()
        stack.close()
        sc.Holder.doClassCleanups()
    print("=== SUMMARY", {v: sum(1 for r in RESULTS if r[1] == v) for v in ("PASS", "FAIL")})
    return 1 if any(r[1] == "FAIL" for r in RESULTS) else 0


if __name__ == "__main__":
    sys.exit(main(set(sys.argv[1:]) or None))

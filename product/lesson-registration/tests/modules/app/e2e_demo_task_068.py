"""TASK-068: Windows local MOCK only. Run with the app, remote, and verification groups."""
from pathlib import Path
import re
from uuid import uuid4

from playwright.sync_api import TimeoutError as BrowserTimeout

import e2e_kmong_scenarios as e

A = "기초 기타 개인 레슨"
A_EDITED = "합주 준비 기타 개인 레슨"
B = "보컬 기초 개인 레슨"
AUTH_PATH = "/v1/access-contexts/authentication"
OBS = '[data-panel="result"] [data-browser-observer]'


def read_lesson(stack, lesson_id):
    status, view = e.api(stack, "GET", f"/v1/lessons/{lesson_id}?include_latest=true")
    assert status == 200
    return view


def field(content, key):
    return content["common"][key]["value"]


def saved_copy(page, stack):
    page.click("#start")
    page.wait_for_selector(e.W + "#f-title")
    page.click('#guide [data-act="autofill"]')
    page.fill(e.W + "#f-title", A)
    with page.expect_response(lambda r: r.request.method == "PUT" and r.url.endswith("/draft")) as saving:
        page.click(e.W + '[data-act="save"]')
    response = saving.value
    assert response.ok
    request = response.request.post_data_json
    lesson_id = response.url.split("/")[-2]
    lesson_again = read_lesson(stack, lesson_id)
    status, draft = e.api(stack, "GET", f"/v1/lessons/{lesson_id}/draft")
    assert status == 200 and field(draft["content"], "lesson.title") == A
    assert lesson_again["copies"]["draft"] and not lesson_again["copies"]["latest"]
    assert request["trigger"] == "EXPLICIT" and field(request["content"], "lesson.title") == A
    print(f"PUT /v1/lessons/:id/draft {response.status}, mode={request['mode']}, "
          f"base={request['base_revision']}, generation={request['draft_generation']}; "
          f"GET /draft 200 generation={draft['draft_generation']}, GET ?include_latest=true latest=false", flush=True)
    return lesson_id


def verify_draft_conflict(page, stack, lesson_id):
    path = f"/v1/lessons/{lesson_id}/draft"
    status, draft = e.api(stack, "GET", path)
    assert status == 200
    draft["content"]["common"]["lesson.title"]["value"] = A + " 초안"
    body = {key: draft[key] for key in ("base_revision", "draft_generation", "edit_id", "content")}
    body.update(mode="UPDATE", trigger="EXPLICIT", save_token=str(uuid4()))
    status, _ = e.api(stack, "PUT", path, body=body)
    assert status == 200

    mine = A + " 내 입력"
    page.fill(e.W + "#f-title", mine)
    with page.expect_response(lambda r: r.request.method == "PUT" and r.url.endswith("/draft")) as conflict:
        page.click(e.W + '[data-act="save"]')
    assert conflict.value.status == 409 and conflict.value.json()["code"] == "DRAFT_BASIS_CONFLICT"
    page.wait_for_selector(e.W + "[data-conflict]")
    assert page.locator(e.W + "#f-title").input_value() == mine
    assert not read_lesson(stack, lesson_id)["copies"]["latest"]
    page.click(e.W + '[data-act="adopt"]')
    assert page.locator(e.W + "#f-title").input_value() == A + " 초안"
    page.fill(e.W + "#f-title", A)
    print("PUT /v1/lessons/:id/draft with stale generation 409 DRAFT_BASIS_CONFLICT; "
          "UI kept input, GET latest absent, explicit server copy choice restored the server title", flush=True)


def verify_commit_recheck(page, stack, lesson_id):
    url = re.compile(r"/v1/lessons/[^/?]+\?include_latest=true$")
    page.route(url, lambda route: route.abort())
    post_latest = lambda response: response.request.method == "POST" and response.url.endswith("/latest")
    with page.expect_response(post_latest) as commit:
        e.confirm_plan(page)
    receipt = commit.value.json()
    assert commit.value.ok and receipt["latest_change_no"] == 1
    page.wait_for_selector(e.W + "[data-pending]")
    assert "최신본 없음" in page.locator(e.W + "[data-chips]").inner_text()
    assert e.locked(page, "login")
    page.unroute(url)
    with page.expect_response(post_latest) as replay:
        page.click(e.W + '[data-act="retry-commit"]')
    assert replay.value.request.post_data_json == commit.value.request.post_data_json
    assert replay.value.json()["latest_change_no"] == 1
    page.wait_for_function("location.hash === '#/login'")
    assert "최신본 v1" in page.locator(e.W + "[data-chips]").text_content()
    view = read_lesson(stack, lesson_id)
    assert view["latest"]["revision"] == 1
    assert field(view["latest"]["content"], "lesson.title") == A
    body = commit.value.request.post_data_json
    print(f"POST /v1/lessons/:id/latest {commit.value.status}, mode={body['mode']}, "
          f"base={body['base_revision']}, generation={body['draft_generation']}; GET lost => UI unknown; "
          "same request replay + GET 200 => revision=1", flush=True)


def review_after_login(page, stack, pos):
    sessions = len(stack.site.sessions)
    e.open_viewer(page)
    e.human_login(page, stack, pos, sessions)
    assert len(stack.site.sessions) == sessions + 1
    e.finish_login(page)
    page.wait_for_function("location.hash === '#/review'")


def observe_result(page, stack, submissions):
    e.approve_submit(page)
    try:
        page.wait_for_function("""selector => {
          const canvas = document.querySelector(selector + ' canvas');
          return !!canvas && canvas.width === 1280 && canvas.height > 0
            && canvas.getContext('2d').getImageData(0, 0, 1, 1).data[3] > 0;
        }""", arg=OBS)
    except BrowserTimeout:
        _, last = e.latest_goal()
        print("observer diagnostics:", page.locator(OBS + " [data-observer-status]").inner_text(),
              {key: last.get(key) for key in ("phase", "result", "held_reason")},
              "submissions", stack.site.submissions, flush=True)
        raise
    button = page.locator(OBS + " [data-observer-toggle]")
    canvas = page.locator(OBS + " canvas")
    normal_width = canvas.bounding_box()["width"]
    button.click()
    assert button.get_attribute("aria-expanded") == "true"
    assert canvas.bounding_box()["width"] > normal_width
    button.click()
    assert button.get_attribute("aria-expanded") == "false"
    assert abs(canvas.bounding_box()["width"] - normal_width) < 1
    page.wait_for_selector(e.T + '[data-phase="ENDED"]')
    assert "접수" in page.locator(e.T + "[data-headline]").inner_text()
    assert "관찰이 끝났습니다" in page.locator(OBS + " [data-observer-status]").inner_text()
    assert stack.site.submissions == submissions
    work_id, goal = e.latest_goal()
    assert goal["phase"] == "ENDED" and goal["result"] == "CONFIRMED"
    access_id = goal["access"]["access_id"]
    print(f"GET /v1/works/:id ENDED/CONFIRMED, total receipts={submissions}; "
          "read-only frame 1280px, expanded/collapsed, completion text", flush=True)
    return work_id, access_id


def verify_disposal(page, stack, access_id):
    page.wait_for_function("""async ({id, owner}) => {
      const response = await fetch('/v1/access-contexts/authentication', {
        method: 'POST', headers: {'Content-Type': 'application/json',
          'X-Mock-Owner': owner},
        body: JSON.stringify({action:'STATUS', access_id: id, generation:1}),
      });
      const current = response.ok && (await response.json()).current;
      return current?.state === 'CLOSED' && current?.access?.cleanup === 'DISPOSED';
    }""", arg={"id": access_id, "owner": e.OWNER})
    assert not list(Path(stack.auth_state.name).glob("*.bin"))
    print("POST /v1/access-contexts/authentication STATUS 200 CLOSED/DISPOSED, encrypted files=0", flush=True)


def verify_expired_auth_requests_login(browser, stack, source):
    e.db("UPDATE access_contexts SET expires_at=CURRENT_TIMESTAMP WHERE access_id=%s RETURNING access_id",
         (source,))
    status, retained = e.api(stack, "GET", f"/v2/access-contexts/{source}/retentions?generation=1")
    assert status == 200 and retained["retained"] is False
    page = e.new_page(browser, stack, [])
    try:
        e.to_plan(page, title="만료 확인 피아노 레슨")
        e.confirm_plan(page)
        page.wait_for_function("location.hash === '#/login'")
        with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith(AUTH_PATH)) as opened:
            e.open_viewer(page)
        auth = opened.value.json()
        assert auth["current"]["state"] == "HUMAN" and auth["grant"]
        assert e.locked(page, "review") and stack.site.submissions == 3
        page.click(e.M + '[data-act="cancel"]')
        print("expired retained source: retention GET false; OPEN HUMAN, review locked, no new receipt",
              flush=True)
    finally:
        page.context.close()


@e.scenario("TASK-068", "draft restore, consent, new work reuse and real observer")
def demo(browser, stack, pos):
    stack.site.response_delay_ms = 450
    setup = e.new_page(browser, stack, [])
    try:
        lesson_id = saved_copy(setup, stack)
    finally:
        setup.context.close()

    page = e.new_page(browser, stack, [])
    try:
        page.click("#start")
        with page.expect_response(lambda r: r.request.method == "GET"
                                  and r.url.endswith(f"/{lesson_id}/draft")) as loaded:
            page.locator(e.W + "#pick").select_option(lesson_id)
        assert loaded.value.ok
        page.wait_for_function("location.hash === '#/plan'")
        page.click('nav a[data-step="basic"]')
        page.wait_for_function("title => document.querySelector('#f-title')?.value === title", arg=A)
        assert "최신본 없음" in page.locator(e.W + "[data-chips]").inner_text()
        print("fresh Chromium UI context: server draft restored, latest absent", flush=True)
        verify_draft_conflict(page, stack, lesson_id)
        page.click(e.W + '[data-act="next-basic"]')
        page.wait_for_function("location.hash === '#/plan'")
        verify_commit_recheck(page, stack, lesson_id)
        review_after_login(page, stack, pos)
        work_a, access_a = observe_result(page, stack, 1)
        verify_disposal(page, stack, access_a)

        page.click('nav a[data-step="basic"]')
        page.fill(e.W + "#f-title", A_EDITED)
        page.click(e.W + '[data-act="next-basic"]')
        page.wait_for_function("location.hash === '#/plan'")
        e.confirm_plan(page)
        page.wait_for_function("location.hash === '#/login'")
        review_after_login(page, stack, pos)
        page.click('nav a[data-step="login"]')
        page.check(e.L + "[data-retain-consent]")
        with page.expect_response(lambda r: r.request.method == "POST" and "/retentions" in r.url) as consent:
            page.click(e.L + '[data-act="retain"]')
        assert consent.value.ok and consent.value.json()["retained"] is True
        assert consent.value.request.post_data_json["consent"] == "RETAIN_SYNTHETIC_AUTH"
        page.wait_for_selector(e.L + "[data-retained]")
        assert len(list(Path(stack.auth_state.name).glob("*.bin"))) == 1
        print("POST /v2/access-contexts/:id/retentions 200 retained=true, expiry present, encrypted files=1",
              flush=True)
        page.click('nav a[data-step="review"]')
        work_a2, source = observe_result(page, stack, 2)
        assert work_a != work_a2 and access_a != source
    finally:
        page.context.close()

    new_lesson = e.new_page(browser, stack, [])
    try:
        original_sessions = len(stack.site.sessions)
        e.to_plan(new_lesson, title=B)
        e.confirm_plan(new_lesson)
        new_lesson.wait_for_function("location.hash === '#/login'")
        with new_lesson.expect_response(
            lambda r: r.request.method == "POST" and r.url.endswith(AUTH_PATH)
        ) as opened:
            new_lesson.click(e.L + '[data-act="open"]')
        body = opened.value.json()
        assert body["current"]["state"] == "VERIFIED" and "grant" not in body
        assert body["current"]["access"]["permission"] == "GRANTED"
        assert not new_lesson.locator(e.M + "canvas").is_visible()
        new_lesson.wait_for_function("location.hash === '#/review'")
        login_posts = stack.site.requests.count(("POST", "/login"))
        work_b, access_b = observe_result(new_lesson, stack, 3)
        assert len(stack.site.sessions) == original_sessions
        assert stack.site.requests.count(("POST", "/login")) == login_posts == 2
        assert len({work_a, work_a2, work_b}) == 3 and len({access_a, source, access_b}) == 3
        row = e.db("SELECT scope->>'retained_auth_source' FROM access_contexts WHERE access_id=%s", (access_b,))
        assert row == [(source,)]
        print("new lesson/work/RemoteRuntime browser context: OPEN verified without Viewer grant, same two login posts",
              flush=True)
    finally:
        new_lesson.context.close()
    verify_expired_auth_requests_login(browser, stack, source)
    return e.verdict(True, "three confirmed executions, two logins, no retained bytes before explicit consent")


if __name__ == "__main__":
    e.SCENARIOS.append(demo)
    raise SystemExit(e.main({"TASK-068"}))

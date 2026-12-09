import test from "node:test";
import assert from "node:assert/strict";
import { FIELDS, PKG_FIELDS, REGION_EXAMPLES, buildAnswers, checklist, checkRequired, emptyState, fromLessonValues, issueMessage, knownPath, labelOf, partOf, perSession, placeIssues, sampleState, summarize, toLessonValues } from "../../../../web/js/kmong-form.js";
import { guideHTML } from "../../../../web/js/guide.js";
import { overviewHTML, stateOf } from "../../../../web/js/overview.js";
import { STEP_IDS } from "../../../../web/js/steps.js";
import { createWorkSession } from "../../../../web/js/works.js";
import { fieldIdOf } from "../../../../web/js/write.js";

test("빈 양식은 크몽 필수값을 모두 빈 칸으로 알려 주고, 요금제 오류는 요금제마다 한 줄로 묶음", () => {
  const errs = checkRequired(emptyState());
  for (const k of ["/title", "/category_path", "/description", "/recruitment", "/delivery", "/process", "/preparation", "/main_images"]) assert.ok(errs[k], k);
  assert.ok(errs["/packages/2/minutes_per_session"]);
  const rows = summarize(errs);
  assert.equal(rows.filter((r) => r.path.startsWith("/packages/")).length, 3, "요금제 3개 = 3줄");
  assert.match(rows.find((r) => r.path.startsWith("/packages/0/")).text, /STANDARD 요금제: 7칸/);
});

test("합성 예시는 화면 검사를 통과하고, 숫자 칸에 글자가 있으면 막음", () => {
  const st = sampleState();
  assert.deepEqual(checkRequired(st), {});
  st.packages[1].sessions = "네번";
  assert.match(checkRequired(st)["/packages/1/sessions"], /DELUXE 월 수업 횟수: 숫자만/);
});

test("오프라인이면 지역·공개 확인이 필수, 온라인이면 묻지 않음", () => {
  const st = sampleState(); st.delivery = "offline";
  assert.ok(checkRequired(st)["/region"]);
  st.region_detail = "합성 주소"; st.region_confirmed = true;
  assert.equal(checkRequired(st)["/region"], undefined);
});

test("answers: 입력값을 바꾸지 않고(50분 그대로) 빈 칸은 보내지 않음", () => {
  const st = emptyState();
  st.title = "피아노"; st.packages[0].minutes_per_session = "50"; st.packages[0].amount_vat_included_krw = "200000";
  const answers = buildAnswers(st);
  const pkg = answers["platform.packages"].value;
  assert.equal(pkg.length, 1);
  assert.equal(pkg[0].minutes_per_session, 50, "허용 시간 판정은 서버(R02)가 한다");
  assert.equal(pkg[0].tier, "STANDARD");
  assert.equal(pkg[0].period, "month");
  assert.equal("platform.process" in answers, false);
  assert.equal("platform.main_images" in answers, false, "이미지 체크 전에는 보내지 않음");
});

test("카테고리는 경로 배열로, 오프라인이면 모의 지역과 공개 확인, 이미지는 모의 1장", () => {
  const st = sampleState(); st.delivery = "offline"; st.region_detail = "합성 주소"; st.region_confirmed = true;
  const a = buildAnswers(st);
  assert.deepEqual(a["platform.category_path"].value, ["lesson", "music", "vocal_mock"]);
  assert.equal(a["platform.region"].value.public_scope_confirmed, true);
  assert.equal(a["platform.main_images"].value.length, 1);
  assert.equal(a["platform.packages"].value.length, 3);
  st.delivery = "online";
  assert.equal("platform.region" in buildAnswers(st), false);
});

test("레슨 최신본에는 공통 키와 크몽 입력을 함께 남기고, 다시 읽으면 같은 양식이 됨", () => {
  const st = sampleState();
  const v = toLessonValues(st);
  assert.equal(v["lesson.title"], st.title);
  assert.equal(v["lesson.minutes_per_session"], 60, "요금제 1 기준");
  assert.equal(v["lesson.price"], 180000);
  assert.deepEqual(fromLessonValues(JSON.parse(JSON.stringify(v))), st);
  assert.equal(toLessonValues(emptyState())["kmong.packages"], null, "빈 요금제는 보내지 않음");
});

test("이전 양식(P1)으로 저장한 레슨은 요금제 1에만 옮기고 없는 값은 만들지 않음", () => {
  const st = fromLessonValues({ "lesson.title": "피아노", "lesson.price": 200000, "lesson.sessions_per_month": 4, "lesson.minutes_per_session": 50 });
  assert.equal(st.packages[0].minutes_per_session, "50");
  assert.equal(st.packages[1].minutes_per_session, "");
  assert.equal(st.description, "");
});

test("이슈를 정확한 입력칸 옆에, 없으면 상위 경로로, 그래도 없으면 목록으로", () => {
  const have = (p) => ["/packages/0/minutes_per_session", "/packages", "/title"].includes(p);
  const issues = [
    { code: "invalid", field_path: "/packages/0/minutes_per_session", blocking: true },
    { code: "missing", field_path: "/packages/2", blocking: true },
    { code: "missing", field_path: "/title", blocking: true },
    { code: "missing", field_path: "/unknown_field", blocking: true },
  ];
  const { byPath, loose } = placeIssues(issues, have);
  assert.equal(byPath["/packages/0/minutes_per_session"].length, 1);
  assert.equal(byPath["/packages"].length, 1);
  assert.equal(loose.length, 1);
  assert.match(issueMessage(issues[0]), /STANDARD 회당 수업 시간: 크몽 규격/);
  assert.equal(labelOf("/packages/1"), "DELUXE 요금제");
});

test("오류 경로에서 이동할 입력칸 id", () => {
  assert.equal(fieldIdOf("/title"), "f-title");
  assert.equal(fieldIdOf("/packages/2/sessions"), "f-pk-2-sessions");
  assert.equal(fieldIdOf("/packages/1"), "f-pk-1-title");
  assert.equal(fieldIdOf("/main_images"), "f-use_image");
});

test("UI-07: 1회 환산 금액은 총액과 별개의 안내값", () => {
  assert.equal(perSession("200000", "4"), 50000);
  assert.equal(perSession("", "4"), null);
});

function fakeApi() {
  const calls = [];
  let sel = 1; let drop = false; let stale = false;
  const goal = () => ({ item: { goal_id: "G" }, prep_token: "T" + sel, issues: [{ code: "invalid", field_path: "/packages/0/minutes_per_session", blocking: true }], review: { ready: false } });
  const view = () => ({ work_id: "W", selection_change_no: sel, goals: [goal()] });
  return { calls, set drop(v) { drop = v; }, set stale(v) { stale = v; },
    async post(path, body) { calls.push(["POST", path, body]); return { ok: true, status: 201, data: { receipt: { work_id: "W" }, current_work: view() } }; },
    async get(path) { calls.push(["GET", path]); return { ok: true, status: 200, data: view() }; },
    async patch(path, body) {
      calls.push(["PATCH", path, body]);
      if (drop) { drop = false; return { ok: false, unknown: true, status: 0 }; }
      if (stale) { stale = false; return { ok: false, status: 409, problem: { code: "STALE_REVISION" } }; }
      sel += 1; return { ok: true, status: 200, data: { current_work: view() } };
    } };
}

test("업무 만들기 → 준비: 서버 이슈로 갱신, prep_token·선택 번호는 서버 값만 사용", async () => {
  const api = fakeApi(); const w = createWorkSession(api);
  assert.equal((await w.create("L", "ACC")).kind, "created");
  assert.equal(api.calls[0][2].goals[0].external_account_id, "ACC");
  assert.equal((await w.prepare({ "platform.title": { presence: "VALUE", value: "x" } })).kind, "prepared");
  const edit = api.calls.find((c) => c[0] === "PATCH")[2];
  assert.equal(edit.expected_selection_change_no, 1);
  assert.equal(edit.edits[0].prep_token, "T1");
  assert.equal(w.ready(), false);
  assert.equal(w.issues()[0].field_path, "/packages/0/minutes_per_session");
});

test("준비 요청 응답 유실: 같은 키·같은 내용으로만 재시도, 그 사이 새 준비 요청 차단", async () => {
  const api = fakeApi(); const w = createWorkSession(api);
  await w.create("L", "ACC");
  api.drop = true;
  assert.equal((await w.prepare({})).kind, "unknown");
  assert.equal((await w.prepare({})).pending, true);
  assert.equal((await w.retryPending()).kind, "prepared");
  const patches = api.calls.filter((c) => c[0] === "PATCH");
  assert.equal(patches.length, 2);
  assert.deepEqual(patches[0][2], patches[1][2]);
  assert.equal(w.pending, null);
});

test("선택 번호 충돌(STALE_REVISION)은 stale로 구분", async () => {
  const api = fakeApi(); const w = createWorkSession(api);
  await w.create("L", "ACC");
  api.stale = true;
  assert.equal((await w.prepare({})).kind, "stale");
});

test("두 화면 나눔: ① 기본 정보와 ② 진행·가격의 필수값을 따로 검사", () => {
  const basic = Object.keys(checkRequired(emptyState(), "basic")).sort();
  assert.deepEqual(basic, ["/category_path", "/description", "/main_images", "/title"]);
  const plan = Object.keys(checkRequired(emptyState(), "plan"));
  assert.ok(plan.includes("/recruitment") && plan.includes("/packages/2/sessions") && !plan.includes("/title"));
  assert.equal(partOf("/packages/1/title"), "plan");
  assert.equal(partOf("/main_images/0"), "basic");
  assert.deepEqual(STEP_IDS, ["basic", "plan", "login", "review", "result"]);
});

test("서버 이슈를 지금 보이지 않는 화면의 칸에도 붙일 수 있게 알려진 경로를 판정", () => {
  assert.equal(knownPath("/title"), true);
  assert.equal(knownPath("/packages/2/minutes_per_session"), true);
  assert.equal(knownPath("/packages/5/title"), false);
  assert.equal(knownPath("/packages/0/unknown"), false);
  const { byPath } = placeIssues([{ field_path: "/description", code: "invalid" }], knownPath);
  assert.ok(byPath["/description"], "② 화면에 있어도 ①의 설명 칸에 연결");
});

test("입력 보조의 예시·빠른 선택 값은 모두 크몽 모의 규격 안", () => {
  const ex = (k) => FIELDS.find((f) => f.key === k).examples;
  for (const t of ex("title")) assert.ok(t.length >= 10 && t.length <= 30, t);
  for (const t of ex("description")) assert.ok(t.length >= 100, `설명 ${t.length}자`);
  for (const k of ["process", "preparation"]) for (const t of ex(k)) assert.ok(t.length >= 50, `${k} ${t.length}자`);
  const pk = (k) => PKG_FIELDS.find((f) => f.key === k);
  for (const c of pk("minutes_per_session").choices) { const n = Number(c.value); assert.ok(n >= 30 && n <= 540 && n % 15 === 0, c.value); }
  assert.deepEqual(pk("sessions").choices.map((c) => c.value), ["4"]);
  for (const t of pk("title").examples) assert.ok(t.length <= 20);
  for (const t of pk("description").examples) assert.ok(t.length <= 60);
  assert.ok(REGION_EXAMPLES.every((r) => r.includes("모의")), "실제 주소처럼 보이지 않게 모의 표시");
  for (const f of [...FIELDS.filter((x) => x.control !== "segment"), ...PKG_FIELDS]) assert.ok(f.placeholder, `${f.key} 플레이스홀더`);
  assert.ok(FIELDS.filter((f) => f.type === "select").every((f) => f.control === "segment"), "선택 항목은 세그먼트");
});

test("가이드 점검표: 채운 칸만 체크, 자동 세팅(합성 예시) 뒤에는 모두 채움", () => {
  const empty = checklist(emptyState(), "basic");
  assert.equal(empty.length, 4);
  assert.ok(empty.every((i) => !i.done));
  const st = sampleState();
  assert.ok(checklist(st, "basic").every((i) => i.done));
  const plan = checklist(st, "plan");
  assert.ok(plan.every((i) => i.done) && plan.filter((i) => i.label.endsWith("요금제")).length === 3);
  st.delivery = "offline";
  assert.ok(checklist(st, "plan").some((i) => i.path === "/region" && !i.done), "오프라인이면 지역 항목이 생기고 비어 있음");
});

test("가이드 패널: 단계별 할 일·자동 세팅은 작성 화면에만, 서버가 정하는 조건은 시연본에서만", () => {
  const html = guideHTML("basic", { items: checklist(emptyState(), "basic"), done: false, available: () => true, active: "normal" });
  assert.match(html, /STEP 1\/5 · 기본 정보/);
  assert.match(html, /data-act="autofill"/);
  assert.match(html, /0\/4/);
  const login = guideHTML("login", { items: null, done: true, available: () => true, active: "authExpired" });
  assert.doesNotMatch(login, /data-act="autofill"/);
  assert.match(login, /아이디·비밀번호를 받지 않습니다/);
  assert.match(login, /aria-pressed="true"/);
  const result = guideHTML("result", { items: null, available: (id) => id !== "rejected" });
  assert.match(result, /data-gsc="rejected"[^>]*disabled/);
});

test("홈 진행 절차: 다섯 단계 섹션과 상태(완료·지금·잠김), 잠긴 단계에는 여는 조건 안내", () => {
  assert.equal(stateOf({ done: true, open: true }), "done");
  assert.equal(stateOf({ done: false, open: true }), "now");
  assert.equal(stateOf({ done: false, open: false }), "locked");
  const st = sampleState();
  const html = overviewHTML({
    state: { basic: "done", plan: "now", login: "locked", review: "locked", result: "locked" },
    basic: { items: checklist(st, "basic"), st }, plan: { items: checklist(st, "plan"), st, spec: "2" },
    login: { hint: "" }, review: { accepted: false, pending: false, rev: null },
    result: { lines: [], headline: { tone: "idle", title: "아직 제출 요청이 없습니다", body: "" } },
  });
  assert.equal((html.match(/<section class="step ov/g) || []).length, 5);
  assert.match(html, /id="ov-plan"[^>]*data-ov="plan"/);
  assert.match(html, /크몽 규격: 고칠 곳 2곳/);
  assert.match(html, /처음 시작하는 보컬 일대일 레슨/);
  assert.match(html, /data-go="login" aria-disabled="true"/);
  assert.match(html, /먼저 ② 진행·가격에서 최신본 확정/);
  assert.match(html, /아이디·비밀번호를 받거나 저장하지 않습니다/);
});

test("시연 모드가 아니면 시연 조건이 걸리지 않고, 가이드는 켜기 버튼 대신 안내만", async () => {
  const { createScenario } = await import("../../../../web/js/scenario.js");
  const mem = new Map(); const store = { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => mem.set(k, v) };
  store.setItem("lr.scenario", JSON.stringify({ id: "lost", armed: true })); // 이전 시연에서 남은 값
  const off = createScenario({ store, enabled: false });
  assert.equal(off.is("lost"), false);
  assert.equal(off.take("lost"), false, "기본 모드에서는 응답을 버리지 않음");
  assert.equal(off.available({ id: "authExpired" }), false);
  off.set("authExpired");
  assert.equal(off.id, "normal");
  const on = createScenario({ store, enabled: true });
  assert.equal(on.take("lost"), true);
  const html = guideHTML("login", { items: null, demo: false, available: () => false, active: "normal" });
  assert.doesNotMatch(html, /data-gsc=/);
  assert.match(html, /\?demo=1/);
});

test("F4: 예시·자동 입력 제목에 콜론이 없다(합성 크몽 KM-T02b 거절 회피)", () => {
  assert.equal(sampleState().title.includes(":"), false);
  const title = FIELDS.find((f) => f.key === "title");
  for (const t of [...title.examples, title.placeholder]) assert.equal(t.includes(":"), false, t);
});

test("F4: 서버의 /title 이슈(field_key 없음)는 제목 칸 옆에 붙고 입력값은 그대로 둔다는 문구", () => {
  const issue = { code: "invalid", field_path: "/title", blocking: true };
  const { byPath, loose } = placeIssues([issue], knownPath);
  assert.deepEqual(Object.keys(byPath), ["/title"]);
  assert.equal(loose.length, 0);
  assert.equal(issueMessage(issue), "서비스 제목: 크몽 규격에 맞지 않습니다. 입력한 값은 그대로 두었습니다.");
  assert.equal(partOf("/title"), "basic", "① 기본 정보 화면의 칸");
});

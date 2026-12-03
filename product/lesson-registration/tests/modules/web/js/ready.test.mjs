import test from "node:test";
import assert from "node:assert/strict";
import { buildAnswers, issueMessage, labelOf, perSession, placeIssues, prefillFromLesson } from "../../../../web/js/kmong-form.js";
import { createWorkSession } from "../../../../web/js/works.js";

const lessonValues = { "lesson.title": "피아노", "lesson.price": 200000, "lesson.sessions_per_month": 4, "lesson.minutes_per_session": 50 };

test("레슨 값은 요금제 1에만 가져오고 없는 값은 만들지 않음", () => {
  const st = prefillFromLesson(lessonValues);
  assert.equal(st.packages[0].minutes_per_session, "50");
  assert.equal(st.packages[0].amount_vat_included_krw, "200000");
  assert.equal(st.packages[1].minutes_per_session, "");
  assert.equal(st.top.description, "");
});

test("answers: 입력한 값은 바꾸지 않고(50분 그대로) 빈 칸은 보내지 않음", () => {
  const st = prefillFromLesson(lessonValues);
  const { answers, errors } = buildAnswers(st);
  assert.deepEqual(errors, {});
  const pkg = answers["platform.packages"].value;
  assert.equal(pkg.length, 1);
  assert.equal(pkg[0].minutes_per_session, 50, "허용 시간 판정은 서버(R02)가 한다");
  assert.equal(pkg[0].tier, "STANDARD");
  assert.equal("platform.title" in answers, true);
  assert.equal("platform.process" in answers, false);
});

test("숫자 칸에 숫자가 아니면 로컬 오류, 전송 값에서 제외", () => {
  const st = prefillFromLesson(lessonValues);
  st.packages[0].minutes_per_session = "한시간";
  const { answers, errors } = buildAnswers(st);
  assert.match(errors["/packages/0/minutes_per_session"], /숫자/);
  assert.equal("minutes_per_session" in answers["platform.packages"].value[0], false);
});

test("오프라인이면 모의 지역과 공개 확인을 함께 보냄, 이미지는 모의 1장", () => {
  const st = prefillFromLesson(lessonValues);
  st.top.delivery = "offline"; st.region = { detail_address: "합성 주소", confirmed: true }; st.useImage = true;
  const { answers } = buildAnswers(st);
  assert.equal(answers["platform.region"].value.public_scope_confirmed, true);
  assert.equal(answers["platform.main_images"].value.length, 1);
  st.top.delivery = "online";
  assert.equal("platform.region" in buildAnswers(st).answers, false);
});

test("이슈를 정확한 입력칸 옆에, 없으면 상위 경로로, 그래도 없으면 목록으로", () => {
  const have = (p) => ["/packages/0/minutes_per_session", "/packages", "/title"].includes(p);
  const issues = [
    { code: "invalid", field_path: "/packages/0/minutes_per_session", blocking: true },
    { code: "missing", field_path: "/packages/2/title", blocking: true },
    { code: "missing", field_path: "/title", blocking: true },
    { code: "missing", field_path: "/unknown_field", blocking: true },
  ];
  const { byPath, loose } = placeIssues(issues, have);
  assert.equal(byPath["/packages/0/minutes_per_session"].length, 1);
  assert.equal(byPath["/packages"].length, 1, "요금제 3 제목은 /packages로 올려 표시");
  assert.equal(byPath["/title"].length, 1);
  assert.equal(loose.length, 1);
  assert.match(issueMessage(issues[0]), /요금제 1의 회당 수업 시간/);
  assert.equal(labelOf("/packages/1"), "요금제 2");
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

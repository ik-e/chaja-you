import test from "node:test";
import assert from "node:assert/strict";
import { createWorkSession } from "../../../../web/js/works.js";
import { REASON_TEXT, summarizeInput } from "../../../../web/js/review.js";

const review = (extra = {}) => ({ ready: true, basis: { prep_token: "T", info_digest: "I", scope_digest: "S" }, information_required: true, consents: [], ...extra });
function api(handlers) {
  const calls = [];
  const work = { work_id: "W", selection_change_no: 3, goals: [{ item: { goal_id: "G", accepted: false }, prep_token: "T", review: review() }] };
  return { calls, work,
    async post(path, body) { calls.push(["POST", path, body]); return handlers.post(path, body); },
    async get(path) { calls.push(["GET", path]); return { ok: true, status: 200, data: work }; } };
}
async function opened(a) { const w = createWorkSession(a); await w.open("W"); return w; }

test("승인 요청에 digest·prep_token·선택 번호를 그대로 싣는다", async () => {
  const a = api({ post: async () => ({ ok: true, status: 200, data: { accepted_goal_ids: ["G"], not_accepted: [], selection_change_no: 4 } }) });
  const w = await opened(a);
  assert.equal((await w.accept({})).kind, "accepted");
  const [, path, body] = a.calls.at(-1);
  assert.equal(path, "/v1/works/W/acceptance");
  assert.equal(body.expected_selection_change_no, 3);
  assert.deepEqual(body.goals[0], { goal_id: "G", intent: "MUTATION_APPROVAL", approve_scope: true, review_scope_digest: "S", consents: [], approve_information: true, review_info_digest: "I", prep_token: "T" });
});

test("동의 항목은 사람이 체크한 것만 approved로 보낸다", async () => {
  const a = api({ post: async () => ({ ok: true, status: 200, data: { accepted_goal_ids: ["G"], not_accepted: [] } }) });
  a.work.goals[0].review = review({ consents: [{ kind: "X", policy_ref: "P", scope_digest: "D" }] });
  const w = await opened(a);
  await w.accept({ consents: { X: true } });
  assert.deepEqual(a.calls.at(-1)[2].goals[0].consents, [{ kind: "X", policy_ref: "P", scope_digest: "D", approved: true }]);
});

test("서버가 승인하지 않은 사유(REVIEW_CHANGED 등)는 not_accepted로 구분하고 문구가 있다", async () => {
  const a = api({ post: async () => ({ ok: true, status: 200, data: { accepted_goal_ids: [], not_accepted: [{ goal_id: "G", reason_code: "REVIEW_CHANGED" }] } }) });
  const r = await (await opened(a)).accept({});
  assert.equal(r.kind, "not_accepted"); assert.deepEqual(r.reasons, ["REVIEW_CHANGED"]);
  assert.ok(REASON_TEXT.REVIEW_CHANGED);
});

test("응답 유실: 같은 키·같은 내용으로만 재시도, 그 사이 새 승인 차단", async () => {
  let n = 0;
  const a = api({ post: async () => (n++ === 0 ? { ok: false, unknown: true, status: 0 } : { ok: true, status: 200, data: { accepted_goal_ids: ["G"], not_accepted: [] } }) });
  const w = await opened(a);
  assert.equal((await w.accept({})).kind, "unknown");
  assert.equal((await w.accept({})).pending, true);
  assert.equal((await w.retryPending()).kind, "accepted");
  const posts = a.calls.filter((c) => c[0] === "POST");
  assert.deepEqual(posts[0][2], posts[1][2]);
});

test("선택 번호 충돌은 stale", async () => {
  const a = api({ post: async () => ({ ok: false, status: 409, problem: { code: "STALE_REVISION" } }) });
  assert.equal((await (await opened(a)).accept({})).kind, "stale");
});

test("서버 검토 값이 없을 때 쓰는 입력 요약", () => {
  const rows = summarizeInput({ top: { title: "제목입니다", delivery: "online", description: "" } });
  assert.deepEqual(rows.map((r) => r[0]), ["서비스 제목", "제공 방식"]);
  assert.equal(rows[1][1], "온라인");
});

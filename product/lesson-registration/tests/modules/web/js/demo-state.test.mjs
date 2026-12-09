// TASK-067: 실패·미확인을 완료처럼 보이지 않게 하는 판정과 인증 보존 상태 문구.
import test from "node:test";
import assert from "node:assert/strict";
import { createAuthSession, retentionText } from "../../../../web/js/auth.js";
import { attentionOf, guideHTML } from "../../../../web/js/guide.js";
import { stateOf } from "../../../../web/js/overview.js";

test("실패·미확인 결과와 응답 없는 제출 요청은 '완료'가 아니라 확인 필요", () => {
  assert.equal(attentionOf("result", { tone: "ok" }), null);
  for (const tone of ["err", "unknown"]) {
    const a = attentionOf("result", { tone });
    assert.ok(a);
    assert.equal(stateOf({ done: true, open: true, attention: a }), "check");
    const html = guideHTML("result", { done: true, attention: a });
    assert.ok(!html.includes("이 단계를 마쳤습니다"));
  }
  assert.ok(attentionOf("review", { acceptPending: true }));
  assert.equal(attentionOf("review", {}), null);
});

test("보존 상태 문구: 미보존·보존(만료 시각)·만료·미확인을 구분", () => {
  const now = Date.parse("2026-12-09T01:00:00Z");
  assert.equal(retentionText({}, now).state, "none");
  assert.equal(retentionText({ retained: true, retainedUntil: "2026-12-09T01:10:00Z" }, now).state, "retained");
  assert.equal(retentionText({ retained: true, retainedUntil: "2026-12-09T00:59:00Z" }, now).state, "expired");
  assert.equal(retentionText({ retentionUnknown: true }, now).state, "unknown");
});

test("보존 조회에 실패하면 '보존 안 함'으로 단정하지 않는다", async () => {
  const api = {
    post: async () => ({ ok: true, status: 200, data: { receipt: { access_id: "A", generation: 1 }, current: { state: "VERIFIED" } } }),
    get: async () => ({ ok: false, unknown: true }),
  };
  const a = createAuthSession(api);
  await a.open({ work_id: "W", selection_change_no: 1, goals: [{ item: { goal_id: "G" } }] });
  await a.retentionStatus();
  assert.equal(a.retentionUnknown, true);
  assert.equal(retentionText(a).state, "unknown");
  a.reset();
  assert.equal(a.retentionUnknown, false);
});

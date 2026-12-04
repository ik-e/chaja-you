import test from "node:test";
import assert from "node:assert/strict";
import { describe, headline, linesOf, startedCount, reasonOf, reasonText, PHASE_TEXT, RESULT_TEXT } from "../../../../web/js/result.js";
import { createScenario } from "../../../../web/js/scenario.js";

const g = (phase, result) => ({ item: { phase, result, accepted: true } });

test("완료는 ENDED+CONFIRMED일 때만, 확인 못 한 결과는 성공으로 보이지 않음", () => {
  assert.equal(describe(g("ENDED", "CONFIRMED")).ok, true);
  for (const r of ["UNKNOWN", "FAILED", "NOT_REACHED", "UNDETERMINED"]) assert.equal(describe(g("ENDED", r)).ok, false);
  assert.equal(describe(g("ENDED", "UNKNOWN")).problem, true);
  assert.equal(describe(g("EXECUTING", "UNDETERMINED")).terminal, false);
  assert.match(RESULT_TEXT.UNKNOWN, /다시 올리지 말고/);
});

test("실행 시작 횟수는 STARTED 시도 기록만 센다", () => {
  const h = { items: [
    { record_kind: "JUDGMENT", judgment: { verdict: "CONFIRMED" } },
    { record_kind: "ATTEMPT", attempt_event: { stage: "ENDED" } },
    { record_kind: "ATTEMPT", attempt_event: { stage: "STARTED" } },
    { record_kind: "ACCEPTANCE" },
  ] };
  assert.equal(startedCount(h), 1);
  assert.equal(startedCount(null), 0);
});

test("다섯 줄: 접수 확인만 확인됨, 심사 결과·공개는 크몽이 정하므로 대기", () => {
  const lines = linesOf({ goal: g("ENDED", "CONFIRMED"), started: 1, rev: 2, nativeId: "mock-1" });
  assert.deepEqual(lines.map((l) => l.state), ["ok", "ok", "wait", "wait", "ok"]);
  assert.match(lines[4].text, /v2/);
  assert.deepEqual(linesOf({ goal: g("ENDED", "UNKNOWN"), started: 1 }).map((l) => l.state).slice(0, 2), ["ok", "unknown"]);
  assert.equal(linesOf({ goal: g("ENDED", "FAILED"), started: 1 })[1].state, "err");
  assert.deepEqual(linesOf({ pending: true }).map((l) => l.state).slice(0, 2), ["unknown", "unknown"]);
  assert.equal(linesOf({ goal: null }).every((l) => l.state === "wait"), true);
});

test("헤드라인은 접수·심사·공개를 섞지 않고 응답 유실은 재제출하지 않는다고 안내", () => {
  assert.equal(headline({ goal: null }).tone, "idle");
  assert.equal(headline({ goal: g("EXECUTING", "UNDETERMINED"), rev: 1 }).tone, "doing");
  assert.match(headline({ goal: g("ENDED", "CONFIRMED") }).body, /심사 승인이나 공개가 아닙니다/);
  assert.equal(headline({ goal: g("ENDED", "FAILED") }).tone, "err");
  assert.match(headline({ pending: true }).body, /다시 제출하지 않고/);
});

test("시연 조건은 다음 한 번의 동작에만 걸림", () => {
  const mem = new Map();
  const store = { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => mem.set(k, v) };
  const sc = createScenario({ store });
  assert.equal(sc.take("lost"), false);
  sc.set("lost");
  assert.equal(sc.take("authExpired"), false);
  assert.equal(sc.take("lost"), true);
  assert.equal(sc.take("lost"), false, "한 번만");
  assert.equal(sc.is("lost"), true, "선택 표시는 유지");
  assert.equal(sc.available({ simOnly: true }), false, "서버가 정하는 조건은 시연본 전용");
});

test("F1: 사유는 이력 항목 최상위 reason_code에서 읽는다(judgment.reason은 계약에 없음)", () => {
  const h = { items: [
    { record_kind: "JUDGMENT", goal_id: "G", judgment: { verdict: "FAILED", reason: "옛 필드" }, reason_code: "VALIDATION_FAILED", recorded_at: "2026-12-04T03:00:00Z" },
    { record_kind: "JUDGMENT", goal_id: "OTHER", judgment: { verdict: "FAILED" }, reason_code: "DUPLICATE_RISK", recorded_at: "2026-12-04T04:00:00Z" },
  ] };
  assert.equal(reasonOf(h, { goalId: "G", verdict: "FAILED" }), "VALIDATION_FAILED");
  assert.equal(reasonOf({ items: [{ record_kind: "JUDGMENT", judgment: { verdict: "FAILED", reason: "x" } }] }, { verdict: "FAILED" }), null, "judgment.reason만 있으면 사유 없음");
});

test("F1: 같은 판정의 JUDGMENT에 사유가 없으면 같은 목표의 시도·오류 기록에서, 가장 최근 것을 쓴다", () => {
  const h = { items: [
    { record_kind: "JUDGMENT", goal_id: "G", judgment: { verdict: "NOT_REACHED" } },
    { record_kind: "ATTEMPT", goal_id: "G", reason_code: "RUNTIME_ERROR", recorded_at: "2026-12-04T01:00:00Z" },
    { record_kind: "ATTEMPT", goal_id: "G", reason_code: "AUTH_REQUIRED", recorded_at: "2026-12-04T02:00:00Z" },
    { record_kind: "ACCEPTANCE", goal_id: "G", reason_code: "NOT_A_CAUSE" },
  ] };
  assert.equal(reasonOf(h, { goalId: "G", verdict: "NOT_REACHED" }), "AUTH_REQUIRED");
  assert.equal(reasonOf({ items: [] }, { goalId: "G" }), null);
  assert.equal(reasonOf(null), null);
});

test("F1: 사유 코드 문구(알려진 코드·처음 보는 코드·없음)", () => {
  assert.deepEqual(reasonText("VALIDATION_FAILED"), { code: "VALIDATION_FAILED", text: "크몽 입력 규격에 맞지 않는 값이 있었습니다." });
  assert.match(reasonText("AUTH_REQUIRED").text, /다시 로그인/);
  assert.deepEqual(reasonText("NEW_CODE_X"), { code: "NEW_CODE_X", text: "알려진 설명이 없는 사유입니다. 사유 코드를 확인해 주세요." });
  assert.equal(reasonText(null), null);
});

test("F1: 강사 승인과 크몽 심사 승인을 다른 말로, 대기 문구에는 결과 낱말(거부·반려)이 없다", () => {
  assert.match(PHASE_TEXT.ACCEPTED, /강사 승인/);
  const waiting = linesOf({ goal: g("ACCEPTED", "UNDETERMINED") });
  assert.match(waiting[0].text, /강사 승인 완료/);
  assert.equal(waiting[2].label, "크몽 심사 결과");
  for (const lines of [waiting, linesOf({ goal: g("ENDED", "CONFIRMED"), started: 1 }), linesOf({ goal: null }), linesOf({ pending: true })]) {
    assert.doesNotMatch(lines.map((l) => l.text).join(" "), /거부|반려|거절/);
  }
  assert.match(linesOf({ goal: g("ENDED", "CONFIRMED"), started: 1 })[2].text, /모의 범위 밖/);
  assert.match(linesOf({ goal: g("ENDED", "NOT_REACHED") })[1].text, /보내지 않음/);
  assert.match(headline({ goal: g("ENDED", "CONFIRMED") }).body, /크몽 심사 승인이나 공개가 아닙니다/);
});

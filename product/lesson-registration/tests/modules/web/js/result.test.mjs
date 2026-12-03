import test from "node:test";
import assert from "node:assert/strict";
import { describe, headline, linesOf, startedCount, RESULT_TEXT } from "../../../../web/js/result.js";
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

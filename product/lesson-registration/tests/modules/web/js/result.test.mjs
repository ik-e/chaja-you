import test from "node:test";
import assert from "node:assert/strict";
import { describe, startedCount, RESULT_TEXT } from "../../../../web/js/result.js";

const g = (phase, result) => ({ item: { phase, result } });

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

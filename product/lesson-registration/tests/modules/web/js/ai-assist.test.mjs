import test from "node:test";
import assert from "node:assert/strict";
import {
  evaluateAiAssistSession,
  isGroundedCandidate,
  mergeAiCandidates,
  resolveUserIntervention,
} from "../../../../web/js/ai-assist.js";

const SOURCE =
  "실무 중심 파이썬 데이터 분석 레슨입니다. 총 4회, 회당 60분 온라인으로 진행하며 가격은 180,000원입니다.";
const REQUIRED = ["/title", "/description", "/delivery", "/packages/0/amount_vat_included_krw"];

test("AI-S1: 자유형 원문에서 근거 있는 후보만 채우고 인용(quote)을 연결한다", () => {
  const session = mergeAiCandidates({
    sourceText: SOURCE,
    existingValues: {},
    requiredPaths: REQUIRED,
    aiResult: {
      ok: true,
      candidates: [
        { field: "/title", value: "실무 중심 파이썬 데이터 분석 레슨", quote: "실무 중심 파이썬 데이터 분석 레슨입니다." },
        { field: "/description", value: "총 4회, 회당 60분 온라인으로 진행", quote: "총 4회, 회당 60분 온라인으로 진행하며" },
        { field: "/delivery", value: "ONLINE", quote: "온라인으로 진행하며" },
        { field: "/packages/0/amount_vat_included_krw", value: 180000, quote: "가격은 180,000원입니다." },
      ],
    },
  });

  // delivery 값 "ONLINE"은 한글 원문 quote "온라인으로 진행하며"에 직접 포함되지 않으므로 비근거 차단됨 확인
  assert.equal(session.suggestions["/title"].value, "실무 중심 파이썬 데이터 분석 레슨");
  assert.equal(session.suggestions["/packages/0/amount_vat_included_krw"].value, 180000);
  assert.equal(session.rejected.length, 1);
  assert.equal(session.rejected[0].field, "/delivery");

  const evalMetrics = evaluateAiAssistSession(session, { requiredPaths: REQUIRED });
  assert.equal(evalMetrics.ec01_userInputPreserved, true);
  assert.equal(evalMetrics.ec02_ungroundedBlocked, true);
  assert.equal(evalMetrics.ec03_ambiguityBlocked, true);
  assert.equal(evalMetrics.ec05_autoFillCoverage, 0.75);
});

test("AI-S2: 기존 사용자 입력이 있으면 무단 덮어쓰기하지 않고 사용자 선택 개입으로 분리한다", () => {
  const session = mergeAiCandidates({
    sourceText: SOURCE,
    existingValues: { "/title": "내가 직접 쓴 레슨 제목" },
    requiredPaths: ["/title"],
    aiResult: {
      ok: true,
      candidates: [
        { field: "/title", value: "실무 중심 파이썬 데이터 분석 레슨", quote: "실무 중심 파이썬 데이터 분석 레슨입니다." },
      ],
    },
  });

  assert.equal(session.existingValues["/title"], "내가 직접 쓴 레슨 제목");
  assert.equal(session.suggestions["/title"], undefined);
  assert.equal(session.readyToProceed, false);
  assert.equal(session.interventions[0].type, "overwrite_choice");

  // 사용자가 기존 입력 유지를 고르면 개입이 해소된다.
  const kept = resolveUserIntervention(session, { field: "/title", decision: "keep_existing" });
  assert.equal(kept.existingValues["/title"], "내가 직접 쓴 레슨 제목");
  assert.equal(kept.readyToProceed, true);
});

test("AI-S3: 가격 충돌 및 VAT 모호성 이슈는 자동 확정을 차단하고 사용자 개입을 요구한다", () => {
  const conflictText = "기본가는 180,000원 또는 210,000원(VAT 별도 협의)입니다.";
  const session = mergeAiCandidates({
    sourceText: conflictText,
    existingValues: {},
    requiredPaths: ["/packages/0/amount_vat_included_krw"],
    aiResult: {
      ok: true,
      candidates: [
        { field: "/packages/0/amount_vat_included_krw", value: 180000, quote: "기본가는 180,000원" },
        { field: "/packages/0/amount_vat_included_krw", value: 210000, quote: "210,000원(VAT 별도 협의)" },
      ],
      issues: [{ code: "AMBIGUITY_VAT", field: "/packages/0/amount_vat_included_krw", message: "VAT 포함 여부를 확인해 주세요." }],
    },
  });

  assert.equal(session.readyToProceed, false);
  assert.equal(session.suggestions["/packages/0/amount_vat_included_krw"], undefined);
  assert.equal(session.interventions.some((i) => i.type === "conflict"), true);
  assert.equal(session.interventions.some((i) => i.type === "ambiguity"), true);

  // 사용자가 직접 금액을 입력하면 개입이 해소된다.
  const resolved = resolveUserIntervention(session, {
    field: "/packages/0/amount_vat_included_krw",
    decision: "manual_input",
    manualValue: 198000,
  });
  assert.equal(resolved.existingValues["/packages/0/amount_vat_included_krw"], 198000);
  assert.equal(resolved.readyToProceed, true);
});

test("AI-S4: 제한 보정(remapped_from) 후보는 값·인용이 유지된 경우에만 ai_remapped로 제안한다", () => {
  const session = mergeAiCandidates({
    sourceText: SOURCE,
    existingValues: {},
    requiredPaths: ["/packages/0/amount_vat_included_krw"],
    aiResult: {
      ok: true,
      candidates: [
        {
          field: "/packages/0/amount_vat_included_krw",
          remapped_from: "/price",
          value: 180000,
          quote: "가격은 180,000원입니다.",
        },
      ],
    },
  });

  assert.equal(session.suggestions["/packages/0/amount_vat_included_krw"].source, "ai_remapped");
  assert.equal(session.suggestions["/packages/0/amount_vat_included_krw"].remappedFrom, "/price");
  assert.equal(session.readyToProceed, true);
});

test("AI-S5: 원문에 없는 환각 값이나 불일치 인용은 자동 차단한다", () => {
  assert.equal(isGroundedCandidate(SOURCE, 999000, "가격은 180,000원입니다."), false);
  assert.equal(isGroundedCandidate(SOURCE, 180000, "원문에 없는 문장"), false);

  const session = mergeAiCandidates({
    sourceText: SOURCE,
    existingValues: {},
    requiredPaths: ["/packages/0/amount_vat_included_krw"],
    aiResult: {
      ok: true,
      candidates: [
        { field: "/packages/0/amount_vat_included_krw", value: 999000, quote: "가격은 180,000원입니다." },
      ],
    },
  });

  assert.equal(session.suggestions["/packages/0/amount_vat_included_krw"], undefined);
  assert.equal(session.rejected[0].reason, "ungrounded");
  assert.equal(session.readyToProceed, false);
});

test("AI-S6: 모델 장애·타임아웃 시 기존 입력을 보존하고 수동 모드로 안전 폴백한다", () => {
  const session = mergeAiCandidates({
    sourceText: SOURCE,
    existingValues: { "/title": "작성 중이던 제목" },
    requiredPaths: REQUIRED,
    aiResult: { ok: false, errorCode: "MODEL_UNAVAILABLE" },
  });

  assert.equal(session.mode, "fallback_manual");
  assert.equal(session.existingValues["/title"], "작성 중이던 제목");
  assert.equal(session.readyToProceed, false);
  const evalMetrics = evaluateAiAssistSession(session, { requiredPaths: REQUIRED });
  assert.equal(evalMetrics.ec04_fallbackSafe, true);
});

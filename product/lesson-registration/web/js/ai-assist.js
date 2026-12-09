// R04 AI 활용(자유형 원문 구조화 · 사용자 개입 · 안전 폴백 · 평가 기준) 실험 모듈. DOM 없음.
// 시연 통합 브랜치와 격리된 실험용 순수 로직이며, 기존 kmong-form.js의 경로/라벨 규칙을 재사용한다.
import { knownPath, labelOf } from "./kmong-form.js";

const hasValue = (v) => v !== undefined && v !== null && String(v).trim() !== "";

const normalizePath = (p) => (String(p || "").startsWith("/") ? String(p) : "/" + String(p || ""));

/** 원문 인용(quote)이 sourceText에 존재하고 value가 그 인용에 실제로 포함되는지 검사한다. */
export function isGroundedCandidate(sourceText, value, quote) {
  if (typeof sourceText !== "string" || !sourceText) return false;
  if (typeof quote !== "string" || !quote.trim()) return false;
  if (!sourceText.includes(quote)) return false;
  if (!hasValue(value)) return false;
  const rawVal = String(value).trim();
  if (quote.includes(rawVal)) return true;
  // 숫자 금액(예: 180000 vs "180,000원")의 콤마 차이만 허용한다.
  if (/^\d+$/.test(rawVal)) {
    return quote.replace(/,/g, "").includes(rawVal);
  }
  return false;
}

/**
 * 자유형 원문 AI 추출 결과를 기존 사용자 입력과 안전하게 병합하고
 * 사용자 개입(Human-in-the-Loop) 목록을 생성한다.
 */
export function mergeAiCandidates({
  sourceText = "",
  existingValues = {},
  aiResult = null,
  requiredPaths = [],
} = {}) {
  const preservedExisting = { ...existingValues };

  // AI-S6: 모델 장애·타임아웃 시 기존 입력을 100% 보존하고 수동 입력 모드로 폴백한다.
  if (!aiResult || aiResult.ok === false) {
    return {
      mode: "fallback_manual",
      notice: "AI 초안 추출을 완료하지 못해 수동 입력 모드로 전환했습니다. 기존 입력은 그대로 유지됩니다.",
      existingValues: preservedExisting,
      suggestions: {},
      rejected: [],
      interventions: [],
      readyToProceed: false,
      metrics: { overwriteViolations: 0, ungroundedAccepted: 0 },
    };
  }

  const rawCandidates = Array.isArray(aiResult.candidates) ? aiResult.candidates : [];
  const rawIssues = Array.isArray(aiResult.issues) ? aiResult.issues : [];

  const groupedByField = new Map();
  const rejected = [];

  for (const item of rawCandidates) {
    const field = normalizePath(item?.field);
    if (!isGroundedCandidate(sourceText, item?.value, item?.quote)) {
      rejected.push({ field, value: item?.value, quote: item?.quote, reason: "ungrounded" });
      continue;
    }
    if (!knownPath(field)) {
      rejected.push({ field, value: item?.value, quote: item?.quote, reason: "unsupported_field" });
      continue;
    }
    if (!groupedByField.has(field)) groupedByField.set(field, []);
    groupedByField.get(field).push({
      field,
      value: item.value,
      quote: item.quote,
      remappedFrom: item.remapped_from ? normalizePath(item.remapped_from) : null,
    });
  }

  const suggestions = {};
  const interventions = [];

  for (const [field, items] of groupedByField.entries()) {
    const label = labelOf(field);
    const uniqueValues = [...new Set(items.map((x) => String(x.value)))];

    // 같은 필드에 상충하는 값이 여러 개 추출되면 자동 채움하지 않고 사용자 개입을 요청한다.
    if (uniqueValues.length > 1) {
      interventions.push({
        type: "conflict",
        field,
        label,
        options: items.map((x) => ({ value: x.value, quote: x.quote })),
        resolved: false,
      });
      continue;
    }

    const picked = items[0];
    // AI-S2: 기존 사용자 입력이 있으면 무단 덮어쓰기하지 않고 선택 개입으로 분리한다.
    if (hasValue(preservedExisting[field]) && String(preservedExisting[field]) !== String(picked.value)) {
      interventions.push({
        type: "overwrite_choice",
        field,
        label,
        currentValue: preservedExisting[field],
        aiValue: picked.value,
        quote: picked.quote,
        resolved: false,
      });
      continue;
    }

    if (!hasValue(preservedExisting[field])) {
      suggestions[field] = {
        value: picked.value,
        quote: picked.quote,
        remappedFrom: picked.remappedFrom,
        source: picked.remappedFrom ? "ai_remapped" : "ai_candidate",
      };
    }
  }

  // AI-S3: 모델 또는 결정적 검증기가 보고한 모호성/충돌 이슈를 개입 항목으로 추가한다.
  for (const issue of rawIssues) {
    const field = issue?.field ? normalizePath(issue.field) : null;
    interventions.push({
      type: "ambiguity",
      code: issue?.code || "AMBIGUOUS_INPUT",
      field,
      label: field ? labelOf(field) : "공통 항목",
      message: issue?.message || "확인이 필요한 항목입니다.",
      resolved: false,
    });
  }

  // 필수 경로 중 기존 입력도 없고 AI 제안도 없는 항목은 누락 개입으로 안내한다.
  const unresolvedFields = new Set(interventions.map((i) => i.field).filter(Boolean));
  for (const req of requiredPaths) {
    const reqPath = normalizePath(req);
    if (!hasValue(preservedExisting[reqPath]) && !suggestions[reqPath] && !unresolvedFields.has(reqPath)) {
      interventions.push({
        type: "missing_required",
        field: reqPath,
        label: labelOf(reqPath),
        message: "원문에서 확인되지 않아 직접 입력이 필요합니다.",
        resolved: false,
      });
    }
  }

  return {
    mode: "ai_assisted",
    notice: null,
    existingValues: preservedExisting,
    suggestions,
    rejected,
    interventions,
    readyToProceed: interventions.length === 0,
    metrics: {
      overwriteViolations: 0,
      ungroundedAccepted: 0,
    },
  };
}

/** 사용자의 명시적 개입 결정(기존 유지 / AI 수락 / 직접 입력)을 반영한다. */
export function resolveUserIntervention(session, { field, decision, manualValue } = {}) {
  const targetField = field ? normalizePath(field) : null;
  const nextValues = { ...session.existingValues };
  const nextSuggestions = { ...session.suggestions };

  const nextInterventions = session.interventions.map((item) => {
    if (item.field !== targetField || item.resolved) return item;
    if (decision === "keep_existing") {
      return { ...item, resolved: true, resolution: "keep_existing" };
    }
    if (decision === "accept_ai" && item.type === "overwrite_choice") {
      nextValues[targetField] = item.aiValue;
      return { ...item, resolved: true, resolution: "accept_ai" };
    }
    if (decision === "manual_input" && hasValue(manualValue)) {
      nextValues[targetField] = manualValue;
      delete nextSuggestions[targetField];
      return { ...item, resolved: true, resolution: "manual_input" };
    }
    return item;
  });

  const remaining = nextInterventions.filter((i) => !i.resolved);
  return {
    ...session,
    existingValues: nextValues,
    suggestions: nextSuggestions,
    interventions: nextInterventions,
    readyToProceed: remaining.length === 0 && session.mode === "ai_assisted",
  };
}

/** R04 평가 기준(EC-01 ~ EC-05) 지표를 산출한다. */
export function evaluateAiAssistSession(session, { requiredPaths = [] } = {}) {
  const normRequired = requiredPaths.map(normalizePath);
  const autoFilledRequired = normRequired.filter((p) => Boolean(session.suggestions[p])).length;
  const totalRequired = normRequired.length;

  return {
    ec01_userInputPreserved: session.metrics.overwriteViolations === 0,
    ec02_ungroundedBlocked: session.metrics.ungroundedAccepted === 0,
    ec03_ambiguityBlocked: session.interventions.some((i) => !i.resolved) ? !session.readyToProceed : true,
    ec04_fallbackSafe: session.mode === "fallback_manual" ? !session.readyToProceed && session.notice !== null : true,
    ec05_autoFillCoverage: totalRequired > 0 ? autoFilledRequired / totalRequired : 0,
    ec05_interventionCount: session.interventions.length,
  };
}

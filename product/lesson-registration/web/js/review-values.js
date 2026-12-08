// 서버 검토값(review.values = PlannedValue[])을 미리보기 표시용 모델로 바꾼다(TASK-062 F2). DOM 없음.
// 왜: 강사가 승인 전에 보는 값이 서버가 준비해 승인·실행에 묶는 값과 같아야 한다(HRESP-20261204-03 1·4항).
// - 값은 서버가 준비한 그대로 쓰고 화면은 표시 이름만 붙인다.
// - 서버 값이 없는 항목은 숨기지 않고 '입력값(서버 검토값 아님)'으로 구분한다(D1 안 A: 승인은 허용, 경고 표시).
// - 계약에 자리가 없는 값(요금제 기간 등)은 추정해 표시하지 않는다(D2 안 A).
import { TIERS, buildAnswers, categoryLabel, deliveryLabel, knownPath, labelOf, recruitmentLabel } from "./kmong-form.js";
import { won } from "./ui.js";

// 크몽 입력 화면의 항목 순서. 서버 값의 경로 첫 마디(/title 등)로 어느 입력을 덮었는지 판단한다.
const INPUT_ROOTS = ["title", "category_path", "description", "recruitment", "delivery", "process", "preparation", "region", "main_images", "packages"];
// 서버 경로 이름이 화면 입력 이름과 다를 때만 둔다(R02 표시 매핑 인계 전 잠정).
const PATH_ALIASES = { category: "category_path" };
// 값 하나가 화면 입력 여러 칸을 함께 덮는 경우(R03 220a4001이 계약에 맞춰 본 R02 후보: lesson.delivery = {mode, recruitment}).
const MULTI_ROOTS = { "lesson.delivery": ["delivery", "recruitment"] };
const isObject = (v) => !!v && typeof v === "object" && !Array.isArray(v);

// 경로로 표시 이름을 찾지 못할 때 쓰는 의미 키 이름. 표시 전용이며 값 변환에는 쓰지 않는다.
const KEY_LABELS = {
  "lesson.title": "서비스 제목", "lesson.summary": "요약", "lesson.description": "서비스 설명", "lesson.audience": "모집 대상",
  "lesson.procedure": "서비스 제공 절차", "lesson.client_preparation": "의뢰인 준비사항", "lesson.delivery": "진행 방식",
  "lesson.locations": "지역", "lesson.materials": "자료·이미지", "lesson.price": "가격", "platform.category": "카테고리", "platform.packages": "요금제",
};
const ROLE_LABELS = { LISTING_MAIN: "대표 이미지", LISTING_DETAIL: "상세 이미지", THUMBNAIL: "썸네일", BODY_IMAGE: "본문 이미지", PROFILE: "프로필 이미지", VIDEO: "동영상", PORTFOLIO: "포트폴리오" };
const BASIS_LABELS = { PACKAGE: "요금제 총액", PER_SESSION: "회당 금액", PER_HOUR: "시간당 금액", OTHER_VERIFIED: "기타 기준", UNSPECIFIED: "기준 미지정" };
const TAX_LABELS = { INCLUDED: "VAT 포함", EXCLUDED: "VAT 별도", UNKNOWN: "VAT 미확인" };
// 화면에 보여 주지 않는 내부 값(식별·검증용). 사용자에게 digest·token 원문 표시를 강제하지 않는다(HRESP 3항).
const HIDDEN_KEYS = /digest|token|secret|grant|password|evidence_id|material_id/i;

const rootOf = (path) => {
  const r = String(path || "").split("/").filter(Boolean)[0] || "";
  return PATH_ALIASES[r] || r;
};
/** 서버 값 경로가 요구 경로를 덮는지(같거나 상위 경로). */
export const covers = (valuePath, reqPath) => valuePath === reqPath || String(reqPath).startsWith(String(valuePath) + "/");

export function labelFor({ field_key: key, path }) {
  if (MULTI_ROOTS[key]) return MULTI_ROOTS[key].map((r) => labelOf("/" + r)).join(" · ");
  const root = rootOf(path);
  if (INPUT_ROOTS.includes(root) && knownPath("/" + root)) return labelOf("/" + root);
  return KEY_LABELS[key] || `표시 이름 미정 항목(${key || path || "?"})`;
}

const tierLabel = (key) => TIERS.find((t) => t.tier === key)?.label || key || "요금제";

/** 요금제 배열 → 표 행. 서버 배열 순서를 그대로 둔다. */
export function packageRows(list) {
  return (Array.isArray(list) ? list : []).map((p) => {
    const price = p?.price || {};
    return {
      tier: tierLabel(p?.key), title: p?.title ?? "—", description: p?.description ?? "",
      amount: won(price.amount), basis: BASIS_LABELS[price.basis] || "", tax: TAX_LABELS[price.tax] || "",
      minutes: price.minutes_per_session ?? null, sessions: price.sessions ?? null,
      time: `${price.minutes_per_session ?? "—"}분 × ${price.sessions ?? "—"}회`,
      work_days: p?.work_days ?? null, revision_count: p?.revision_count ?? null,
    };
  });
}

function safeText(value) {
  const s = JSON.stringify(value, (k, v) => (k && HIDDEN_KEYS.test(k) ? undefined : v));
  return s && s.length > 160 ? s.slice(0, 160) + "…" : s || "";
}

/** 서버 값 하나 → 한 줄 문구. 모르는 형식도 숨기지 않고 안전한 요약으로 보여 준다. */
export function formatValue(key, value) {
  if (value === null || value === undefined) return "—";
  if (key === "platform.packages" && Array.isArray(value)) return `${value.length}개 요금제(아래 표)`;
  if (key === "platform.category" && Array.isArray(value)) return categoryLabel(value.join("/")) || value.join(" > ");
  if (key === "lesson.delivery" && isObject(value)) {
    return [value.mode !== undefined ? deliveryLabel(value.mode) : "", value.recruitment !== undefined ? recruitmentLabel(value.recruitment) : ""].filter(Boolean).join(" · ") || "—";
  }
  if (key === "lesson.materials" && Array.isArray(value)) {
    if (!value.length) return "없음";
    return value.map((m) => `${ROLE_LABELS[m?.role] || m?.role || "자료"}(${Number(m?.position ?? 0) + 1}번째)`).join(", ");
  }
  if (typeof value === "string") return value;
  if (typeof value === "number") return String(value);
  if (typeof value === "boolean") return value ? "예" : "아니요";
  if (Array.isArray(value) && value.every((v) => typeof v === "string")) return value.join(" / ");
  return safeText(value);
}

function formatInput(root, value) {
  if (root === "category_path") return categoryLabel(Array.isArray(value) ? value.join("/") : value) || "—";
  if (root === "recruitment") return recruitmentLabel(value);
  if (root === "delivery") return deliveryLabel(value);
  if (root === "main_images") {
    const refs = Array.isArray(value) ? value : [];
    if (!refs.length) return "합성 대표 이미지 없음";
    return refs.map((asset, i) => {
      const identity = asset?.asset_id ? `참조 ${asset.asset_id}` : `이미지 ${i + 1}`;
      const fingerprint = typeof asset?.digest === "string" ? ` · SHA-256 ${asset.digest.slice(0, 16)}` : " · digest 미확인";
      return `${identity}${fingerprint}`;
    }).join(" / ");
  }
  if (root === "region") return `${value?.detail_address || "—"}${value?.public_scope_confirmed ? " (공개 범위 확인)" : ""}`;
  if (root === "packages") return `${Array.isArray(value) ? value.length : 0}개 요금제(아래 표)`;
  return typeof value === "string" ? value : safeText(value);
}

const PKG_COMPARE = [
  ["title", (p) => p?.title, (a) => a?.title],
  ["description", (p) => p?.description, (a) => a?.description],
  ["amount_vat_included_krw", (p) => p?.price?.amount, (a) => a?.amount_vat_included_krw],
  ["minutes_per_session", (p) => p?.price?.minutes_per_session, (a) => a?.minutes_per_session],
  ["sessions", (p) => p?.price?.sessions, (a) => a?.sessions],
  ["work_days", (p) => p?.work_days, (a) => a?.work_days],
  ["revision_count", (p) => p?.revision_count, (a) => a?.revision_count],
];

/** 서버 값과 강사 입력이 다른 곳. 승인 대상은 서버 값이며 차이를 알리기만 한다. */
function diffsOf(v, answers) {
  if (v.presence !== "VALUE") return [];
  if (v.field_key === "lesson.delivery" && isObject(v.value)) {
    return [["delivery", "mode", deliveryLabel], ["recruitment", "recruitment", recruitmentLabel]]
      .filter(([r, k]) => answers["platform." + r] && v.value[k] !== undefined && v.value[k] !== answers["platform." + r].value)
      .map(([r, k, label]) => ({ path: "/" + r, label: labelOf("/" + r), input: label(answers["platform." + r].value), server: label(v.value[k]) }));
  }
  const root = rootOf(v.path);
  const input = answers["platform." + root]?.value;
  if (input === undefined) return [];
  if (v.field_key === "platform.packages" && Array.isArray(v.value) && Array.isArray(input)) {
    const out = [];
    v.value.forEach((p, i) => {
      for (const [k, srv, inp] of PKG_COMPARE) {
        const s = srv(p), a = inp(input[i]);
        if (s !== undefined && a !== undefined && String(s) !== String(a)) out.push({ path: `/packages/${i}/${k}`, label: labelOf(`/packages/${i}/${k}`), input: String(a), server: String(s) });
      }
    });
    if (v.value.length !== input.length) out.push({ path: "/packages", label: "요금제 개수", input: String(input.length), server: String(v.value.length) });
    return out;
  }
  if (typeof v.value === "string" && typeof input === "string" && v.value !== input) return [{ path: v.path, label: labelFor(v), input, server: v.value }];
  if (Array.isArray(v.value) && Array.isArray(input) && v.value.every((x) => typeof x === "string") && v.value.join("/") !== input.join("/")) {
    return [{ path: v.path, label: labelFor(v), input: formatInput(root, input), server: formatValue(v.field_key, v.value) }];
  }
  return [];
}

/**
 * 미리보기 모델.
 * - server: 서버가 준비한 값(승인 대상). packages가 있으면 요금제 표를 서버 값으로 그린다.
 * - inputOnly: 강사가 입력했지만 서버 검토값이 아직 없는 항목(D1 안 A 경고 대상).
 * - missingRequired: 서버가 필수라고 한 경로(field_requirements) 중 검토값이 없는 것.
 * - diffs: 서버 값과 입력이 다른 곳.
 */
export function reviewModel({ review, st }) {
  const values = Array.isArray(review?.values) ? review.values : [];
  const answers = st ? buildAnswers(st) : {};
  const server = values.map((v) => ({
    key: v.field_key, path: v.path, root: rootOf(v.path), label: labelFor(v), presence: v.presence,
    text: v.presence === "CLEAR" ? "비움(이 항목의 값을 지웁니다)" : formatValue(v.field_key, v.value),
    packages: v.field_key === "platform.packages" && v.presence === "VALUE" ? packageRows(v.value) : null,
    raw: v.value,
  }));
  const coveredRoots = new Set(server.flatMap((s) => MULTI_ROOTS[s.key] || [s.root]));
  const inputOnly = INPUT_ROOTS.filter((r) => answers["platform." + r] && !coveredRoots.has(r))
    .map((r) => ({ root: r, label: labelOf("/" + r), text: formatInput(r, answers["platform." + r].value) }));
  const missingRequired = (Array.isArray(review?.field_requirements) ? review.field_requirements : [])
    .filter((r) => r.requirement === "REQUIRED" && !values.some((v) => covers(v.path, r.path)))
    .map((r) => ({ key: r.field_key, path: r.path, label: labelFor(r) }));
  const diffs = values.flatMap((v) => diffsOf(v, answers));
  return { server, inputOnly, missingRequired, diffs, hasServer: server.length > 0, serverPackages: server.find((s) => s.packages)?.packages || null };
}

/** 서버 값이 있으면 그 값을, 없으면 입력값을 고른다(카드 표시용). 출처를 함께 돌려준다. */
export function pick(model, root, inputValue) {
  const s = model?.server.find((x) => x.root === root && x.presence === "VALUE");
  if (s && typeof s.raw === "string") return { value: s.raw, src: "server" };
  return { value: inputValue, src: "input" };
}

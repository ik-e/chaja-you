// 레슨 작성 양식(크몽 등록에 실제로 필요한 필수값 포함). 시안 A의 '레슨 작성' 한 화면에서 모두 입력한다.
// 항목은 R02 모의 프로필(kmong.service_listing.mock.v2)의 필수 항목을 따른다.
// 규칙: 화면은 비어 있는 칸·숫자 형식만 막고, 글자 수·허용 시간 같은 크몽 규격은 R02 준비 결과(이슈)로만 판정한다.
// 원본에 없는 값은 채우지 않는다(합성 예시는 사람이 버튼을 눌렀을 때만).

export const TIERS = [
  { tier: "STANDARD", label: "STANDARD" },
  { tier: "DELUXE", label: "DELUXE" },
  { tier: "PREMIUM", label: "PREMIUM" },
];

export const CATEGORY = [
  { value: "lesson/music/vocal_mock", label: "레슨·실무교육 > 음악 > 보컬(모의)", short: "보컬(모의)" },
  { value: "lesson/music/rap_mock", label: "레슨·실무교육 > 음악 > 랩(모의)", short: "랩(모의)" },
];
const RECRUIT = [{ value: "individual", label: "개인 레슨" }, { value: "group", label: "그룹 교육" }, { value: "corporate", label: "기업 강의" }];
const DELIVERY = [{ value: "online", label: "온라인(화상)" }, { value: "offline", label: "오프라인" }];

// 입력 보조(예시 문장 고르기). 모두 합성 예시이며 크몽 모의 규격(글자 수)을 만족한다. 고른 뒤에도 자유롭게 고칠 수 있다.
const EX = {
  // 제목 예시에는 콜론을 넣지 않는다: 합성 크몽이 제목의 콜론을 거절함(R03 KM-T02b). 실제 허용 여부는 R02·R05가 근거를 대조 중.
  title: ["처음 시작하는 보컬 일대일 레슨", "직장인 퇴근 후 발성 교정 레슨", "한 곡 완창 목표 보컬 트레이닝"],
  description: [
    "호흡과 발성의 기초부터 좋아하는 한 곡 완창까지, 매 회차 녹음 피드백과 연습 과제를 드리는 1:1 보컬 레슨입니다. 첫 수업에서 음역과 목 상태를 함께 확인하고, 수강생의 목표에 맞춰 곡을 고릅니다. 수업은 화상으로 진행합니다.",
    "노래할 때 목이 쉽게 잠기거나 고음이 답답한 분을 위한 발성 교정 레슨입니다. 호흡·공명·발음을 차례로 점검하고, 매 회차 짧은 녹음으로 전후를 비교해 드립니다. 연습 방법은 집에서도 따라 할 수 있게 정리해 드립니다.",
    "목표 곡 한 곡을 정해 4주 동안 완성하는 집중 보컬 트레이닝입니다. 구간별로 나누어 음정·리듬·감정 표현을 다듬고, 마지막 회차에는 완창 녹음본과 다음 단계 연습 계획을 드립니다. 초보자도 참여할 수 있습니다.",
  ],
  process: [
    "첫 수업에서 음역·호흡을 진단하고 목표 곡을 정합니다. 이후 매 회차 발성 연습과 곡 연습을 하고, 녹음 파일로 피드백을 드립니다.",
    "사전 설문으로 목표를 확인한 뒤 첫 회차에 진단을 합니다. 2~3회차는 기초 발성, 4회차는 곡 적용과 녹음 피드백으로 마무리합니다.",
  ],
  preparation: [
    "필수 준비물은 없습니다. 이어폰과 조용한 공간이 있으면 좋고, 연습하고 싶은 곡이 있으면 미리 알려 주세요.",
    "화상 수업이 가능한 기기와 이어폰을 준비해 주세요. 연습하고 싶은 곡의 음원이나 영상 링크를 첫 수업 전에 보내 주시면 좋습니다.",
  ],
  region_detail: ["서울 강남구 (모의 지역)", "부산 해운대구 (모의 지역)"],
};

// part: 화면 나눔(① 기본 정보 basic / ② 진행·가격 plan). control: segment = 고르는 버튼(세그먼트), 그 밖은 입력칸 + 아래 보조.
export const FIELDS = [
  { key: "title", part: "basic", label: "서비스 제목", type: "text", max: 30, hint: "10~30자, 핵심 대상과 결과가 드러나게", placeholder: "예) 처음 시작하는 보컬 일대일 레슨", examples: EX.title },
  { key: "category_path", part: "basic", label: "카테고리", type: "select", control: "segment", options: CATEGORY },
  { key: "description", part: "basic", label: "서비스 설명", type: "textarea", rows: 4, hint: "100자 이상, 진행 방식·준비물 포함", placeholder: "누구에게, 어떤 방식으로, 무엇을 얻게 하는 레슨인지 100자 이상 적어 주세요.", examples: EX.description },
  { key: "recruitment", part: "plan", label: "모집 형태", type: "select", control: "segment", options: RECRUIT },
  { key: "delivery", part: "plan", label: "진행 방식", type: "select", control: "segment", options: DELIVERY },
  { key: "process", part: "plan", label: "서비스 제공 절차", type: "textarea", rows: 3, hint: "50자 이상, 첫 수업부터 마무리까지", placeholder: "첫 수업부터 마무리까지 어떤 순서로 진행하는지 50자 이상 적어 주세요.", examples: EX.process },
  { key: "preparation", part: "plan", label: "의뢰인 준비사항", type: "textarea", rows: 3, hint: "50자 이상, 필수 준비물이 없으면 없다고 적어 주세요", placeholder: "수강생이 미리 준비할 것을 50자 이상 적어 주세요.", examples: EX.preparation },
];
export const REGION_EXAMPLES = EX.region_detail;

const won0 = (n) => `${(n / 10000).toLocaleString("ko-KR")}만 원`;
// choices: 세그먼트로 고르는 숫자 값(모의 규격 안의 값만). examples: 드롭다운으로 고르는 예시 문장.
export const PKG_FIELDS = [
  { key: "title", label: "요금제 제목", type: "text", hint: "20자 이내", placeholder: "예) 기본 4회", examples: ["기본 4회", "심화 4회", "집중 4회"] },
  { key: "description", label: "요금제 설명", type: "text", hint: "60자 이내", placeholder: "예) 월 4회 1:1 기본 레슨", examples: ["월 4회 1:1 기본 레슨", "월 4회 심화 레슨과 녹음 피드백", "월 4회 집중 레슨과 곡 완성 코칭"] },
  { key: "amount_vat_included_krw", label: "금액(VAT 포함·월 총액)", type: "int", unit: "원", placeholder: "예) 180000", choices: [150000, 180000, 240000, 320000].map((v) => ({ value: String(v), label: won0(v) })) },
  { key: "work_days", label: "작업 기간", type: "int", unit: "일", placeholder: "예) 30", choices: [7, 14, 30].map((v) => ({ value: String(v), label: `${v}일` })) },
  { key: "revision_count", label: "수정 횟수", type: "int", unit: "회", placeholder: "예) 1", choices: [0, 1, 2, 3].map((v) => ({ value: String(v), label: `${v}회` })) },
  { key: "minutes_per_session", label: "회당 수업 시간", type: "int", unit: "분", hint: "모의 규격: 30~540분, 15분 단위", placeholder: "예) 60", choices: [30, 45, 60, 90, 120].map((v) => ({ value: String(v), label: `${v}분` })) },
  { key: "sessions", label: "월 수업 횟수", type: "int", unit: "회", hint: "모의 규격: 월 4회", placeholder: "예) 4", choices: [{ value: "4", label: "4회" }] },
];

const BASIC_ROOTS = new Set(["title", "category_path", "description", "main_images"]);
/** 오류 경로가 어느 화면(① basic / ② plan)에 있는지. */
export const partOf = (path) => (BASIC_ROOTS.has(path.split("/").filter(Boolean)[0]) ? "basic" : "plan");

/** 화면에 입력칸이 있는 경로인지(지금 보이지 않는 화면의 칸도 포함). 서버 이슈를 칸에 붙일 때 쓴다. */
export function knownPath(path) {
  const p = path.split("/").filter(Boolean);
  if (p[0] === "packages") return p.length === 1 || (p.length === 3 && !!TIERS[Number(p[1])] && PKG_FIELDS.some((f) => f.key === p[2]));
  return p.length === 1 && (FIELDS.some((f) => f.key === p[0]) || p[0] === "main_images" || p[0] === "region");
}

// 실제 이미지 업로드는 이번 모의 범위 밖: R02 fixture의 합성 이미지 1장을 쓴다.
export const MOCK_IMAGE = {
  asset_id: "synthetic-image",
  digest: "845c28a150885b6b3c3318a0dc2ed38c49bbcdce57bc2146d2d2e459e39b19e7",
  mime: "image/png", bytes: 118, width: 652, height: 488, rights_confirmed: true,
};
export const MOCK_REGION = { region_key: "mock_region", district_key: "mock_district" };

export const emptyState = () => ({
  title: "", category_path: "", description: "", recruitment: "", delivery: "", process: "", preparation: "",
  region_detail: "", region_confirmed: false, use_image: false,
  packages: TIERS.map(() => Object.fromEntries(PKG_FIELDS.map((f) => [f.key, ""]))),
});

/** 합성 예시(실제 강사·연락처 정보 아님). 사람이 '합성 예시로 채우기'를 눌렀을 때만 쓴다. */
export function sampleState() {
  const pk = (title, description, amount, revision, minutes) => ({ title, description, amount_vat_included_krw: amount, work_days: "30", revision_count: revision, minutes_per_session: minutes, sessions: "4" });
  return {
    title: "처음 시작하는 보컬 일대일 레슨",
    category_path: "lesson/music/vocal_mock",
    description: "호흡과 발성의 기초부터 좋아하는 한 곡 완창까지, 매 회차 녹음 피드백과 연습 과제를 드리는 1:1 보컬 레슨입니다. 첫 수업에서 음역과 목 상태를 함께 확인하고, 수강생의 목표에 맞춰 곡을 고릅니다. 수업은 화상으로 진행합니다.",
    recruitment: "individual", delivery: "online",
    process: "첫 수업에서 음역·호흡을 진단하고 목표 곡을 정합니다. 이후 매 회차 발성 연습과 곡 연습을 하고, 녹음 파일로 피드백을 드립니다.",
    preparation: "필수 준비물은 없습니다. 이어폰과 조용한 공간이 있으면 좋고, 연습하고 싶은 곡이 있으면 미리 알려 주세요.",
    region_detail: "", region_confirmed: false, use_image: true,
    packages: [pk("기본 4회", "월 4회 1:1 기본 레슨", "180000", "0", "60"), pk("심화 4회", "월 4회 심화 레슨과 녹음 피드백", "240000", "1", "90"), pk("집중 4회", "월 4회 집중 레슨과 곡 완성 코칭", "320000", "2", "120")],
  };
}

const num = (s) => (/^\d+$/.test(String(s ?? "").trim()) ? Number(String(s).trim()) : null);
const optLabel = (opts, v) => opts.find((o) => o.value === v)?.label || v || "";
export const categoryLabel = (v) => optLabel(CATEGORY, v);
export const deliveryLabel = (v) => optLabel(DELIVERY, v);
export const recruitmentLabel = (v) => optLabel(RECRUIT, v);

/** 양식 → 레슨 content 값. 레슨 공통 키(lesson.*)와 크몽 입력(kmong.*)을 함께 최신본에 남긴다. */
export function toLessonValues(st) {
  const p0 = st.packages[0] || {};
  return {
    "lesson.title": st.title.trim(),
    "lesson.description": st.description.trim(),
    "lesson.minutes_per_session": num(p0.minutes_per_session),
    "lesson.price": num(p0.amount_vat_included_krw),
    "lesson.sessions_per_month": num(p0.sessions),
    "kmong.category_path": st.category_path,
    "kmong.recruitment": st.recruitment,
    "kmong.delivery": st.delivery,
    "kmong.process": st.process.trim(),
    "kmong.preparation": st.preparation.trim(),
    "kmong.region_detail": st.delivery === "offline" ? st.region_detail.trim() : "",
    "kmong.region_confirmed": st.delivery === "offline" && st.region_confirmed ? true : null,
    "kmong.use_mock_image": st.use_image ? true : null,
    // 요금제 칸이 모두 비어 있으면 보내지 않는다(빈 새 레슨이 '저장 안 된 입력'으로 보이지 않게).
    "kmong.packages": st.packages.some((p) => PKG_FIELDS.some((f) => String(p[f.key] ?? "").trim()))
      ? st.packages.map((p) => Object.fromEntries(PKG_FIELDS.map((f) => [f.key, String(p[f.key] ?? "").trim()]))) : null,
  };
}

/** 레슨 content 값 → 양식. 없는 값은 비워 둔다. */
export function fromLessonValues(v) {
  const st = emptyState();
  const s = (k) => (v[k] === undefined || v[k] === null ? "" : String(v[k]));
  Object.assign(st, {
    title: s("lesson.title"), description: s("lesson.description"), category_path: s("kmong.category_path"), recruitment: s("kmong.recruitment"),
    delivery: s("kmong.delivery"), process: s("kmong.process"), preparation: s("kmong.preparation"), region_detail: s("kmong.region_detail"),
    region_confirmed: v["kmong.region_confirmed"] === true, use_image: v["kmong.use_mock_image"] === true,
  });
  if (Array.isArray(v["kmong.packages"])) {
    st.packages = TIERS.map((_, i) => Object.fromEntries(PKG_FIELDS.map((f) => [f.key, String(v["kmong.packages"][i]?.[f.key] ?? "")])));
  } else {
    // 이전 양식(P1)으로 저장한 레슨: 요금제 1에만 옮긴다.
    st.packages[0].minutes_per_session = s("lesson.minutes_per_session");
    st.packages[0].amount_vat_included_krw = s("lesson.price");
    st.packages[0].sessions = s("lesson.sessions_per_month");
  }
  return st;
}

const LABELS = Object.fromEntries([...FIELDS, { key: "main_images", label: "대표 이미지" }, { key: "region", label: "지역·상세주소" }, { key: "packages", label: "가격 정보" }].map((f) => [f.key, f.label]));
const PKG_LABELS = Object.fromEntries(PKG_FIELDS.map((f) => [f.key, f.label]));

export function labelOf(path) {
  const parts = path.split("/").filter(Boolean);
  if (parts[0] === "packages" && parts.length >= 3) return `${TIERS[Number(parts[1])]?.label || "요금제"} ${PKG_LABELS[parts[2]] || parts[2]}`;
  if (parts[0] === "packages" && parts.length === 2) return `${TIERS[Number(parts[1])]?.label || "요금제"} 요금제`;
  return LABELS[parts[0]] || path;
}

/** 확정 저장 전 화면 검사: 빈 칸과 숫자 형식만. 결과는 {경로: 문구}. part를 주면 그 화면의 칸만 본다. */
export function checkRequired(st, part) {
  const errors = {};
  for (const f of FIELDS) if (!String(st[f.key] ?? "").trim()) errors["/" + f.key] = `${f.label}: 입력해 주세요.`;
  if (!st.use_image) errors["/main_images"] = "대표 이미지: 모의 대표 이미지 사용에 체크해 주세요.";
  if (st.delivery === "offline" && (!st.region_detail.trim() || !st.region_confirmed)) errors["/region"] = "지역·상세주소: 주소를 적고 공개 범위를 확인해 주세요.";
  st.packages.forEach((p, i) => {
    for (const f of PKG_FIELDS) {
      const raw = String(p[f.key] ?? "").trim();
      const path = `/packages/${i}/${f.key}`;
      if (!raw) errors[path] = `${labelOf(path)}: 입력해 주세요.`;
      else if (f.type === "int" && num(raw) === null) errors[path] = `${labelOf(path)}: 숫자만 입력해 주세요.`;
    }
  });
  if (!part) return errors;
  return Object.fromEntries(Object.entries(errors).filter(([p]) => partOf(p) === part));
}

/** 가이드 패널의 필수 입력 점검표: 화면(part)별 항목과 채움 여부. 규격 판정이 아니라 '채웠는지'만 본다. */
export function checklist(st, part) {
  const filled = (v) => String(v ?? "").trim() !== "";
  const items = FIELDS.filter((f) => f.part === part).map((f) => ({ path: "/" + f.key, label: f.label, done: filled(st[f.key]) }));
  if (part === "basic") items.push({ path: "/main_images", label: "대표 이미지", done: st.use_image === true });
  if (part === "plan") {
    if (st.delivery === "offline") items.splice(2, 0, { path: "/region", label: "지역·상세주소", done: filled(st.region_detail) && st.region_confirmed === true });
    TIERS.forEach((t, i) => items.push({ path: `/packages/${i}/title`, label: `${t.label} 요금제`, done: PKG_FIELDS.every((f) => filled(st.packages[i][f.key])) }));
  }
  return items;
}

/** 오류 요약: 요금제 칸은 요금제마다 한 줄로 묶어 첫 칸으로 이동한다. */
export function summarize(errors) {
  const out = []; const tiers = {};
  for (const [path, msg] of Object.entries(errors)) {
    const m = path.match(/^\/packages\/(\d+)\//);
    if (!m) { out.push({ path, text: msg }); continue; }
    (tiers[m[1]] ||= []).push(path);
  }
  for (const [i, paths] of Object.entries(tiers)) {
    out.push({ path: paths[0], text: paths.length === 1 ? errors[paths[0]] : `${TIERS[i].label} 요금제: ${paths.length}칸을 확인해 주세요.` });
  }
  return out;
}

/** 양식 → R02 준비 입력(answers). 비어 있는 칸은 보내지 않고 입력값을 바꾸지 않는다. */
export function buildAnswers(st) {
  const answers = {};
  const put = (key, value) => { answers["platform." + key] = { presence: "VALUE", value }; };
  for (const f of FIELDS) {
    const v = String(st[f.key] ?? "").trim();
    if (v) put(f.key, f.key === "category_path" ? v.split("/") : v);
  }
  if (st.use_image) put("main_images", [MOCK_IMAGE]);
  if (st.delivery === "offline" && (st.region_detail.trim() || st.region_confirmed)) {
    put("region", { ...MOCK_REGION, detail_address: st.region_detail.trim(), public_scope_confirmed: st.region_confirmed === true });
  }
  const pkgs = [];
  st.packages.forEach((p, i) => {
    const out = { tier: TIERS[i].tier, period: "month" }; let any = false;
    for (const f of PKG_FIELDS) {
      const raw = String(p[f.key] ?? "").trim();
      if (!raw) continue;
      any = true;
      if (f.type === "int") { const n = num(raw); if (n !== null) out[f.key] = n; } else out[f.key] = raw;
    }
    if (any) pkgs.push(out);
  });
  if (pkgs.length) put("packages", pkgs);
  return answers;
}

/** (code, field_path) → 문구. 서버 이슈에는 문구가 없다. */
export function issueMessage(issue) {
  const name = labelOf(issue.field_path);
  if (issue.code === "missing") return `${name}: 입력해 주세요.`;
  if (issue.code === "invalid") return `${name}: 크몽 규격에 맞지 않습니다. 입력한 값은 그대로 두었습니다.`;
  return `${name}: 확인해 주세요. (${issue.code})`;
}

/** 이슈를 입력칸에 연결한다. 정확한 칸이 없으면 상위 경로로, 그래도 없으면 loose로. */
export function placeIssues(issues, hasField) {
  const byPath = {}; const loose = [];
  for (const it of issues) {
    let p = it.field_path;
    while (p && !hasField(p)) p = p.slice(0, p.lastIndexOf("/"));
    if (p) (byPath[p] ||= []).push(it); else loose.push(it);
  }
  return { byPath, loose };
}

/** 1회 환산 금액(안내용, 서버 값 아님). 월 총액과 구별해 보여 주기 위함(UI-07). */
export function perSession(amount, sessions) {
  const a = num(amount), s = num(sessions);
  return a !== null && s ? Math.round(a / s) : null;
}

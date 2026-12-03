// 크몽 등록 정보 입력(P2). R02 모의 프로필(kmong.service_listing.mock.v2)의 항목을 따른다.
// 규격 판정(허용 시간·글자 수 등)은 화면이 아니라 R02 준비 모듈이 한다. 화면은 형식(숫자 여부)만 거르고,
// 서버가 돌려준 이슈를 (code, field_path)로 입력칸 옆에 보여 준다(PreparationIssue에는 문구가 없다).

export const TIERS = [
  { tier: "STANDARD", label: "요금제 1 (STANDARD)" },
  { tier: "DELUXE", label: "요금제 2 (DELUXE)" },
  { tier: "PREMIUM", label: "요금제 3 (PREMIUM)" },
];

export const TOP_FIELDS = [
  { key: "title", label: "서비스 제목", type: "text", hint: "크몽에 보일 제목입니다." },
  { key: "category_path", label: "카테고리", type: "select", options: [
    { value: "lesson/music/vocal_mock", label: "레슨 > 음악 > 보컬(모의)" },
    { value: "lesson/music/rap_mock", label: "레슨 > 음악 > 랩(모의)" }] },
  { key: "description", label: "서비스 설명", type: "textarea", rows: 5 },
  { key: "recruitment", label: "모집 형태", type: "select", options: [
    { value: "individual", label: "개인 레슨" }, { value: "group", label: "그룹 교육" }, { value: "corporate", label: "기업 강의" }] },
  { key: "delivery", label: "제공 방식", type: "select", options: [
    { value: "offline", label: "오프라인" }, { value: "online", label: "온라인" }] },
  { key: "process", label: "서비스 제공 절차", type: "textarea", rows: 4 },
  { key: "preparation", label: "의뢰인 준비사항", type: "textarea", rows: 4 },
];

export const PKG_FIELDS = [
  { key: "title", label: "제목", type: "text" },
  { key: "description", label: "설명", type: "text" },
  { key: "amount_vat_included_krw", label: "금액(VAT 포함, 월 총액)", type: "int", unit: "원" },
  { key: "work_days", label: "작업 기간", type: "int", unit: "일" },
  { key: "revision_count", label: "수정 횟수", type: "int", unit: "회" },
  { key: "minutes_per_session", label: "회당 수업 시간", type: "int", unit: "분" },
  { key: "sessions", label: "횟수", type: "int", unit: "회" },
];

// 모의 대표 이미지: 실제 업로드는 이번 범위 밖이므로 R02 fixture의 합성 이미지 1장을 쓴다.
export const MOCK_IMAGE = {
  asset_id: "synthetic-image",
  digest: "845c28a150885b6b3c3318a0dc2ed38c49bbcdce57bc2146d2d2e459e39b19e7",
  mime: "image/png", bytes: 118, width: 652, height: 488, rights_confirmed: true,
};
export const MOCK_REGION = { region_key: "mock_region", district_key: "mock_district" };

/** 레슨 최신본 값에서 요금제 1에 가져올 수 있는 값. 값이 없으면 비워 둔다(만들어 넣지 않음). */
export function prefillFromLesson(lessonValues) {
  const pick = (k) => (lessonValues[k] === undefined ? "" : String(lessonValues[k]));
  return {
    top: { title: pick("lesson.title"), description: pick("lesson.description"), delivery: "", recruitment: "", category_path: "", process: "", preparation: "" },
    useImage: false,
    region: { detail_address: "", confirmed: false },
    packages: TIERS.map((t, i) => ({
      title: "", description: "",
      amount_vat_included_krw: i === 0 ? pick("lesson.price") : "",
      work_days: "", revision_count: "",
      minutes_per_session: i === 0 ? pick("lesson.minutes_per_session") : "",
      sessions: i === 0 ? pick("lesson.sessions_per_month") : "",
    })),
  };
}

const num = (s) => (/^\d+$/.test(String(s).trim()) ? Number(String(s).trim()) : null);

/** 화면 상태 → 서버 answers. 비어 있는 칸은 보내지 않고, 입력한 값은 바꾸지 않는다. 숫자가 아닌 칸은 errors로 돌려준다. */
export function buildAnswers(state) {
  const answers = {}; const errors = {};
  const put = (key, value) => { answers["platform." + key] = { presence: "VALUE", value }; };
  for (const f of TOP_FIELDS) {
    const v = String(state.top[f.key] ?? "").trim();
    if (!v) continue;
    put(f.key, f.key === "category_path" ? v.split("/") : v);
  }
  if (state.useImage) put("main_images", [MOCK_IMAGE]);
  if (state.top.delivery === "offline" && (state.region.detail_address.trim() || state.region.confirmed)) {
    put("region", { ...MOCK_REGION, detail_address: state.region.detail_address.trim(), public_scope_confirmed: state.region.confirmed === true });
  }
  const pkgs = [];
  state.packages.forEach((p, i) => {
    const out = { tier: TIERS[i].tier, period: "month" };
    let any = false;
    for (const f of PKG_FIELDS) {
      const raw = String(p[f.key] ?? "").trim();
      if (!raw) continue;
      any = true;
      if (f.type === "int") {
        const n = num(raw);
        if (n === null) errors[`/packages/${i}/${f.key}`] = `${f.label}: 숫자만 입력해 주세요.`;
        else out[f.key] = n;
      } else out[f.key] = raw;
    }
    if (any) pkgs.push(out);
  });
  if (pkgs.length) put("packages", pkgs);
  return { answers, errors };
}

const LABELS = Object.fromEntries([...TOP_FIELDS, { key: "main_images", label: "메인 이미지" }, { key: "region", label: "지역·상세주소" }, { key: "packages", label: "가격 정보" }].map((f) => [f.key, f.label]));
const PKG_LABELS = Object.fromEntries(PKG_FIELDS.map((f) => [f.key, f.label]));

/** 이슈 경로 → 사람이 읽는 항목 이름. */
export function labelOf(path) {
  const parts = path.split("/").filter(Boolean);
  if (parts[0] === "packages" && parts.length >= 3) return `요금제 ${Number(parts[1]) + 1}의 ${PKG_LABELS[parts[2]] || parts[2]}`;
  if (parts[0] === "packages" && parts.length === 2) return `요금제 ${Number(parts[1]) + 1}`;
  return LABELS[parts[0]] || path;
}

/** (code, field_path) → 문구. 서버가 입력값을 바꾸지 않으므로 문구도 "값을 고쳐 달라"는 안내만 한다. */
export function issueMessage(issue) {
  const name = labelOf(issue.field_path);
  if (issue.code === "missing") return `${name}: 입력해 주세요.`;
  if (issue.code === "invalid") return `${name}: 크몽 규격에 맞지 않는 값입니다. 입력한 값은 그대로 두었으니 확인해 주세요.`;
  return `${name}: 확인해 주세요. (${issue.code})`;
}

/** 이슈를 입력칸에 연결한다. 정확한 칸이 없으면 상위 경로, 그래도 없으면 위쪽 목록으로 보낸다. */
export function placeIssues(issues, hasField) {
  const byPath = {}; const loose = [];
  for (const it of issues) {
    let p = it.field_path;
    while (p && !hasField(p)) p = p.slice(0, p.lastIndexOf("/"));
    if (p) (byPath[p] ||= []).push(it); else loose.push(it);
  }
  return { byPath, loose };
}

/** 1회 환산 금액(안내용). 월 총액과 구별해 보여 주기 위함이며 서버 값이 아니다. */
export function perSession(amount, sessions) {
  const a = num(amount), s = num(sessions);
  return a !== null && s ? Math.round(a / s) : null;
}

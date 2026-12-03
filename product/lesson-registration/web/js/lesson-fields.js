// 레슨 입력 항목. 키 이름은 한곳에서만 정의한다.
// 주의: R02 정보 준비 모듈이 읽는 lesson.* 항목 키 대응표는 R02 확인 전이다(KM-T-EVIDENCE "항목 키 대응표는 R02 답변 전").
// 서버는 lesson.title만 목록 제목으로 쓰고 나머지 키는 자유 형식으로 저장한다.
export const FIELDS = [
  { key: "lesson.title", label: "레슨 이름", type: "text", required: true, max: 60, hint: "예: 성인 입문 피아노 1:1 레슨" },
  { key: "lesson.description", label: "레슨 소개", type: "textarea", required: false, max: 1000, hint: "수강생이 알아야 할 내용을 적어 주세요." },
  { key: "lesson.sessions_per_month", label: "월 수업 횟수", type: "int", required: true, min: 1, max: 31, unit: "회", hint: "한 달에 몇 번 수업하나요?" },
  { key: "lesson.minutes_per_session", label: "회당 수업 시간", type: "int", required: true, min: 1, max: 1440, unit: "분", hint: "크몽에 맞지 않는 시간이면 다음 단계에서 이 칸 옆에 안내가 나옵니다." },
  { key: "lesson.price", label: "총 수강료", type: "int", required: true, min: 0, max: 100000000, unit: "원", hint: "월 기준 총액입니다. 회당 금액이 아닙니다." },
];

export const won = (n) => (typeof n === "number" ? n.toLocaleString("ko-KR") + "원" : "—");

/** 화면 입력 문자열 → 값. 빈 칸은 null, 숫자 칸의 잘못된 입력은 {error}. */
export function parseField(field, raw) {
  const text = String(raw ?? "").trim();
  if (text === "") return { value: null };
  if (field.type === "int") {
    if (!/^\d+$/.test(text)) return { value: null, error: `${field.label}: 숫자만 입력해 주세요.` };
    const n = Number(text);
    if (field.min !== undefined && n < field.min) return { value: null, error: `${field.label}: ${field.min}${field.unit || ""} 이상으로 입력해 주세요.` };
    if (field.max !== undefined && n > field.max) return { value: null, error: `${field.label}: ${field.max}${field.unit || ""} 이하로 입력해 주세요.` };
    return { value: n };
  }
  if (field.max && text.length > field.max) return { value: null, error: `${field.label}: ${field.max}자 이하로 입력해 주세요.` };
  return { value: text };
}

/** 모든 칸을 검사한다. 저장은 빈 칸을 허용하고, 확정은 필수 칸이 채워져야 한다. */
export function validate(rawValues, { forCommit = false } = {}) {
  const values = {};
  const errors = {};
  for (const f of FIELDS) {
    const r = parseField(f, rawValues[f.key]);
    values[f.key] = r.value;
    if (r.error) errors[f.key] = r.error;
    else if (forCommit && f.required && r.value === null) errors[f.key] = `${f.label}: 입력해 주세요.`;
  }
  return { values, errors, ok: Object.keys(errors).length === 0 };
}

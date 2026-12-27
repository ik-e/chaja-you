export const FIELDS = [['registration_status', '등록'], ['exposure_status', '노출'], ['review', '심사'], ['student_requests', '수강 요청']];
const STATES = { absent: '없음', not_applicable: '해당 없음', unsupported: '확인할 수 없는 항목', unknown: '확인하지 못함' };
/** 플랫폼이 준 값은 그대로 보이고, 값이 없으면 왜 없는지를 적는다. */
export const fieldText = (name, field) => (field.state !== 'present' ? STATES[field.state] : name === 'student_requests' ? `${field.value.toLocaleString('ko-KR')}건` : field.value);

const later = (a, b) => Date.parse(a) - Date.parse(b);
/** 네 상태 가운데 가장 나중에 확인한 시각. 확인한 적이 없으면 null. */
export const checkedAt = (o) => FIELDS.map(([name]) => o[name]?.observed_at).filter(Boolean).sort(later).at(-1) ?? null;
/** 서버는 지난 실패를 지우지 않고 함께 준다. 그 뒤에 다시 확인했으면 최근 실패가 아니다. */
export function failureOf(o) {
  if (!o.error) return null; const checked = checkedAt(o);
  return checked && later(checked, o.attempted_at) > 0 ? null : { at: o.attempted_at, partial: o.error.code === 'OBSERVATION_PARTIAL' };
}

const two = (n) => String(n).padStart(2, '0');
/** 오늘이면 시각만, 아니면 날짜도 적는다. */
export function clock(iso, now = new Date()) { const d = new Date(iso); const time = `${two(d.getHours())}:${two(d.getMinutes())}`; return d.toDateString() === now.toDateString() ? time : `${d.getMonth() + 1}/${d.getDate()} ${time}`; }

// Our minimum cooling-off interval, not a claim about the platform's Retry-After.
// Only this UI tab is covered; do not use it as a server-wide rate-limit guarantee.
export const LOCAL_LOOKUP_COOLDOWN_MS = 5 * 60 * 1000;
const ACCESS_REASONS = Object.freeze({
  http_429: { code:'OBSERVATION_UNKNOWN', label:'요청 제한 (429)', message:'외부 플랫폼이 요청을 제한했습니다. 로그인 실패가 아닙니다.', note:'올리오는 요청 제한 결과를 받은 뒤 최소 5분간 이 화면에서 다시 조회하지 않습니다. 플랫폼의 실제 제한 시간은 확인되지 않았으며, 이후에도 직접 요청해야 합니다.' },
  http_403: { code:'OBSERVATION_UNKNOWN', label:'접근 거부 (403)', message:'외부 플랫폼이 접근을 거부했습니다. 로그인 실패가 아닙니다.', note:'이전에 확인한 내용은 그대로 둡니다. 접근 가능 여부를 확인한 뒤 필요한 경우 직접 다시 조회하세요.' },
  read_support_unverified: { code:'OBSERVATION_BLOCKED', label:'조회 지원 미확인', message:'이 플랫폼의 등록물 조회 경로가 아직 검증되지 않았습니다.', note:'로그인 요청은 시작하지 않았습니다.' },
  read_support_unsupported: { code:'OBSERVATION_BLOCKED', label:'조회 미지원', message:'이 플랫폼은 현재 등록물 조회를 지원하지 않습니다.', note:'로그인 요청은 시작하지 않았습니다.' },
});
export function readSupportLock(platform) {
  const read = platform?.operations?.READ;
  if (read === 'supported') return null;
  return read === 'unsupported' ? '이 플랫폼은 조회를 지원하지 않습니다.' : '이 플랫폼은 조회를 지원하는지 확인 전입니다.';
}

// Accept a recognized backend reason *and* its contract code; never interpret
// login-required or arbitrary error text as a transport failure.
export function accessFailure(error, scope = 'list', now = Date.now()) {
  const reason = error?.reason_code;
  if (!Object.hasOwn(ACCESS_REASONS, reason) || ACCESS_REASONS[reason].code !== error.code) return null;
  return { reason, scope:scope === 'detail' ? 'detail' : 'list', at:new Date(now).toISOString(), retryNotBefore:reason === 'http_429' ? now + LOCAL_LOOKUP_COOLDOWN_MS : null };
}
export function accessFailureView(value, now = Date.now()) {
  if (!value || !Object.hasOwn(ACCESS_REASONS, value.reason)) return null;
  const wait = value.reason === 'http_429' && Number.isSafeInteger(value.retryNotBefore)
    ? Math.max(0, value.retryNotBefore - now) : 0;
  const { label, message, note } = ACCESS_REASONS[value.reason];
  return { label: value.scope === 'detail' ? '상세 ' + label : label, message, note, wait };
}

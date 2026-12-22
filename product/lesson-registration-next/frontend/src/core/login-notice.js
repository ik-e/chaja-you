const EXPIRED = ['로그인 정보가 만료되었거나 요청이 올바르지 않습니다.', '다시 로그인해 주세요.'];
const BUSY = ['일시적으로 로그인할 수 없습니다.', '잠시 후 다시 시도해 주세요.'];
const ERRORS = new Map([
  ['ACCOUNT_RETIRED', ['탈퇴한 계정입니다.', '폐기된 계정은 자동으로 복구되지 않습니다.']],
  ['LOGIN_CSRF_INVALID', EXPIRED], ['BAD_REQUEST', EXPIRED],
  ['INVALID_GOOGLE_PROOF', ['Google 인증 정보를 확인하지 못했습니다.', '다시 시도해 주세요.']],
  ['UNAVAILABLE', BUSY], ['INTERNAL_ERROR', BUSY],
]);
const STATES = new Map([
  ['auth', { tone: 'warn', title: '로그인이 필요합니다.', text: 'Google로 로그인하면 이어서 쓸 수 있습니다.' }],
  ['signed-out', { tone: 'info', title: '로그아웃했습니다.', text: '이미 승인한 업무는 취소되지 않습니다.' }],
  ['logout-unknown', { tone: 'error', title: '로그아웃을 확인하지 못했습니다.', text: '이 컴퓨터에 로그인이 남아 있을 수 있습니다. 다시 로그아웃해 주세요.', action: 'logout' }],
  ['retired', { tone: 'info', title: '탈퇴했습니다.', text: '계정과 레슨이 폐기되었습니다. 플랫폼에 올린 등록물은 그대로 남아 있습니다.' }],
  ['retire-unknown', { tone: 'error', title: '탈퇴됐는지 확인하지 못했습니다.', text: '같은 계정으로 Google로 다시 로그인하면 탈퇴 여부를 확인할 수 있습니다.' }],
]);

/** 로그인 화면 주소(?error=, ?state=)를 고정 문구로 바꾼다. 주소의 값은 허용한 코드일 때만 돌려준다. */
export function loginNotice(search, { retireCheck = false } = {}) {
  const query = new URLSearchParams(search);
  const state = STATES.get(query.get('state'));
  if (!query.has('error')) return state ? { code: null, action: null, ...state } : null;

  const code = ERRORS.has(query.get('error')) ? query.get('error') : null;
  let [title, text] = ERRORS.get(code) ?? ['로그인하지 못했습니다.', '다시 시도해 주세요.'];
  if (retireCheck && code === 'ACCOUNT_RETIRED') title = '탈퇴가 처리된 것을 확인했습니다.';
  else if (retireCheck) text += ' 탈퇴 여부는 아직 확인하지 못했습니다.';
  return { tone: 'error', title, text, code, action: null };
}

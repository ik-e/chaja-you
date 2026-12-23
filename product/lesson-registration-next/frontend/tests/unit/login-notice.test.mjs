import assert from 'node:assert/strict';
import test from 'node:test';
import { loginNotice } from '../../src/core/login-notice.js';

test('허용한 로그인 오류 6종만 고정 문구로 바꾼다', () => {
  const text = (code) => { const n = loginNotice(`?error=${code}`); assert.equal(n.tone, 'error'); assert.equal(n.code, code); return `${n.title} ${n.text}`; };
  assert.match(text('ACCOUNT_RETIRED'), /탈퇴한 계정입니다.*자동으로 복구되지 않습니다/);
  assert.equal(text('LOGIN_CSRF_INVALID'), text('BAD_REQUEST')); assert.match(text('BAD_REQUEST'), /만료되었거나 요청이 올바르지 않습니다/);
  assert.match(text('INVALID_GOOGLE_PROOF'), /Google 인증 정보를 확인하지 못했습니다/); assert.equal(text('UNAVAILABLE'), text('INTERNAL_ERROR')); assert.match(text('UNAVAILABLE'), /일시적으로 로그인할 수 없습니다/);
});
test('모르는 값은 일반 문구만 보이고 주소의 값을 옮기지 않는다', () => {
  for (const value of ['<img src=x>', 'toString', '__proto__', 'account_retired', '']) {
    const n = loginNotice(`?error=${encodeURIComponent(value)}`); assert.equal(n.code, null); assert.equal(n.title, '로그인하지 못했습니다.');
    if (value) assert.ok(!JSON.stringify(n).includes(value), value);
  }
  assert.equal(loginNotice(''), null); assert.equal(loginNotice('?state=toString'), null); assert.equal(loginNotice('?next=https://evil.example'), null);
});
test('로그아웃과 탈퇴 상태: 확인하지 못한 것은 성공으로 쓰지 않는다', () => {
  assert.equal(loginNotice('?state=signed-out').title, '로그아웃했습니다.'); assert.equal(loginNotice('?state=signed-out').action, null);
  const out = loginNotice('?state=logout-unknown'); assert.equal(out.title, '로그아웃을 확인하지 못했습니다.'); assert.equal(out.action, 'logout'); assert.equal(out.tone, 'error');
  assert.match(loginNotice('?state=retired').title, /탈퇴했습니다/);
  const unknown = loginNotice('?state=retire-unknown'); assert.match(unknown.title, /탈퇴됐는지 확인하지 못했습니다/); assert.match(unknown.text, /Google로 다시 로그인/); assert.equal(unknown.action, null);
  assert.match(loginNotice('?state=auth').title, /로그인이 필요합니다/);
});
test('탈퇴 확인 중에 거절되면 같은 계정인지 모르므로 결과를 단정하지 않는다', () => {
  const n = loginNotice('?error=ACCOUNT_RETIRED', { retireCheck: true }); assert.equal(n.title, '탈퇴한 계정입니다.'); assert.match(n.text, /요청한 계정으로 로그인했다면.*다른 계정으로 로그인했다면.*아직 확인하지 못했습니다/); assert.doesNotMatch(`${n.title} ${n.text}`, /처리된 것을 확인했습니다/);
  for (const code of ['UNAVAILABLE', 'INVALID_GOOGLE_PROOF', 'nope']) assert.match(loginNotice(`?error=${code}`, { retireCheck: true }).text, /탈퇴 여부는 아직 확인하지 못했습니다/);
});

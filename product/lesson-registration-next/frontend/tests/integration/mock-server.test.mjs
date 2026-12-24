import assert from 'node:assert/strict';
import test from 'node:test';
import { createApiClient } from '../../src/core/api-client.js';
import { cookieFetch } from '../support/cookie-fetch.mjs';
import { startMockServer } from '../support/mock-server.mjs';

async function setup(t, { login = true } = {}) {
  const server = await startMockServer(); t.after(() => server.close());
  const web = cookieFetch(server.origin); const api = createApiClient({ fetch: web.fetch, readCookies: web.cookies, timeoutMs: 300 });
  const signIn = (credential = 'mock-credential', proof = 'g1') => { web.jar.set('g_csrf_token', 'g1'); return web.fetch('/auth/google', { method: 'POST', redirect: 'manual', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ credential, g_csrf_token: proof }) }); };
  if (login) await signIn();
  return { server, web, api, signIn };
}

test('로그인 → 조회 → 동의 변경 → 로그아웃', async (t) => {
  const { server, web, api } = await setup(t);
  assert.deepEqual((await api.call('A02')).data, { settings: { background_access: false } });
  assert.equal((await api.call('A05', { body: { background_access: true } })).ok, true); assert.equal(server.state.settings.background_access, true);
  assert.deepEqual((await api.call('L02')).data, []); assert.equal((await api.call('P01')).data[0].name, '크몽');
  assert.equal((await api.call('A04')).ok, true); assert.equal(web.jar.has('session'), false); assert.equal((await api.call('A02')).code, 'AUTH_REQUIRED');
  assert.deepEqual(server.contractErrors, []);
});
test('로그인 실패는 정해진 오류 코드로 돌아온다', async (t) => {
  const { server, signIn } = await setup(t, { login: false });
  assert.equal((await signIn('wrong')).headers.get('location'), '/login?error=INVALID_GOOGLE_PROOF'); assert.equal((await signIn('mock-credential', 'g2')).headers.get('location'), '/login?error=LOGIN_CSRF_INVALID');
  assert.equal((await signIn('')).headers.get('location'), '/login?error=BAD_REQUEST'); server.state.retired = true; assert.equal((await signIn()).headers.get('location'), '/login?error=ACCOUNT_RETIRED');
});
test('CSRF 값이 없거나 계약에 없는 필드를 보내면 거절한다', async (t) => {
  const { server, web, api } = await setup(t);
  const noToken = createApiClient({ fetch: web.fetch, readCookies: () => '' });
  assert.equal((await noToken.call('A05', { body: { background_access: true } })).code, 'CSRF_INVALID');
  assert.equal((await api.call('A05', { body: { background_access: 'yes' } })).code, 'BAD_REQUEST'); assert.equal((await api.call('A05', { body: { background_access: true, extra: 1 } })).code, 'BAD_REQUEST');
  assert.equal(server.state.settings.background_access, false);
});
test('장애 주입: 효과 전과 후의 응답 유실을 모두 불명으로 다루고, 다시 조회하면 실제 상태를 안다', async (t) => {
  const { server, api } = await setup(t);
  for (const [when, kind, stored] of [['before', 'drop', false], ['after', 'drop', true], ['after', 'html', true], ['after', 'hang', true], ['after', 'MUTATION_UNKNOWN', true]]) {
    server.state.settings = { background_access: false }; server.calls.length = 0; server.fail('A05', when, kind);
    const r = await api.call('A05', { body: { background_access: true } });
    assert.equal(r.effect, 'unknown', `${when} ${kind}`); assert.equal(server.calls.length, 1); assert.equal((await api.call('A02')).data.settings.background_access, stored, `${when} ${kind}`);
  }
});
test('계약과 다른 모의 응답은 내보내지 않는다', async (t) => {
  const { server, api } = await setup(t); server.handle('L02', () => ({ message: 'x', data: [{ lesson_id: 1 }] }));
  assert.equal((await api.call('L02')).code, 'INTERNAL_ERROR'); assert.match(server.contractErrors[0], /L02 응답이 계약과 다름/); assert.throws(() => server.handle('Z01', () => {}), /계약에 없는/);
});

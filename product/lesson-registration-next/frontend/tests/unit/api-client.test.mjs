import assert from 'node:assert/strict';
import test from 'node:test';
import { OPERATIONS, createApiClient, materialUrl } from '../../src/core/api-client.js';
import { operations } from '../support/contract.mjs';

const reply = (status, body, headers = {}) => async () => new Response(typeof body === 'string' ? body : JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'X-Request-ID': 'req-1', ...headers } });
const client = (fetch, extra = {}) => createApiClient({ fetch, readCookies: () => 'a=1; XSRF-TOKEN=t%2B1', timeoutMs: 50, ...extra });
const LESSON = '11111111-1111-4111-8111-111111111111';

test('클라이언트의 API 목록은 계약과 같다(A01 양식 전송, F02 화면 이동 제외)', () => {
  const contract = operations.filter((o) => !['A01', 'F02'].includes(o.id)).map((o) => `${o.id} ${o.method} ${o.path}`).sort();
  assert.deepEqual(Object.entries(OPERATIONS).map(([id, [method, path]]) => `${id} ${method} ${path}`).sort(), contract);
});
test('성공하면 data와 요청 번호를 준다', async () => {
  const r = await client(reply(200, { code: 'SUCCESS', message: '좋음', data: { settings: { background_access: true } } })).call('A02');
  assert.deepEqual(r, { ok: true, status: 200, message: '좋음', data: { settings: { background_access: true } }, requestId: 'req-1' });
});
test('조회에는 CSRF 값을 보내지 않고 변경에는 보낸다', async () => {
  const seen = []; const c = client(async (url, init) => { seen.push([url, init]); return reply(200, { code: 'SUCCESS', message: '', data: null })(); });
  await c.call('L03', { params: { lesson_id: LESSON } }); await c.call('L07', { params: { lesson_id: LESSON } }); await c.call('A05', { body: { background_access: true } });
  assert.equal(seen[0][0], `/lessons/${LESSON}`); assert.equal(seen[0][1].headers['X-CSRF-Token'], undefined);
  assert.equal(seen[1][1].headers['X-CSRF-Token'], 't+1'); assert.equal(seen[1][1].body, undefined); assert.equal(seen[1][1].headers['Content-Type'], undefined);
  assert.equal(seen[2][1].headers['Content-Type'], 'application/json'); assert.equal(seen[2][1].body, '{"background_access":true}');
  assert.ok(seen.every(([, i]) => i.credentials === 'same-origin' && i.cache === 'no-store'));
});
test('거절된 변경은 효과 없음으로 구분한다', async () => {
  for (const [status, code] of [[400, 'BAD_REQUEST'], [401, 'AUTH_REQUIRED'], [403, 'CSRF_INVALID'], [404, 'NOT_FOUND'], [409, 'CONFLICT'], [422, 'UNPROCESSABLE'], [503, 'UNAVAILABLE']]) {
    const r = await client(reply(status, { code, message: '이유', data: null })).call('A05', { body: { background_access: true } });
    assert.deepEqual([r.ok, r.effect, r.code, r.message, r.status, r.requestId], [false, 'none', code, '이유', status, 'req-1'], code);
  }
});
test('변경 결과를 알 수 없는 응답은 모두 불명으로 구분하고 다시 보내지 않는다', async () => {
  let timedOut = false;
  const cases = {
    '결과 불명 코드': reply(503, { code: 'MUTATION_UNKNOWN', message: '', data: null }), '서버 내부 오류': reply(500, { code: 'INTERNAL_ERROR', message: '', data: null }),
    '중간 서버의 HTML': reply(502, '<h1>Bad Gateway</h1>'), '깨진 성공 응답': reply(200, '{"code":'), '모양이 다른 성공 응답': reply(200, { hello: 1 }), '모양이 다른 거절 응답': reply(409, { detail: 'x' }),
    '모르는 5xx 코드': reply(503, { code: 'SOMETHING', message: '', data: null }), '연결 끊김': async () => { throw new TypeError('fetch failed'); },
    '응답 없음': (url, init) => new Promise((_, no) => {
      // Node's AbortSignal.timeout timer is unref'ed. A mock fetch has no socket
      // to keep the event loop alive. Keep a bounded ref'ed watchdog only in
      // the test, and independently assert that the real abort occurred.
      const watchdog = setTimeout(() => no(new Error('abort signal did not fire')), 1000);
      init.signal.addEventListener('abort', () => {
        clearTimeout(watchdog); timedOut = init.signal.reason?.name === 'TimeoutError'; no(init.signal.reason);
      }, { once: true });
    }),
  };
  for (const [name, fetch] of Object.entries(cases)) {
    let n = 0; const r = await client((...a) => { n += 1; return fetch(...a); }).call('L05', { params: { lesson_id: LESSON }, body: {} });
    assert.equal(r.ok, false, name); assert.equal(r.effect, 'unknown', name); assert.equal(n, 1, name);
    if (name === '응답 없음') assert.equal(timedOut, true, 'actual timeout signal fired');
  }
});
test('조회 실패는 불명이 아니라 다시 조회할 수 있는 실패다', async () => {
  for (const fetch of [async () => { throw new TypeError('x'); }, reply(500, { code: 'INTERNAL_ERROR', message: '', data: null }), reply(502, '<p>')]) assert.equal((await client(fetch).call('A02')).effect, 'none');
});
test('로그인이 끊기면 한 번 알린다', async () => {
  let n = 0; await client(reply(401, { code: 'AUTH_REQUIRED', message: '', data: null }), { onAuthRequired: () => { n += 1; } }).call('A02'); assert.equal(n, 1);
});
test('주소에 넣는 값은 형식을 확인한다', async () => {
  let n = 0; const c = client(async () => { n += 1; return reply(200, {})(); });
  await assert.rejects(c.call('L03', { params: { lesson_id: '../account' } }), TypeError); await assert.rejects(c.call('W04', { params: { work_id: 0 } }), TypeError);
  await assert.rejects(c.call('L03'), TypeError); await assert.rejects(c.call('Z99'), TypeError); assert.equal(n, 0);
  assert.throws(() => materialUrl('x/../..'), TypeError); assert.equal(materialUrl(LESSON), `/materials/${LESSON}`);
});

test('sends the embedded deployment release for API compatibility fencing', async () => {
  let request;
  const api = client(async (_url, options) => {
    request = options;
    return new Response(JSON.stringify({ code: 'SUCCESS', message: 'ok', data: [] }), {
      status: 200, headers: { 'Content-Type': 'application/json' },
    });
  }, { releaseId: 'release-123' });
  await api.call('P01');
  assert.equal(request.headers['X-Client-Release'], 'release-123');
});

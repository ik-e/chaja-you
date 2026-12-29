import assert from 'node:assert/strict';
import test from 'node:test';
import { createApiClient } from '../../src/core/api-client.js';
import { cookieFetch } from '../support/cookie-fetch.mjs';
import { startMockServer } from '../support/mock-server.mjs';
import { sampleLessons, sampleListings, urlAt, uuid } from '../support/sample-lessons.mjs';

async function setup(t) {
  const server = await startMockServer(); t.after(() => server.close()); const web = cookieFetch(server.origin); const { session, csrf } = server.state.login(); web.jar.set('session', session); web.jar.set('XSRF-TOKEN', csrf);
  server.state.lessons = sampleLessons(); server.state.works.listings = sampleListings();
  const api = createApiClient({ fetch: web.fetch, readCookies: web.cookies, timeoutMs: 300 });
  const read = async (...targets) => { const id = (await api.call('W02', { body: { targets } })).data.work_id; return { id, results: (await api.call('W04', { params: { work_id: id } })).data.results }; };
  const bring = (work_id, ...targets) => api.call('I01', { body: { work_id, targets } }); const pick = (n, lesson_id = null) => ({ platform_id: 1, url: urlAt(1, n), lesson_id });
  return { server, api, read, bring, pick };
}

test('조회 → 불러오기: 새 레슨은 반영본만 생기고, 기존 레슨의 최신본은 그대로다', async (t) => {
  const { server, api, read, bring, pick } = await setup(t); const { id, results } = await read({ platform_id: 1 }, { platform_id: 1, lesson_id: uuid(1) });
  assert.deepEqual(results[0].items.map((i) => i.lesson_id), [null, null, uuid(1), undefined]); assert.equal(results[0].error.code, 'OBSERVATION_PARTIAL'); assert.equal(results[1].items.length, 1);
  const before = structuredClone(server.state.lessons.find((l) => l.lesson_id === uuid(2)).latest); const r = await bring(id, pick(11), pick(12, uuid(2))); assert.equal(r.status, 202);
  const done = (await api.call('W04', { params: { work_id: r.data.work_id } })).data; assert.deepEqual(done.results.map((x) => x.result), ['confirmed', 'confirmed']);
  const fresh = (await api.call('L03', { params: { lesson_id: done.results[0].lesson_id } })).data; assert.deepEqual([fresh.latest, fresh.draft, fresh.applied[0].content.lesson.title], [null, { lesson: { title: '재즈 화성학 1:1' } }, '재즈 화성학 1:1']);
  assert.deepEqual(server.state.lessons.find((l) => l.lesson_id === uuid(2)).latest, before); assert.deepEqual(server.contractErrors, []);
});
test('서버가 받지 않는 불러오기: 확인 못한 등록물, 중복, 이미 연결된 레슨, 끝나지 않은 조회', async (t) => {
  const { server, api, read, bring, pick } = await setup(t); const { id } = await read({ platform_id: 1 });
  assert.equal((await bring(id, pick(13))).code, 'UNPROCESSABLE'); assert.equal((await bring(id, pick(1))).code, 'UNPROCESSABLE'); assert.equal((await bring(id, pick(11, uuid(2)), pick(12, uuid(2)))).code, 'UNPROCESSABLE'); assert.equal((await bring(id, pick(11, uuid(1)))).code, 'CONFLICT'); assert.equal((await bring(999, pick(11))).code, 'NOT_FOUND');
  server.state.works.hold = 'running'; const open = (await api.call('W02', { body: { targets: [{ platform_id: 1 }] } })).data.work_id; assert.equal((await bring(open, pick(11))).code, 'CONFLICT'); assert.deepEqual(server.contractErrors, []);
});
test('불러오기 응답을 잃어도 같은 요청은 기존 업무 번호를 돌려준다', async (t) => {
  const { server, read, bring, pick } = await setup(t); const { id } = await read({ platform_id: 1 }); server.fail('I01', 'after', 'drop');
  assert.equal((await bring(id, pick(11), pick(12))).effect, 'unknown'); const count = server.state.works.rows.size; const again = await bring(id, pick(12), pick(11)); assert.equal(again.ok, true); assert.equal(server.state.works.rows.size, count);
});
test('조회 실패는 앞서 확인한 값을 지우지 않는다', async (t) => {
  const { server, api, read } = await setup(t); server.state.works.readErrors[1] = 'OBSERVATION_UNKNOWN'; await read({ platform_id: 1 }, { platform_id: 1, lesson_id: uuid(1) });
  const [o] = (await api.call('L03', { params: { lesson_id: uuid(1) } })).data.observations; assert.equal(o.review.value, '심사중'); assert.equal(o.error.code, 'OBSERVATION_UNKNOWN'); assert.ok(o.attempted_at); assert.deepEqual(server.contractErrors, []);
});

import assert from 'node:assert/strict';
import test from 'node:test';
import { createApiClient } from '../../src/core/api-client.js';
import { cookieFetch } from '../support/cookie-fetch.mjs';
import { startMockServer } from '../support/mock-server.mjs';
import { SUPPORTED, applied, lesson, sampleListings, short, urlAt, uuid } from '../support/sample-lessons.mjs';

async function setup(t) {
  const server = await startMockServer(); t.after(() => server.close()); const web = cookieFetch(server.origin); const { session, csrf } = server.state.login(); web.jar.set('session', session); web.jar.set('XSRF-TOKEN', csrf);
  for (const p of server.state.platforms) p.operations = { ...SUPPORTED }; server.state.works.listings = sampleListings();
  server.state.lessons = [lesson(1, { latest: short('힙합', { notice: '공지' }), applied: [applied(1, short('옛 제목'))] }), lesson(2, { applied: [applied(1, short('보컬'), 5)] })];
  const api = createApiClient({ fetch: web.fetch, readCookies: web.cookies, timeoutMs: 3000 }); const at = (n, platform_id) => ({ lesson_id: uuid(n), platform_id });
  const prepare = (operation, ...targets) => api.call('W01', { body: { operation, targets } }); const approve = (preparation_id, ...targets) => api.call('W03', { body: { preparation_id, targets } }); const work = async (r) => (await api.call('W04', { params: { work_id: r.data.work_id } })).data;
  return { server, at, prepare, approve, work };
}

test('등록: 준비 → 승인 → 결과. 준비만으로는 아무것도 바뀌지 않는다', async (t) => {
  const { server, at, prepare, approve, work } = await setup(t); const { data } = await prepare('CREATE', at(1, 2), at(1, 1)); assert.deepEqual(data.targets.map((x) => x.executable), [true, false]); assert.equal('target_url' in data.targets[0], false); assert.equal(server.state.lessons[0].applied.length, 1);
  const done = await work(await approve(data.preparation_id, at(1, 2))); assert.deepEqual([done.operation, done.results[0].external_effect, done.results[0].applied_update], ['CREATE', 'confirmed', 'confirmed']); assert.equal(server.state.lessons[0].applied.length, 2); assert.equal(server.state.working.size, 0); assert.deepEqual(server.contractErrors, []);
});
test('수정: 이전 값이 있으면 before가 있고, 모르는 값이면 없다. 삭제: 마지막 연결이면 레슨도 사라진다', async (t) => {
  const { server, at, prepare, approve, work } = await setup(t); const { data } = await prepare('UPDATE', at(1, 1)); assert.deepEqual(data.targets[0].changes.map((c) => [c.label, c.before, c.after]), [['레슨 제목', '옛 제목', '힙합'], ['공지', undefined, '공지']]); assert.equal(data.targets[0].target_url, urlAt(1, 1));
  const gone = (await prepare('DELETE', at(2, 1))).data; assert.deepEqual(gone.targets[0].effects, ['EXTERNAL_DELETE', 'LESSON_RETIRE']); await work(await approve(gone.preparation_id, at(2, 1))); assert.deepEqual(server.state.lessons.map((l) => l.lesson_id), [uuid(1)]); assert.deepEqual(server.contractErrors, []);
});
test('승인: 같은 요청은 같은 업무 번호, 다른 선택·만료·바뀐 레슨·진행 중은 거절한다', async (t) => {
  const { server, at, prepare, approve } = await setup(t); server.state.works.hold = 'running'; const { data } = await prepare('CREATE', at(1, 2), at(1, 3)); server.fail('W03', 'after', 'drop'); assert.equal((await approve(data.preparation_id, at(1, 2), at(1, 3))).effect, 'unknown');
  const again = await approve(data.preparation_id, at(1, 3), at(1, 2)); assert.equal(again.ok, true); assert.equal(server.state.works.rows.size, 1); assert.match((await approve(data.preparation_id, at(1, 2))).message, /이미 다른 대상/); assert.equal((await approve(999, at(1, 2))).code, 'NOT_FOUND');
  const busy = (await prepare('UPDATE', at(1, 1))).data; assert.match((await approve(busy.preparation_id, at(1, 1))).message, /진행 중/); server.state.working.clear(); server.state.lessons[0].latest = short('바뀜'); assert.match((await approve(busy.preparation_id, at(1, 1))).message, /변경되었습니다/); server.state.works.preparations.get(busy.preparation_id).expires = 0; assert.match((await approve(busy.preparation_id, at(1, 1))).message, /만료/);
  const none = await prepare('CREATE', at(1, 1)); assert.equal('preparation_id' in none.data, false); assert.deepEqual(server.contractErrors, []);
});
test('결과 조합은 모두 계약에 맞고, 불명인 등록은 연결을 만들지 않는다', async (t) => {
  for (const name of ['done', 'unrecorded', 'mismatch', 'unsure', 'unknown', 'late', 'failed']) { const { server, at, prepare, approve, work } = await setup(t); server.state.works.outcomes[2] = name; const { data } = await prepare('CREATE', at(1, 2)); const r = (await work(await approve(data.preparation_id, at(1, 2)))).results[0]; assert.equal(Boolean(r.error), name !== 'done'); assert.equal(server.state.lessons[0].applied.length, name === 'done' ? 2 : 1); assert.deepEqual(server.contractErrors, [], name); }
});

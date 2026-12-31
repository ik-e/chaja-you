import assert from 'node:assert/strict';
import test from 'node:test';
import { checkPicks, destinationsFor, importState, needsConfirm, readView } from '../../src/core/import-validator.js';
import { observed, sampleLessons, urlAt, uuid } from '../support/sample-lessons.mjs';

const item = (n, more) => ({ url: urlAt(1, n), title: `등록물 ${n}`, lesson_id: null, observation: observed(), ...more });
const ERROR = { code: 'OBSERVATION_UNKNOWN', message: 'x' }; const unknown = (name) => ({ ...observed(), [name]: { state: 'unknown' } });
const { lesson_id: _, ...unsure } = item(9, { error: ERROR });

test('S32 연결 없음이 확인되고 오류가 없고 네 상태가 모두 확인된 등록물만 고를 수 있다', () => {
  assert.equal(importState(item(1), 'supported').can, true);
  for (const name of ['registration_status', 'exposure_status', 'review', 'student_requests']) assert.equal(importState(item(1, { observation: unknown(name) }), 'supported').can, false, name);
  for (const state of ['absent', 'not_applicable', 'unsupported']) assert.equal(importState(item(1, { observation: { ...observed(), review: { state } } }), 'supported').can, true, state);
  const cases = [[item(1, { lesson_id: uuid(1) }), '연결됨', /이미 연결된 등록물/], [unsure, '연결 확인 못함', /확인하지 못해/], [item(1, { error: ERROR }), '미연결', /확인하지 못해/], [item(1, { observation: { ...observed(), error: ERROR, attempted_at: '2026-12-22T01:00:00Z' } }), '미연결', /확인하지 못해/], [item(1, { lesson_id: uuid(1), missing: true }), '플랫폼에 없음', /찾을 수 없습니다/]];
  for (const [x, label, reason] of cases) { const s = importState(x, 'supported'); assert.equal(s.can, false); assert.equal(s.label, label); assert.match(s.reason, reason); }
  for (const [availability, reason] of [['unsupported', /지원하지 않/], ['unverified', /확인 전/]]) { const s = importState(item(1), availability); assert.equal(s.can, false); assert.match(s.reason, reason); }
});
test('조회 결과: 목록과 연결된 등록물을 합치고, 없음과 확인 못함을 나눈다', () => {
  const list = { platform_id: 1, items: [item(1), item(2, { lesson_id: uuid(1) })] }; const detail = (n, more) => ({ platform_id: 1, lesson_id: uuid(n), items: [], ...more });
  const same = readView([list, detail(1, { items: [item(2, { title: null, lesson_id: uuid(1) })] })], 1); assert.deepEqual(same.items.map((x) => x.title), ['등록물 1', '등록물 2']); assert.equal(same.partial, false); assert.equal(same.failure, null);
  const gone = readView([list, detail(5, { items: [item(5, { title: null, lesson_id: uuid(5) })], error: { code: 'TARGET_NOT_FOUND', message: 'x' } })], 1); assert.deepEqual(gone.items.map((x) => Boolean(x.missing)), [false, false, true]); assert.equal(gone.partial, false); assert.equal(gone.failure, null);
  const partial = readView([{ ...list, error: { code: 'OBSERVATION_PARTIAL', message: 'x' } }], 1); assert.equal(partial.items.length, 2); assert.equal(partial.partial, true); assert.equal(partial.failure, null);
  assert.equal(readView([list, detail(5, { error: ERROR })], 1).partial, true);
  const failed = readView([{ platform_id: 1, items: [], error: ERROR }, detail(5, { error: ERROR })], 1); assert.equal(failed.failure, ERROR);
  const empty = readView([{ platform_id: 1, items: [] }], 1); assert.deepEqual([empty.items.length, empty.failure, empty.partial], [0, null, false]); assert.equal(readView([{ ...list, platform_id: 2 }], 1).items.length, 0);
});
test('연결할 곳: 이미 그 플랫폼에 연결된 레슨과 확인하지 못한 레슨은 고를 수 없다', () => {
  const lessons = [[1, '힙합'], [2, '재즈'], [3, null], [5, '보컬']].map(([n, title]) => ({ lesson_id: uuid(n), title }));
  const rows = destinationsFor(lessons, { linked: new Set([uuid(1)]), unread: new Set([uuid(5)]) });
  assert.deepEqual(rows.map((r) => [r.title, r.blocked]), [['힙합', '이미 연결됨'], ['재즈', null], ['(제목 없는 레슨)', null], ['보컬', '연결 확인 못함']]);
});
test('같은 등록물이나 같은 레슨을 두 번 고르면 모두 표시하고 보낼 것을 만들지 않는다. 새 레슨은 여러 번 고를 수 있다', () => {
  const pick = (n, to = null) => ({ platform_id: 1, url: urlAt(1, n), lesson_id: to });
  assert.deepEqual(checkPicks([pick(1), pick(2), pick(3, uuid(2))]), { targets: [pick(1), pick(2), pick(3, uuid(2))], clashes: new Set() });
  const twice = checkPicks([pick(1, uuid(2)), pick(2, uuid(2)), pick(3)]); assert.equal(twice.targets, null); assert.deepEqual(twice.clashes, new Set([urlAt(1, 1), urlAt(1, 2)]));
  assert.equal(checkPicks([pick(1), pick(1, uuid(2))]).targets, null); assert.equal(checkPicks([]).targets, null);
  assert.equal(needsConfirm([pick(1)]), false); assert.equal(needsConfirm([pick(1), pick(2, uuid(2))]), true); assert.ok(sampleLessons().length);
});

test("Prompie service hierarchy retains empty services without creating import targets",()=>{
  const child=item(1);
  const groups=[{code:"rap",label:"Rap",url:"https://prompie.com/partners/profile/me/service-intro/?service_code=rap",curriculum_urls:[child.url]},
    {code:"vocal",label:"Vocal",url:"https://prompie.com/partners/profile/me/service-intro/?service_code=vocal",curriculum_urls:[]}];
  const result=readView([{platform_id:3,read_status:"confirmed",items:[child],prompie_services:groups}],3);
  assert.deepEqual(result.serviceGroups,groups);
  assert.deepEqual(result.items,[child]);
  const empty=readView([{platform_id:3,read_status:"confirmed",items:[],prompie_services:[groups[1]]}],3);
  assert.equal(empty.items.length,0);assert.equal(empty.serviceGroups.length,1);
  assert.equal(empty.failure,null);
  assert.equal(readView([{platform_id:3,read_status:"partial",items:[child],prompie_services:groups}],3).serviceGroups.length,0);
});

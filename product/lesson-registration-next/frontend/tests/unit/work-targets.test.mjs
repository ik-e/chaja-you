import assert from 'node:assert/strict';
import test from 'node:test';
import { fingerprint, keepPicks, operationGroups, selectionSupport, targetRows, targetState } from '../../src/core/work-targets.js';
import { SUPPORTED, applied, lesson, short, urlAt, uuid } from '../support/sample-lessons.mjs';

const at = (platform_id, more) => ({ platform_id, name: `플랫폼 ${platform_id}`, operations: { ...SUPPORTED, ...more } });
const full = lesson(1, { latest: short('가'), applied: [applied(1, short('나'))] });

test('등록: 지원되고 최신본이 있고 연결이 없을 때만 고를 수 있다. 안 되면 이유와 다음 행동이 있다', () => {
  assert.deepEqual(targetState('CREATE', at(2), full), { can: true, text: '등록할 수 있음', next: null, url: null });
  assert.deepEqual(targetState('CREATE', at(1), full), { can: false, text: '이미 연결된 등록물이 있음', next: 'UPDATE', url: urlAt(1, 1) });
  assert.equal(targetState('CREATE', at(2, { CREATE: 'unverified' }), full).text, '지원 여부 확인 전'); assert.equal(targetState('CREATE', at(2, { CREATE: 'unsupported' }), full).text, '지원하지 않음'); assert.equal(targetState('CREATE', at(2, { CREATE: 'unsupported' }), full).next, 'manual');
  const empty = lesson(2, { draft: short('다') }); assert.deepEqual([targetState('CREATE', at(2), empty).can, targetState('CREATE', at(2), empty).next], [false, 'lesson']); assert.equal(targetState('CREATE', at(2, { CREATE: 'unverified' }), empty).next, 'lesson', '작성안은 최신본으로 만들므로 저장이 먼저다');
});
test('수정과 삭제: 연결이 정확히 하나여야 하고 삭제는 최신본이 없어도 된다', () => {
  assert.equal(targetState('UPDATE', at(1), full).can, true); assert.deepEqual([targetState('UPDATE', at(2), full).can, targetState('UPDATE', at(2), full).next], [false, 'CREATE']); assert.deepEqual([targetState('DELETE', at(2), full).can, targetState('DELETE', at(2), full).next], [false, null]);
  const only = lesson(5, { applied: [applied(1, short('라'))] }); assert.deepEqual([targetState('UPDATE', at(1), only).can, targetState('UPDATE', at(1), only).next], [false, 'lesson']); assert.equal(targetState('DELETE', at(1), only).can, true); assert.equal(targetState('DELETE', at(1, { DELETE: 'unsupported' }), only).can, false); assert.equal(targetState('DELETE', at(1, { DELETE: 'unverified' }), only).next, null);
  const two = lesson(6, { latest: short('마'), applied: [applied(1, short('바')), applied(1, short('사'), 2)] }); for (const op of ['UPDATE', 'DELETE']) assert.match(targetState(op, at(1), two).text, /여러 개/);
});
test('고른 대상은 지금 고를 수 있는 것만 남긴다', () => {
  const rows = targetRows('CREATE', [at(1), at(2)], [full, lesson(2, { latest: short('다') })]); assert.equal(rows.length, 4);
  const pick = (n, platform_id) => ({ lesson_id: uuid(n), platform_id }); assert.deepEqual(keepPicks([pick(1, 1), pick(1, 2), pick(9, 2), pick(2, 1)], rows), [pick(1, 2), pick(2, 1)]);
});
test('통합 선택은 연결을 기준으로 후보 업무를 분류하고 서로 다른 요청으로 묶는다',()=>{const rows=targetRows('APPLY',[at(1),at(2)],[full]);assert.deepEqual(rows.map(r=>r.operation),['UPDATE','CREATE']);assert.deepEqual(operationGroups(rows,[full]).map(g=>[g.operation,g.picks.map(p=>p.platform_id)]),[['CREATE',[2]],['UPDATE',[1]]]);});
test('준비에 쓰이는 내용이 바뀌면 지문이 바뀌고, 임시저장본과 관측은 상관없다', () => {
  assert.notEqual(fingerprint(full), fingerprint({ ...full, latest: short('새') })); assert.notEqual(fingerprint(full), fingerprint({ ...full, applied: [] })); assert.equal(fingerprint(full), fingerprint({ ...full, draft: short('임시'), observations: [{}] }));
  assert.equal(fingerprint({ ...full, latest: { lesson: { title: 'a', summary: 'b' } } }), fingerprint({ ...full, latest: { lesson: { summary: 'b', title: 'a' } } }), '키 순서는 뜻이 없다');
  assert.notEqual(fingerprint(full), fingerprint({ ...full, materials: [{ url: 'u', targets: ['/latest/lesson'] }] })); assert.equal(fingerprint(full), fingerprint({ ...full, materials: [{ url: 'u', targets: ['/draft/lesson'] }] }));
});

test('개발 QA 여부와 무관하게 서버의 업무별 지원 상태를 따른다', () => {
  const qa = { ...at(2, { CREATE: 'unverified', UPDATE: 'unsupported' }), qa_enabled: true };
  assert.equal(targetState('CREATE', qa, full).can, false);
  assert.match(targetState('CREATE', qa, full).text, /지원 여부 확인 전/);
  assert.equal(targetState('UPDATE', {...qa,platform_id:1}, full).can, false);
  assert.equal(targetState('CREATE', {...qa,operations:{...qa.operations, CREATE:'supported'}},full).can,true);
  assert.equal(targetState('CREATE', {...at(1), qa_enabled:true}, full).can, false);
  assert.equal(targetState('CREATE', qa, lesson(2, {draft:short('임시')})).can, false);
});

test('selection reports declared operation and read support, never linkage or inferred capability',()=>{
 const [linked,unlinked]=targetRows('APPLY',[at(1),at(2)],[full]);
 assert.equal(selectionSupport(linked),'지원');assert.equal(selectionSupport(unlinked),'지원');
 assert.equal(selectionSupport({...linked,platform:at(1,{READ:'unsupported'})}),'미지원');
 assert.equal(selectionSupport({...linked,platform:at(1,{UPDATE:'unverified'})}),'지원 여부 확인 전');
 assert.equal(selectionSupport({...linked,can:false,text:'missing lesson'}),'지원');
});

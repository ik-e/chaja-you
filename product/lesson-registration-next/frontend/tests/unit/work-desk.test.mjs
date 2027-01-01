import assert from 'node:assert/strict';
import test from 'node:test';
import { stepStates } from '../../src/core/work-steps.js';
import { createDesk } from '../../src/core/work-desk.js';
import { parseRoute, workIdOf } from '../../src/core/routes.js';
import { lesson, short, uuid } from '../support/sample-lessons.mjs';

function memory() { const m = new Map(); return { map: m, getItem: (k) => m.get(k) ?? null, remember: (k, v) => m.set(k, v), forget: (k) => m.delete(k) }; }
const pick = { lesson_id: uuid(1), platform_id: 2 }; const row = lesson(1, { latest: short('가') });
const prepared = (desk, more) => desk.prepared({ operation: 'CREATE', picks: [pick], lessons: [row], preparation: { preparation_id: 7, targets: [{ ...pick, secret: '승인할 값' }] }, ...more });

test('업무 화면의 주소를 읽는다', () => { assert.equal(parseRoute('#/work/review'), 'review'); assert.equal(parseRoute('#/works/12'), 'works'); assert.equal(workIdOf('#/works/12'), 12); for (const h of ['#/works/0', '#/works/x', '#/works/12/a', '#/works/99999999999999999999']) { assert.equal(workIdOf(h), null); assert.equal(parseRoute(h), 'entry'); } });
test('레슨에서 다시 오면 고른 곳을 유지하고, 다른 레슨이면 새로 시작한다', () => {
  const desk = createDesk(memory()); desk.fromLesson(uuid(1)); assert.deepEqual(desk.session, { from: { lesson_id: uuid(1) }, operation: null, lessons: [uuid(1)], picks: [] });
  desk.change({ operation: 'CREATE', picks: [pick] }); desk.fromLesson(uuid(1)); assert.deepEqual(desk.session.picks, [pick]); desk.fromLesson(uuid(2)); assert.deepEqual(desk.session.picks, []); assert.deepEqual(desk.session.lessons, [uuid(2)]);
});
test('플랫폼에서 오면 업무와 대상이 정해져 있다', () => {
  const desk = createDesk(memory()); desk.fromPlatform({ operation: 'UPDATE', platform_id: 1, lesson_id: uuid(1) }); assert.deepEqual(desk.session, { from: { platform_id: 1 }, operation: 'UPDATE', lessons: [uuid(1)], picks: [{ lesson_id: uuid(1), platform_id: 1 }], fixedOperation: true }); desk.fromPlatform({ operation: 'CREATE', platform_id: 1, lesson_id: null }); assert.deepEqual([desk.session.lessons, desk.session.picks], [[], []]);
});
test('같은 내용과 선택이면 준비를 다시 쓰고, 하나라도 바뀌면 버린다 (S38)', () => {
  const desk = createDesk(memory()); desk.fromLesson(uuid(1)); desk.change({ operation: 'CREATE', picks: [pick] }); prepared(desk); const same = { operation: 'CREATE', picks: [pick], lessons: [row] };
  assert.equal(desk.reusable(same), true); assert.equal(desk.reusable({ ...same, picks: [pick, { ...pick, platform_id: 3 }] }), false); assert.equal(desk.reusable({ ...same, operation: 'UPDATE' }), false); assert.equal(desk.reusable({ ...same, lessons: [{ ...row, latest: short('나') }] }), false);
  desk.lessonSaved({ ...row, draft: short('임시') }); assert.ok(desk.prep); desk.lessonSaved({ ...row, latest: short('나') }); assert.equal(desk.prep, null);
});
test('탭에는 번호와 고른 대상만 남고 내용은 남지 않는다. 새로고침하면 준비 내용은 없다', () => {
  const store = memory(); const desk = createDesk(store); desk.fromLesson(uuid(1)); desk.change({ operation: 'CREATE', picks: [pick] }); prepared(desk); assert.doesNotMatch(JSON.stringify([...store.map]), /승인할 값|가/);
  const again = createDesk(store); assert.deepEqual(again.session.picks, [pick]); assert.equal(again.prep, null); assert.equal(again.lostPrep, true);
});
test('승인 요청은 보내기 전에 적어 두고, 접수되면 업무로 바꾼다', () => {
  const store = memory(); const desk = createDesk(store); desk.fromLesson(uuid(1)); desk.change({ operation: 'CREATE', picks: [pick] }); prepared(desk); desk.submitting([pick]); assert.deepEqual(createDesk(store).session.submit, { preparation_id: 7, targets: [pick] });
  desk.fromLesson(uuid(9)); desk.fromPlatform({ operation: 'CREATE', platform_id: 1, lesson_id: null }); assert.ok(desk.session.submit, '접수 여부를 모르는 동안에는 새 업무로 덮어쓰지 않는다');
  desk.accepted(100, 'req'); assert.equal(desk.session.work, 100); assert.equal(desk.session.submit, undefined); assert.deepEqual(createDesk(store).works, [{ id: 100, operation: 'CREATE', targets: [pick], from: { lesson_id: uuid(1) } }]); assert.deepEqual(desk.approved(100).targets.map((t) => t.secret), ['승인할 값']); assert.equal(createDesk(store).approved(100), null);
  desk.seen(100); assert.deepEqual(desk.works, []); assert.equal(store.map.size, 0); assert.equal(desk.session.work, 100, '이 화면에서는 뒤로 가도 승인한 내용을 볼 수 있다'); desk.fromLesson(uuid(1)); assert.equal(desk.session.work, undefined); assert.deepEqual(desk.session.picks, []);
});
test('거절된 승인은 준비까지 버린다. 업무가 여럿이면 따로 기억한다', () => {
  const desk = createDesk(memory()); desk.fromLesson(uuid(1)); desk.change({ operation: 'CREATE', picks: [pick] }); prepared(desk); desk.submitting([pick]); desk.refused(); assert.equal(desk.session.submit, undefined); assert.equal(desk.prep.stale, true); assert.equal(desk.reusable({ operation: 'CREATE', picks: [pick], lessons: [row] }), false);
  prepared(desk); desk.submitting([pick]); desk.accepted(1); desk.fromLesson(uuid(2)); desk.change({ operation: 'CREATE', picks: [pick] }); prepared(desk); desk.submitting([pick]); desk.accepted(2); assert.deepEqual(desk.works.map((w) => w.id), [1, 2]); desk.seen(1); assert.deepEqual(desk.works.map((w) => w.id), [2]); assert.equal(desk.session.work, 2);
});
test('등록을 요청하고 결과를 확인하지 않은 플랫폼만 알려 준다', () => { const store = memory(); store.remember('cju.works', JSON.stringify([{ id: 1, operation: 'CREATE', targets: [pick], from: { platform_id: 2 } }, { id: 2, operation: 'UPDATE', targets: [{ ...pick, platform_id: 3 }], from: { platform_id: 3 } }])); const desk = createDesk(store); assert.deepEqual(desk.registering(uuid(1)), [2]); assert.deepEqual(desk.registering(uuid(9)), []); desk.seen(1); assert.deepEqual(desk.registering(uuid(1)), []); });
test('레슨을 담은 업무 가운데 가장 나중 것을 알려 주고, 결과를 본 업무는 뺀다', () => { const store = memory(); const other = { lesson_id: uuid(2), platform_id: 1 }; store.remember('cju.works', JSON.stringify([{ id: 1, operation: 'CREATE', targets: [pick], from: { platform_id: 2 } }, { id: 2, operation: 'UPDATE', targets: [other, { ...pick, platform_id: 3 }], from: { platform_id: 3 } }, { id: 3, operation: 'DELETE', targets: [other], from: { platform_id: 1 } }])); const desk = createDesk(store); assert.equal(desk.lastWorkOf(uuid(1)), 2); desk.seen(2); assert.equal(desk.lastWorkOf(uuid(1)), 1); desk.seen(1); assert.equal(desk.lastWorkOf(uuid(1)), null); });
test('깨진 값은 버리고 시작한다', () => { for (const bad of ['{', '3', '{"lessons":1}', '{"from":{},"operation":"READ","lessons":[],"picks":[]}']) { const store = memory(); store.remember('cju.work', bad); store.remember('cju.works', bad); const desk = createDesk(store); assert.equal(desk.session, null); assert.deepEqual(desk.works, []); } });

const states = (o) => stepStates(o).map((s) => s.state).join(' ');
test('단계 이동 규칙: 승인 전에는 앞뒤로, 승인 뒤에는 보기만, 끝나야 결과가 열린다', () => {
  assert.equal(states({ stage: 'write', view: 'write' }), 'now locked locked locked'); assert.equal(states({ stage: 'write', view: 'write', readable: true }), 'now open locked locked'); assert.equal(states({ stage: 'approve', view: 'approve' }), 'done now locked locked');
  assert.equal(states({ stage: 'login', view: 'login', readable: true }), 'done done now locked'); assert.equal(states({ stage: 'login', view: 'approve', readable: true }), 'done now running locked'); assert.equal(states({ stage: 'login', view: 'write', readable: false }), 'now locked running locked');
  assert.equal(states({ stage: 'result', view: 'result', readable: true }), 'done done done now'); assert.equal(states({ stage: 'result', view: 'approve', readable: true }), 'done now done done'); assert.equal(states({ stage: 'result', view: 'login', readable: false }), 'done locked now done');
});
test('잠긴 단계는 언제 열리는지, 새로고침 뒤에는 왜 못 보는지 적는다 (S40, S42)', () => {
  const note = (o, i) => stepStates(o)[i].note; assert.match(note({ stage: 'write', view: 'write' }, 1), /등록물 확인 후 열림/); assert.match(note({ stage: 'write', view: 'write' }, 2), /승인하면 열림/); assert.match(note({ stage: 'login', view: 'login' }, 3), /끝나면 열림/); assert.match(note({ stage: 'login', view: 'login', readable: false }, 1), /새로고침/); assert.match(note({ stage: 'write', view: 'write', lost: true }, 1), /새로고침/);
  assert.equal(stepStates({ stage: 'login', view: 'login', notes: { login: '탈잉 로그인 대기' } })[2].note, '탈잉 로그인 대기'); assert.equal(stepStates({ stage: 'login', view: 'login' })[2].percent, null, '진행률을 추정하지 않는다');
});

test('플랫폼에서 선택한 여러 레슨은 기존 단일 대상과 같은 업무 계약을 사용한다', () => {
  const desk = createDesk(memory());
  desk.fromPlatform({ operation: 'CREATE', platform_id: 2, lesson_ids: [uuid(1), uuid(2), uuid(1)] });
  assert.deepEqual(desk.session.lessons, [uuid(1), uuid(2)]);
  assert.deepEqual(desk.session.picks, [{ lesson_id: uuid(1), platform_id: 2 }, { lesson_id: uuid(2), platform_id: 2 }]);
});

test('explicit operation from lesson is fixed and switches without carrying old targets',()=>{const d=createDesk(memory());d.fromLesson(uuid(1),'CREATE');d.change({picks:[pick]});d.fromLesson(uuid(1),'DELETE');assert.equal(d.session.operation,'DELETE');assert.equal(d.session.fixedOperation,true);assert.deepEqual(d.session.picks,[]);});

test('일반 플랫폼 선택은 미승인 DELETE 세션을 재사용하지 않는다',()=>{
 const store=memory(), desk=createDesk(store);desk.fromLesson(uuid(1),'DELETE');desk.change({picks:[pick]});
 const resumed=createDesk(store);resumed.fromLesson(uuid(1));assert.equal(resumed.session.operation,null);assert.deepEqual(resumed.session.picks,[]);
});

test('mixed batch retry preserves only exact finished work history and pending groups across reload',()=>{
  const store=memory(),desk=createDesk(store);
  const unknown={...pick,platform_id:3},update={...pick,platform_id:1};
  const plan=[{operation:'CREATE',picks:[pick,unknown]},{operation:'UPDATE',picks:[update]}];
  desk.fromLesson(uuid(1));assert.ok(desk.startBatch(plan));
  desk.change({readCheck:{id:10,picks:[pick,unknown,update],at:Date.now(),done:true}});
  prepared(desk,{picks:[pick,unknown]});desk.submitting([pick,unknown]);
  assert.equal(desk.retry({workId:50,from:{lesson_id:uuid(1)},operation:'CREATE',targets:[pick]}),false);
  assert.equal(desk.session.submit.preparation_id,7);
  desk.accepted(50);desk.seen(50);
  desk.detailObservations.set(`${pick.lesson_id}:${pick.platform_id}`,{work_id:10});
  assert.equal(desk.retry({workId:50,from:{lesson_id:uuid(1)},operation:'CREATE',targets:[pick]}),true);
  assert.equal(desk.auto,true);assert.equal(desk.prep,null);assert.equal(desk.session.readCheck,undefined);
  assert.equal(desk.detailObservations.has(`${pick.lesson_id}:${pick.platform_id}`),false);
  assert.deepEqual(desk.session.picks,[pick]);
  const reload=createDesk(store);
  assert.deepEqual(reload.session.batch,{plan,remaining:[plan[1]],completed:[{id:50,operation:'CREATE'}]});
  assert.deepEqual(reload.session.picks,[pick]);assert.equal(reload.prep,null);assert.equal(reload.session.submit,undefined);
  assert.equal(reload.session.work,undefined);assert.equal(reload.auto,false,'reload never auto-approves');
  assert.doesNotMatch(JSON.stringify([...store.map]),/승인할 값/);
});

test('new lesson work clears completed read and old per-target evidence but keeps choices',()=>{
  const desk=createDesk(memory());
  desk.fromLesson(uuid(1));desk.change({operation:'APPLY',picks:[pick],readCheck:{id:10,picks:[pick],at:Date.now(),done:true}});
  desk.detailObservations.set(`${pick.lesson_id}:${pick.platform_id}`,{work_id:10});
  desk.fromLesson(uuid(1));assert.deepEqual(desk.session.picks,[pick]);assert.equal(desk.session.readCheck,undefined);assert.equal(desk.detailObservations.size,0);
  desk.change({readCheck:{id:11,picks:[pick],at:Date.now(),done:false}});
  desk.fromLesson(uuid(1));assert.equal(desk.session.readCheck.id,11);
});

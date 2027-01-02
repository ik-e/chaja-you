import assert from 'node:assert/strict';
import test from 'node:test';
import { approveLabel, effectText, readPrepared, valueText, preparedChangeText } from '../../src/core/preparation.js';
import { uuid } from '../support/sample-lessons.mjs';

const target = (more) => ({ lesson_id: uuid(1), platform_id: 1, executable: true, inputs: [], missing: [], errors: [], effects: ['EXTERNAL_CREATE'], changes: [], ...more });
const input = (field_id, label, value) => ({ field_id, label, value });

test('승인할 수 있는 대상은 효과와 입력값을 하나도 빼지 않고 준다', () => {
  const r = readPrepared(target({ inputs: [input('a', '제목', '가'), input('b', '가격', 50000), input('c', '태그', ['x', 'y'])] }), 'CREATE'); assert.equal(r.state, 'ready'); assert.deepEqual(r.values, [['제목', '가'], ['가격', '50,000'], ['태그', 'x, y']]);
});
test('수정: 이전 값을 모르는 것과 값이 없는 것을 나누고, 바뀌지 않는 값도 빼지 않는다', () => {
  const r = readPrepared(target({ effects: ['EXTERNAL_UPDATE'], target_url: 'https://a.example/1', inputs: [input('a', '제목', '가'), input('b', '공지', '나'), input('c', '요약', '다'), input('d', '장소', '라')], changes: [{ field_id: 'a', label: '제목', before: '전', after: '가' }, { field_id: 'b', label: '공지', after: '나' }, { field_id: 'c', label: '요약', before: null, after: '다' }] }), 'UPDATE');
  assert.deepEqual(r.changes, [{ label: '제목', before: '전', after: '가', known: true }, { label: '공지', before: '이전 값 확인 못함', after: '나', known: false }, { label: '요약', before: '값 없음', after: '다', known: false }]); assert.deepEqual(r.values, [['장소', '라']]);
});
test('보완할 수 있는 것과 막힌 것을 나눈다. 필수가 아닌 빈 항목은 막지 않는다', () => {
  const fix = readPrepared(target({ executable: false, effects: [], missing: [{ field_id: 'c', label: '커리큘럼', required: true, lesson_path: '/latest/lesson/packages/0/curriculum' }], errors: [{ code: 'X', message: '가격이 너무 낮습니다.', lesson_path: '/latest/lesson/packages/0/pricing/amount' }] }), 'CREATE');
  assert.equal(fix.state, 'fix'); assert.deepEqual(fix.problems, [{ text: '커리큘럼 입력이 필요합니다.', path: '/latest/lesson/packages/0/curriculum', kind:'required', label:'커리큘럼', fieldId:'c' }, { text: '가격이 너무 낮습니다.', path: '/latest/lesson/packages/0/pricing/amount', kind:'condition', label:undefined, code:'X', fieldId:undefined }]);
  const stuck = readPrepared(target({ executable: false, effects: [], missing: [{ field_id: 'c', label: '판매자 등급', required: true }] }), 'CREATE'); assert.equal(stuck.state, 'blocked'); assert.equal(stuck.manual, false, '필드 경로가 없는 차단은 직접 등록 근거가 아니다');
  assert.equal(readPrepared(target({ executable: false, effects: [], errors: [{ code: 'ALREADY_LINKED', message: 'm' }] }), 'CREATE').manual, false); assert.equal(readPrepared(target({ executable: false, effects: [], errors: [{ code: 'SOMETHING_NEW', message: 'm' }] }), 'UPDATE').manual, false, '작성안은 등록일 때만 쓴다');
  assert.equal(readPrepared(target({ executable: false, effects: [], errors: [{ code: 'MATERIALS_NOT_SUPPORTED', message: 'm' }] }), 'CREATE').manual, false, 'CREATE는 W01의 명시적 자료 제외로 다시 준비한다'); assert.equal(readPrepared(target({ executable: false, effects: [], errors: [{ code: 'MATERIALS_NOT_SUPPORTED', message: 'm' }] }), 'UPDATE').manual, true, 'UPDATE는 기존 플랫폼 편집 흐름을 안내한다');
  const extra = readPrepared(target({ missing: [{ field_id: 'v', label: '영상', required: false }] }), 'CREATE'); assert.equal(extra.state, 'ready'); assert.deepEqual(extra.optional, ['영상']); assert.deepEqual(extra.problems, []);
});
test('서버가 실행 가능이라고 하지 않으면 이유가 없어도 승인할 수 없다', () => { const r = readPrepared(target({ executable: false, effects: [] }), 'CREATE'); assert.equal(r.state, 'blocked'); assert.equal(r.problems.length, 1); });
test('효과와 값 문구', () => {
  assert.deepEqual(['EXTERNAL_CREATE', 'EXTERNAL_UPDATE', 'EXTERNAL_DELETE', 'LESSON_RETIRE'].map((e) => effectText(e, '탈잉')), ['탈잉에 새 등록물을 만듭니다', '탈잉 등록물의 내용을 바꿉니다', '탈잉 등록물을 삭제합니다', '이 레슨도 올리오에서 함께 삭제됩니다']); assert.match(effectText('NEW_EFFECT', '탈잉'), /NEW_EFFECT/, '모르는 효과를 숨기지 않는다');
  assert.deepEqual([valueText(null), valueText(''), valueText(true), valueText([]), valueText({ 시작: '18:00', 끝: 21 }), valueText([{ a: 1 }, { a: 2 }])], ['값 없음', '값 없음', '예', '값 없음', '시작: 18:00, 끝: 21', 'a: 1\na: 2']);
});
test('승인 버튼은 플랫폼과 수를 적는다', () => {
  assert.equal(approveLabel('CREATE', ['탈잉']), '탈잉 1곳에 등록 승인'); assert.equal(approveLabel('CREATE', ['탈잉', '숨고']), '탈잉·숨고 2곳에 등록 승인'); assert.equal(approveLabel('CREATE', ['a', 'b', 'c']), '3곳에 등록 승인'); assert.equal(approveLabel('UPDATE', ['크몽']), '크몽 1곳 수정 승인'); assert.equal(approveLabel('UPDATE', ['크몽', '크몽']), '크몽 2건 수정 승인'); assert.equal(approveLabel('CREATE', []), '승인할 곳 없음'); assert.equal(approveLabel('DELETE', ['크몽']), '크몽 등록물 삭제 승인'); assert.equal(approveLabel('DELETE', ['크몽', '탈잉']), '등록물 2건 삭제 승인');
});

test('W01 위험 오류는 명시 후속 행동을 받고 직접 등록이 닫힌다', () => {
  for (const code of ['EXTERNAL_SCOPE_UNRESOLVED', 'ALREADY_LINKED', 'APPLIED_INTEGRITY_VIOLATION', 'TARGET_NOT_LINKED']) {
    const r = readPrepared(target({ executable: false, effects: [], errors: [{ code, message: 'blocked' }] }), 'CREATE');
    assert.equal(r.state, 'blocked'); assert.equal(r.manual, false); assert.equal(r.guidance[0].code, code); assert.ok(r.guidance[0].text);
  }
  assert.equal(readPrepared(target({ executable: false, effects: [], errors: [{ code: 'SUPPORT_UNSUPPORTED', message: 'blocked' }] }), 'CREATE').manual, true);
  assert.equal(readPrepared(target({ executable: false, effects: [], errors: [{ code: 'SUPPORT_UNVERIFIED', message: 'blocked' }] }), 'CREATE').manual, false);
});

test('Kmong service process correction maps to the common process field, not curriculum',()=>{const r=readPrepared(target({executable:false,missing:[{field_id:'KMONG-P08.2-F06',label:'서비스 제공 절차',required:true,lesson_path:'/latest/lesson/packages/0/curriculum'}]}),'CREATE',{lesson:{packages:[{}]}});assert.equal(r.problems[0].path,'/latest/lesson/platform_source/kmong/service_process');});

test('학력 승인에서 변경된 한 학력만 날짜와 함께 자연스럽게 표시한다',()=>{
  const first={type:'학력',description:'학교: A\n전공: Music',start_month:'2018-03',end_month:'2022-02',ongoing:false};
  const other={...first,description:'학교: B'};
  const before=[first,other],after=[{...first,description:'학교: A\n전공: Composition'},other];
  const change={field_id:'SOOMGO-EDUCATION-RECORDS',label:'학력',before,after};
  const t=preparedChangeText(change);
  assert.match(t.before,/1번째 학력.*학교: A/s);assert.match(t.after,/Composition.*2018-03 ~ 2022-02/s);
  assert.doesNotMatch(t.after,/학교: B|start_month|object Object/);
  const r=readPrepared(target({effects:['EXTERNAL_UPDATE'],changes:[change],inputs:[input(change.field_id,change.label,after)]}),'UPDATE');
  assert.equal(r.changes[0].before,t.before);assert.equal(r.changes[0].after,t.after);
  assert.deepEqual(r.values,[]);
});

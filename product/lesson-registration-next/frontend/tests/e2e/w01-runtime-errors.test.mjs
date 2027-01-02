import assert from 'node:assert/strict';
import test from 'node:test';
import { workSuite } from '../support/work-suite.mjs';
import { FULL, lesson, uuid } from '../support/sample-lessons.mjs';

const ready = (lesson_id, platform_id) => ({ lesson_id, platform_id, executable: true, inputs: [], missing: [], errors: [], effects: ['EXTERNAL_CREATE'], changes: [] });
const blocked = (lesson_id, platform_id, code) => ({ lesson_id, platform_id, executable: false, inputs: [], missing: [], errors: [{ code, message: '합성 W01 오류' }], effects: [], changes: [] });

workSuite('W01 runtime 오류/부분 성공/보충 재요청', (t, { page, open, pick, press, text, called, sent, primary, tick, CHECK, until }) => {
  test('risk actions, target-only approval, and per-target supplement retry', async () => {
    const lesson_id = uuid(2);
    for (const code of ['EXTERNAL_SCOPE_UNRESOLVED', 'ALREADY_LINKED', 'APPLIED_INTEGRITY_VIOLATION', 'TARGET_NOT_LINKED']) {
      await open(2); t.server.state.works.prep.forced = { 2: blocked(lesson_id, 2, code) };
      await pick('탈잉'); await press('1곳 준비 검사', '.app-foot'); await until('W01 response rendered', async () => /등록 내용 확인|수정 내용 확인|준비 검사를 하지 못했습니다|준비 결과를 받지 못했습니다/.test(await text('.app-main')));
      assert.match(await text('.app-main'), /합성 W01 오류/); assert.doesNotMatch(await text('.app-main'), /직접 등록용 작성안/);
      if (code === 'EXTERNAL_SCOPE_UNRESOLVED') assert.match(await text('.app-main'), /처리 중이거나 결과를 확인하지 못한 상태/);
      await press('플랫폼 등록물과 연결 확인', '.app-main'); await until('platform route', async () => (await page.run(() => location.hash)) === '#/platforms/2'); assert.equal(called('W03'), 0, code);
    }

    await open(2); t.server.state.works.prep.forced = { 2: ready(lesson_id, 2), 3: blocked(lesson_id, 3, 'TARGET_NOT_LINKED') };
    await pick('탈잉'); await pick('숨고'); await press('2곳 준비 검사', '.app-foot'); await until('mixed W01 result', async () => called('W01') === 1 && await page.run(() => document.querySelectorAll('.review-card input[type=checkbox]').length===2));
    assert.equal(await page.run(() => [...document.querySelectorAll('.review-card input[type=checkbox]')].filter((x) => !x.disabled).length), 1);
    assert.deepEqual(await primary(), [['탈잉 1곳에 등록 승인', true]]); await tick(CHECK); await press('탈잉 1곳에 등록 승인', '.app-foot'); await until('W03 sent', async () => called('W03') === 1);
    assert.deepEqual(sent('W03')[0].targets, [{ lesson_id, platform_id: 2 }]);

    await open(2); const field = { field_id: 'notice', label: '공지 보완', value_type: 'string', repeated: false, constraints: [] };
    t.server.state.works.prep.forced = { 2: ready(lesson_id, 2), 3: { ...blocked(lesson_id, 3, 'MATERIALS_NOT_SUPPORTED'), material_exclusion_available: true, supplement_fields: [field] } };
    await pick('탈잉'); await pick('숨고'); await press('2곳 준비 검사', '.app-foot'); await until('supplement W01 result', async () => called('W01') === 1 && await page.run(() => Boolean(document.querySelector('input[aria-label$="이번 등록에서만 자료 제외"]'))));
    assert.equal(await page.run(() => [...document.querySelectorAll('input[aria-label="공지 보완"]')].length), 0);
    await page.run(() => { document.querySelector('input[aria-label$="이번 등록에서만 자료 제외"]').click(); });
    await press('보완하고 다시 준비 검사', '.app-foot'); await until('second W01 request', async () => called('W01') === 2);
    assert.deepEqual(sent('W01')[1].targets, [
      { lesson_id, platform_id: 2 },
      { lesson_id, platform_id: 3, omit_materials: true },
    ]);
  });

  test('크몽 보완은 기존 레슨 입력칸으로 이동하고 승인 화면에 추가 입력이나 W01 supplement를 만들지 않는다', async () => {
    const lesson_id=uuid(2), latest=structuredClone(FULL); latest.lesson.packages.splice(1); delete latest.lesson.packages[0].participants.description;
    const cases=[
      ['KMONG-P08.3.1-F05','패키지 작업 기간','packages.0.workDays'],
      ['KMONG-P08.3.1-F06','패키지 수정 횟수','packages.0.revisionCount'],
      ['KMONG-P08.5-F01','대상자','packages.0.audience'],
      ['KMONG-P07-F02','1차 카테고리','lesson.subject'],
    ];
    for (const [field_id,label,field] of cases) {
      await open(2,{lessons:[lesson(2,{latest})]});
      const message=label+': 저장된 레슨에서 이 값을 확정하지 못했습니다.';
      t.server.state.works.prep.forced={1:{...blocked(lesson_id,1,'MAPPING_UNCONFIRMED'),errors:[{code:'MAPPING_UNCONFIRMED',field_id,message}],supplement_fields:[{field_id,label,value_type:'string',repeated:false,constraints:[]}]}};
      await pick('크몽');await press('1곳 준비 검사','.app-foot');
      await until('review',async()=>await page.run(()=>Boolean(document.querySelector('.review-card'))));
      assert.doesNotMatch(await text('.app-main'),/이번 플랫폼 등록에 필요한 추가 정보/);
      assert.equal(await page.run(()=>document.querySelectorAll('.review-card :is(input:not([type=checkbox]),textarea,select)').length),0);
      assert.equal(called('W03'),0);assert.equal(sent('W01')[0].targets[0].supplement,undefined);
      await press('보완하기','.review-card[data-review-state=fix]');
      await until('targeted canonical field',async()=>await page.run(f=>Boolean(document.querySelector('[data-field="'+f+'"] .platform-field-hint')),field));
      assert.equal(called('L05'),0);
    }
  });

});

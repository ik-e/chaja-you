import assert from 'node:assert/strict';
import test from 'node:test';
import { workSuite } from '../support/work-suite.mjs';
import { uuid } from '../support/sample-lessons.mjs';

const ready = (lesson_id, platform_id) => ({ lesson_id, platform_id, executable: true, inputs: [], missing: [], errors: [], effects: ['EXTERNAL_CREATE'], changes: [] });
const blocked = (lesson_id, platform_id, code) => ({ lesson_id, platform_id, executable: false, inputs: [], missing: [], errors: [{ code, message: '합성 W01 오류' }], effects: [], changes: [] });

workSuite('W01 runtime 오류/부분 성공/보충 재요청', (t, { page, open, pick, press, text, called, sent, primary, tick, CHECK, until }) => {
  test('risk actions, target-only approval, and per-target supplement retry', async () => {
    const lesson_id = uuid(2);
    for (const code of ['EXTERNAL_SCOPE_UNRESOLVED', 'ALREADY_LINKED', 'APPLIED_INTEGRITY_VIOLATION', 'TARGET_NOT_LINKED']) {
      await open(2); t.server.state.works.prep.forced = { 2: blocked(lesson_id, 2, code) };
      await pick('탈잉'); await press('1곳 준비 검사', '.app-foot'); await until('W01 response rendered', async () => /확인하고 승인|준비 검사를 하지 못했습니다|준비 결과를 받지 못했습니다/.test(await text('.app-main')));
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
    await pick('탈잉'); await pick('숨고'); await press('2곳 준비 검사', '.app-foot'); await until('supplement W01 result', async () => called('W01') === 1 && await page.run(() => Boolean(document.querySelector('input[aria-label="공지 보완"]'))));
    assert.equal(await page.run(() => [...document.querySelectorAll('input[aria-label="공지 보완"]')].length), 1);
    await page.run(() => { document.querySelector('input[aria-label="공지 보완"]').value = '사전 확인'; document.querySelector('input[aria-label$="이번 등록에서만 자료 제외"]').click(); });
    await press('보완하고 다시 준비 검사', '.app-foot'); await until('second W01 request', async () => called('W01') === 2);
    assert.deepEqual(sent('W01')[1].targets, [
      { lesson_id, platform_id: 2 },
      { lesson_id, platform_id: 3, supplement: { notice: '사전 확인' }, omit_materials: true },
    ]);
  });

  test('Kmong category supplements use only W01 response choices and send the selected reference values back', async () => {
    const lesson_id = uuid(2);
    const choices = (values) => ({ kind: 'value_choices', value: { values: values.map((value) => ({ value, label: value })) } });
    const fields = [
      { field_id: 'KMONG-P07-F02', label: '대분류', value_type: 'string', repeated: false, constraints: [choices(['레슨', '음악'])] },
      { field_id: 'KMONG-P07-F03', label: '중분류', value_type: 'string', repeated: false, constraints: [choices(['보컬', '작곡'])] },
      { field_id: 'KMONG-P07-F04', label: '소분류', value_type: 'string', repeated: false, constraints: [choices(['랩', '피아노'])] },
    ];
    await open(2);
    t.server.state.works.prep.forced = { 1: { ...blocked(lesson_id, 1, 'TARGET_NOT_LINKED'), supplement_fields: fields } };
    await pick('크몽'); await press('1곳 준비 검사', '.app-foot');
    await until('server reference choices', async () => called('W01') === 1 && await page.run(() => document.querySelectorAll('.review-card select').length === 3));
    assert.deepEqual(await page.run(() => [...document.querySelectorAll('.review-card select')].map((select) => [...select.options].map((x) => x.value))), [
      ['', '레슨', '음악'], ['', '보컬', '작곡'], ['', '랩', '피아노'],
    ]);
    await page.run(() => [...document.querySelectorAll('.review-card select')].forEach((select, i) => { select.value = [['레슨'], ['보컬'], ['랩']][i][0]; select.dispatchEvent(new Event('change', { bubbles: true })); }));
    await press('보완하고 다시 준비 검사', '.app-foot'); await until('W01 supplement sent', async () => called('W01') === 2);
    assert.deepEqual(sent('W01')[1].targets, [{ lesson_id, platform_id: 1, supplement: {
      'KMONG-P07-F02': '레슨', 'KMONG-P07-F03': '보컬', 'KMONG-P07-F04': '랩',
    } }]);
    assert.deepEqual(t.server.contractErrors, []);
  });
});

import assert from 'node:assert/strict';
import test from 'node:test';
import { countProgress } from '../../src/core/lesson-progress.js';
import { blankForm, blankPackage, toForm } from '../../src/core/lesson-schema.js';
import { FULL } from '../support/sample-lessons.mjs';

const counts = (form, files = 0) => { const p = countProgress(form, files); return [p.done, p.total, ...p.sections.map((s) => `${s.done}/${s.total}`)]; };
test('S50 빈 레슨은 22개 중 0개, 상품을 더하면 11개, 온라인이면 2개 줄어든다', () => {
  const form = blankForm(); assert.deepEqual(counts(form), [0, 22, '0/4', '0/11', '0/6', '0/1']); form.packages.push(blankPackage()); assert.equal(countProgress(form, 0).total, 33);
  form.packages[1].places[0].mode = 'ONLINE'; assert.deepEqual(counts(form), [1, 31, '0/4', '1/20', '0/6', '0/1']); form.packages[1].places[0].online = 'Zoom'; assert.equal(countProgress(form, 0).done, 2);
});
test('다 채운 레슨은 100%이고, 접어 둔 항목은 세지 않는다', () => {
  const form = toForm({ ...FULL, lesson: { ...FULL.lesson, packages: [FULL.lesson.packages[0]] } }); assert.deepEqual(counts(form, 1), [22, 22, '4/4', '11/11', '6/6', '1/1']); assert.equal(countProgress(form, 1).percent, 100);
  Object.assign(form.packages[0], { description: '', items: [], stages: [], classes: [], preparations: [], audience: '', tax: '', scope: '', note: '' }); assert.equal(countProgress(form, 1).done, 22);
});
test('공백은 세지 않고, 미정과 제한 없음은 센다', () => {
  const form = blankForm(); form.lesson.title = '  '; assert.equal(countProgress(form, 0).done, 0); form.packages[0].undecided = true; form.packages[0].noMax = true; form.faq[0].question = '질문'; assert.equal(countProgress(form, 0).done, 2); form.faq[0].answer = '답'; assert.equal(countProgress(form, 0).done, 3);
});
test('퍼센트는 반올림하되 다 채우기 전에는 100이 되지 않는다', () => {
  const form = toForm({ ...FULL, lesson: { ...FULL.lesson, packages: Array.from({ length: 20 }, () => FULL.lesson.packages[0]) } }); assert.equal(countProgress(form, 0).percent, 99);
});

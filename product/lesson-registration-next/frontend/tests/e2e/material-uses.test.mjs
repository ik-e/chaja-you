import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { sampleLessons, uuid } from '../support/sample-lessons.mjs';

// 기존 SCR-017 사용처 선택 화면 시험은 새 결정(자료 위치만 입력하고 플랫폼 판정은 W01)과 상충해 대체했다.
appSuite('I7 레슨: 자료 위치와 준비 검사 안내', (t, { page, text, seen, start, count, lowContrast }) => {
  test('자료 규격은 각 용도의 입력란 도움말에서 확인할 수 있다', async () => {
    await start(`#/lessons/${uuid(1)}`, { lessons: sampleLessons() }); await seen('.ed-section');
    const materials=await page.run(()=>[...document.querySelectorAll('[data-material-purpose]')].map(e=>({purpose:e.dataset.materialPurpose,help:e.querySelector('.file-drop .lesson-field-help')?.textContent??''})));for(const purpose of ['cover_image','detail_image','intro_video','curriculum_image']){const found=materials.find(m=>m.purpose===purpose);assert.ok(found?.help,purpose);assert.match(found.help,/입력 내용:[\s\S]*플랫폼:[\s\S]*형식:/);}assert.match(materials.find(m=>m.purpose==='cover_image').help,/가로 652~2,000px·세로 488~3,000px/);
    assert.equal(await count('[aria-label*= "사용처 고르기"]'),0); assert.deepEqual(page.errors,[]);
    assert.deepEqual(await lowContrast(), []);
  });
  test('모바일에도 첨부 위치는 동일하고 오래된 연결은 별도 신규 입력으로 바뀌지 않는다', async () => {
    await start(`#/lessons/${uuid(2)}`, { lessons: sampleLessons(), size:[360,740] }); await seen('.ed-section');
    assert.deepEqual(await page.run(()=>[...document.querySelectorAll('[data-material-purpose]')].map(e=>[e.dataset.materialPurpose,e.dataset.materialTarget])),[['cover_image','/lesson'],['detail_image','/lesson'],['intro_video','/lesson']]);
    await page.run(()=>document.querySelectorAll('.ed-section,.ed-more,.ed-subsection').forEach(d=>{d.open=true})); assert.equal(await page.run(()=>document.documentElement.scrollWidth<=innerWidth),true); assert.equal(await count('[aria-label*= "사용처 고르기"]'),0); assert.deepEqual(page.errors,[]);
  });
});

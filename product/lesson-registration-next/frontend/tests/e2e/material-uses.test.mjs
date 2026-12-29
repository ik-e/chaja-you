import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { sampleLessons, uuid } from '../support/sample-lessons.mjs';

// 기존 SCR-017 사용처 선택 화면 시험은 새 결정(자료 위치만 입력하고 플랫폼 판정은 W01)과 상충해 대체했다.
appSuite('I7 레슨: 자료 위치와 준비 검사 안내', (t, { page, text, seen, start, count, lowContrast }) => {
  test('가이드는 네 위치와 준비 검사만 설명하며 별도 사진 메뉴나 사용처 선택을 안내하지 않는다', async () => {
    await start(`#/lessons/${uuid(1)}`, { lessons: sampleLessons() }); await seen('.ed-section');
    const guide = '#side-guide'; await page.click(`${guide} details summary`); const words = await text(guide); assert.match(words,/대표 이미지/); assert.match(words,/상세 이미지/); assert.match(words,/커리큘럼 이미지/); assert.match(words,/준비 검사/); assert.doesNotMatch(words,/사진 · 자료에|사용처를 고르면/); assert.doesNotMatch(words,/커리큘럼 이미지를 자동/);
    assert.equal(await count('[aria-label*= "사용처 고르기"]'),0); assert.deepEqual(page.errors,[]);
    assert.deepEqual(await lowContrast(), []);
  });
  test('모바일에도 첨부 위치는 동일하고 오래된 연결은 별도 신규 입력으로 바뀌지 않는다', async () => {
    await start(`#/lessons/${uuid(2)}`, { lessons: sampleLessons(), size:[360,740] }); await seen('.ed-section');
    assert.deepEqual(await page.run(()=>[...document.querySelectorAll('[data-material-purpose]')].map(e=>[e.dataset.materialPurpose,e.dataset.materialTarget])),[['cover_image','/lesson'],['detail_image','/lesson'],['intro_video','/lesson']]);
    await page.run(()=>document.querySelectorAll('.ed-section,.ed-more,.ed-subsection').forEach(d=>{d.open=true})); assert.equal(await page.run(()=>document.documentElement.scrollWidth<=innerWidth),true); assert.equal(await count('[aria-label*= "사용처 고르기"]'),0); assert.deepEqual(page.errors,[]);
  });
});

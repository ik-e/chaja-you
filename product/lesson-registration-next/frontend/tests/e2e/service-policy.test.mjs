import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';

appSuite('통합 서비스 이용 안내', (t, { page, start, seen, count, text, until, called }) => {
  const policy = { allowed: false, policy_version: 'ai-test-v1' };
  const press = (label) => page.run((s) => { const b = [...document.querySelectorAll('dialog button')].find((n) => n.innerText.trim() === s); if (!b) return false; b.click(); return true; }, label);
  test('계정: 별도 AI 설정 없이 명시적 안내 확인만 저장', async () => {
    await start('#/settings', { lessons: 1, aiConsent: policy }); await seen('#service-policy-link');
    assert.equal(await count('.switch'), 1); assert.equal(await count('#ai-transfer-toggle'), 0); assert.equal(called('A05'), 0);
    await page.run(()=>document.querySelector('#service-policy-link').scrollIntoView({block:'center',behavior:'instant'})); await page.click('#service-policy-link'); await until('안내', async () => /미동의/.test(await text('dialog')));
    assert.match(await text('dialog'), /OpenAI/); assert.equal(called('A05'), 0);
    assert.equal(await press('안내 확인 및 동의'), true); await until('동의 완료', async () => t.server.state.settings.ai_data_transfer.allowed === true);
    assert.equal(t.server.state.settings.background_access, false); assert.equal(called('A05'), 1);
    await until('닫힘', async () => await count('dialog') === 0);
    await page.run(() => { location.hash = '#/lessons'; }); await seen('.lesson-list'); assert.equal(await count('#service-policy-notice'), 0);
  });
  test('미동의 상태에도 일반 화면 사용 가능, 응답 유실 시 조회만', async () => {
    await start('#/lessons', { lessons: 1, aiConsent: policy, saved: true }); await seen('.lesson-list'); assert.equal(await count('#service-policy-notice'),0);
    assert.equal(called('A05'), 0); await page.run(() => { location.hash = '#/'; }); await seen('#landing-policy #service-policy-notice'); await page.click('#service-policy-notice .ui-btn--tertiary'); assert.equal(await count('#service-policy-notice'), 0);
    await page.run(() => { location.hash = '#/settings'; }); await seen('#service-policy-link'); await page.run(()=>document.querySelector('#service-policy-link').scrollIntoView({block:'center',behavior:'instant'})); await page.click('#service-policy-link'); await until('안내', async () => /미동의/.test(await text('dialog')));
    t.server.fail('A05', 'after', 'MUTATION_UNKNOWN'); assert.equal(await press('안내 확인 및 동의'), true);
    await until('미확인', async () => /변경 결과를 확인하지 못했습니다/.test(await text('dialog')));
    assert.equal(await press('현재 상태 확인'), true); await until('조회 확인', async () => /확인: 완료/.test(await text('dialog')));
    assert.equal(called('A05'), 1); assert.equal(t.server.state.settings.background_access, true);
    assert.equal(await press('데이터 처리 동의 철회'), true); await until('철회', async () => t.server.state.settings.ai_data_transfer.allowed === false);
    assert.equal(called('A05'), 2); assert.equal(t.server.state.settings.background_access, true);
  });
});

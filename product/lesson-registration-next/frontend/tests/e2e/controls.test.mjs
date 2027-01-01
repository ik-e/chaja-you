import assert from 'node:assert/strict';
import test from 'node:test';
import { sleep } from '../support/browser.mjs';
import { gallerySuite } from '../support/gallery-suite.mjs';

gallerySuite('I0 공통 화면: controls', (t, { page, open, count, focused }) => {
  test('버튼: 영역마다 주 버튼 1개 이하와 세컨더리, 높이와 간격', async () => {
    await open(); await page.click('#ask-delete');
    const areas = await page.run(() => [...document.querySelectorAll('.app-foot, dialog[open] .modal__foot')].map((a) => ({ main: a.querySelectorAll('.ui-btn--primary,.ui-btn--danger').length, second: a.querySelectorAll('.ui-btn--secondary').length })));
    assert.deepEqual(areas, [{ main: 1, second: 1 }, { main: 1, second: 1 }]);
    const h = (s) => page.run((q) => document.querySelector(q).getBoundingClientRect().height, s);
    assert.deepEqual([await h('.app-foot .ui-btn--primary'), await h('.app-foot .ui-btn--secondary'), await h('.app-foot .ui-btn--tertiary')], [44, 44, 36]);
    const near = await page.run(() => { const bad = []; for (const p of new Set([...document.querySelectorAll('.ui-btn')].map((b) => b.parentElement))) { const r = [...p.children].filter((c) => c.matches('.ui-btn') && c.checkVisibility()).map((c) => c.getBoundingClientRect()); r.forEach((a, i) => r.slice(i + 1).forEach((b) => { const gap = Math.max(b.left - a.right, a.left - b.right, b.top - a.bottom, a.top - b.bottom); if (gap < 8) bad.push(gap); })); } return bad; });
    assert.deepEqual(near, []);
  });
  test('S40 잠긴 단계는 마우스와 키보드 모두 이동 없이 이유를 알린다', async () => {
    await open(); await page.run(() => { window.gallery.log.length = 0; });
    await page.click('.steps-mini li:nth-child(2) .mini-step'); await page.run(() => document.querySelectorAll('.mini-step')[2].focus()); await page.key('Enter'); await page.key('Space');
    assert.deepEqual(await page.run(() => window.gallery.log), ['locked:approve', 'locked:login', 'locked:login']); assert.match(await page.run(() => document.querySelector('.toasts').textContent), /저장하고 등록할 플랫폼을 고르면 열림/);
    assert.deepEqual(await page.run(() => [...document.querySelectorAll('.mini-step')].map((e) => [e.getAttribute('aria-current'), e.getAttribute('aria-disabled')])), [['step', null], [null, 'true'], [null, 'true'], [null, 'true']]);
    await page.click('.steps-mini li:nth-child(1) .mini-step'); assert.equal((await page.run(() => window.gallery.log)).at(-1), 'open:write');
  });
  test('진행 단계 상태와 초점 및 현재 단계는 한 곳에서 유지된다', async () => {
    await open(); const read = () => page.run(() => [...document.querySelectorAll('.mini-step')].map(e => [e.getAttribute('aria-current'), e.querySelector('.mini-step__note').textContent]));
    assert.match((await read())[0][1], /지금 단계 · 입력 18\/22/);
    await page.run(() => { document.querySelector('.mini-step').focus(); window.gallery.steps('login'); });
    assert.deepEqual((await read()).map(x => x[0]), [null, null, 'step', null]);
    assert.match((await read())[2][1], /진행 중 · 탈잉 로그인/);
    assert.equal(await page.run(() => document.activeElement.matches('.mini-step')), true);
    await page.run(() => window.gallery.steps('review'));
    assert.deepEqual((await read()).map(x => x[0]), [null, 'step', null, null]);
    assert.match((await read())[2][1], /진행 중/);
  });
  test('S49 이전 접기 설정과 무관하게 상단 진행 목록 하나만 표시', async () => {
    const NAMES = ['레슨 작성', '플랫폼 선택 및 로그인', '업무 확정 승인', '결과 확인']; const names = () => page.run(() => [...document.querySelectorAll('.mini-step__name')].map(e => e.textContent));
    await open(); await page.run(() => localStorage.setItem('cju.steps.folded','1')); await open(1440, 900, {keep:true});
    assert.deepEqual(await names(), NAMES); assert.equal(await count('nav[aria-label="진행 단계"]'),1); assert.equal(await count('.step-card,.app-panel-toggle--top,.steps-segments'),0);
    await open(360, 740, {keep:true}); assert.equal(await count('.mini-step'),0); assert.match(await page.run(() => document.querySelector('.steps-mini__toggle').textContent), /1\/4\s*레슨 작성/);
    await page.click('.steps-mini__toggle'); assert.deepEqual(await names(), NAMES); assert.equal(await count('.mini-step'),4); await page.key('Escape'); assert.equal(await count('.mini-step'),0);
  });
  test('모달: 처음 초점은 취소, 초점 가둠, Esc와 초점 복귀, 처리 중 닫기 차단', async () => {
    await open(); await page.click('#ask-delete'); assert.equal(await focused(), '취소');
    for (let i = 0; i < 6; i += 1) { await page.key('Tab', { shift: i % 2 === 1 }); assert.equal(await page.run(() => document.activeElement === document.body || !!document.activeElement.closest('dialog')), true); }
    await page.key('Escape'); assert.equal(await count('dialog'), 0); assert.equal(await focused(), '레슨 삭제');
    await page.click('#ask-delete'); await page.click('dialog .ui-btn--danger'); assert.equal(await page.run(() => document.querySelector('dialog').getAttribute('aria-busy')), 'true');
    await page.key('Escape'); await page.key('Escape'); await page.key('Escape'); await page.clickAt(5, 5); await page.run(() => document.querySelector('.modal__close').click()); await page.key('Enter');
    assert.equal(await count('dialog'), 1); assert.equal((await page.run(() => window.gallery.log)).filter((x) => x === 'delete').length, 1); assert.equal(await page.run(() => document.querySelector('dialog [role=status]').textContent), '삭제하고 있습니다.');
    await page.run(() => window.gallery.finish()); await sleep(50); assert.equal(await count('dialog'), 0); assert.equal(await focused(), '레슨 삭제');
  });
});

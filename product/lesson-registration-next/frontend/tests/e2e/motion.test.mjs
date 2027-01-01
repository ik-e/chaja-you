import assert from 'node:assert/strict';
import test from 'node:test';
import { sleep } from '../support/browser.mjs';
import { gallerySuite } from '../support/gallery-suite.mjs';

gallerySuite('I0 공통 화면: motion', (t, { page, open, count, focused, lowContrast }) => {
  test('S53 12색과 밝은 노랑: 대비를 지키고 오류·위험 색은 그대로이며 새로고침 뒤에도 남는다', async () => {
    await open(); const fixed = () => page.run(() => ['--c-error', '--c-error-ink', '--c-danger', '--c-ok', '--c-warn'].map((k) => getComputedStyle(document.documentElement).getPropertyValue(k).trim()));
    const accent = () => page.run(() => getComputedStyle(document.documentElement).getPropertyValue('--c-accent').trim().toLowerCase()); const base = await fixed();
    await page.click('.fab'); assert.equal(await count('.swatch'), 12);
    for (let i = 0; i < 12; i += 1) { await page.run((n) => document.querySelectorAll('.swatch')[n].click(), i); await sleep(250); assert.deepEqual(await lowContrast(), [], `${i}번째 색`); assert.deepEqual(await fixed(), base); }
    await page.key('Escape'); assert.equal(await accent(), '#be1e5a', '쓰기를 누르지 않고 닫으면 되돌아온다'); assert.match(await focused(), /강조색/);
    await page.click('.fab'); await page.click('.accent__more'); await page.run(() => { const e = document.querySelector('.accent__hex'); e.value = 'ffe600'; e.dispatchEvent(new Event('input', { bubbles: true })); }); await sleep(250);
    assert.deepEqual(await lowContrast(), []); await page.click('.accent .ui-btn--primary'); assert.equal(await accent(), '#ffe600'); await open(1440, 1000, { keep: true }); assert.equal(await accent(), '#ffe600');
    await page.click('.fab'); await page.click('.accent .ui-btn--secondary'); await page.click('.accent .ui-btn--primary'); assert.equal(await accent(), '#be1e5a');
  });
  test('S57 움직임: 스스로 반복하는 것은 처리 중 표시뿐이고, 줄이기 설정이면 0건이다', async () => {
    const running = () => page.run(() => document.getAnimations().map((a) => [a.effect.target.closest('.progress,.step-card,.ui-btn')?.className ?? a.effect.target.className, a.effect.getComputedTiming().iterations === Infinity]));
    await open(); await page.run(() => window.gallery.steps('login')); const loops = (await running()).filter(([, loop]) => loop); assert.ok(loops.length >= 1); assert.ok(loops.every(([c]) => /progress/.test(c)), JSON.stringify(loops));
    await sleep(4200); assert.ok((await running()).every(([, loop]) => loop), '그림은 한 번만 움직인다');
    await page.calm(true); await page.go(t.url); await page.run(() => window.gallery.steps('login')); await page.click('[aria-label="레슨 목록 접기"]'); assert.deepEqual(await running(), []);
    assert.equal(await page.run(() => { const b = document.querySelector('.app-main .progress[role=progressbar]:not([aria-valuenow])'); return b.firstElementChild.getBoundingClientRect().width / b.getBoundingClientRect().width; }), 1); assert.match(await page.run(() => getComputedStyle(document.querySelector('.app-main .progress[role=progressbar]:not([aria-valuenow]) > i')).backgroundImage), /repeating-linear-gradient/, '꽉 찬 단색은 완료로 읽힌다'); assert.equal(await count('.mini-step.is-running'), 1);
  });
});

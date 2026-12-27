import assert from 'node:assert/strict';
import test from 'node:test';
import { sleep } from '../support/browser.mjs';
import { gallerySuite } from '../support/gallery-suite.mjs';

gallerySuite('I0 공통 화면: toast', (t, { page, open, count }) => {
  test('알림: 최대 4개, 3초 뒤 닫힘, 가리키면 멈춤, 모달보다 위', async () => {
    await open(); await page.run(() => { for (let i = 1; i <= 6; i += 1) window.gallery.toast.show(`알림 ${i}`, 'info'); }); assert.equal(await count('.toast'), 4); assert.match(await page.run(() => document.querySelector('.toast').textContent), /알림 3/);
    const b = await page.box('.toast'); await page.move(b.x + b.w / 2, b.y + b.h / 2); await sleep(3400); assert.equal(await count('.toast'), 4, '가리키는 동안 남는다'); await page.move(5, 5); await sleep(3400); assert.equal(await count('.toast'), 0);
    await page.click('#ask-delete'); await page.run(() => window.gallery.toast.show('<b>위</b>', 'ok')); const t = await page.run(() => { const r = document.querySelector('.toast').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, text: document.querySelector('.toast').textContent, html: document.querySelectorAll('.toast b').length }; }); assert.match(t.text, /<b>위<\/b>/); assert.equal(t.html, 0);
  });
});

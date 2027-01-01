import assert from 'node:assert/strict';
import test from 'node:test';
import { sleep } from '../support/browser.mjs';
import { gallerySuite } from '../support/gallery-suite.mjs';

gallerySuite('I0 공통 화면: layout', (t, { page, open, count, focused, lowContrast, until }) => {
  test('S52 패널을 키보드로 접고 펴도 입력과 스크롤이 남고, 새로고침 뒤에도 기억한다', async () => {
    await open(1440, 600); await page.run(() => { document.querySelector('#title').value = '바꾼 제목'; window.scrollTo(0, 120); });
    const mainWidth=()=>page.run(()=>document.querySelector('.app-main').getBoundingClientRect().width);
    let previous=await mainWidth();
    for (const [side, w] of [['left', 300], ['right', 320]]) {
      const width = () => page.run((s) => Math.round(document.querySelector(`.panel--${s}`).getBoundingClientRect().width), side);
      assert.equal(await width(), w); const selector=`.panel--${side} .app-panel-toggle--${side}`; const position=()=>page.run(q=>{const r=document.querySelector(q).getBoundingClientRect();return {x:Math.round(r.x),y:Math.round(r.y)}},selector); const before=await position(); await page.run((q) => document.querySelector(q).focus({ preventScroll: true }), selector); await page.key('Enter');
      await until(`${side} 44px`, async () => (await width()) === 44); assert.match(await focused(), /펼치기$/); assert.equal(await page.run((q) => document.activeElement.getAttribute('aria-expanded') === 'false' && document.activeElement.matches(q), selector), true); const after=await position();assert.equal(after.x,before.x);assert.equal(after.y,before.y); assert.ok(await mainWidth()>previous,'접힌 공간을 본문이 사용한다');previous=await mainWidth();
    }
    assert.deepEqual(await page.run(() => [document.querySelector('#title').value, window.scrollY]), ['바꾼 제목', 120]);
    const visited = []; await page.run(() => { document.activeElement.blur(); }); for (let i = 0; i < 60; i += 1) { await page.key('Tab'); visited.push(await page.run(() => !!document.activeElement.closest('.panel__body'))); }
    assert.equal(visited.filter(Boolean).length, 0, '접힌 목록에 초점이 가지 않는다');
    await open(1440, 600, { keep: true });
    assert.deepEqual([await count('.panel__body'), await count('.mini-step')], [0, 4]); await page.click('.app-panel-toggle--left'); assert.equal(await count('.panel--left .panel__body'), 1); assert.match(await focused(), /접기$/);
  });
  test('하단 줄 버튼에 초점이 가도 본문이 밀리지 않고, 본문의 초점은 고정 줄에 가리지 않는다', async () => {
    await open(1440, 600); await page.run(() => window.scrollTo(0, 150)); await page.run(() => document.querySelector('.app-foot .ui-btn--primary').focus()); assert.equal(await page.run(() => window.scrollY), 150);
    const hidden = await page.run(() => { const bad = []; const all = [...document.querySelectorAll('.app-main button:enabled, .app-main input, .steps-mini button')]; for (const e of [...all, ...all.reverse()].filter(x=>x.checkVisibility()&&!x.closest('.steps-mini'))) { e.focus(); const r = e.getBoundingClientRect(); if (r.top < document.querySelector('.app-bar').getBoundingClientRect().bottom || r.bottom > document.querySelector('.app-foot').getBoundingClientRect().top) bad.push(e.textContent || e.id); } return bad; });
    assert.deepEqual(hidden, []);
  });
  test('폭별 배치: 가로 넘침 0, 좁은 화면의 가이드는 겹쳐 열리고 Esc로 닫힌다', async () => {
    for (const [w, h] of [[1440, 900], [1100, 900], [1099, 900], [860, 900], [859, 900], [360, 740]]) {
      await open(w, h); assert.ok(await page.run(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), `${w}px 넘침`); const inflow = w >= 1100;
      assert.equal(await count('.panel--right .panel__body'), inflow ? 1 : 0, `${w}px 가이드`); assert.equal(await count('.panel--left .panel__body'), w >= 860 ? 1 : 0, `${w}px 목록`);
      if (inflow) continue;
      const opener = '.app-guide'; await page.click(opener); await sleep(300); const s = await page.box('dialog.sheet'); const vw = await page.run(() => document.documentElement.clientWidth); assert.ok(w >= 860 ? Math.round(s.x + s.w) === vw : Math.round(s.y + s.h) === h && s.w >= vw, JSON.stringify(s));
      assert.equal(await count('dialog.sheet .guide-box'), 3); await page.key('Escape'); assert.equal(await count('dialog.sheet'), 0); assert.match(await focused(), /가이드/);
      if (w === 1099) { await page.click(opener); await page.size(1440, 900); await sleep(100); assert.equal(await count('dialog.sheet'), 0); assert.equal(await count('.panel--right .panel__body'), 1, '넓어지면 본문 옆으로 돌아간다'); }
    }
  });
  test('모바일: 누르는 곳 44px 이상, 하단 줄과 색 버튼이 겹치지 않음', async () => {
    await open(360, 740); const small = await page.run(() => [...document.querySelectorAll('button,input,summary')].filter((e) => e.checkVisibility()).map((e) => [e.getAttribute('aria-label') ?? e.textContent, e.getBoundingClientRect().height]).filter(([, h]) => h < 44)); assert.deepEqual(small, []);
    const [fab, foot] = await page.run(() => ['.fab', '.app-foot'].map((s) => document.querySelector(s).getBoundingClientRect().toJSON())); assert.ok(foot.top - fab.bottom >= 15.5, `${fab.bottom} / ${foot.top}`); assert.ok(Math.abs(foot.bottom - 740) < 1);
    assert.ok(foot.height <= 120, `하단 줄 ${foot.height}px`);
    await page.click('.app-guide'); await sleep(350); const sheet = await page.run(() => { const s = document.querySelector('dialog.sheet'); const last = s.querySelector('.sheet__foot').getBoundingClientRect(); return { gap: s.getBoundingClientRect().bottom - last.bottom, top: s.getBoundingClientRect().top, buttons: [...s.querySelectorAll('.sheet__foot .ui-btn')].map((b) => [b.className, b.textContent]) }; });
    assert.ok(Math.abs(sheet.gap) < 1 && sheet.top > 200, JSON.stringify(sheet)); assert.deepEqual(sheet.buttons, [['ui-btn ui-btn--secondary', '닫기'], ['ui-btn ui-btn--primary', '플랫폼 선택']]);
    await page.click('.sheet__foot .ui-btn--secondary'); assert.equal(await count('dialog.sheet'), 0);
    await page.click('.app-menu'); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.app-nav a')].filter((e) => e.checkVisibility()).map((e) => e.textContent)), ['레슨', '플랫폼', '계정']);
  });
  test('글자 대비 4.5:1 이상, 외부 주소 검사, 오류 0건', async () => {
    for (const w of [1440, 360]) { await open(w, 900); assert.deepEqual(await lowContrast(), [], `${w}px`); }
    assert.deepEqual(await page.run(() => ['https://kmong.com/a', 'http://a.kr/', 'javascript:alert(1)', ' data:text/html,x', '/a', null].map((u) => window.gallery.externalUrl(u))), ['https://kmong.com/a', 'http://a.kr/', null, null, null, null]);
    assert.deepEqual(page.errors, []);
  });
});

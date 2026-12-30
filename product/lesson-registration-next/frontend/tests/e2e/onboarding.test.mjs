import assert from 'node:assert/strict';
import test from 'node:test';
import { sleep } from '../support/browser.mjs';
import { appSuite } from '../support/gallery-suite.mjs';

appSuite('I1 온보딩과 첫 화면 판단', (t, { page, count, focused, lowContrast, text, until, seen, at, start, called }) => {
  const NAMES = ['레슨 작성', '확인하고 승인', '플랫폼 로그인', '제출 결과'];
  test('S36 비로그인은 온보딩, 레슨 0개는 첫 사용, 1개 이상은 레슨, 조회 실패는 레슨의 실패 안내', async () => {
    await start('', { login: false }); await seen('.ob'); assert.match(await text('.ob-hero .ui-btn--primary'), /^시작하기/); assert.equal(await text('.app-bar .ui-btn'), '로그인'); assert.equal(await at(), '/');
    await start(); await seen('.ob'); assert.match(await text('.ob-hero .ui-btn--primary'), /^첫 레슨 작성하기/); assert.equal(await text('.ob-hero .ui-btn--secondary'), '플랫폼에서 가져오기');
    assert.deepEqual(await page.run(() => [...document.querySelectorAll('.ob .step-card__state')].map((e) => e.textContent)), ['지금 단계', '아직 잠김', '아직 잠김', '아직 잠김']);
    await start('', { lessons: 1 }); await until('레슨으로 이동', async () => (await at()) === '/#/lessons'); assert.equal(await count('.ob'), 0); assert.equal(await count('.ui-alert--error'), 0);
    await start('', { login: true }); t.server.fail('L02', 'before', 'UNAVAILABLE'); await page.go(`${t.server.origin}/`); await until('실패 안내', async () => /레슨 목록을 불러오지 못했습니다/.test(await text('.ui-alert--error'))); assert.equal(await count('.ob'), 0);
    await page.click('.ui-alert--error .ui-btn'); await seen('.ob'); assert.match(await text('.ob-hero .ui-btn--primary'), /^첫 레슨/);
  });
  test('로그인 여부를 확인하지 못하면 온보딩 대신 다시 시도를 보인다', async () => {
    await start('', { login: false }); t.server.fail('A02', 'before', 'UNAVAILABLE'); await page.go(`${t.server.origin}/`); await seen('.ui-alert--error'); assert.equal(await count('.ob'), 0); assert.match(await text('#root'), /연결하지 못했습니다/);
    await page.click('.focus-page .ui-btn--primary'); await seen('.ob');
  });
  test('로고로 온보딩을 다시 보고, 레슨이 있으면 첫 레슨이라고 하지 않는다', async () => {
    await start('#/lessons', { lessons: 2 }); await seen('.app-main'); await page.click('.app-bar .logo'); await seen('.ob'); assert.equal(await at(), '/#/'); assert.match(await text('.ob-hero .ui-btn--primary'), /^레슨으로 가기/); assert.deepEqual(await page.run(() => document.querySelectorAll('.ob .is-now').length), 0);
  });
  test('단계 카드, 바로가기, 진행 절차 보기는 해당 설명으로 옮기고 주소를 바꾸지 않는다', async () => {
    await start('', { login: false }); await seen('.ob');
    for (const list of ['.ob .step-card__name', '.ob-nav button span', '.ob-part h2 span']) assert.deepEqual(await page.run((s) => [...document.querySelectorAll(s)].map((e) => e.textContent), list), NAMES, `S49 ${list}`);
    const inView = () => page.run(() => { const r = document.activeElement.getBoundingClientRect(); return r.top >= 60 && r.bottom <= innerHeight; });
    await page.click('.ob-steps li:nth-child(3) .step-card'); await sleep(50); assert.match(await focused(), /플랫폼 로그인/); assert.equal(await inView(), true);
    await page.click('.ob-nav button:nth-of-type(2)'); await sleep(50); assert.match(await focused(), /확인하고 승인/); assert.equal(await inView(), true);
    await page.click('.ob-hero .ui-btn--secondary'); await sleep(50); assert.match(await focused(), /한눈에 보는 진행 절차/); assert.equal(await inView(), true); assert.equal(await at(), '/');
  });
  test('시작하기와 로그인은 로그인 화면으로 간다', async () => {
    for (const s of ['.ob-hero .ui-btn--primary', '.app-bar .ui-btn', '.ob-vow .ui-btn']) { await start('', { login: false }); await seen('.ob'); await page.click(s); await seen('.login'); assert.equal(await at(), '/login/'); }
  });
  test('S37 키보드와 360px: 시작하기와 카드에 초점, 넘침 0, 장식은 읽히지 않고 좁으면 숨는다', async () => {
    await start('', { login: false, size: [360, 740] }); await seen('.ob'); const visited = []; for (let i = 0; i < 9; i += 1) { await page.key('Tab'); visited.push(await focused()); }
    assert.ok(visited.some((x) => /^시작하기/.test(x)), visited.join('|')); for (const n of NAMES) assert.ok(visited.some((x) => x.includes(n)), n);
    assert.deepEqual(await page.run(() => ['.ob-thread', '.ob-spool', '.ob-chip'].map((s) => document.querySelector(s).closest('[aria-hidden=true]') !== null)), [true, true, true]); assert.equal(await count('.ob-thread, .ob-spool'), 0);
    const small = await page.run(() => [...document.querySelectorAll('a,button')].filter((e) => e.checkVisibility() && !e.matches('.skip-link,.logo')).map((e) => [e.textContent, e.getBoundingClientRect().height]).filter(([, h]) => h < 44)); assert.deepEqual(small, []);
    for (const login of [false, true]) for (const w of [360, 859, 860, 1099, 1100, 1440, 1920]) { await start('', { login, size: [w, 800] }); await seen('.ob'); assert.ok(await page.run(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), `${w}px 넘침`); assert.deepEqual(await lowContrast(), [], `${w}px`); }
  });
  test('모바일은 첫 구역을 지나면 아래 줄에 처음으로와 시작하기를 보인다', async () => {
    await start('', { login: false, size: [360, 740] }); await seen('.ob'); assert.equal(await count('.app-foot'), 0); assert.ok((await page.box('.ob-hero .ui-btn--primary')).w >= 300, '첫 구역 버튼은 전체 폭'); await page.click('.ob-hero .ui-btn--secondary'); await seen('.app-foot'); assert.match(await text('.app-foot'), /처음으로\s*시작하기/);
    await until('색 버튼이 줄 위에 있음', () => page.run(() => document.querySelector('.app-foot').getBoundingClientRect().top - document.querySelector('.fab').getBoundingClientRect().bottom >= 15)); await page.click('.app-foot .ui-btn--secondary'); await until('줄 숨김', async () => (await count('.app-foot')) === 0); assert.equal(await page.run(() => window.scrollY), 0);
  });
  test('실 장식은 글자 위를 지나지 않는다', async () => {
    for (const login of [false, true]) for (const w of [1100, 1280, 1440, 1920]) {
      await start('', { login, size: [w, 900] }); await seen('.ob'); await sleep(100);
      const hits = await page.run(() => {
        const path = document.querySelector('.ob-thread path'); const box = path.ownerSVGElement.getBoundingClientRect(); const n = path.getTotalLength(); if (!(n > 500)) return ['선 없음'];
        const texts = []; const walk = document.createTreeWalker(document.querySelector('.ob'), NodeFilter.SHOW_TEXT); while (walk.nextNode()) { const node = walk.currentNode; if (!node.textContent.trim() || node.parentElement.closest('[aria-hidden=true], .ui-card, .step-card, .ob-vow, .ob-verdict, .ui-btn')) continue; const r = document.createRange(); r.selectNodeContents(node); texts.push(...[...r.getClientRects()].map((x) => [node.textContent, x])); }
        const bad = new Set(); for (let i = 0; i <= n; i += 3) { const p = path.getPointAtLength(i); for (const [name, r] of texts) if (p.x + box.x > r.left - 2 && p.x + box.x < r.right + 2 && p.y + box.y > r.top && p.y + box.y < r.bottom) bad.add(name); } return [...bad];
      }); assert.deepEqual(hits, [], `${w}px`);
    }
  });
  test('움직임: 설명은 한 번 나타나고, 줄이기 설정이면 처음부터 모두 보인다', async () => {
    const faded = () => page.run(() => [...document.querySelectorAll('.ob-part, .ob-steps li')].filter((e) => getComputedStyle(e).opacity !== '1').length);
    await start('', { login: false }); await seen('.ob'); assert.equal(await faded(), 0); assert.equal(await page.run(() => document.getAnimations().length), 0);
    await page.calm(false); await page.go(`${t.server.origin}/`); await seen('.ob'); assert.ok(await faded() > 0); await page.run(() => document.querySelector('.ob-vow').scrollIntoView()); await page.run(() => document.querySelectorAll('.ob-part').forEach((e) => e.scrollIntoView())); await until('모두 나타남', async () => { await page.run(() => { const n = [...document.querySelectorAll('.ob-part')].find((e) => getComputedStyle(e).opacity !== '1'); n?.scrollIntoView(); }); return (await faded()) === 0; });
    assert.equal(await page.run(() => document.getAnimations().filter((a) => a.effect.getComputedTiming().iterations === Infinity).length), 0);
  });
  test('폐기된 계정과 사용 중 만료는 로그인 화면으로 보낸다', async () => {
    await start(); t.server.state.retired = true; await page.go(`${t.server.origin}/`); await seen('.login'); assert.equal(await at(), '/login/?error=ACCOUNT_RETIRED');
    await start('#/settings', { login: false }); await seen('.login'); assert.equal(await at(), '/login/?state=auth');
    await start('#/lessons', { lessons: 1 }); await seen('.app-main'); await page.send('Network.clearBrowserCookies'); await page.click('.app-bar .logo'); await seen('.login'); assert.equal(await at(), '/login/?state=auth'); assert.equal(called('A01'), 0); assert.deepEqual(t.server.contractErrors, []);
  });
});

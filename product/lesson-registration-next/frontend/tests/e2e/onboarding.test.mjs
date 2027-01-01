import assert from 'node:assert/strict';
import test from 'node:test';
import { sleep } from '../support/browser.mjs';
import { appSuite } from '../support/gallery-suite.mjs';

appSuite('I1 온보딩과 첫 화면 판단', (t, { page, count, focused, lowContrast, text, until, seen, at, start, called }) => {
  const NAMES = ['레슨 작성', '플랫폼 선택 및 로그인', '업무 확정 승인', '결과 확인'];
  test('S36 비로그인은 온보딩, 레슨 0개는 첫 사용, 1개 이상은 레슨, 조회 실패는 레슨의 실패 안내', async () => {
    await start('', { login: false }); await seen('.ob'); assert.match(await text('.ob-hero .ui-btn--primary'), /^시작하기/); assert.equal(await text('.app-bar .ui-btn'), '로그인'); assert.equal(await at(), '/');
    await start(); await seen('.ob'); assert.match(await text('.ob-hero .ui-btn--primary'), /^첫 레슨 작성하기/); assert.equal(await text('.ob-hero .ui-btn--secondary'), '플랫폼에서 가져오기');
    assert.equal(await count('.ob-step'),4);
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
  test('랜딩은 간단한 네 단계 설명만 제공하고 불필요한 링크와 상세 영역을 제거한다', async () => {
    for (const login of [false,true]) {
      await start('', { login }); await seen('.ob');
      assert.deepEqual(await page.run(() => [...document.querySelectorAll('.ob .step-card__name')].map(e=>e.textContent)),NAMES);
      assert.deepEqual(await page.run(() => [...document.querySelectorAll('.ob-step__header')].map(e=>[e.children[0].textContent,e.children[1].textContent])),NAMES.map((name,i)=>[String(i+1),name]));
      assert.equal(await count('.ob-step button, .ob-step a, .ob-nav, .ob-part, .ob-hero__flow, .step-card__state'),0);
      assert.doesNotMatch(await text('.ob'),/한 줄로 따라가|카드를 누르면|수강 요청|One Lesson, Every Platform/);
      assert.equal(await count('.ob-vow'),0); assert.doesNotMatch(await text('.ob'),/승인한 업무만 실행합니다|비밀번호와 인증번호는 저장하지 않습니다/);
      assert.match(await page.run(()=>document.title),/올리오/);
      assert.equal(await count('.ob-hero .ui-btn--secondary'),login?1:0);
    }
  });
  test('시작하기와 로그인은 로그인 화면으로 간다', async () => {
    for (const s of ['.ob-hero .ui-btn--primary', '.app-bar .ui-btn']) { await start('', { login: false }); await seen('.ob'); await page.click(s); await seen('.login'); assert.equal(await at(), '/login/'); }
  });
  test('S37 키보드와 360px: 시작하기에 초점, 안내 카드는 탭에서 제외, 넘침 0, 장식은 읽히지 않고 좁으면 숨는다', async () => {
    await start('', { login: false, size: [360, 740] }); await seen('.ob'); const visited = []; for (let i = 0; i < 10; i += 1) { await page.key('Tab'); visited.push(await focused()); assert.equal(await page.run(()=>!!document.activeElement.closest('.ob-step')),false); }
    assert.ok(visited.some((x) => /^시작하기/.test(x)), visited.join('|'));
    assert.deepEqual(await page.run(() => ['.ob-thread', '.ob-spool', '.ob-chip'].map((s) => document.querySelector(s).closest('[aria-hidden=true]') !== null)), [true, true, true]); assert.equal(await count('.ob-thread, .ob-spool'), 0);
    const small = await page.run(() => [...document.querySelectorAll('a,button')].filter((e) => e.checkVisibility() && !e.matches('.skip-link,.logo')).map((e) => [e.textContent, e.getBoundingClientRect().height]).filter(([, h]) => h < 44)); assert.deepEqual(small, []);
    for (const login of [false, true]) for (const w of [360, 859, 860, 1099, 1100, 1440, 1920]) { await start('', { login, size: [w, 800] }); await seen('.ob'); assert.ok(await page.run(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), `${w}px 넘침`); assert.deepEqual(await lowContrast(), [], `${w}px`); }
  });
  test('랜딩 하단은 약관 링크만 있고 추가 버튼이나 스티키 바가 없다', async () => {
    for (const login of [false, true]) for (const w of [360, 1440]) {
      await start('', { login, size: [w, 740], aiConsent: { allowed: false, policy_version: 'ai-test-v1' } }); await seen('.ob');
      await page.run(() => document.querySelector('#landing-policy').scrollIntoView({ block: 'end', behavior: 'instant' }));
      assert.equal(await count('.app-foot, .ob-vow, #landing-policy button, #service-policy-notice'), 0);
      assert.equal(await count('#landing-policy a'), 2);
    }
  });
  test('실 장식은 글자 위를 지나지 않는다', async () => {
    for (const login of [false, true]) for (const w of [1100, 1280, 1440, 1920]) {
      await start('', { login, size: [w, 900] }); await seen('.ob'); await sleep(100);
      const hits = await page.run(() => {
        const path = document.querySelector('.ob-thread path'); const box = path.ownerSVGElement.getBoundingClientRect(); const n = path.getTotalLength(); if (!(n > 100)) return ['선 없음'];
        const texts = []; const walk = document.createTreeWalker(document.querySelector('.ob'), NodeFilter.SHOW_TEXT); while (walk.nextNode()) { const node = walk.currentNode; if (!node.textContent.trim() || node.parentElement.closest('[aria-hidden=true], .ui-card, .step-card, .ob-verdict, .ui-btn')) continue; const r = document.createRange(); r.selectNodeContents(node); texts.push(...[...r.getClientRects()].map((x) => [node.textContent, x])); }
        const bad = new Set(); for (let i = 0; i <= n; i += 3) { const p = path.getPointAtLength(i); for (const [name, r] of texts) if (p.x + box.x > r.left - 2 && p.x + box.x < r.right + 2 && p.y + box.y > r.top && p.y + box.y < r.bottom) bad.add(name); } return [...bad];
      }); assert.deepEqual(hits, [], `${w}px`);
    }
  });
  test('움직임: 카드 애니메이션은 한 번만 나타나고 줄이기 설정에서는 정적이다', async () => {
    await start('', { login: false }); await seen('.ob');
    assert.equal(await page.run(() => document.getAnimations().length),0);
    await page.calm(false); await page.go(`${t.server.origin}/`); await seen('.ob');
    await until('모두 나타남',async()=>await page.run(()=>[...document.querySelectorAll('.ob-steps li')].every(e=>getComputedStyle(e).opacity==='1')));
    assert.equal(await page.run(() => document.getAnimations().filter(a=>a.effect.getComputedTiming().iterations===Infinity).length),0);
  });
  test('폐기된 계정과 사용 중 만료는 로그인 화면으로 보낸다', async () => {
    await start(); t.server.state.retired = true; await page.go(`${t.server.origin}/`); await seen('.login'); assert.equal(await at(), '/login/?error=ACCOUNT_RETIRED');
    await start('#/settings', { login: false }); await seen('.login'); assert.equal(await at(), '/login/?state=auth');
    await start('#/lessons', { lessons: 1 }); await seen('.app-main'); await page.send('Network.clearBrowserCookies'); await page.click('.app-bar .logo'); await seen('.login'); assert.equal(await at(), '/login/?state=auth'); assert.equal(called('A01'), 0); assert.deepEqual(t.server.contractErrors, []);
  });
});

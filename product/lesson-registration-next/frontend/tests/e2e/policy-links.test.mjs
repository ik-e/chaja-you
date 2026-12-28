import assert from 'node:assert/strict';
import test from 'node:test';
import { SAMPLE_POLICY, appSuite } from '../support/gallery-suite.mjs';

appSuite('I7 약관 링크', (t, { page, count, focused, lowContrast, until, seen, at, start }) => {
  const LINKS = '.policy-links a';
  const SCREENS = {
    랜딩: async (o) => { await start('', { login:false, ...o }); await seen('#landing-policy'); },
    로그인: async (o) => { await start('', { login: false, ...o }); await page.go(`${t.server.origin}/login`); await seen('.login__google button'); },
    계정: async (o) => { await start('#/settings', { lessons: 1, ...o }); await seen('.switch'); },
  };
  const links = () => page.run((q) => [...document.querySelectorAll(q)].map((a) => [a.textContent, a.href, a.target, a.rel]), LINKS);
  const tabs = async () => (await page.send('Target.getTargets')).targetInfos.filter((x) => x.type === 'page');

  for (const [name, open] of Object.entries(SCREENS)) {
    test(`S62 ${name}: 링크 두 개가 새 창으로 열리고 보던 화면은 그대로다`, async () => {
      await open({ policy: SAMPLE_POLICY }); const rel = 'noopener noreferrer';
      assert.deepEqual(await links(), [['이용약관 ↗', SAMPLE_POLICY.terms, '_blank', rel], ['개인정보 처리방침 ↗', SAMPLE_POLICY.privacy, '_blank', rel]]);
      const here = await at();
      for (const [i, url] of [SAMPLE_POLICY.terms, SAMPLE_POLICY.privacy].entries()) {
        const before = (await tabs()).map((x) => x.targetId); await page.run((q, n) => { document.querySelectorAll(q)[n].focus(); }, LINKS, i); await page.key('Enter'); let opened;
        await until(`새 창 ${url}`, async () => { opened = (await tabs()).find((x) => !before.includes(x.targetId)); return opened?.url === url; });
        await page.send('Target.closeTarget', { targetId: opened.targetId });
      }
      assert.equal(await at(), here); assert.deepEqual(page.errors, []);
    });
    test(`S62 ${name}: Tab으로 이용약관 다음 개인정보 처리방침에 닿고 초점이 보인다`, async () => {
      await open({ policy: SAMPLE_POLICY }); const order = []; await page.run(() => document.activeElement.blur());
      for (let i = 0; i < 40; i += 1) { await page.key('Tab'); const name = await focused(); if (/이용약관|처리방침/.test(name)) { order.push(name); assert.ok(await page.run(() => { const s = getComputedStyle(document.activeElement); return s.outlineStyle !== 'none' || s.boxShadow !== 'none'; }), `${name} 초점 표시`); } if (order.length === 2) break; }
      assert.deepEqual(order, ['이용약관 ↗', '개인정보 처리방침 ↗']);
    });
    test(`S62 ${name}: 공식 주소가 없을 때 개발용 안내를 열 수 있다`, async () => {
      for (const policy of [null, { terms: 'http://policy.example/terms', privacy: 'javascript:alert(1)' }]) {
        await open({ policy });
        const expected = ['/src/policies/terms.html', '/src/policies/privacy.html'].map((path) => t.server.origin + path);
        assert.deepEqual((await links()).map((x) => x[1]), expected);
        for (const url of expected) {
          const response = await fetch(url); assert.equal(response.status, 200); assert.match(await response.text(), /개발용 안내입니다/);
        }
      }
      await open({ policy: { terms: '', privacy: SAMPLE_POLICY.privacy } });
      assert.deepEqual((await links()).map((x) => x[1]), [t.server.origin + '/src/policies/terms.html', SAMPLE_POLICY.privacy]);
    });
    test(`S62 ${name}: 폭별 넘침 0, 글자 대비, 휴대폰 폭에서 누를 곳 44px`, async () => {
      for (const w of [360, 1440]) {
        await open({ policy: SAMPLE_POLICY, size: [w, 740] }); assert.equal(await count(LINKS), 2); assert.ok(await page.run(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), `${w}px`); assert.deepEqual(await lowContrast(), [], `${w}px`);
        if (w === 360) assert.deepEqual(await page.run((q) => [...document.querySelectorAll(q)].filter((a) => a.getBoundingClientRect().height < 43.5).length, LINKS), 0);
      }
    });
  }
});

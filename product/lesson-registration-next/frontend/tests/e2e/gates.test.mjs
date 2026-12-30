import assert from 'node:assert/strict';
import test from 'node:test';
import { auditBasics, auditButtons, auditEdges } from '../support/audit.mjs';
import { EVIL, evilLesson, scenes } from '../support/scenes.mjs';
import { SUPPORTED, observed } from '../support/sample-lessons.mjs';
import { workSuite } from '../support/work-suite.mjs';

workSuite('I5 실측 게이트', (t, k) => {
  const { page } = k; const all = scenes(t, k);
  const sweep = async (size, check) => { const found = {}; for (const [name, open] of Object.entries(all)) { await open(size); const bad = await check(name); if (bad.length > 0) found[name] = bad; assert.deepEqual(page.errors, [], name); } assert.deepEqual(t.server.contractErrors, []); assert.deepEqual(found, {}); };
  test('넓은 화면: 버튼 위계와 간격, 글자와 경계의 대비, 이름, 넘침, 화면 길이', () => sweep([1440, 900], async () => [...await page.run(auditButtons), ...await k.lowContrast(), ...await page.run(auditEdges), ...await page.run(auditBasics, false), ...await page.run(() => { const n = document.documentElement.scrollHeight / innerHeight; return n > 3 ? [`화면 ${n.toFixed(1)}배`] : []; })]));
  test('S63 360px: 버튼 위계와 간격, 대비, 이름, 넘침, 누를 곳 44px', () => sweep([360, 740], async () => [...await page.run(auditButtons), ...await k.lowContrast(), ...await page.run(auditEdges), ...await page.run(auditBasics, true)]));
  // S61: 어둡게를 고른 채 모든 화면을 다시 연다. 시험이 화면마다 저장소를 비우므로 문서가 열릴 때마다 고른 값을 넣는다.
  for (const [name, size] of [['넓은 폭', [1440, 900]], ['휴대폰 폭', [360, 740]]]) test(`S61 어두운 화면 ${name}: 모든 화면의 글자 대비 4.5:1, 경계 3:1, 이름, 넘침`, async () => {
    const stop = await page.before("try { localStorage.setItem('cju.theme', 'dark'); } catch {}");
    try { await sweep(size, async () => [...await page.run(() => (document.documentElement.dataset.theme === 'dark' ? [] : ['밝은 화면으로 열림'])), ...await k.lowContrast(), ...await page.run(auditEdges), ...await page.run(auditBasics, size[0] < 860)]); } finally { await stop(); }
  });
  test('키보드: 모든 화면에서 조작할 수 있는 것에 초점이 가고, 초점이 보이며 고정 줄에 가리지 않는다', () => sweep([1440, 900], async () => {
    const bad = []; const want = await page.run(() => { const top = [...document.querySelectorAll('dialog:modal')].at(-1) ?? document; const list = [...top.querySelectorAll('button, a[href], input, select, textarea, summary')].filter((e) => e.checkVisibility() && !e.disabled && e.tabIndex >= 0 && !(e.type === 'radio' && !e.checked)); list.forEach((e, i) => { e.dataset.tab = i; }); document.activeElement.blur(); return Math.min(list.length, 60); });
    const got = new Set(); for (let i = 0; i < want + 8; i += 1) { await page.key('Tab'); const r = await page.run(() => { const e = document.activeElement; if (!e || e === document.body) return null; const b = e.getBoundingClientRect(); const s = getComputedStyle(e); const foot = document.querySelector('.app-foot')?.getBoundingClientRect(); return { tab: e.dataset.tab, name: (e.getAttribute('aria-label') ?? e.textContent).trim().slice(0, 30), ring: e.tagName === 'IFRAME' || s.outlineStyle !== 'none' || s.boxShadow !== 'none', hidden: Boolean(foot?.height > 0 && !e.closest('.app-foot, dialog, .fab, .accent') && b.top >= foot.top) }; }); if (!r) continue; got.add(r.tab); if (!r.ring) bad.push(`초점 표시 없음: ${r.name}`); if (r.hidden) bad.push(`하단 줄에 가림: ${r.name}`); }
    got.delete(undefined); if (got.size < want) bad.push(`초점이 간 곳 ${got.size}/${want}`); return bad;
  }));
  test('서버가 준 모든 글자는 글자로만 보이고, 위험한 주소는 링크가 되지 않는다', async () => {
    const platforms = structuredClone(t.server.state.platforms);
    try {
      for (const p of t.server.state.platforms) { p.name = EVIL; p.operations = { ...SUPPORTED }; }
      const safe = async (name) => assert.deepEqual(await page.run(() => [window.hacked ?? null, document.querySelectorAll('img[src="x"], #root script').length, [...document.querySelectorAll('a[href], iframe, img')].filter((e) => /^\s*(javascript|data:text)/i.test(e.getAttribute('href') ?? e.getAttribute('src') ?? '')).length]), [null, 0, 0], name);
      for (const [hash, wait] of [['#/lessons', '.lesson-list'], ['#/lessons/00000000-0000-4000-8000-000000000001', '.ed-section'], ['#/platforms/1', '.listing'], ['#/work', '.app-main']]) { await k.start('#/settings', { lessons: [evilLesson()] }); await k.go(hash); await k.seen(wait); await safe(hash); assert.ok((await k.text('#root')).includes('<img src=x') || hash === '#/work', hash); }
      await k.start('#/settings', { lessons: [evilLesson()] }); t.server.state.works.listings = { 1: [{ url: 'https://a.example/1', title: EVIL, observation: observed() }] }; await k.go('#/platforms/1'); await k.main(/<img src=x/); await safe('조회 결과');
      assert.deepEqual(t.server.contractErrors, []);
    } finally { t.server.state.platforms = platforms; }
  });
  test('보안: 로그인 창 주소와 업로드 허가는 저장소와 화면 주소에 남지 않는다', async () => { await all['로그인 창']([1440, 900]); assert.doesNotMatch(await k.stored(), /viewer|grant/); assert.doesNotMatch(await k.at(), /viewer|grant/); assert.equal(await page.run(() => document.querySelectorAll('a[href*="viewer"]').length), 0); });
});

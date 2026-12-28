import assert from 'node:assert/strict';
import test from 'node:test';
import { auditBasics, auditButtons, auditEdges } from '../support/audit.mjs';
import { EVIL, evilLesson, scenes } from '../support/scenes.mjs';
import { SUPPORTED, observed, sampleListings } from '../support/sample-lessons.mjs';
import { workLessons, workSuite } from '../support/work-suite.mjs';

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
      await k.start('#/settings', { lessons: [evilLesson()] }); t.server.state.works.listings = { 1: [{ url: 'https://a.example/1', title: EVIL, observation: observed() }] }; await k.go('#/platforms/1'); await k.seen('.listing'); await k.press('로그인 요청'); await k.main(/<img src=x/); await safe('조회 결과');
      assert.deepEqual(t.server.contractErrors, []);
    } finally { t.server.state.platforms = platforms; }
  });
  test('보안: 로그인 창 주소와 업로드 허가는 저장소와 화면 주소에 남지 않는다', async () => { await all['로그인 창']([1440, 900]); assert.doesNotMatch(await k.stored(), /viewer|grant/); assert.doesNotMatch(await k.at(), /viewer|grant/); assert.equal(await page.run(() => document.querySelectorAll('a[href*="viewer"]').length), 0); });
  // 걸린 시간은 자동 조작이 화면을 기다린 시간이다. 사람이 읽고 판단하는 시간은 들어 있지 않다.
  test('비용 측정: 다섯 업무를 끝까지 마치고, 클릭 수가 계획안 11.4의 계산과 같거나 적다 (9.3)', async () => {
    const counts = {}; const ready = async (hash, wait, lessons = workLessons()) => { for (const p of t.server.state.platforms) p.operations = { ...SUPPORTED }; await k.start('#/settings', { lessons }); k.works().listings = sampleListings(); if(hash==='#/platforms/1') await page.run(()=>sessionStorage.setItem('cju.lookup-auth.1','confirmed')); await k.go(hash); await k.seen(wait); };
    const cost = {};
    /** 단계 카드의 위치. 단계가 없는 화면은 null이다. */
    const place = () => page.run(() => { const i = [...document.querySelectorAll('.step-card')].findIndex((c) => c.matches('.is-now')); return i < 0 ? null : i; });
    /** done은 서버에 남은 결과로 완료를 판정한다. 되돌아감은 마지막 조작(원래 화면으로 복귀) 전에 앞 단계로 옮긴 횟수다. */
    const run = async (name, { done, approved }, ...steps) => {
      counts[name] = 0; let back = 0; let was = await place(); const from = performance.now(); let spent = 0;
      for (const [i, [act, ready]] of steps.entries()) { await act(); counts[name] += 1; await ready?.(); spent = performance.now() - from; const now = await place(); if (i < steps.length - 1 && now !== null && was !== null && now < was) back += 1; was = now ?? was; }
      const sent = k.sent('W03').flatMap((b) => b.targets.map((x) => `${Number(x.lesson_id.slice(-3))}-${x.platform_id}`)).sort(); cost[name] = { 완료: Boolean(done()) && JSON.stringify(sent) === JSON.stringify(approved), 클릭: counts[name], 되돌아감: back, 자동조작초: Number((spent / 1000).toFixed(1)) }; k.clean();
    }; const linked = (n, id) => k.row(n).applied?.filter((a) => a.platform_id === id).length ?? 0; const press = (label, inside) => () => k.press(label, inside); const review = () => k.heading(/확인하고 승인/); const result = () => k.heading(/제출 결과/); const card = (label) => () => page.run((l) => { [...document.querySelectorAll('.listing')].find((x) => x.textContent.includes('힙합 기초')).querySelectorAll('button').forEach((b) => { if (b.textContent.trim() === l) b.click(); }); }, label); const at = (end) => () => k.until(end, async () => (await k.at()).endsWith(end));
    await ready('#/lessons/00000000-0000-4000-8000-000000000002', '.ed-section'); await k.type('[data-field="lesson.summary"] input', '재즈가 처음인 분');
    await run('등록', { approved: ['2-1', '2-2', '2-3'], done: () => [1, 2, 3].every((id) => linked(2, id) === 1) }, [press('저장하고 등록할 플랫폼 고르기', '.app-foot'), () => k.seen('.targets')], [press('가능한 곳 모두 선택')], [press('3곳 준비 검사', '.app-foot'), review], [() => k.tick(k.CHECK)], [async () => k.press((await k.primary())[0][0], '.app-foot'), result], [press('레슨으로 돌아가기', '.app-foot'), () => k.seen('.ed-section')]);
    await ready('#/platforms/1', '.listing'); await run('수정', { approved: ['1-1'], done: () => k.row(1).applied[0].content.lesson.title === k.row(1).latest.lesson.title }, [card('수정'), () => k.seen('.targets')], [press('1곳 준비 검사', '.app-foot'), review], [() => k.tick(k.CHECK)], [async () => k.press((await k.primary())[0][0], '.app-foot'), result], [press('플랫폼으로 돌아가기', '.app-foot'), at('#/platforms/1')]);
    await ready('#/platforms/1', '.listing'); await run('삭제', { approved: ['1-1'], done: () => linked(1, 1) === 0 }, [card('외부 등록물 삭제'), () => k.seen('.targets')], [press('1곳 준비 검사', '.app-foot'), review], [press('외부 등록물 삭제', '.app-foot'), () => k.seen('dialog')], [() => k.tick('삭제할 등록물과 효과를 확인했습니다')], [press('크몽 등록물 삭제 승인', 'dialog'), result], [press('플랫폼으로 돌아가기', '.app-foot'), at('#/platforms/1')]);
    await ready('#/platforms/1', '.listing'); await run('불러오기', { approved: [], done: () => t.server.state.lessons.filter((l) => l.applied?.some((a) => a.content.lesson.title === '재즈 화성학 1:1')).length === 1 }, [press('등록물 조회'), () => k.main(/재즈 화성학/)], [() => page.run(() => [...document.querySelectorAll('.pick .listing')].find((r) => r.textContent.includes('재즈 화성학')).querySelector('input').click())], [press('선택한 1건 불러오기'), () => k.main(/새 레슨 편집본을 만들었습니다/)], [press('레슨 보기'), () => k.until('레슨', async () => /#\/lessons\/[0-9a-f-]{36}$/.test(await k.at()))]);
    await k.open(2); k.works().prep.missing = { 2: [{ field_id: 'f1', label: '공지', required: true, lesson_path: '/latest/lesson/notice' }] }; await k.prepare('탈잉'); let typed;
    await run('보완', { approved: [], done: () => typed && k.row(2).latest.lesson.notice === '당일 취소 불가' && k.called('W01') === 2 }, [press('공지 입력이 필요합니다. 보완하기'), async () => { await k.seen('.ed-section'); await k.until('칸', () => page.run(() => document.activeElement.closest('[data-field]')?.dataset.field === 'lesson.notice')); await page.send('Input.insertText', { text: '당일 취소 불가' }); k.works().prep.missing = {}; typed = true; }], [press('저장하고 다시 준비', '.app-foot'), review]); assert.ok(typed);
    console.log(`# 비용 측정(자동 조작): ${JSON.stringify(cost)}`); assert.deepEqual(Object.entries(cost).filter(([, c]) => !c.완료), [], '끝내지 못했거나 고르지 않은 대상을 승인했다'); assert.deepEqual(Object.values(cost).map((c) => c.되돌아감), [0, 0, 0, 0, 1], '보완만 레슨 작성으로 한 번 되돌아간다'); for (const [name, most] of Object.entries({ 등록: 7, 수정: 5, 삭제: 6, 불러오기: 4, 보완: 2 })) assert.ok(counts[name] <= most, `${name} ${counts[name]}회`);
  });
});

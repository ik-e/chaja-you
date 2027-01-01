import assert from 'node:assert/strict';
import test from 'node:test';
import { sleep } from '../support/browser.mjs';
import { sampleListings, summaryOf } from '../support/sample-lessons.mjs';
import { workLessons, workSuite } from '../support/work-suite.mjs';

const uuid = (n) => `00000000-0000-4000-8000-${String(n).padStart(12, '0')}`;
workSuite('6.3 자리 표시와 결과 등장', (t, k) => {
  const { page } = k; const SLOT = '.skeleton';
  /** P01이나 L02의 답을 붙잡아 둔다. 돌려주는 함수를 부르면 답한다. */
  const hold = (id) => { let free; const gate = new Promise((r) => { free = r; }); t.server.handle(id, async () => { await gate; return { message: '조회했습니다.', data: id === 'P01' ? t.server.state.platforms : t.server.state.lessons.map(summaryOf) }; }); return free; };
  const moving = () => page.run(() => document.getAnimations().map((a) => [a.animationName, a.effect.getTiming().iterations === Infinity, a.effect.getTiming().duration]));
  const start = async (hash = '#/settings') => { await k.start(hash, { lessons: workLessons() }); };

  test('레슨과 플랫폼 화면을 여는 동안 카드 자리와 상태 글자를 함께 보이고, 열리면 사라진다', async () => {
    for (const [hash, name, done] of [['#/lessons', '레슨', '.lesson-list'], [`#/lessons/${uuid(2)}`, '레슨', '.ed-section'], ['#/platforms/1', '플랫폼', '.listing']]) {
      await start(); await k.seen('.switch'); const free = hold('P01'); await k.go(hash); await k.seen(SLOT); assert.match(await k.text('#root'), new RegExp(`${name} 화면을 불러오고 있습니다`)); assert.equal(await page.run(() => [...document.querySelectorAll('[role=status]')].filter((e) => e.checkVisibility() && /불러오고/.test(e.textContent)).length), 1);
      assert.equal(await page.run(() => [...document.querySelectorAll('.skeletons')].every((e) => e.getAttribute('aria-hidden') === 'true')), true); assert.deepEqual(await k.lowContrast(), []); free(); await k.seen(done); assert.equal(await k.count(SLOT), 0); k.clean();
    }
  });
  test('첫 화면: 레슨이 있는 사람에게만 레슨 자리를 보인다. 좁은 화면에서도 상태 글자가 보인다', async () => {
    for (const size of [[1440, 900], [360, 740]]) { await k.start('#/settings', { lessons: workLessons(), size }); const free = hold('P01'); await page.go(`${t.server.origin}/?first`); await k.seen(SLOT); assert.match(await k.text('#root'), /레슨 화면을 불러오고 있습니다/); assert.equal(await page.run(() => document.documentElement.scrollWidth <= innerWidth), true); free(); await k.seen('.lesson-list'); }
    await k.start('#/settings', { lessons: 0 }); const free = hold('L02'); await page.go(`${t.server.origin}/?first2`); await sleep(500); assert.equal(await k.count(SLOT), 0); assert.match(await k.text('#root'), /불러오고 있습니다/); free(); await k.seen('.onb, .onboarding, .ob'); k.clean();
  });
  test('같은 메뉴 안에서 옮길 때와 기다리다 다른 화면으로 갈 때는 자리 표시로 덮지 않는다', async () => {
    await start(`#/lessons/${uuid(1)}`); await k.seen('.ed-section'); const free = hold('P01'); await k.go(`#/lessons/${uuid(2)}`); await sleep(500); assert.equal(await k.count(SLOT), 0); assert.equal(await k.count('.lesson-list'), 1); free();
    await k.until('둘째 레슨', async () => /재즈 피아노/.test(await k.text('.page-head h1'))); const late = hold('P01'); await k.go('#/platforms/1'); await sleep(50); await k.go('#/settings'); await k.seen('.switch'); await sleep(400); assert.equal(await k.count(SLOT), 0); late(); await sleep(100); assert.equal(await k.count('.switch'), 1); k.clean();
  });
  test('등록물 재조회 중: 인증 확인 전 이전 등록물을 숨기고 새 결과 자리만 보인다. 1.2초로 반복하고 줄이기 설정에서는 멈춘다 (S57)', async () => {
    const open = async () => { await k.start('#/settings', { lessons: workLessons() }); await k.seen('.switch'); k.works().listings = sampleListings(); await k.go('#/platforms/1'); await k.main(/방금 조회한 결과/); await k.seen('.listing'); }; hold('P01')(); for (const p of t.server.state.platforms) p.operations = { ...p.operations, READ: 'supported', IMPORT: 'supported' };
    await open(); const before = await k.text('.listing'); k.works().hold = 'running'; await k.press('다시 조회','.app-foot'); await k.main(/새 결과가 여기에 표시됩니다/); assert.equal(await k.count(SLOT), 2); assert.equal(await k.count('.listing'), 0); assert.deepEqual(await moving(), []); assert.match(await k.text('.app-main'), /로그인 상태와 등록물을 확인하고 있습니다/);
    await page.calm(false); const loops = (await moving()).filter(([n]) => n === 'breathe'); assert.equal(loops.length, 6); assert.ok(loops.every(([, loop, ms]) => loop && ms === 1200)); await page.calm(true);
    k.works().hold = 'login'; await k.press('지금 상태 확인'); await k.main(/로그인이 필요/); assert.equal(await k.count(SLOT), 0, '로그인을 기다리는 동안은 불러오는 중이 아니다'); await k.press('로그인 하기'); await k.seen('.modal--login'); k.works().hold = null; await k.press('지금 상태 확인','dialog'); await k.main(/방금 조회한 결과/); assert.equal(await k.count(SLOT), 0); assert.equal(await k.text('.listing'),before); k.clean();
  });
  test('제출 결과: 카드가 0.08초 간격으로 한 번만 나타나고 확인 필요도 되풀이하지 않는다. 줄이기 설정이면 처음부터 모두 보인다', async () => {
    const send = async (calm) => { await k.open(2); k.works().outcomes[3] = 'unknown'; await k.prepare('탈잉', '숨고'); await page.calm(calm); await page.run(() => { window.born = []; new MutationObserver(() => { const all = [...document.querySelectorAll('.result-card')]; if (all.length > 0 && window.born.length === 0) window.born = all.map((e) => e.getAnimations().map((a) => { const { delay, duration, iterations } = a.effect.getTiming(); return [a.animationName, delay, duration, iterations]; })); }).observe(document.body, { childList: true, subtree: true }); }); await k.approve('탈잉·숨고 2곳에 등록 승인'); await k.heading(/결과 확인/); await k.seen('.result-card'); await k.until('기록', () => page.run(() => window.born.length > 0)); return page.run(() => window.born); };
    assert.deepEqual(await send(false), [[['rise', 0, 400, 1]], [['rise', 80, 400, 1]]]); await k.step('플랫폼 선택 및 로그인'); await k.heading(/등록 대상 확인/); await k.step('결과 확인'); await k.heading(/결과 확인/); assert.equal(await page.run(() => document.querySelectorAll('.result-card.is-new').length), 0, '다시 볼 때는 움직이지 않는다');
    assert.deepEqual(await send(true), [[], []]); assert.equal(await page.run(() => [...document.querySelectorAll('.result-card')].every((e) => getComputedStyle(e).opacity === '1')), true); k.clean();
  });
});

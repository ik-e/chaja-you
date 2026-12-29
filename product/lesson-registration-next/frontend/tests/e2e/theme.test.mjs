import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';

appSuite('I7 화면 밝기', (t, { page, count, lowContrast, text, until, seen, start }) => {
  const account = async (o) => { await page.night(false); await start('#/settings', { lessons: 1, ...o }); await seen('.themes'); };
  const pick = (name) => page.run((n) => { const e = [...document.querySelectorAll('.themes button')].find((b) => b.textContent.trim() === n); e.focus(); e.click(); }, name);
  const chosen = () => page.run(() => [...document.querySelectorAll('.themes [aria-pressed="true"]')].map((b) => b.textContent.trim()).join());
  const look = () => page.run(() => { const s = getComputedStyle(document.documentElement); return [document.documentElement.dataset.theme, getComputedStyle(document.body).backgroundColor, s.colorScheme]; });
  const LIGHT = ['light', 'rgb(255, 255, 255)', 'light']; const DARK = ['dark', 'rgb(20, 20, 20)', 'dark'];
  /** 문서를 처음부터 다시 연다. 같은 주소로는 새 문서가 열리지 않아 빈 문서를 거친다. */
  const reopen = async () => { await page.go('about:blank'); await page.go(`${t.server.origin}/#/settings`); await seen('.themes'); };
  const token = (...names) => page.run((n) => n.map((k) => getComputedStyle(document.documentElement).getPropertyValue(`--c-${k}`).trim().toLowerCase()), names);

  test('S61 어둡게: 누르는 즉시 바뀌고 새로고침 뒤와 로그인 화면에서도 유지하며, 서버로 보내지 않는다', async () => {
    await account(); assert.deepEqual(await look(), LIGHT); assert.equal(await chosen(), '밝게'); t.server.calls.length = 0;
    await pick('어둡게'); assert.deepEqual(await look(), DARK); assert.equal(await chosen(), '어둡게'); assert.equal(t.server.calls.length, 0); assert.match(await text('.app-main'), /이 브라우저에만/); assert.deepEqual(await lowContrast(), []);
    await reopen(); assert.deepEqual(await look(), DARK); assert.equal(await chosen(), '어둡게');
    await page.click('.app-foot .ui-btn--secondary'); await seen('.login'); assert.deepEqual(await look(), DARK); assert.deepEqual(await lowContrast(), []);
    await account(); await pick('어둡게'); await pick('밝게'); assert.deepEqual(await look(), LIGHT); assert.deepEqual(page.errors, []);
  });
  test('S61 기기 설정 따르기: 기기 설정이 바뀌면 화면도 바뀌고, 새로고침 뒤에도 따른다', async () => {
    await account(); await pick('기기 설정 따르기'); assert.deepEqual(await look(), LIGHT); await page.night(true); await until('어두워짐', async () => (await look())[0] === 'dark'); assert.deepEqual(await look(), DARK); assert.deepEqual(await lowContrast(), []);
    assert.deepEqual(await token('accent'), ['#ff8db4'], '강조색도 함께 바뀐다'); await page.go(`${t.server.origin}/login`); await seen('.login'); assert.deepEqual(await look(), DARK); await page.night(false); await until('밝아짐', async () => (await look())[0] === 'light');
  });
  test('S61 저장 값을 읽지 못하면 밝게 열고, 저장이 막히면 이번 화면에만 적용한다고 알린다', async () => {
    await account(); await page.night(true); await page.run(() => localStorage.setItem('cju.theme', 'navy')); await reopen(); assert.deepEqual(await look(), LIGHT); assert.equal(await chosen(), '밝게');
    const stop = await page.before("Object.defineProperty(window, 'localStorage', { get() { throw new Error('막힘'); } })");
    try { await reopen(); assert.deepEqual(await look(), LIGHT); await pick('어둡게'); assert.deepEqual(await look(), DARK); assert.match(await text('.app-main'), /저장을 막아 이번 화면에만/); } finally { await stop(); }
  });
  test('S61 첫 그림 전에 밝기가 정해진다: 화면 코드가 아직 없어도 어두운 바탕이다', async () => {
    await account(); await pick('어둡게'); await page.send('Network.enable'); await page.send('Network.setBlockedURLs', { urls: ['*/src/main.js'] });
    try { await page.go('about:blank'); await page.go(`${t.server.origin}/#/settings`); assert.equal(await count('.app'), 0); assert.deepEqual(await look(), DARK); } finally { await page.send('Network.setBlockedURLs', { urls: [] }); page.errors.length = 0; }
  });
  test('S61 어두운 화면에서 12색을 바꿔도 글자가 읽히고, 오류·위험·상태 색은 그대로이며 강조색과 다르다', async () => {
    await account(); await pick('어둡게'); const FIXED = ['error', 'error-ink', 'danger', 'danger-ink', 'ok', 'warn']; const base = await token(...FIXED); await page.click('.fab'); assert.equal(await count('.swatch'), 12);
    for (let i = 0; i < 12; i += 1) { await page.run((n) => document.querySelectorAll('.swatch')[n].click(), i); assert.deepEqual(await lowContrast(), [], `${i}번째 색`); assert.deepEqual(await token(...FIXED), base); assert.ok(!base.includes((await token('accent-ink'))[0]), `${i}번째 색이 상태 색과 같다`); assert.match(await text('.accent [role="status"]'), /어두운 화면/); }
    await page.key('Escape'); assert.deepEqual(await token('accent'), ['#ff8db4']); assert.deepEqual(page.errors, []);
  });
  test('S61 계정 구역은 보관, 로그아웃, 탈퇴, 화면 밝기 순서이고 자판으로 고를 수 있다', async () => {
    await account(); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.app-main .ui-card h2')].map((e) => e.textContent)), ['플랫폼 로그인 정보 보관', '로그아웃', '탈퇴', '화면 밝기', '약관과 개인정보']);
    await page.run(() => document.querySelector('.themes button').focus()); await page.key('Tab'); await page.key('Space'); assert.deepEqual(await look(), DARK); assert.equal(await page.run(() => document.activeElement.textContent.trim()), '어둡게', '초점이 남는다');
    await start('#/settings', { lessons: 1, size: [360, 740] }); await seen('.themes'); assert.ok(await page.run(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('.themes button')].every((b) => b.getBoundingClientRect().height >= 43.5)));
  });
});

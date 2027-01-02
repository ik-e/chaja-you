import assert from 'node:assert/strict';
import { after, before, describe } from 'node:test';
import { chromePath, openBrowser, sleep } from './browser.mjs';
import { startMockServer } from './mock-server.mjs';
import { freshWorks } from './mock-works.mjs';
import { SAMPLE_FILE, lesson } from './sample-lessons.mjs';

export { SAMPLE_POLICY } from './sample-lessons.mjs';

export const gallerySuite = (name, define) => browserSuite(name, '/tests/gallery/', define);
export const appSuite = (name, define) => browserSuite(name, '/', define);

// Chrome이 없으면 통과로 치지 않고 건너뜀(NOT_RUN)으로 남긴다.
function browserSuite(name, path, define) {
  describe(name, { skip: chromePath ? false : 'Chrome 없음: NOT_RUN' }, () => {
    const t = {};
    before(async () => { t.server = await startMockServer(); t.page = await openBrowser(); t.url = `${t.server.origin}${path}`; });
    after(async () => { await t.page?.close(); await t.server?.close(); });
    define(t, helpers(t));
  });
}

function helpers(t) {
  const page = new Proxy({}, { get: (_, key) => t.page[key] });
  const open = async (w = 1440, h = 1000, { keep = false } = {}) => { await page.calm(false); await page.size(w, h); if (!keep) { await page.go(t.url); await page.run(() => localStorage.clear()); } await page.go(t.url); };
  const count = (s) => page.run((q) => [...document.querySelectorAll(q)].filter((e) => e.checkVisibility()).length, s);
  const focused = () => page.run(() => { const e = document.activeElement; return e.getAttribute('aria-label') ?? e.textContent.trim(); });
  // 화면에 보이는 글자의 실제 대비를 잰다. 장식과 비활성 버튼은 WCAG 예외라 뺀다.
  const lowContrast = () => page.run(() => {
    const rgba = (c) => { const x = c.match(/[\d.]+/g).map(Number); return [x[0], x[1], x[2], x[3] ?? 1]; };
    const over = (a, b) => [0, 1, 2].map((i) => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
    const lum = (c) => { const [r, g, b] = c.map((v) => v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
    const bg = (e) => { const s = []; for (let n = e; n; n = n.parentElement) s.unshift(rgba(getComputedStyle(n).backgroundColor)); return s.reduce((a, c) => over(c, a), [255, 255, 255, 1]); };
    const bad = [];
    for (const e of document.querySelectorAll('body *')) {
      if (!e.checkVisibility() || e.closest('[aria-hidden=true],:disabled,script') || ![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
      const b = bg(e); const f = over(rgba(getComputedStyle(e).color), b); const [x, y] = [lum(f), lum(b)]; const r = (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
      if (r < 4.5) bad.push(`${e.textContent.trim().slice(0, 20)} ${r.toFixed(2)}`);
    }
    return bad;
  });

  const text = (s) => page.run((q) => [...document.querySelectorAll(q)].filter((e) => e.checkVisibility()).map((e) => e.innerText.trim()).join('\n'), s);
  const until = async (what, check) => { for (let i = 0; i < 60; i += 1) { if (await check().catch(() => false)) return; await sleep(50); } assert.fail(`3초 안에 되지 않음: ${what}`); };
  const seen = (s) => until(s, async () => (await count(s)) > 0);
  const at = () => page.run(() => location.pathname + location.search + location.hash);
  /** 쿠키와 서버 상태를 처음으로 되돌리고 연다. */
  const start = async (hash = '', { login = true, lessons = 0, size = [1440, 900], saved = false, retentionDecided = true, policy = null, aiConsent = null } = {}) => {
    const { state, calls } = t.server; state.retired = false; state.settings = { background_access: saved, ...(!saved&&retentionDecided?{background_access_decided:true}:{}), ...(aiConsent ? { ai_data_transfer: aiConsent } : {}) }; state.gis = 'mock'; state.policy = policy; calls.length = 0;
    state.files.clear(); state.files.set(...SAMPLE_FILE); state.working.clear(); state.storage = 'ok'; state.works = freshWorks();
    // lessons는 레슨 수 또는 레슨 목록(sample-lessons.mjs)
    state.lessons = Array.isArray(lessons) ? lessons : Array.from({ length: lessons }, (_, i) => lesson(i + 1, { latest: { lesson: { title: '예시 레슨' } } }));
    await page.calm(true); await page.size(...size); await page.run(() => { try { sessionStorage.clear(); } catch { /* about:blank */ } }); await page.go('about:blank'); await page.send('Network.clearBrowserCookies'); await page.send('Storage.clearDataForOrigin', { origin: t.server.origin, storageTypes: 'local_storage' });
    if (login) { const { session, csrf } = state.login(); for (const [name, value] of [['session', session], ['XSRF-TOKEN', csrf]]) await page.send('Network.setCookie', { name, value, url: t.server.origin }); }
    await page.go(`${t.server.origin}/${hash}`); page.errors.length = 0; calls.length = 0;
  };
  /** 입력칸을 비우고 실제 자판 입력으로 적은 뒤 칸을 벗어난다. */
  const type = async (selector, value) => { await page.click(selector); await page.run((s) => { const e = document.querySelector(s); if (e.select) e.select(); }, selector); if (value) await page.send('Input.insertText', { text: value }); else await page.run((s) => { const e = document.querySelector(s); e.value = ''; e.dispatchEvent(new Event('input', { bubbles: true })); }, selector); await page.run(() => document.activeElement.blur()); };
  const called = (id) => t.server.calls.filter((c) => c.id === id).length;

  return { page, open, count, focused, lowContrast, text, until, seen, at, start, called, type };
}


// Legacy workflow tests intentionally proceed through the new advisory.
// Dedicated tests exercise cancellation, highlighting, and confirmation.
export async function continuePlatformPrecheck(page) {
  for(let i=0;i<60;i++){
    const state=await page.run(()=>{
      const modal=document.querySelector('dialog.lesson-precheck-dialog:modal');
      if(modal){[...modal.querySelectorAll('button')].find(b=>b.textContent==='플랫폼 선택하기')?.click();return 'done';}
      if(location.hash.startsWith('#/work')||document.querySelector('dialog:modal')||document.querySelector('.app-main .ui-alert--error'))return 'done';
      return 'waiting';
    });
    if(state==='done')return;
    await sleep(50);
  }
}

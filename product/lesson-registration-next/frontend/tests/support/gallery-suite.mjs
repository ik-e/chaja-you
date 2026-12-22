import { after, before, describe } from 'node:test';
import { chromePath, openBrowser } from './browser.mjs';
import { startMockServer } from './mock-server.mjs';

// Chrome이 없으면 통과로 치지 않고 건너뜀(NOT_RUN)으로 남긴다.
export function gallerySuite(name, define) {
  describe(name, { skip: chromePath ? false : 'Chrome 없음: NOT_RUN' }, () => {
    const t = {};
    before(async () => { t.server = await startMockServer(); t.page = await openBrowser(); t.url = `${t.server.origin}/tests/gallery/`; });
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

  return { page, open, count, focused, lowContrast };
}

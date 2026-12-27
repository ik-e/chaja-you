// 브라우저 안에서 지금 화면을 재는 함수. 어긴 곳을 글자로 돌려주며 빈 목록이면 통과다. 모달이 열려 있으면 모달만 잰다.
/** R-04, R-05: 한 영역에 주(또는 위험) 버튼은 1개 이하, 하단 줄과 모달에는 세컨더리가 함께 있다. R-03: 버튼 사이 8px 이상 */
export function auditButtons() {
  const bad = []; const top = [...document.querySelectorAll('dialog:modal')].at(-1); const seen = (e) => e.checkVisibility() && !e.closest('.fab, .accent');
  const areas = top ? [top] : [...document.querySelectorAll('.app-foot, .app-main, .onboarding, main, .app-bar')];
  for (const area of areas) {
    const name = area.className || area.tagName; const all = [...area.querySelectorAll('.ui-btn')].filter((e) => seen(e) && (area.matches('.app-foot, .app-bar') || !e.closest('.app-foot')));
    const strong = all.filter((e) => e.matches('.ui-btn--primary, .ui-btn--danger')); const second = all.filter((e) => e.matches('.ui-btn--secondary'));
    if (!area.matches('.onb, .onboarding') && strong.length > 1) bad.push(`${name}: 주 버튼 ${strong.map((e) => e.textContent.trim()).join(', ')}`);
    if (area.matches('.app-foot, dialog') && (strong.length > 0 || area.matches('dialog')) && second.length !== 1) bad.push(`${name}: 세컨더리 ${second.length}개 (${all.map((e) => e.textContent.trim()).join(', ')})`);
  }
  const boxes = [...(top ?? document).querySelectorAll('.ui-btn, .icon-btn, .ui-choice, .ui-chip')].filter(seen).map((e) => [e, e.getBoundingClientRect()]).filter(([, r]) => r.width > 0);
  for (const [i, [a, p]] of boxes.entries()) for (const [b, q] of boxes.slice(i + 1)) {
    if (a.parentElement !== b.parentElement || a.matches('.ui-choice') && b.matches('.ui-choice')) continue; // 고르기 묶음은 한 부품이다.
    const gap = Math.max(q.left - p.right, p.left - q.right, q.top - p.bottom, p.top - q.bottom); if (gap < 7.5) bad.push(`간격 ${gap.toFixed(1)}px: ${a.textContent.trim()} / ${b.textContent.trim()}`);
  }
  return bad;
}
/** WCAG 1.4.11: 입력칸, 체크칸, 스위치의 경계는 바탕과 3:1 이상이어야 알아볼 수 있다. */
export function auditEdges() {
  const rgb = (c) => (c.match(/[\d.]+/g) ?? [0, 0, 0, 0]).map(Number); const lum = (c) => { const [r, g, b] = c.slice(0, 3).map((v) => v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)]; return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }; const behind = (e) => { for (let n = e.parentElement; n; n = n.parentElement) { const c = rgb(getComputedStyle(n).backgroundColor); if ((c[3] ?? 1) > 0) return c; } return [255, 255, 255]; };
  const bad = new Set();
  for (const e of document.querySelectorAll('.ui-input, .ui-choice, .switch, .accent__color')) { if (!e.checkVisibility() || e.disabled) continue; const s = getComputedStyle(e); const around = behind(e); const best = Math.max(parseFloat(s.borderTopWidth) > 0 ? ratio(rgb(s.borderTopColor), around) : 1, (rgb(s.backgroundColor)[3] ?? 1) > 0 ? ratio(rgb(s.backgroundColor), around) : 1); if (best < 3) bad.add(`${e.className} ${best.toFixed(2)}`); }
  return [...bad];
}
/** 이름 없는 조작 요소, 겹친 id, 가로 넘침, 44px보다 낮은 누를 곳(모바일) */
export function auditBasics(phone) {
  const bad = []; const top = [...document.querySelectorAll('dialog:modal')].at(-1) ?? document;
  for (const e of top.querySelectorAll('button, a[href], input, select, textarea, [role=progressbar], iframe, dialog')) {
    if (!e.checkVisibility()) continue; const by = (e.getAttribute('aria-labelledby') ?? '').split(' ').map((i) => i && document.getElementById(i)?.textContent).join('');
    if (!(by || e.getAttribute('aria-label') || e.title || e.labels?.[0]?.textContent || e.textContent).trim()) bad.push(`이름 없음: ${e.outerHTML.slice(0, 90)}`);
    if (phone && e.matches('button, .ui-btn, select, summary') && !e.matches('.switch') && Math.min(e.getBoundingClientRect().height, e.offsetHeight) < 43.5) bad.push(`낮음 ${Math.round(e.offsetHeight)}px: ${e.textContent.trim() || e.className}`);
  }
  const ids = [...document.querySelectorAll('[id]')].map((e) => e.id); for (const id of new Set(ids.filter((x, i) => ids.indexOf(x) !== i))) bad.push(`겹친 id: ${id}`);
  const raw = /\[object \w+\]|\bundefined\b|\bNaN\b/.exec(document.body.innerText); if (raw) bad.push(`값이 그대로 나옴: ${raw[0]}`);
  if (document.documentElement.scrollWidth > innerWidth) bad.push(`가로로 넘침 ${document.documentElement.scrollWidth}px`);
  return bad;
}

import { button } from '../button.js';
import { el } from '../dom.js';
import { guideContent } from '../guide.js';
import { createPanel } from '../panels.js';
import { createShell } from '../shell.js';

export const facts = (rows) => rows.flatMap(([name, value]) => [el('dt', {}, name), el('dd', {}, value)]);

/** 대행 업무 네 단계가 함께 쓰는 틀. draw로 제목, 본문, 하단 버튼, 가이드를 한꺼번에 바꾼다. */
export function createFrame({ steps, left = null, current = 'lessons' }) {
  const script = el('span', { class: 'page-head__script', 'aria-hidden': 'true', hidden:true }); const title = el('h1', { tabindex: -1 }); const lead = el('p', { role: 'status' }); const meta=el('div',{class:'page-head__meta',hidden:true});
  const slot = el('div', { class: 'ui-slot' }); const alerts = el('div', { class: 'ui-slot' }); const start = el('div', { class: 'ui-slot' }); const end = el('div', { class: 'ui-slot' }); const guide = el('div', { class: 'ui-slot' });
  const main = () => end.querySelector('.ui-btn--primary, .ui-btn--danger'); const sheetButton = button('', { grade: 'primary', onClick: () => main()?.click() });
  const right = createPanel({ side: 'right', title: '이 화면 가이드', content: guide, sheetAction: () => sheetButton });
  const { element } = createShell({ current, steps, left, right, main: [el('header', { class: 'page-head' }, script, el('div',{class:'page-head__title-row'},title,meta), lead), alerts, slot], footStart: [start], footEnd: [end] });
  const frame = {
    element, title,
    draw(d) { script.textContent = d.script; title.textContent = d.title; lead.textContent = d.lead ?? ''; meta.replaceChildren(...(d.meta?[d.meta]:[]));meta.hidden=!d.meta; slot.replaceChildren(...d.content.filter(Boolean)); frame.foot(d.start ?? [], d.end ?? []); guide.replaceChildren(...guideContent(d.guide)); if (element.isConnected && document.activeElement === document.body) title.focus({ preventScroll: true }); },
    guide(id) { guide.replaceChildren(...guideContent(id)); },
    foot(startNodes, endNodes) { start.replaceChildren(...startNodes.filter(Boolean)); end.replaceChildren(...endNodes.filter(Boolean)); frame.sync(); },
    /** 모바일 가이드 판의 버튼을 본문의 주 버튼과 맞춘다. */
    sync() { const b = main(); sheetButton.hidden = !b || b.tagName === 'A'; if (b) { sheetButton.textContent = b.textContent; sheetButton.disabled = b.disabled ?? false; } },
    say(tone, text, ...actions) {
      if (!text) { alerts.replaceChildren(); return; }
      const box = el('div', { class: `ui-alert ui-alert--${tone}`, role: 'alert', tabindex: -1 }, el('span', {}, text), actions.length > 0 && el('div', { class: 'ui-row' }, actions)); alerts.replaceChildren(box); if (element.isConnected) { box.focus({ preventScroll: true }); box.scrollIntoView({ block: 'center' }); }
    },
  };
  return frame;
}

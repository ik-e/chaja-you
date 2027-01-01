import { prefs } from '../core/prefs.js';
import { button } from './button.js';
import { el } from './dom.js';
import { panelToggle, updatePanelToggle } from './panel-toggle.js';

const SIDES = { left: '(min-width: 860px)', right: '(min-width: 1100px)' };
let panelNumber=0;

/** The same toolbar control remains available when its panel is hidden.
 * On narrow screens the right panel is a modal sheet; the left remains a separate list view.
 */
export function createPanel({ side, title, content, count = null, openAtFirst = true, sheetAction = null }) {
  const key = `cju.panel.${side}`;
  const media = matchMedia(SIDES[side]);
  let open = { open: true, shut: false }[prefs.getItem(key)] ?? openAtFirst;
  let currentTitle = title;
  const control = panelToggle(side, () => {
    if (media.matches) set(!open);
    else if (sheet.open) closeSheet();
    else openSheet();
  });
  if(side==='right') control.classList.add('app-guide');
  const heading = el('h2', {}, title);
  const counter = count !== null && el('span', { class: 'panel__count' }, String(count));
  const body = el('div', { class: 'panel__body', id:`panel-${side}-${++panelNumber}` }, el('div', { class: 'panel__head' }, heading, counter), content);
  control.setAttribute('aria-controls',body.id);
  const rail = el('div', { class: 'panel__rail' }, control);
  const element = el('aside', { class: `panel panel--${side}`, 'aria-label': title }, rail, body);
  const sheet = el('dialog', { class: 'sheet', 'aria-label': title });
  const action = sheetAction?.();
  action?.addEventListener('click', () => closeSheet(), { capture: true });
  const sheetFoot = el('footer', { class: 'sheet__foot' }, button('닫기', { grade: 'secondary', onClick: () => closeSheet() }), action);
  sheet.addEventListener('close', () => { if (!sheet.open) restore(); });
  sheet.addEventListener('click', (e) => { if (e.target === sheet) closeSheet(); });

  function render() {
    const page = side === 'left' && !media.matches;
    const shown = page || (media.matches && open);
    const expanded = shown || sheet.open;
    body.hidden = !expanded;
    element.toggleAttribute('data-shut', !shown);
    control.hidden = page;
    updatePanelToggle(control,side==='right'&&!media.matches&&!sheet.open?title:currentTitle,expanded);
  }
  function restore() {
    if (body.parentElement === sheet) { element.append(body); sheet.remove(); render(); }
  }
  function closeSheet() { if (sheet.open) sheet.close(); restore(); }
  function openSheet() {
    if (sheet.open) return;
    if(media.matches){set(true);return;}
    if(side==='left')return;
    document.body.append(sheet); sheet.append(body, sheetFoot); body.hidden = false; sheet.showModal(); render();
  }
  function set(next) {
    open = next; prefs.remember(key, open ? 'open' : 'shut'); render();
    control.focus({ preventScroll: true });
  }
  media.addEventListener('change', () => { closeSheet(); render(); });
  render();
  return {
    element, title, body, rail, control, openSheet, closeSheet,
    reveal() { if (!media.matches) openSheet(); else if (!open) { open = true; render(); } },
    retitle(text, { withAction = true } = {}) {
      currentTitle = text; heading.textContent = text; sheet.setAttribute('aria-label',text); element.setAttribute('aria-label',text);
      if (action) action.hidden = !withAction; render();
    },
    setCount(n) { if(counter) counter.textContent = String(n); },
  };
}

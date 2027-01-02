import { el } from './dom.js';

/** value가 없으면 끝나는 때를 모르는 처리로 보고 %를 표시하지 않는다. */
export function progressBar({ label, value = null, max = 100, unit = '개' }) {
  const fill = el('i');
  const element = el('span', { class: 'progress', role: 'progressbar', 'aria-label': label }, fill);
  const set = (now, total = max) => {
    const unknown = now === null;
    element.classList.toggle('is-unknown', unknown);
    fill.style.width = unknown ? '' : `${total > 0 ? Math.min(100, (now / total) * 100) : 0}%`;
    const values = unknown ? { 'aria-valuetext': '진행 중' } : { 'aria-valuemin': 0, 'aria-valuemax': total, 'aria-valuenow': now, 'aria-valuetext': unit === '%' ? `${now}%` : `${total}${unit} 중 ${now}${unit}` };
    for (const name of ['aria-valuemin', 'aria-valuemax', 'aria-valuenow', 'aria-valuetext']) {
      if (name in values) element.setAttribute(name, values[name]); else element.removeAttribute(name);
    }
  };
  set(value, max);
  return { element, set };
}

// Preparation and execution use the same symbol, spinner and state labels.
export function statusIndicatorLine(label,state,text) {
  const symbol=['done','observed'].includes(state)?'✓':['checking','running'].includes(state)?'':['failed','unconfirmed','review','blocked','login','missing','partial'].includes(state)?'!':'○';
  return el('div',{class:'prep-indicator__line','data-check-state':state},el('span',{class:'prep-indicator__symbol','aria-hidden':'true'},symbol),label?el('span',{},label):null,el('strong',{},text));
}

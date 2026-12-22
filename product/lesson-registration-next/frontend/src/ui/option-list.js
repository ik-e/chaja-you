import { el } from './dom.js';

let sequence = 0;
/** 하나만 고르는 목록. options: { value, title, note } */
export function optionList({ label, options, value, onPick }) {
  sequence += 1; const name = `options-${sequence}`; let picked = value;
  const element = el('div', { class: 'option-list', role: 'radiogroup', 'aria-label': label }, options.map((o) => {
    const input = el('input', { type: 'radio', name, on: { change: () => { picked = o.value; onPick?.(o.value); } } }); input.checked = o.value === value;
    return el('label', { class: 'option' }, input, el('span', {}, el('strong', {}, o.title), el('span', { class: 'ui-sub' }, o.note)));
  }));
  return { element, get value() { return picked; } };
}

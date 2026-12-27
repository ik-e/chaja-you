import { el } from './dom.js';

let sequence = 0;
/** 하나만 고르는 목록. options: { value, title, note, disabled }. 나눠 보일 때는 groups: { title, note, options }를 준다. */
export function optionList({ label, options, groups = [{ options }], value, onPick }) {
  sequence += 1; const name = `options-${sequence}`; let picked = value;
  const row = (o) => {
    const input = el('input', { type: 'radio', name, disabled: o.disabled, on: { change: () => { picked = o.value; onPick?.(o.value); } } }); input.checked = o.value === value;
    return el('label', { class: 'option' }, el('span', {}, el('strong', {}, o.title), el('span', { class: 'ui-sub' }, o.note)), input);
  };
  const element = el('div', { class: 'option-list', role: 'radiogroup', 'aria-label': label }, groups.flatMap((g, i) => (g.title ? el('div', { class: 'option-group', role: 'group', 'aria-labelledby': `${name}-${i}` }, el('h3', { id: `${name}-${i}` }, g.title), g.note && el('p', { class: 'ui-sub' }, g.note), g.options.map(row)) : g.options.map(row))));
  return { element, get value() { return picked; } };
}

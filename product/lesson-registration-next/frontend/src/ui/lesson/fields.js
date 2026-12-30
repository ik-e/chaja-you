import { button, iconButton } from '../button.js';
import { el } from '../dom.js';

let sequence = 0;
const nextId = () => { sequence += 1; return `f${sequence}`; };

/** 글자를 정해진 모양으로 다듬는다. 알아볼 수 없으면 적은 그대로 두고 검사가 알린다. */
export const TIDY = {
  number: (v) => (/^\s*[0-9][0-9,]*\s*$/.test(v) && Number.isSafeInteger(Number(v.replaceAll(',', ''))) ? Number(v.replaceAll(',', '')).toLocaleString('ko-KR') : v),
  month: (v) => { const m = /^\s*(\d{4})\s*[-./년 ]?\s*(\d{1,2})\s*월?\s*$/.exec(v); return m ? `${m[1]}-${m[2].padStart(2, '0')}` : v; },
  time: (v) => { const m = /^\s*(\d{1,2})\s*(?::\s*(\d{2}))?\s*$/.exec(v) ?? /^\s*(\d{1,2})(\d{2})\s*$/.exec(v); return m ? `${m[1].padStart(2, '0')}:${m[2] ?? '00'}` : v; },
};

/**
 * 입력칸을 만들고 오류를 칸 아래에 붙인다. 이름(path)은 core/lesson-schema.js의 오류 이름과 같다.
 * 오류는 벗어난 칸에만 보이고, 저장을 누르면 모두 보인다. 적는 동안에는 새 오류를 띄우지 않는다.
 */
export function createFields({ onChange }) {
  const fields = new Map(); const left = new Set(); let all = false; let errors = new Map();
  function paint(path) {
    const f = fields.get(path); if (!f) return; const text = all || left.has(path) ? errors.get(path) ?? '' : '';
    f.error.textContent = text; for (const node of f.inputs) if (text) node.setAttribute('aria-invalid', 'true'); else node.removeAttribute('aria-invalid');
  }
  function register(path, element, inputs) {
    const error = el('span', { class: 'ui-field__error', id: nextId() }); fields.set(path, { element, inputs, error });
    element.dataset.field = path; element.append(error); inputs.forEach((n) => n.setAttribute('aria-describedby', error.id));
    element.addEventListener('focusout', (e) => { if (element.contains(e.relatedTarget)) return; if (element.isConnected) { left.add(path); paint(path); } });
    paint(path); return element;
  }

  function text({ path, label, of, key, note, tidy, unit, counted = false, lines = 0, placeholder, hideLabel = false, after = null, disabled = false }) {
    const input = el(lines ? 'textarea' : 'input', { class: 'ui-input', id: nextId(), placeholder, rows: lines || null, autocomplete: 'off', disabled, inputmode: tidy === 'number' ? 'numeric' : null, 'aria-label': hideLabel ? label : null });
    input.value = disabled ? '' : of[key]; const hint = note && el('span', { class: 'ui-field__note', id: nextId() }, note); const size = counted && el('span', { class: 'ui-field__note' });
    const measure = () => { if (size) size.textContent = `${[...input.value].length}자`; }; measure();
    input.addEventListener('input', () => { of[key] = input.value; measure(); onChange(); });
    if (tidy) input.addEventListener('change', () => { input.value = TIDY[tidy](input.value); of[key] = input.value; onChange(); });
    const box = unit ? el('span', { class: 'ui-suffix' }, input, el('span', { 'aria-hidden': 'true' }, unit)) : input;
    const field = register(path, el('div', { class: 'ui-field' }, !hideLabel && el('div', { class: 'ui-field__head' }, el('label', { class: 'ui-field__label', for: input.id }, label), size), after ? el('div', { class: 'ui-field__line' }, box, after) : box, hint), [input]);
    if (hint) input.setAttribute('aria-describedby', `${hint.id} ${input.getAttribute('aria-describedby')}`); return field;
  }
  /** 고르기 버튼. 고른 것을 다시 누르면 비운다. */
  function choice({ path, label, of, key, options, empty = '', onPick }) {
    const id = nextId(); const show = () => nodes.forEach((n, i) => n.setAttribute('aria-pressed', String(of[key] === options[i][0])));
    const nodes = options.map(([value, name]) => el('button', { type: 'button', class: 'ui-choice', on: { click: () => { of[key] = of[key] === value ? empty : value; show(); onPick?.(); onChange(); } } }, name)); show();
    return register(path, el('div', { class: 'ui-field', role: 'group', 'aria-labelledby': id }, el('span', { class: 'ui-field__label', id }, label), el('div', { class: 'ui-row' }, nodes)), nodes);
  }
  function select({ path, label, of, key, options, hideLabel = false, none = '선택' }) {
    const node = el('select', { class: 'ui-input', id: nextId(), 'aria-label': hideLabel ? label : null, on: { change: () => { of[key] = node.value; onChange(); } } }, none !== null && el('option', { value: '' }, none), options.map(([value, name]) => el('option', { value }, name))); node.value = of[key];
    return register(path, el('div', { class: 'ui-field' }, !hideLabel && el('label', { class: 'ui-field__label', for: node.id }, label), node), [node]);
  }
  function check({ label, of, key, onPick }) {
    const node = el('input', { type: 'checkbox', on: { change: () => { of[key] = node.checked; onPick?.(); onChange(); } } }); node.checked = of[key] === true;
    return el('label', { class: 'ui-check' }, node, el('span', {}, label));
  }
  /** 짧은 글을 여러 개 넣는 칸. 칸을 벗어나면 적던 글도 넣는다. */
  function chips({ path, label, of, list, name, max }) {
    const id = nextId(); const row = el('div', { class: 'ui-row' }); const field = register(path, el('div', { class: 'ui-field', role: 'group', 'aria-labelledby': id }, el('span', { class: 'ui-field__label', id }, label), row), []); let open = of.adding !== ''; let drawing = false;
    const warn = (t) => { fields.get(path).error.textContent = t; };
    function add() {
      const value = of.adding; if (value === '') return true;
      if (!/\S/.test(value)) { warn('공백만 적을 수는 없습니다.'); return false; } if (of[list].includes(value.trim())) { warn(`이미 넣은 ${name}입니다.`); return false; }
      of[list].push(value.trim()); of.adding = ''; onChange(); return true;
    }
    function draw(focus) {
      const input = open && el('input', { class: 'ui-input ui-chip-input', 'aria-label': `추가할 ${name}`, maxlength: max, autocomplete: 'off', on: {
        input: () => { of.adding = input.value; warn(''); onChange(); },
        keydown: (e) => { if (e.isComposing) return; if (e.key === 'Enter') { e.preventDefault(); if (add()) draw('input'); } if (e.key === 'Escape') { of.adding = ''; open = false; onChange(); draw('add'); } },
        blur: () => { if (!drawing && input.isConnected && add()) { open = false; draw(); } } } }); if (input) { input.value = of.adding; input.setAttribute('aria-describedby', fields.get(path).error.id); }
      const plus = button('＋ 추가', { grade: 'add', onClick: () => { open = true; draw('input'); } }); plus.setAttribute('aria-label', `${name} 추가`);
      drawing = true; // 다시 그리며 입력칸을 떼면 blur가 나지만 사용자가 칸을 떠난 것이 아니다.
      row.replaceChildren(...of[list].map((value, i) => chip(value, `${value} 삭제`, () => { of[list].splice(i, 1); onChange(); draw('add'); })), open ? input : plus); drawing = false;
      if (focus) (open ? input : plus).focus();
    }
    draw(); return field;
  }
  return {
    register, text, choice, select, check, chips,
    /** 이 칸의 오류만 바로 보인다. */
    touch(path) { left.add(path); paint(path); },
    update(next) { errors = next; for (const path of fields.keys()) if (all || left.has(path) || !errors.has(path)) paint(path); },
    showAll(next) { all = true; errors = next; for (const path of fields.keys()) paint(path); },
    /** 줄 번호가 바뀌면 앞서 벗어난 칸의 기록이 다른 줄에 붙으므로 지운다. */
    forget(prefix) { for (const path of [...fields.keys()]) if (path.startsWith(prefix)) { fields.delete(path); left.delete(path); } },
    /** 접힌 곳을 펴고 그 칸으로 옮긴다. */
    focus(path) {
      const f = fields.get(path); if (!f?.element.isConnected) return false;
      for (let n = f.element.parentElement; n; n = n.parentElement) if (n.tagName === 'DETAILS') n.open = true;
      (f.inputs.find((n) => n.getAttribute('aria-pressed') === 'true') ?? f.inputs.find((n) => !n.disabled) ?? f.element.querySelector('input, select, textarea, button'))?.focus({ preventScroll: true }); f.element.scrollIntoView({ block: 'center' }); return true;
    },
  };
}
export const chip = (text, label, onRemove) => el('span', { class: 'ui-chip' }, text, iconButton('✕', label, { class: 'ui-chip__x', on: { click: onRemove } }));

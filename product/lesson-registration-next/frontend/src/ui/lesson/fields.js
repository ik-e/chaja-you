import { inputFormatWarnings } from '../../core/lesson-requirements.js';
import { attachFieldHelp } from './field-help.js';
import { button, iconButton } from '../button.js';
import { el } from '../dom.js';

let sequence = 0;
const nextId = () => { sequence += 1; return `f${sequence}`; };

/** 글자를 정해진 모양으로 다듬는다. 알아볼 수 없으면 적은 그대로 두고 검사가 알린다. */
export function focusNearby(node,{scroll=true}={}) {
  if (!node?.isConnected) return false;
  node.focus({preventScroll:true});
  if(scroll) {
    const rect=node.getBoundingClientRect();
    const header=document.querySelector('.app-bar')?.getBoundingClientRect().bottom??0;
    const footer=document.querySelector('.app-foot')?.getBoundingClientRect().top??window.innerHeight;
    const top=Math.max(0,header)+8,bottom=Math.min(window.innerHeight,footer)-8;
    if(rect.top<top || rect.bottom>bottom) {
      node.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
      const moved=node.getBoundingClientRect();
      if(moved.top<top)window.scrollBy({top:moved.top-top,behavior:'instant'});
      else if(moved.bottom>bottom)window.scrollBy({top:moved.bottom-bottom,behavior:'instant'});
    }
  }
  return true;
}
export const TIDY = {
  number: (v) => (/^\s*[0-9][0-9,]*\s*$/.test(v) && Number.isSafeInteger(Number(v.replaceAll(',', ''))) ? Number(v.replaceAll(',', '')).toLocaleString('ko-KR') : v),
  month: (v) => { const m = /^\s*(\d{4})\s*[-./년 ]?\s*(\d{1,2})\s*월?\s*$/.exec(v); return m ? `${m[1]}-${m[2].padStart(2, '0')}` : v; },
  time: (v) => { const m = /^\s*(\d{1,2})\s*(?::\s*(\d{2}))?\s*$/.exec(v) ?? /^\s*(\d{1,2})(\d{2})\s*$/.exec(v); return m ? `${m[1].padStart(2, '0')}:${m[2] ?? '00'}` : v; },
};

/**
 * 입력칸을 만들고 오류를 칸 아래에 붙인다. 이름(path)은 core/lesson-schema.js의 오류 이름과 같다.
 * 입력한 칸은 잠시 멈추거나 벗어나면 검사 결과를 보이고, 저장하면 모두 보인다.
 */
export function createFields({ onChange }) {
  const fields = new Map(); const left = new Set(); let all = false; let errors = new Map();
  function paint(path) {
    const f = fields.get(path); if (!f) return; const text = all || left.has(path) ? errors.get(path) ?? '' : '';
    if(f.error.textContent!==text)f.error.textContent = text; for (const node of f.inputs) if (text) node.setAttribute('aria-invalid', 'true'); else node.removeAttribute('aria-invalid');
  }
  function register(path, element, inputs, help = {}) {
    const error = el('span', { class: 'ui-field__error', id: nextId(), 'aria-live':'polite' }); fields.set(path, { element, inputs, error });
    element.dataset.field = path; element.append(error); inputs.forEach((n) => n.setAttribute('aria-describedby', error.id));
    const label=help.label??element.getAttribute('aria-label')??element.querySelector('.ui-field__label')?.textContent??'';
    const helpId=attachFieldHelp(element,path,{...help,label},inputs);
    fields.get(path).helpId=helpId;
    let timer;
    const validate=()=>{clearTimeout(timer);if(element.isConnected&&fields.get(path)?.element===element){left.add(path);paint(path);}};
    // Do not interrupt incomplete composition or check untouched fields.
    element.addEventListener('input', e=>{if(e.target.closest('[data-field]')!==element||e.isComposing)return;clearTimeout(timer);timer=setTimeout(validate,450);});
    element.addEventListener('compositionend', e=>{if(e.target.closest('[data-field]')===element){clearTimeout(timer);timer=setTimeout(validate,450);}});
    element.addEventListener('change',e=>{if(e.target.closest('[data-field]')===element)validate();});
    element.addEventListener('focusout', (e) => { if (!element.contains(e.relatedTarget)) validate(); });
    paint(path); return element;
  }

  function text({ path, label, of, key, note, tidy, unit, counted = false, lines = 0, placeholder, hideLabel = false, after = null, disabled = false }) {
    const input = el(lines ? 'textarea' : 'input', { class: 'ui-input', id: nextId(), placeholder, rows: lines || null, autocomplete: 'off', disabled, inputmode: tidy === 'number' ? 'numeric' : null, 'aria-label': hideLabel ? label : null });
    input.value = disabled ? '' : of[key]; const size = counted && el('span', { class: 'ui-field__note' });
    const advisory=el('span',{class:'ui-field__note format-advisory',id:nextId(),'aria-live':'polite',hidden:true});
    const measure = () => { if (size) size.textContent = `${[...input.value].length}자`;
      const warnings=inputFormatWarnings(path,input.value);advisory.hidden=!warnings.length;advisory.textContent=warnings.join(' · '); }; measure();
    input.addEventListener('input', () => { of[key] = input.value; measure(); onChange(); });
    if (tidy) input.addEventListener('change', () => { input.value = TIDY[tidy](input.value); of[key] = input.value; onChange(); });
    const box = unit ? el('span', { class: 'ui-suffix' }, input, el('span', { 'aria-hidden': 'true' }, unit)) : input;
    const field = register(path, el('div', { class: 'ui-field' }, !hideLabel && el('div', { class: 'ui-field__head' }, el('label', { class: 'ui-field__label', for: input.id }, label), size), after ? el('div', { class: 'ui-field__line' }, box, after) : box,advisory), [input], {label,note});
    input.setAttribute('aria-describedby',[input.getAttribute('aria-describedby'),advisory.id].filter(Boolean).join(' '));
    fields.get(path).warnings=()=>inputFormatWarnings(path,input.value);
    return field;
  }
  /** 고르기 버튼. 고른 것을 다시 누르면 비운다. */
  function choice({ path, label, of, key, options, empty = '', onPick }) {
    const id = nextId(); const show = () => nodes.forEach((n, i) => n.setAttribute('aria-pressed', String(of[key] === options[i][0])));
    const nodes = options.map(([value, name]) => el('button', { type: 'button', class: 'ui-choice', on: { click: () => { of[key] = of[key] === value ? empty : value; show(); onPick?.(value); onChange(); } } }, name)); show();
    return register(path, el('div', { class: 'ui-field', role: 'group', 'aria-labelledby': id }, el('span', { class: 'ui-field__label', id }, label), el('div', { class: 'ui-row' }, nodes)), nodes, {label});
  }
  function select({ path, label, of, key, options, hideLabel = false, none = '선택' }) {
    const node = el('select', { class: 'ui-input', id: nextId(), 'aria-label': hideLabel ? label : null, on: { change: () => { of[key] = node.value; onChange(); } } }, none !== null && el('option', { value: '' }, none), options.map(([value, name]) => el('option', { value }, name))); node.value = of[key];
    return register(path, el('div', { class: 'ui-field' }, !hideLabel && el('label', { class: 'ui-field__label', for: node.id }, label), node), [node], {label});
  }
  function check({ path, label, of, key, onPick }) {
    const node = el('input', { type: 'checkbox', 'aria-label':label, on: { change: () => { of[key] = node.checked; onPick?.(node); onChange(); } } }); node.checked = of[key] === true;
    const box=el('label', { class: 'ui-check' }, node, el('span', {}, label));
    if(path){box.dataset.field=path;attachFieldHelp(box,path,{label},[node]);}return box;
  }
  /** 짧은 글을 여러 개 넣는 칸. 칸을 벗어나면 적던 글도 넣는다. */
  function chips({ path, label, of, list, name, max }) {
    const id = nextId(); const row = el('div', { class: 'ui-row' }); const editingNote=el('span',{class:'ui-field__note',hidden:true},'입력 중 · Enter 또는 다른 곳을 누르면 추가됩니다.'); const field = register(path, el('div', { class: 'ui-field', role: 'group', 'aria-labelledby': id }, el('span', { class: 'ui-field__label', id }, label), row,editingNote), []); let open = of.adding !== ''; let drawing = false;
    const warn = (t) => { fields.get(path).error.textContent = t; };
    function add() {
      const value = of.adding; if (value === '') return true;
      if (!/\S/.test(value)) { warn('공백만 적을 수는 없습니다.'); return false; } if (of[list].includes(value.trim())) { warn(`이미 넣은 ${name}입니다.`); return false; }
      of[list].push(value.trim()); of.adding = ''; onChange(); return true;
    }
    function draw(focus) {
      editingNote.hidden=!open;
      const input = open && el('input', { class: 'ui-input ui-chip-input', 'aria-label': `추가할 ${name}`, maxlength: max, autocomplete: 'off', on: {
        input: () => { of.adding = input.value; warn(''); onChange(); },
        keydown: (e) => { if (e.isComposing) return; if (e.key === 'Enter') { e.preventDefault(); if (add()) draw('input'); } if (e.key === 'Escape') { of.adding = ''; open = false; onChange(); draw('add'); } },
        blur: (e) => { if(e.relatedTarget?.closest('[role="alert"]'))return; if (!drawing && input.isConnected && add()) { open = false; draw(); } } } }); if (input) { input.value = of.adding; input.setAttribute('aria-describedby', [fields.get(path).error.id,fields.get(path).helpId].filter(Boolean).join(' ')); }
      const plus = button('＋ 추가', { grade: 'add', onClick: () => { open = true; draw('input'); } }); plus.setAttribute('aria-label', `${name} 추가`); if(fields.get(path).helpId)plus.setAttribute('aria-describedby',fields.get(path).helpId);
      drawing = true; // 다시 그리며 입력칸을 떼면 blur가 나지만 사용자가 칸을 떠난 것이 아니다.
      row.replaceChildren(...of[list].map((value, i) => chip(value, `${value} 삭제`, () => { of[list].splice(i, 1); onChange(); draw('add'); })), open ? input : plus); drawing = false;
      if (focus) focusNearby(open ? input : plus);
    }
    draw(); return field;
  }
  return {
    register, text, choice, select, check, chips,
    warnings:()=>[...new Set([...fields.values()].flatMap(f=>f.warnings?.()??[]))],
    /** 이 칸의 오류만 바로 보인다. */
    touch(path) { left.add(path); paint(path); },
    update(next) { errors = next; for (const path of fields.keys()) if (all || left.has(path) || !errors.has(path)) paint(path); },
    showAll(next) { all = true; errors = next; for (const path of fields.keys()) paint(path); },
    /** 줄 번호가 바뀌면 앞서 벗어난 칸의 기록이 다른 줄에 붙으므로 지운다. */
    forget(prefix, clearVisited=true) { for (const path of [...fields.keys()]) if (path.startsWith(prefix)) { fields.delete(path); if(clearVisited) left.delete(path); } },
    /** 접힌 곳을 펴고 그 칸으로 옮긴다. */
    setDisabled(path, disabled, value, placeholder='') {
      const f=fields.get(path);const node=f?.inputs.find(n=>n.type!=='checkbox');if(!node)return;
      node.disabled=disabled;node.value=disabled?'':(value??'');node.placeholder=placeholder;
    },
    focus(path,{scroll=true,preferred=null}={}) {
      const f = fields.get(path); if (!f?.element.isConnected) return false;
      for (let n = f.element.parentElement; n; n = n.parentElement) if (n.tagName === 'DETAILS') n.open = true;
      const choices=[...f.element.querySelectorAll('input:not([type=hidden]), select, textarea, button')].filter(n=>!n.disabled && n.checkVisibility());
      const registered=f.inputs.filter(n=>choices.includes(n));
      const node=(preferred&&choices.find(n=>(n.getAttribute('aria-label')??n.textContent?.trim())===preferred))
        || registered.find(n=>n.getAttribute('aria-pressed')==='true') || registered[0]
        || choices.find(n=>n.classList.contains('ui-chip-input')) || choices.find(n=>n.tagName==='SELECT')
        || choices.find(n=>n.matches('input:not([type=checkbox]),textarea')) || choices[0];
      return focusNearby(node,{scroll});
    },
  };
}
export const chip = (text, label, onRemove) => el('span', { class: 'ui-chip' }, text, iconButton('✕', label, { class: 'ui-chip__x', on: { click: onRemove } }));

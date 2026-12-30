import { checkPicks, importState } from '../../core/import-validator.js';
import { button } from '../button.js';
import { el } from '../dom.js';
import { NO_TITLE, listingLink } from './listings.js';

const NEW = '';
/** 조회 결과에서 가져올 등록물과 연결할 곳을 고른다. onChange({ count, targets })의 targets는 보낼 수 있을 때만 있다. */
export function createResults({ items, platformId, destinations, availability, nameOf, onChange }) {
  let onlyFree = false; const body = el('tbody'); const counter = el('span', { class: 'ui-sub', role: 'status' });
  const rows = items.map((item) => {
    const state = importState(item, availability); const name = nameOf(item) ?? NO_TITLE; const note = el('span', { class: 'ui-field__error' });
    const box = el('input', { type: 'checkbox', 'aria-label': `${name} 가져오기`, disabled: !state.can, on: { change: changed } });
    const where = state.can && el('select', { class: 'ui-input', 'aria-label': `${name} 연결할 곳`, on: { change: () => { box.checked = true; changed(); } } }, el('option', { value: NEW }, '새 레슨 작성'), destinations.map((d) => el('option', { value: d.lesson_id, disabled: Boolean(d.blocked) }, d.blocked ? `${d.title} (${d.blocked})` : `${d.title}에 연결`)));
    const element = el('tr', {}, el('td', { class: 'pick__box' }, el('label', {}, box)), el('td', {}, el('strong', {}, name), listingLink(item.url)), el('td', { 'data-label': '연결 상태' }, el('span', { class: `ui-badge ui-badge--${state.tone}` }, state.label)), el('td', { 'data-label': '연결할 곳' }, where || el('span', { class: 'ui-sub' }, state.reason), note));
    return { item, state, box, where, note, element };
  });
  const free = rows.filter((r) => r.state.can); const unlinked = rows.filter((r) => r.item.lesson_id === null);
  const every = button('가져올 수 있는 항목 모두 선택', { grade: 'tertiary', disabled: free.length === 0, onClick: () => { const on = free.some((r) => !r.box.checked); free.forEach((r) => { r.box.checked = on; }); changed(); } });
  const chip = (label, only) => el('button', { type: 'button', class: 'ui-filter', on: { click: () => { onlyFree = only; draw(); } } }, label);
  const chips = [chip(`미연결 ${unlinked.length}`, true), chip(`전체 ${rows.length}`, false)];
  function draw() { chips[0].setAttribute('aria-pressed', String(onlyFree)); chips[1].setAttribute('aria-pressed', String(!onlyFree)); body.replaceChildren(...(onlyFree ? unlinked : rows).map((r) => r.element)); }
  const picked = () => free.filter((r) => r.box.checked);
  function changed() {
    const chosen = picked(); const { targets, clashes } = checkPicks(chosen.map((r) => ({ platform_id: platformId, url: r.item.url, lesson_id: r.where.value === NEW ? null : r.where.value })));
    for (const r of free) { const clash = r.box.checked && clashes.has(r.item.url); if (clash) r.where.setAttribute('aria-invalid', 'true'); else r.where.removeAttribute('aria-invalid'); r.note.textContent = clash ? '같은 레슨을 두 번 골랐습니다. 하나만 남겨 주세요.' : ''; }
    every.textContent = free.length > 0 && chosen.length === free.length ? '모두 해제' : '가져올 수 있는 항목 모두 선택'; counter.textContent = `${chosen.length}건 선택`; onChange({ count: chosen.length, targets });
  }
  draw(); changed();
  return {
    element: el('div', { class: 'pick-area' }, el('div', { class: 'ui-row' }, every, el('div', { class: 'ui-row', role: 'group', 'aria-label': '등록물 거르기' }, chips), el('span', { class: 'ui-push' }), counter),
      el('table', { class: 'pick' }, el('thead', {}, el('tr', {}, el('th', { scope: 'col' }, el('span', { class: 'ui-hidden' }, '선택')), ['등록물', '연결 상태', '연결할 곳'].map((x) => el('th', { scope: 'col' }, x)))), body)),
    lock(on) { for (const r of free) { r.box.disabled = on; r.where.disabled = on; } every.disabled = on || free.length === 0; },
  };
}
/** 불러온 결과. entries: { title, target, result } */
export function importReport(entries) {
  const text = ({ target, result: r }) => (r.result === 'confirmed' ? (target?.lesson_id ? '기존 레슨에 연결했습니다' : '새 레슨을 만들었습니다') : r.result === 'unknown' ? '가져왔는지 확인하지 못했습니다' : '가져오지 못했습니다');
  return el('div', { class: 'report' }, entries.map((x) => { const ok = x.result.result === 'confirmed'; return el('article', { class: 'ui-card' }, el('div', { class: 'ui-row' }, el('h2', {}, x.title ?? NO_TITLE), el('span', { class: `ui-badge ui-badge--${ok ? 'ok' : 'warn'}` }, text(x)), el('span', { class: 'ui-push' }), ok ? el('a', { class: 'ui-btn ui-btn--link', href: `#/lessons/${x.result.lesson_id}` }, '레슨 보기') : listingLink(x.result.url)), !ok && el('p', { class: 'ui-sub' }, x.result.error.message)); }));
}

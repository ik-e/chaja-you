import { checkPicks, importState } from '../../core/import-validator.js';
import { button } from '../button.js';
import { el } from '../dom.js';
import { NO_TITLE, listingLink, listingCard } from './listings.js';

/** 연결된 레슨은 바로 열고, 연결되지 않은 등록물은 새 편집본으로만 불러온다. */
export function createResults({ items, platformId, platformName, lessonName, savedFor, onUpdate, onPriceUpdate, onDelete, onDetail, canDetail, availability, nameOf, onChange }) {
  let onlyFree = false; const body = el('div', {class:'pick-cards'}); const counter = el('span', { class: 'ui-sub', role: 'status' });
  const rows = items.map((item) => {
    const saved = savedFor(item.url);
    const state = importState(saved && !item.lesson_id ? {...item, lesson_id:saved.lessonId} : item, availability); const name = nameOf(item) ?? NO_TITLE; const note = el('span', { class: 'ui-field__error' });
    const box = el('input', { type: 'checkbox', 'aria-label': `${name} 가져오기`, disabled: !state.can, on: { change: changed } });
    const lessonId = item.lesson_id ?? saved?.lessonId; const linked = Boolean(lessonId);
    const issue = !state.can && (!linked || item.missing || item.conflict) ? state.reason : null;
    const x = { ...saved, url:item.url, title:name, lessonId, lessonTitle:lessonId ? lessonName(lessonId) ?? saved?.lessonTitle : null, observation:item.observation, missing:item.missing, conflict:item.conflict };
    const element = listingCard(x, {platformName,pick: linked ? null : box, issue, note, onUpdate: linked && onUpdate ? () => onUpdate(lessonId) : null, onPriceUpdate: saved && onPriceUpdate?.can(x) ? ()=>onPriceUpdate.start(lessonId) : null, onDelete: linked && onDelete ? () => onDelete(lessonId) : null, onDetail: saved && onDetail && canDetail?.(saved) ? (event) => onDetail(event, saved) : null, locked: linked && !saved});
    return { item, state, box, note, element, linked };
  });
  const free = rows.filter((r) => r.state.can); const unlinked = rows.filter((r) => r.item.lesson_id === null && !r.linked);
  const every = button('가져올 수 있는 항목 모두 선택', { grade: 'tertiary', disabled: free.length === 0, onClick: () => { const on = free.some((r) => !r.box.checked); free.forEach((r) => { r.box.checked = on; }); changed(); } });
  const chip = (label, only) => el('button', { type: 'button', class: 'ui-filter', on: { click: () => { onlyFree = only; draw(); } } }, label);
  const chips = [chip(`미연결 ${unlinked.length}`, true), chip(`전체 ${rows.length}`, false)];
  function draw() { chips[0].setAttribute('aria-pressed', String(onlyFree)); chips[1].setAttribute('aria-pressed', String(!onlyFree)); body.replaceChildren(...(onlyFree ? unlinked : rows).map((r) => r.element)); }
  const picked = () => free.filter((r) => r.box.checked);
  function changed() {
    const chosen = picked(); const { targets, clashes } = checkPicks(chosen.map((r) => ({ platform_id: platformId, url: r.item.url, lesson_id: null })));
    for (const r of free) { const clash = r.box.checked && clashes.has(r.item.url); if (clash) r.box.setAttribute('aria-invalid', 'true'); else r.box.removeAttribute('aria-invalid'); r.note.textContent = clash ? '같은 등록물이 중복되어 있습니다. 다시 조회해 주세요.' : ''; }
    every.textContent = free.length > 0 && chosen.length === free.length ? '모두 해제' : '가져올 수 있는 항목 모두 선택'; counter.textContent = `${chosen.length}건 선택`; onChange({ count: chosen.length, targets });
  }
  draw(); changed();
  return {
    element: el('div', { class: 'pick-area' }, el('div', { class: 'ui-row' }, every, el('div', { class: 'ui-row', role: 'group', 'aria-label': '등록물 거르기' }, chips), el('span', { class: 'ui-push' }), counter),
      el('div', { class: 'pick pick--cards' }, body)),
    lock(on) { for (const r of rows) { r.box.disabled = on || !r.state.can; for (const b of r.element.querySelectorAll('button')) { if (on) { if (!b.disabled) b.dataset.importLocked = 'true'; b.disabled = true; } else if (b.dataset.importLocked) { b.disabled = false; delete b.dataset.importLocked; } } } every.disabled = on || free.length === 0; },
  };
}
/** 불러온 결과. entries: { title, target, result } */
export function importReport(entries) {
  const text = ({ target, result: r }) => (r.result === 'confirmed' ? (target?.lesson_id ? '기존 레슨에 연결했습니다' : '새 레슨 편집본을 만들었습니다') : r.result === 'unknown' ? '가져왔는지 확인하지 못했습니다' : '가져오지 못했습니다');
  return el('div', { class: 'report' }, entries.map((x) => { const ok = x.result.result === 'confirmed'; return el('article', { class: 'ui-card' }, el('div', { class: 'ui-row' }, el('h2', {}, x.title ?? NO_TITLE), el('span', { class: `ui-badge ui-badge--${ok ? 'ok' : 'warn'}` }, text(x)), el('span', { class: 'ui-push' }), ok ? el('a', { class: 'ui-btn ui-btn--link', href: `#/lessons/${x.result.lesson_id}` }, '레슨 보기') : listingLink(x.result.url)), !ok && el('p', { class: 'ui-sub' }, x.result.error.message)); }));
}

import { importState } from '../../core/import-validator.js';
import { el } from '../dom.js';
import { NO_TITLE, listingLink, listingCard } from './listings.js';

/** 등록물마다 해당 한 건의 작업만 허용한다. 연결된 등록물을 다시 가져와 중복 레슨을 만들지 않는다. */
export function createResults({ items, platformId, platformName, lessonName, savedFor, onUpdate, onDelete, onImport, onReimport, canDetail, availability, nameOf }) {
  const dup = new Set(items.filter((item,i) => items.findIndex(x=>x.url===item.url)!==i).map(x=>x.url));
  const rows = items.map((item) => {
    const saved = savedFor(item.url);
    const state = importState(saved && !item.lesson_id ? {...item, lesson_id:saved.lessonId} : item, availability);
    const lessonId = item.lesson_id ?? saved?.lessonId; const linked = Boolean(lessonId);
    const exact=linked && saved && canDetail?.(saved);
    const conflict=Boolean(item.conflict || dup.has(item.url) || (saved && item.lesson_id && saved.lessonId!==item.lesson_id));
    const x={...saved,url:item.url,title:nameOf(item) ?? NO_TITLE,lessonId,lessonTitle:lessonId ? lessonName(lessonId) ?? saved?.lessonTitle : null,observation:item.observation,missing:item.missing,conflict};
    const issue=conflict?'같은 등록물의 연결이나 조회 결과가 일치하지 않습니다. 다시 조회해 주세요.':!state.can && (!linked || item.missing) ? state.reason : null;
    return listingCard(x,{platformName,showActions:true,locked:linked&&!exact,issue,
      onImport:exact && saved.hasLatest && !conflict && onReimport ? (event)=>onReimport(event,saved) : state.can && !conflict && onImport ? (event)=>onImport({platform_id:platformId,url:item.url,lesson_id:null},event.currentTarget) : null,
      onUpdate:exact && onUpdate ? (event)=>onUpdate(event,saved) : null,
      onDelete:exact && onDelete ? ()=>onDelete(saved) : null});
  });
  return {element:el('div',{class:'pick pick--cards'},el('div',{class:'pick-cards'},rows)),
    lock(on){for(const card of rows) for(const b of card.querySelectorAll('button')) {
      if(on){if(!b.disabled)b.dataset.importLocked='true';b.disabled=true;}
      else if(b.dataset.importLocked){b.disabled=false;delete b.dataset.importLocked;}
    }}};
}
/** 불러온 결과. entries: { title, target, result } */
export function importReport(entries) {
  const text = ({ target, result: r }) => (r.result === 'confirmed' ? (target?.lesson_id ? '기존 레슨에 연결했습니다' : '새 레슨 편집본을 만들었습니다') : r.result === 'unknown' ? '가져왔는지 확인하지 못했습니다' : '가져오지 못했습니다');
  return el('div', { class: 'report' }, entries.map((x) => { const ok = x.result.result === 'confirmed'; return el('article', { class: 'ui-card' }, el('div', { class: 'ui-row' }, el('h2', {}, x.title ?? NO_TITLE), el('span', { class: `ui-badge ui-badge--${ok ? 'ok' : 'warn'}` }, text(x)), el('span', { class: 'ui-push' }), ok ? el('a', { class: 'ui-btn ui-btn--link', href: `#/lessons/${x.result.lesson_id}` }, '레슨 보기') : listingLink(x.result.url)), !ok && el('p', { class: 'ui-sub' }, x.result.error.message)); }));
}

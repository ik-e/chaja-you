import { importState } from '../../core/import-validator.js';
import { el } from '../dom.js';
import { button, setButtonBusy } from '../button.js';
import { NO_TITLE, listingLink, listingCard } from './listings.js';

/** 등록물마다 해당 한 건의 작업만 허용한다. 연결된 등록물을 다시 가져와 중복 레슨을 만들지 않는다. */
export function createResults({ items, platformId, platformName, lessonName, savedFor, onUpdate, onDelete, onImport, canDetail, availability, nameOf, serviceGroups=[], onServiceRemove=null, cached=false, connectionUnknown=()=>false }) {
  const dup = new Set(items.filter((item,i) => items.findIndex(x=>x.url===item.url)!==i).map(x=>x.url));
  const build = (item) => {
    const saved = savedFor(item.url);
    const state = importState(saved && !item.lesson_id ? {...item, lesson_id:saved.lessonId} : item, availability);
    const lessonId = item.lesson_id ?? saved?.lessonId; const linked = Boolean(lessonId);
    const exact=linked && saved && canDetail?.(saved);
    const uncertain=connectionUnknown(item.url) && !saved;
    const conflict=Boolean(item.conflict || dup.has(item.url) || (saved && item.lesson_id && saved.lessonId!==item.lesson_id));
    const x={...saved,url:item.url,targetKind:item.target_kind,title:nameOf(item) ?? NO_TITLE,lessonId,lessonTitle:lessonId ? lessonName(lessonId) ?? saved?.lessonTitle : null,observation:item.observation,missing:item.missing,conflict,connectionUnknown:uncertain||Boolean(linked&&!saved)};
    const issue=cached?'현재 상태는 다시 조회해 주세요.':uncertain?'연결 정보를 확인하지 못했습니다.':conflict?'같은 등록물의 연결이나 조회 결과가 일치하지 않습니다. 다시 조회해 주세요.':!state.can && (!linked || item.missing) ? state.reason : null;
    const card = listingCard(x,{platformName,showActions:true,locked:linked&&!exact,canNavigate:Boolean(saved && !conflict),issue,
      onImport:state.can && !conflict && !uncertain && !cached && onImport ? (event)=>onImport({platform_id:platformId,url:item.url,lesson_id:null},event.currentTarget) : null,
      onUpdate:exact && onUpdate ? (event)=>onUpdate(event,saved) : null,
      onDelete:exact && onDelete ? ()=>onDelete(saved) : null});
    const status = el('div',{class:'listing__import-status',role:'status',tabindex:-1});
    card.append(status);
    return {card,status,action:card.querySelector('.listing__actions > button')};
  };
  const entries = items.map(item=>({item,...build(item)}));
  const rows=entries.map(e=>e.card);
  const entryFor=url=>entries.find(e=>e.item.url===url);
  const used = new Set();
  const grouped = serviceGroups.map(g=>{
    const children = (g.curriculum_urls??[]).map(url=>entryFor(url)).filter(Boolean);
    for(const x of children) used.add(x.item.url);
    return el('section',{class:'ui-card prompie-service-group'},
      el('div',{class:'ui-row'},el('h2',{},g.label),el('span',{class:'ui-sub'},String(children.length)+'개 커리큘럼'),el('span',{class:'ui-push'}),
        onServiceRemove && serviceGroups.length>1 && button('서비스 삭제',{grade:'secondary',onClick:()=>onServiceRemove(g)})),
      children.length ? el('div',{class:'pick-cards'},children.map(x=>x.card)) :
        el('p',{class:'ui-sub'},'등록된 커리큘럼이 없습니다.'));
  });
  const leftovers=entries.filter(e=>!used.has(e.item.url)).map(e=>e.card);
  const body = serviceGroups.length ? [...grouped,...leftovers] : rows;
  return {element:el('div',{class:'pick pick--cards'},el('div',{class:'pick-cards'},body)),
    busy(url,on){
      const e=entryFor(url);if(!e?.action)return false;
      if(on)e.action.dataset.idleLabel=e.action.textContent;
      e.action.textContent=on?'불러오기 진행 중':(e.action.dataset.idleLabel??e.action.textContent);
      setButtonBusy(e.action,on);
      return true;
    },
    status(url,...content){const e=entryFor(url);if(!e)return false;e.status.replaceChildren(...content.filter(Boolean));if(content.length&&document.activeElement===document.body)e.status.focus({preventScroll:true});return true;},
    refresh(url){
      const e=entryFor(url);if(!e)return;
      const next=build(e.item),i=entries.indexOf(e);
      e.card.replaceWith(next.card);Object.assign(e,next);rows[i]=next.card;
    },
    lock(on){for(const card of rows) for(const b of card.querySelectorAll('.listing__actions button')) {
      if(on){if(!b.disabled)b.dataset.importLocked='true';b.disabled=true;}
      else if(b.dataset.importLocked){b.disabled=false;delete b.dataset.importLocked;}
    }}};
}
/** 불러온 결과. entries: { title, target, result } */
export function importReport(entries) {
  const text = ({ target, result: r }) => (r.result === 'confirmed' ? (target?.lesson_id ? '기존 레슨에 연결했습니다' : '새 레슨 편집본을 만들었습니다') : r.result === 'unknown' ? '가져왔는지 확인하지 못했습니다' : '가져오지 못했습니다');
  return el('div', { class: 'report' }, entries.map((x) => { const ok = x.result.result === 'confirmed'; return el('article', { class: 'ui-card' }, el('div', { class: 'ui-row' }, el('h2', {}, x.title ?? NO_TITLE), el('span', { class: `ui-badge ui-badge--${ok ? 'ok' : 'warn'}` }, text(x)), el('span', { class: 'ui-push' }), ok ? el('a', { class: 'ui-btn ui-btn--link', href: `#/lessons/${x.result.lesson_id}` }, '레슨 보기') : listingLink(x.result.url)), !ok && el('p', { class: 'ui-sub' }, x.result.error.message)); }));
}

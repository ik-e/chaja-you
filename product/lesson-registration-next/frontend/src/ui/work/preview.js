import { valueText } from '../../core/preparation.js';
import { materialUrl } from '../../core/api-client.js';
import { internalFileId } from '../../core/file-upload.js';
import { el, externalUrl } from '../dom.js';

const BOARDS = [
  { title: 'HIPHOPPLAYA-P05-F02', body: 'HIPHOPPLAYA-P05-F03', category: 'HIPHOPPLAYA-P05-F01', html: true },
  { title: 'HIPHOPLE-P05-F01', body: 'HIPHOPLE-P05-F02', category: 'HIPHOPLE-P05.2-F01', html: false },
];
const hasValue = (v) => v !== null && v !== undefined && v !== '' && (!Array.isArray(v) || v.length > 0);

// Presentation only: exact W01 values, no re-transformation or omitted inputs.
export function previewLayout(target) {
  const inputs = (target.inputs ?? []).filter((i) => hasValue(i.value));
  const board = BOARDS.find((b) => inputs.some((i) => i.field_id === b.body));
  const routes = target.material_routes ?? [];
  const fields = inputs.filter((i) => !routes.some((r) => r.field_id === i.field_id));
  if (!board) return { fields, routes };
  const lookup = (id) => fields.find((i) => i.field_id === id);
  return { board: { title: lookup(board.title), body: lookup(board.body), category: lookup(board.category), html: board.html },
    fields: fields.filter((i) => ![board.title, board.body, board.category].includes(i.field_id)), routes };
}
// R04 observed owner-editor screens (2026-12-11): visual registration order,
// not the rule declaration order or the worker's safe execution order.
const K = (suffix) => 'KMONG-' + suffix;
const P = (n) => 'PROMPIE-P18-F' + String(n).padStart(2, '0');
const KMONG_GROUPS = [
  ['제목 및 카테고리', ['P07-F01','EDIT-TITLE','P07-F02','P07-F03','P07-F04'].map(K)],
  ['상세 정보', ['P08.2-F01','P08.2-F02','P08.2-F03','P08.2-F04','P08.2-F05','P08.2-F06','P08.2-F07','P08.2.1-F01-ONLINE','P08.2.1-F01','P08.2.1-F03','P08.2.1-F04','P08.2.1-F05','P08.2.1-F02'].map(K)],
  ['가격 정보', ['P08.3.1-F01','P08.3.1-F02','P08.3.1-F03','P08.3.1-F04','P08.3.1-F05','P08.3.1-F06','P08.3.1-F07','P08.3.1-F08','P08.3.1-F10'].map(K)],
  ['판매 핵심 정보', ['P08.4-F01','P08.4-F02','P08.4-F03','P08.4-F04','P08.4-F06'].map(K)],
  ['추가 정보', [...['P08.5-F01','P08.5-F02','P08.5-F03','P08.5-F04'].map(K),'UNMAPPED_INPUT:9bf1bd6da497',...['P08.5-F05','P08.5-F06','P08.5-F07'].map(K)]],
];
const PROMPIE_GROUPS = [
  ['제목', [P(1)]],
  ['기본 정보', [2,3,4,5,6].map(P)],
  ['레슨 비용', [7,8].map(P)],
  ['레슨 설명', [P(10)]],
  ['레슨 계획', [11,12].map(P)],
];
export function orderedFormGroups(target) {
  const { fields, routes } = previewLayout(target);
  const cards = [...fields.map((data) => ({ type:'field', data })), ...routes.map((data) => ({ type:'media', data }))];
  const ids = cards.map((c) => c.data.field_id);
  const spec = ids.some((id) => id.startsWith('KMONG-')) ? KMONG_GROUPS
    : ids.some((id) => id.startsWith('PROMPIE-P18-')) ? PROMPIE_GROUPS : null;
  if (!spec) {
    // Unobserved forms: keep the response order, don't claim exact screen layout.
    return [{ name: null, cards }];
  }
  const used = new Set();
  const groups = spec.map(([name, order]) => ({ name, cards: order.flatMap((id) => cards.filter((c) => {
    if (c.data.field_id !== id || used.has(c)) return false;
    used.add(c); return true;
  })) })).filter((g) => g.cards.length);
  // Same title can be submitted to the create and edit screens. Show it once
  // only if the two approved values match; retain differences visibly.
  const head=groups.find(g=>g.name==='제목 및 카테고리');
  if(head) {
    const title=head.cards.find(c=>c.data.field_id===K('P07-F01'));
    const edit=head.cards.find(c=>c.data.field_id===K('EDIT-TITLE'));
    if(title && edit && title.data.value===edit.data.value) head.cards=head.cards.filter(c=>c!==edit);
  }
  const rest=cards.filter(c=>!used.has(c));
  if(rest.length) groups.push({name:'기타 등록 항목',cards:rest});
  return groups;
}

const TAGS = new Set('p div span br strong em b i u s ul ol li blockquote h1 h2 h3 h4 h5 h6 a img'.split(' '));
const DROP = new Set('script style iframe object embed audio video svg math form input link meta base template'.split(' '));
function observedImage(url) {
  try {
    const u = new URL(url);
    if (u.protocol !== 'https:' || u.username || u.password || u.port || u.search || u.hash) return null;
    if (/%(?:2f|5c|2e)/i.test(u.pathname)) return null;
    return ((u.hostname === 'hiphopplaya.com' && /^\/file\/\d+\/[^/]+\.(png|jpe?g|gif|webp)$/i.test(u.pathname))
      || (u.hostname === 'cdn.mania.kr' && /^\/hiphopplaya\/file\/\d+\/[^/]+\.(png|jpe?g|gif|webp)$/i.test(u.pathname))) ? u.href : null;
  } catch { return null; }
}
// Canonical backend markup uses quoted attributes and escaped text. Parse a bounded
// allowlisted subset into new DOM nodes; no HTML execution sink is used.
const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: '\u00a0' };
function decode(value) {
  return value.replace(/&(#x[0-9a-f]+|#\d+|amp|lt|gt|quot|apos|nbsp);/gi, (all, key) => {
    if (key[0] !== '#') return ENTITIES[key.toLowerCase()] ?? all;
    const n = key[1].toLowerCase() === 'x' ? parseInt(key.slice(2), 16) : Number(key.slice(1));
    return Number.isInteger(n) && n > 0 && n <= 0x10ffff && !(n >= 0xd800 && n <= 0xdfff) ? String.fromCodePoint(n) : all;
  });
}
export function renderBody(value, html) {
  const body = el('div', { class: 'platform-preview__body' });
  if (!html) { body.textContent = String(value ?? ''); return body; }
  const stack = [{ tag: '', host: body, drop: false }];
  const tokens = String(value ?? '').slice(0, 100000).match(/<!--[\s\S]*?-->|<\/?[a-z][a-z0-9]*(?:\s+(?:[^>"']|"[^"]*"|'[^']*')*)?\s*\/?>|[^<]+|</gi) ?? [];
  for (const token of tokens) {
    const parent = stack[stack.length - 1];
    if (token.startsWith('<!--')) continue;
    const match = /^<(\/?)([a-z][a-z0-9]*)([\s\S]*?)>$/i.exec(token);
    if (!match) { if (!parent.drop) parent.host.append(document.createTextNode(decode(token))); continue; }
    const tag = match[2].toLowerCase();
    if (match[1]) { if (stack.length > 1 && parent.tag === tag) stack.pop(); continue; }
    const attrs = Object.fromEntries(Array.from(match[3].matchAll(/([a-z][a-z0-9_-]*)\s*=\s*(?:"([^"]*)"|'([^']*)')/gi), (m) => [m[1].toLowerCase(), decode(m[2] ?? m[3])]));
    const voidTag = tag === 'br' || tag === 'img' || tag === 'input' || tag === 'meta' || tag === 'link' || tag === 'base' || /\/$/.test(match[3].trim());
    let host = parent.host; const drop = parent.drop || DROP.has(tag);
    if (!drop && TAGS.has(tag)) {
      const out = document.createElement(tag);
      const align = /^\s*text-align\s*:\s*(left|center|right|justify)\s*;?\s*$/i.exec(attrs.style ?? '');
      if (align) out.style.textAlign = align[1];
      if (tag === 'a') {
        const url = externalUrl(attrs.href);
        if (url) { out.href = url; out.target = '_blank'; out.rel = 'noopener noreferrer'; }
      }
      if (tag === 'img') {
        const src = observedImage(attrs.src);
        if (!src) { host.append(el('span', { class: 'ui-sub' }, '[이미지]')); continue; }
        out.src = src; out.alt = attrs.alt ?? '본문 이미지'; out.loading = 'lazy'; out.referrerPolicy = 'no-referrer';
        for (const attr of ['width', 'height']) { const n = Number(attrs[attr]); if (Number.isInteger(n) && n > 0 && n <= 4096) out.setAttribute(attr, n); }
      }
      host.append(out); host = out;
    }
    if (!voidTag) stack.push({tag, host, drop});
  }
  return body;
}

function media(route) {
  return el('section', { class: 'platform-preview__field' }, el('h4', {}, route.label),
    el('div', { class: 'platform-preview__media' }, route.urls.map((url, i) => {
      const id = internalFileId(url);
      const video = /동영상|영상/.test(route.label);
      const src = id ? materialUrl(id) : observedImage(url);
      if (src && video && id) return el('video', { src, controls: true, preload: 'none', 'aria-label': route.label + ' ' + (i + 1) });
      if (src && !video) return el('img', { src, alt: route.label + ' ' + (i + 1), loading: 'lazy', referrerpolicy: 'no-referrer' });
      const link = externalUrl(url);
      return link ? el('a', { href: link, target: '_blank', rel: 'noopener noreferrer' }, route.label + ' ' + (i + 1)) : el('span', {}, route.label + ' ' + (i + 1));
    })));
}
function field(i) {
  // Prompie observed select/radio labels; do not change the wire value.
  const labels = { private:'개인레슨', small_group:'소그룹(2~4명)', big_group:'대그룹(5명이상)' };
  const display = i.field_id === P(6) ? labels[i.value] ?? i.value : i.value;
  const content = Array.isArray(display)
    ? el('ol', { class: 'platform-preview__items' }, display.map((v) => el('li', {}, valueText(v))))
    : el('div', { class: 'platform-preview__value' }, valueText(display));
  return el('section', { class: 'platform-preview__field' }, el('h4', {}, i.label), content);
}
function indexedRows(cards, label, names) {
  const max = Math.max(0,...cards.map(c=>Array.isArray(c.data.value)?c.data.value.length:1));
  return el('section',{class:'platform-preview__field'},el('h4',{},label),
    ...Array.from({length:max},(_,index)=>el('div',{class:'platform-preview__row'},
      ...cards.flatMap((c,i)=>{
        const v=Array.isArray(c.data.value)?c.data.value[index]:index===0?c.data.value:undefined;
        return hasValue(v)?[field({...c.data,label:names?.[i]??c.data.label,value:v})]:[];
      }))));
}
function curriculum(cards) {
  const lesson=cards.find(c=>c.data.field_id===K('P08.5-F04'));
  const rows=lesson ? (Array.isArray(lesson.data.value)?lesson.data.value:[lesson.data.value]) : [];
  const assets=cards.filter(c=>c.type==='media');
  const used=new Set();
  return el('section',{class:'platform-preview__field'},el('h4',{},'커리큘럼'),
    ...rows.map((value,i)=>el('div',{class:'platform-preview__row'},el('strong',{},(i+1)+'회차'),el('div',{class:'platform-preview__value'},valueText(value)),
      ...assets.filter(c=>{const row=/커리큘럼 (\d+)번째 항목 이미지/.exec(c.data.label);if(row && Number(row[1])===i+1){used.add(c);return true;}return false;}).map(c=>media(c.data)))),
    ...assets.filter(c=>!used.has(c)).map(c=>media(c.data)));
}
function groupContent(group) {
  const cards=group.cards, used=new Set();
  const find=(ids)=>ids.flatMap(id=>cards.filter(c=>c.data.field_id===id));
  const combos=[
    { ids:[...Array.from({length:7},(_,i)=>K('P08.3.1-F'+String(i+2).padStart(2,'0'))),K('P08.3.1-F10')],name:'기본 가격' },
    { ids:[K('P08.4-F02'),K('P08.4-F03')],name:'자주 묻는 질문' },
    { ids:[K('P08.4-F04'),K('P08.4-F06')],name:'작업 전 요청사항' },
    { ids:[K('P08.5-F05'),K('P08.5-F06'),K('P08.5-F07')],name:'가능일' },
    { ids:[P(11),P(12)],name:'레슨 계획 단계' },
  ];
  const pieces=[];
  for(const card of cards) {
    if(used.has(card))continue;
    const id=card.data.field_id;
    if(id===K('P08.5-F04') || id==='UNMAPPED_INPUT:9bf1bd6da497'){
      const group=find([K('P08.5-F04'),'UNMAPPED_INPUT:9bf1bd6da497']);group.forEach(c=>used.add(c));pieces.push(curriculum(group));continue;
    }
    const combo=combos.find(c=>c.ids.includes(id));
    if(combo){
      const group=find(combo.ids);group.forEach(c=>used.add(c));pieces.push(indexedRows(group,combo.name));continue;
    }
    used.add(card);pieces.push(card.type==='media'?media(card.data):field(card.data));
  }
  return group.name ? el('section',{class:'platform-preview__section'},el('h3',{},group.name),...pieces) : pieces;
}

export function platformPreview(target) {
  const { board, fields, routes } = previewLayout(target);
  if (!board && !fields.length && !routes.length) return null;
  let content;
  if (board?.html) {
    // HipHopPlaya write screen: title, rich body, post options, category.
    content=el('article',{class:'platform-preview__post'},
      board.title && el('h3',{},valueText(board.title.value)),
      renderBody(board.body.value,true), ...routes.map(media), ...fields.map(field),
      board.category && field(board.category));
  } else if (board) {
    // HipHopLE: post settings, category/title, price, body, attachment, tags.
    const settings=fields.filter(i=>['HIPHOPLE-P05-F05','HIPHOPLE-P05-F06','HIPHOPLE-P05-F07'].includes(i.field_id));
    const price=fields.find(i=>i.field_id==='HIPHOPLE-P05.2-F02');
    const tags=fields.find(i=>i.field_id==='HIPHOPLE-P05-F04');
    const others=fields.filter(i=>!settings.includes(i)&&i!==price&&i!==tags);
    content=el('article',{class:'platform-preview__post'},...settings.map(field),
      board.category && field(board.category),board.title && el('h3',{},valueText(board.title.value)),
      price && field(price),renderBody(board.body.value,false),...routes.map(media),
      tags && field(tags),...others.map(field));
  } else {
    content=el('section',{class:'platform-preview__form'},...orderedFormGroups(target).map(groupContent));
  }
  return el('section', { class: 'platform-preview', 'aria-label': '플랫폼 등록 미리보기' }, el('h3', {}, '등록 미리보기'),
    el('p', { class: 'ui-sub' }, '확인된 등록 화면 순서로 전달할 값을 표시합니다. 실제 사이트의 색상과 글꼴은 다를 수 있습니다.'), content);
}

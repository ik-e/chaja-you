import { FIELDS, checkedAt, clock, failureOf, fieldText } from '../../core/observation.js';
import { button } from '../button.js';
import { el, externalUrl } from '../dom.js';

export const NO_TITLE = '제목을 확인하지 못함';
/** 플랫폼의 등록물을 새 탭에서 연다. 주소가 http(s)가 아니면 글자로만 보인다. */
export function listingLink(url) {
  const href = externalUrl(url);
  return href ? el('a', { class: 'ui-btn ui-btn--link', href, target: '_blank', rel: 'noopener noreferrer' }, '등록물 열기 ↗') : el('span', { class: 'ui-sub' }, `열 수 없는 주소: ${url}`);
}
function failureText(o) {
  const failure = failureOf(o); if (!failure) return null; const checked = checkedAt(o);
  const what = failure.partial ? `최근 조회(${clock(failure.at)})에서 일부 항목을 확인하지 못했습니다.` : `최근 조회 실패 ${clock(failure.at)}.`;
  return `${what} ${checked ? `아래는 ${clock(checked)}에 확인한 값입니다.` : '아직 확인한 값이 없습니다.'}`;
}
/** 연결된 등록물 카드. 저장된 값만 보이며, 외부 상태를 추측하지 않는다. */
export function listingCard(x, { onUpdate, onDelete }) {
  const o = x.observation; const failure = o && failureText(o);
  const missing = o?.registration_status?.state === 'absent';
  const value = ([name]) => { const f = o[name]; return [fieldText(name, f), f.changed && el('b', { class: 'ui-badge ui-badge--accent' }, '직전 확인과 달라짐'), f.observed_at && el('span', { class: 'ui-sub' }, clock(f.observed_at))]; };
  const rows = [['연결된 레슨', [el('a', { href: `#/lessons/${x.lessonId}` }, x.lessonTitle)]], ...(o ? FIELDS.map((f) => [f[1], value(f)]) : [])];
  return el('article', { class: 'ui-card listing' }, el('div', { class: 'ui-row listing__head' }, el('h2', {}, x.title ?? NO_TITLE), el('span', { class: `ui-badge ui-badge--${missing ? 'warn' : 'ok'}` }, missing ? '외부 등록물 없음' : '연결됨'), el('span', { class: 'ui-push' }), !missing && listingLink(x.url)),
    failure && el('div', { class: 'ui-alert ui-alert--warn' }, failure), el('dl', { class: 'facts' }, rows.flatMap(([name, v]) => [el('dt', {}, name), el('dd', {}, v)])), !o && el('p', { class: 'ui-sub' }, '아직 상태를 조회하지 않았습니다.'),
    el('div', { class: 'ui-row' }, button('수정', { grade: 'tertiary', disabled: !x.hasLatest || missing, onClick: onUpdate }), button('외부 등록물 삭제', { grade: 'danger-entry', disabled: missing, onClick: onDelete }), missing && el('span', { class: 'ui-sub' }, '외부 등록물이 없어 수정·삭제할 수 없습니다. 연결 기록 확인이 필요합니다.'), !x.hasLatest && el('span', { class: 'ui-sub' }, '수정하려면 레슨을 먼저 저장해 주세요.')));
}

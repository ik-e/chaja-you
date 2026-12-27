import { effectText } from '../../core/preparation.js';
import { operationName } from '../../core/work-targets.js';
import { button } from '../button.js';
import { el } from '../dom.js';
import { listingLink } from '../platform/listings.js';
import { platformPreview, renderBody } from './preview.js';

const table = (heads, rows, size) => el('table', { class: `compare ${size === 2 ? 'compare--two' : ''}` }, el('thead', {}, el('tr', {}, heads.map((h) => el('th', { scope: 'col' }, h)))),
  el('tbody', {}, rows.map(([name, ...values]) => el('tr', {}, el('th', { scope: 'row' }, name), values.map((v, i) => el('td', { 'data-label': heads[i + 1] }, v))))));
/**
 * 준비한 대상 하나. 효과, 입력값, 막힌 이유를 접지 않고 모두 보인다(계획안 8.5의 (2)).
 * t는 readPrepared의 결과. approved면 읽기만 한다. onPick이 없으면 체크칸도 없다.
 */
export function reviewCard(t, { name, title, operation, approved = false, onPick, onFix, onGuide, extra = null }) {
  const ready = t.state === 'ready'; const badge = approved ? ['ok', '승인함'] : ready ? ['ok', '승인할 수 있음'] : t.state === 'fix' ? ['warn', '보완 필요'] : ['warn', t.manual ? `자동 ${operationName(operation)} 불가` : '승인할 수 없음'];
  const box = onPick && el('input', { type: 'checkbox', 'aria-label': `${name}${title ? ` · ${title}` : ''} 승인할 대상에 넣기`, disabled: !ready, on: { change: () => onPick(box.checked) } }); if (box) box.checked = ready;
  const problems = t.problems.map((p) => { const fix = p.path && button('보완하기', { grade: 'tertiary', onClick: () => onFix(p.path) }); if (fix) fix.setAttribute('aria-label', `${p.text} 보완하기`); return el('div', { class: 'ui-alert ui-alert--error' }, el('strong', {}, p.text), fix); });
  const guidance = (t.guidance ?? []).map((g) => el('div', { class: 'ui-alert ui-alert--warn' }, el('strong', {}, g.text), onGuide && onGuide(g.code)));
  const changes = operation === 'UPDATE' && t.changes.length > 0;
  const element = el('article', { class: 'ui-card review-card' },
    el('div', { class: 'ui-row' }, el('label', { class: 'review-card__name' }, box, el('h2', {}, title ? `${name} · ${title}` : name)), el('span', { class: `ui-badge ui-badge--${badge[0]}` }, badge[1]), t.target_url && [el('span', { class: 'ui-push' }), listingLink(t.target_url)]),
    t.effects.length > 0 && el('p', {}, !approved && '승인하면 ', el('strong', {}, `${t.effects.map((e) => effectText(e, name)).join('. ')}.`)), problems, guidance,
    t.state === 'fix' && el('p', { class: 'ui-sub' }, '보완하고 저장하면 선택을 유지한 채 준비 검사를 다시 합니다. 이번 승인에서는 제외됩니다.'),
    changes && [table(['항목', '마지막으로 확인한 값', approved ? '승인한 값' : '바꿀 값'], t.changes.map((c) => [c.label, c.known ? (c.label === '본문' && /^<(?:p|div|h[1-6]|ul|ol|blockquote|span)\b/i.test(c.before) ? renderBody(c.before, true) : c.before) : el('span', { class: 'ui-sub' }, c.before), el('strong', {}, c.label === '본문' && /^<(?:p|div|h[1-6]|ul|ol|blockquote|span)\b/i.test(c.after) ? renderBody(c.after, true) : c.after)])), el('p', { class: 'ui-sub' }, '왼쪽 값은 플랫폼의 실시간 값이 아닐 수 있습니다.')],
    operation === 'UPDATE' && ready && !changes && el('p', { class: 'ui-sub' }, '마지막으로 확인한 값과 달라진 항목이 없습니다.'),
    platformPreview(t), extra);
  return { element, box };
}

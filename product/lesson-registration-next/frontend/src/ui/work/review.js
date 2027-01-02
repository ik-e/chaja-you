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
export function reviewCard(t, { name, title, operation, approved = false, onPick, onFix, fixOptions, onGuide, extra = null, grouped = false, onPrimaryFix, correctionSummary = [] }) {
  const ready = t.state === 'ready'; const badge = approved ? ['ok', '승인함'] : ready ? ['ok', '승인 가능'] : t.state === 'no_change' ? ['outline','변경 없음'] : t.state === 'fix' ? ['warn', '보완 필요'] : ['warn', t.manual ? `대행 ${operationName(operation)} 불가` : '승인 불가'];
  const box = onPick && t.state !== 'no_change' && el('input', { type: 'checkbox', 'aria-label': `${name}${title ? ` · ${title}` : ''} 승인할 대상에 넣기`, disabled: !ready, on: { change: () => onPick(box.checked) } }); if (box) box.checked = ready;
  const problems = t.problems.filter(p=>!grouped||!p.path).map((p) => {
    const options = onFix && p.path ? fixOptions?.(p) ?? [{label:'보완하기'}] : [];
    const fixes = options.map(o=>{const fix=button(o.label,{grade:'tertiary',onClick:()=>onFix(p.path,p.text,o.field)});if(o.label==='보완하기')fix.setAttribute('aria-label',`${p.text} 보완하기`);return fix;});
    return el('div',{class:'ui-alert ui-alert--error'},el('strong',{},p.text),...fixes);
  });
  const guidance = (t.guidance ?? []).map((g) => el('div', { class: 'ui-alert ui-alert--warn' }, el('strong', {}, g.text), onGuide && onGuide(g.code)));
  const changes = operation === 'UPDATE' && t.changes.length > 0;
  const effects = t.effects.length > 0 && el('p', {}, !approved && '승인하면 ', el('strong', {}, `${t.effects.map((e) => t.priceScope && e==='EXTERNAL_UPDATE' ? '크몽 패키지 금액만 바꿉니다' : effectText(e,name)).join('. ')}.`));
  const details = el('div', {class:'review-card__details', hidden:true},
    t.target_url && listingLink(t.target_url),
    t.prompie_service && el('p',{class:'ui-sub'},'서비스: '+t.prompie_service.label),
    t.priceScope && el('p',{class:'ui-sub'},'금액만 수정 · 패키지 금액 외 제목, 설명, 자료와 다른 가격 조건은 변경하지 않습니다.'),
    t.priceScope && ['blocked','fix'].includes(t.state) && t.values.length>0 && el('p',{class:'ui-sub'},'저장한 레슨의 수정 목표 금액: '+t.values[0][1]),
    operation !== 'DELETE' && effects,
    t.state !== 'blocked' && problems, t.state !== 'blocked' && guidance,
    !grouped && t.state === 'fix' && el('p', { class: 'ui-sub' }, '보완하고 저장하면 선택을 유지한 채 준비 검사를 다시 합니다. 이번 승인에서는 제외됩니다.'),
    changes && [table(['항목', t.priceScope?'상세 조회로 확인한 외부 금액':t.observedCurrent?'이번 조회에서 확인한 외부 값':'마지막으로 확인한 값', approved ? '승인한 값' : '바꿀 값'], t.changes.map((c) => [c.label, c.known ? (c.label === '본문' && /^<(?:p|div|h[1-6]|ul|ol|blockquote|span)\b/i.test(c.before) ? renderBody(c.before, true) : c.before) : el('span', { class: 'ui-sub' }, c.before), el('strong', {}, c.label === '본문' && /^<(?:p|div|h[1-6]|ul|ol|blockquote|span)\b/i.test(c.after) ? renderBody(c.after, true) : c.after)])), el('p', { class: 'ui-sub' }, t.priceScope?'외부 금액은 마지막 개별 상세 조회의 관측값입니다. 실행 때 변경 여부를 재확인합니다.':t.observedCurrent?'실행 직전에 변경 전 값을 다시 확인합니다.':'왼쪽 값은 플랫폼의 실시간 값이 아닐 수 있습니다.')],
    operation === 'UPDATE' && ready && !changes && el('p', { class: 'ui-sub' }, '마지막으로 확인한 값과 달라진 항목이 없습니다.'),
    !t.priceScope && operation === 'CREATE' && t.state==='ready' && platformPreview(t));
  const hasDetails = details.childElementCount > 0;
  const detailLabel = operation === 'UPDATE' && (ready || approved) ? '변경 내용 보기' : operation === 'DELETE' ? '삭제 대상 보기' : ready || approved ? '반영 내용 보기' : '확인 내용 보기';
  const toggle = hasDetails && button(detailLabel,{grade:'tertiary',onClick:()=>{
    const open=details.hidden; details.hidden=!open;
    toggle.setAttribute('aria-expanded',String(open));
    toggle.textContent=open?'내용 접기':detailLabel;
  }});
  if(toggle)toggle.setAttribute('aria-expanded','false');
  const action = ['fix','blocked'].includes(t.state) && onPrimaryFix ? button('보완하기',{grade:'secondary',onClick:onPrimaryFix}) : toggle;
  // Required choices and prerequisite effects remain visible. Detailed registration
  // and change values are disclosed only when the user wants to inspect them.
  const opLabel = operation === 'CREATE' ? '신규 등록' : t.priceScope ? '금액 수정' : operationName(operation);
  const element=el('article',{class:'ui-card review-card','data-review-state':t.state},
    el('div',{class:'review-card__row'},
      el('label',{class:'review-card__name'},box,el('h2',{},title?`${name} · ${title}`:name)),
      el('span',{class:'review-card__operation'},opLabel),
      el('span',{class:`ui-badge ui-badge--${badge[0]}`},badge[1]),
      el('div',{class:'review-card__action'},action)),
    correctionSummary.length > 0 && el('details',{class:'review-card__correction-list',open:correctionSummary.length<=4},
      el('summary',{},`보완할 입력 ${correctionSummary.length}개`),
      el('ul',{class:'review-card__corrections','aria-label':'보완할 입력'},...correctionSummary.map(name=>el('li',{},name)))),
    operation === 'DELETE' && effects,
    t.state === 'blocked' && problems,
    t.state === 'blocked' && guidance,
    !t.priceScope && t.state==='no_change' && el('div',{class:'ui-alert'},el('strong',{},'변경할 내용이 없습니다.'),el('p',{},'승인 또는 외부 저장을 실행하지 않습니다.')),
    t.priceScope && t.state==='no_change' && el('div',{class:'ui-alert'},el('strong',{},'외부 금액과 저장된 레슨 금액이 모두 '+t.values[0][1]+'입니다.'),el('p',{},'변경할 내용이 없어 승인 또는 외부 저장을 실행하지 않습니다.')),
    extra,
    action===toggle && details);
  return { element, box };
}

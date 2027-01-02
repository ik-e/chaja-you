import { priceOnly } from '../../core/work-targets.js';
import { currentResolution, readResult, retryTargets } from '../../core/work-results.js';
import { button } from '../button.js';
import { el } from '../dom.js';
import { listingLink } from '../platform/listings.js';
import { facts } from './frame.js';
import { statusIndicatorLine } from '../progress.js';

const LOOK = { CREATE: ['플랫폼 목록 조회', '중복 등록을 막기 위해 다시 등록하지 않습니다. 목록에서 등록물을 찾으면 이 레슨에 연결할 수 있습니다. 방금 올렸다면 아직 표시되지 않았을 수 있습니다.'], UPDATE: ['등록물 상세 조회', '두 번 처리되지 않게 다시 수정하지 않습니다. 등록물을 조회해 지금 상태를 확인해 주세요.'], DELETE: ['등록물 상세 조회', '두 번 처리되지 않게 다시 삭제하지 않습니다. 등록물을 조회해 아직 있는지 확인해 주세요.'] };

/** 결과 카드들(계획안 8.7). fresh면 카드가 한 번만 차례로 나타난다. 다시 준비는 반영되지 않은 것이 확인된 대상에만 있고, 여럿이면 버튼 하나로 묶는다. */
export function resultCards({ results, currentChecks = [], operation, nameOf, titleOf, onRetry, onLook, fresh = false }) {
  const rows = results.map((r) => ({ r, ...readResult(r, operation), name: nameOf(r.platform_id), lesson: titleOf(r.lesson_id),
    current: currentChecks.find((c) => c.lesson_id === r.lesson_id && c.platform_id === r.platform_id && c.url === r.url),
    resolution: currentResolution(r, currentChecks, operation) })); const again = rows.filter((x) => x.next === 'retry'); const single = rows.length === 1;
  const retry = again.length > 0 && button(`이 ${again.length}건 다시 준비`, { grade: 'tertiary', onClick: () => onRetry(retryTargets(results, operation)) }); const [lookLabel, lookNote] = LOOK[operation];
  const card = (x) => {
    const action = x.resolution ? null : x.next === 'look' ? [x.r.url && listingLink(x.r.url), button(lookLabel, { grade: 'tertiary', onClick: () => onLook(x.r.platform_id, operation === 'CREATE' ? null : x.r.lesson_id) })] : x.next === 'retry' ? again.length === 1 && retry : operation !== 'DELETE' && x.r.url && listingLink(x.r.url);
    const displayTitle = x.resolution ? '현재 삭제 상태 확인 · 연결 정리 완료' : x.title;
    const displayTone = x.resolution ? 'ok' : x.tone;
    const indicatorState=displayTone==='ok'?'done':displayTone==='warn'?'unconfirmed':'failed';
    const big = single && displayTone !== 'idle' && el('div', { class: `verdict verdict--${displayTone === 'ok' ? 'ok' : 'unknown'}` }, statusIndicatorLine('',indicatorState,displayTitle), el('span', {}, x.resolution ? '이후 외부 조회로 등록물이 없음을 확인했습니다.' : x.tone === 'ok' ? '플랫폼 반영과 올리오 기록을 확인했습니다.' : '아래 내용을 보고 직접 확인해 주세요.'));
    const check = x.current;
    const latest = check && el('section', { class: `ui-alert ui-alert--${check.presence === 'unknown' ? 'warn' : 'info'}` },
      el('div', {}, el('strong', {}, '이후 조회한 현재 상태: ' + ({ present: '등록물 존재', not_found: '플랫폼에 등록물 없음', unknown: '현재도 확인 못함' }[check.presence] ?? '확인 필요')),
        el('p', { class: 'ui-sub' }, new Date(check.observed_at).toLocaleString('ko-KR') + (check.reconciled ? ' · 올리오 연결 정보도 정리됨' : check.presence === 'not_found' ? ' · 외부 존재 여부만 확인됨' : '')),
        el('p', { class: 'ui-sub' }, '위의 최초 업무 결과는 당시 증거를 나타내며, 이후 조회 결과와 구분합니다.')));
    return el('article', { class: `ui-card result-card ${fresh ? 'is-new' : ''}` }, big, el('div', { class: 'ui-row' }, el('h2', {}, `${x.name} · ${x.lesson}${priceOnly(x.r)?' · 금액만 수정':''}`), !big && el('div', { class: `ui-badge ui-badge--${displayTone} work-result-indicator` }, statusIndicatorLine('',indicatorState,displayTitle)), el('span', { class: 'ui-push' }), action),
      x.resolution && el('p', { class: 'ui-sub' }, '최초 업무 결과 (응답 미확인)'),
      el('dl', { class: 'facts' }, facts(x.facts)), x.guidance && !x.resolution && el('p', { class: 'ui-sub' }, x.guidance), latest, x.next === 'look' && !check?.reconciled && el('p', { class: 'ui-sub' }, lookNote), x.retired && el('p', { class: 'ui-sub' }, '연결된 등록물이 이것뿐이어서 레슨도 올리오에서 함께 삭제했습니다.'));
  };
  return [again.length > 1 && el('div', { class: 'ui-alert' }, el('span', {}, `반영되지 않은 ${again.length}건을 한 번에 다시 준비할 수 있습니다. 반영됐거나 반영 여부를 모르는 대상은 넣지 않습니다.`), retry), ...rows.map(card)].filter(Boolean);
}

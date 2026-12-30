import { readResult, retryTargets } from '../../core/work-results.js';
import { button } from '../button.js';
import { el } from '../dom.js';
import { listingLink } from '../platform/listings.js';
import { facts } from './frame.js';

const LOOK = { CREATE: ['플랫폼 목록 조회', '중복 등록을 막기 위해 다시 등록하지 않습니다. 목록에서 등록물을 찾으면 이 레슨에 연결할 수 있습니다. 방금 올렸다면 아직 표시되지 않았을 수 있습니다.'], UPDATE: ['등록물 조회', '두 번 처리되지 않게 다시 수정하지 않습니다. 등록물을 조회해 지금 상태를 확인해 주세요.'], DELETE: ['등록물 조회', '두 번 처리되지 않게 다시 삭제하지 않습니다. 등록물을 조회해 아직 있는지 확인해 주세요.'] };

/** 결과 카드들(계획안 8.7). fresh면 카드가 한 번만 차례로 나타난다. 다시 준비는 반영되지 않은 것이 확인된 대상에만 있고, 여럿이면 버튼 하나로 묶는다. */
export function resultCards({ results, operation, nameOf, titleOf, onRetry, onLook, fresh = false }) {
  const rows = results.map((r) => ({ r, ...readResult(r, operation), name: nameOf(r.platform_id), lesson: titleOf(r.lesson_id) })); const again = rows.filter((x) => x.next === 'retry'); const single = rows.length === 1;
  const retry = again.length > 0 && button(`이 ${again.length}건 다시 준비`, { grade: 'tertiary', onClick: () => onRetry(retryTargets(results, operation)) }); const [lookLabel, lookNote] = LOOK[operation];
  const card = (x) => {
    const action = x.next === 'look' ? [x.r.url && listingLink(x.r.url), button(lookLabel, { grade: 'tertiary', onClick: () => onLook(x.r.platform_id) })] : x.next === 'retry' ? again.length === 1 && retry : operation !== 'DELETE' && x.r.url && listingLink(x.r.url);
    const big = single && x.tone !== 'idle' && el('div', { class: `verdict verdict--${x.tone === 'ok' ? 'ok' : 'unknown'}` }, el('strong', {}, x.title), el('span', {}, x.tone === 'ok' ? '플랫폼 반영과 차자유 기록을 확인했습니다.' : '아래 내용을 보고 직접 확인해 주세요.'));
    return el('article', { class: `ui-card result-card ${fresh ? 'is-new' : ''}` }, big, el('div', { class: 'ui-row' }, el('h2', {}, `${x.name} · ${x.lesson}`), !big && el('span', { class: `ui-badge ui-badge--${x.tone}` }, x.title), el('span', { class: 'ui-push' }), action),
      el('dl', { class: 'facts' }, facts(x.facts)), x.next === 'look' && el('p', { class: 'ui-sub' }, lookNote), x.retired && el('p', { class: 'ui-sub' }, '연결된 등록물이 이것뿐이어서 레슨도 차자유에서 함께 삭제했습니다.'));
  };
  return [again.length > 1 && el('div', { class: 'ui-alert' }, el('span', {}, `반영되지 않은 ${again.length}건을 한 번에 다시 준비할 수 있습니다. 반영됐거나 반영 여부를 모르는 대상은 넣지 않습니다.`), retry), ...rows.map(card)].filter(Boolean);
}

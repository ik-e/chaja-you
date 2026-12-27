import { idsOf, operationName } from './work-targets.js';

const LOST = '플랫폼에는 반영됐지만 차자유 기록에 남기지 못했습니다';
const EXTERNAL = { confirmed: '확인됨', failed: '반영되지 않음', not_reached: '시작 전에 멈춤', unknown: '확인 못함' };
const RECORD = { confirmed: '저장됨', not_required: '바꾸지 않음', failed: '저장하지 못함', unknown: '확인 못함' };

/**
 * 결과 하나의 문구와 다음 행동(계획안 8.7). next: retry(다시 준비) | look(조회로 확인) | null
 * 이미 반영됐거나 반영 여부를 모르는 대상은 retry가 되지 않는다. 다시 실행하면 두 번 올라갈 수 있다.
 */
export function readResult(r, operation) {
  const verdict = () => {
    if (r.external_effect === 'not_reached') return ['시작하지 못했습니다', 'idle', 'retry'];
    if (r.external_effect === 'failed') return ['반영되지 않았습니다', 'idle', 'retry'];
    if (r.external_effect !== 'confirmed') return ['반영됐는지 확인하지 못했습니다', 'warn', 'look'];
    if (r.error?.code === 'APPLIED_VALUE_MISMATCH') return ['플랫폼에 반영된 값이 승인한 값과 다릅니다', 'warn', 'look'];
    return ['confirmed', 'not_required'].includes(r.applied_update) ? [`${operationName(operation)}했습니다`, 'ok', null] : [LOST, 'warn', 'look'];
  };
  const [title, tone, next] = verdict();
  return { title, tone, next, retired: r.effects.includes('LESSON_RETIRE'), facts: [['플랫폼 반영', EXTERNAL[r.external_effect]], ['차자유 기록', RECORD[r.applied_update]], ...(r.error ? [['이유', r.error.message]] : [])] };
}
/** A subsequent exact read can resolve the current state, not the old write verdict. */
export function currentResolution(result, checks, operation) {
  const c = checks.find((x) => x.lesson_id === result.lesson_id && x.platform_id === result.platform_id && x.url === result.url);
  return operation === 'DELETE' && result.external_effect === 'unknown' && c?.presence === 'not_found' && c.reconciled === true ? c : null;
}
export function currentSummaryText(results, operation, checks = []) {
  const resolved = results.filter((r) => currentResolution(r, checks, operation)).length;
  if (!resolved) return summaryText(results, operation) + (checks.length ? ` · 후속 조회 ${checks.length}건` : '');
  const remaining = results.filter((r) => !currentResolution(r, checks, operation));
  return remaining.length === 0 ? `${results.length}건 중 ${resolved}건 현재 삭제 상태 확인·연결 정리 완료` :
    `${resolved}건 현재 상태 정리 완료 · 나머지 ${summaryText(remaining, operation)}`;
}
export const retryTargets = (results, operation) => results.filter((r) => readResult(r, operation).next === 'retry').map(idsOf);
export function summaryText(results, operation) {
  const tones = results.map((r) => readResult(r, operation).tone); const count = (tone) => tones.filter((t) => t === tone).length;
  return `${results.length}건 중 ${[[count('ok'), `${operationName(operation)} 완료`], [count('warn'), '확인 필요'], [count('idle'), '반영 안 됨']].filter(([n]) => n > 0).map(([n, text]) => `${n}건 ${text}`).join(', ')}`;
}

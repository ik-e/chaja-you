import { idsOf, operationName } from './work-targets.js';

const LOST = '플랫폼에는 반영됐지만 차자유 기록에 남기지 못했습니다';
const EXTERNAL = { confirmed: '확인됨', failed: '반영되지 않음', not_reached: '시작 전에 멈춤', unknown: '확인 못함' };
const RECORD = { confirmed: '저장됨', not_required: '바꾸지 않음', failed: '저장하지 못함', unknown: '확인 못함' };

// W04's diagnostic is a bounded server classification, not proof of a specific
// network fault or external effect. Display it separately from the effect verdict.
const STAGES = {
  browser_creation: '브라우저 실행 및 작업 경로 준비', page_access: '외부 페이지 접근',
  input_element_check: '입력 화면 확인', input: '값 입력 및 입력 확인',
  save: '임시저장 및 저장 후 확인', unknown: '중단 지점 확인 못함',
};
const REASONS = {
  platform_unreachable: '플랫폼에 접근하거나 작업 경로를 준비하지 못했습니다.',
  page_unavailable: '필요한 플랫폼 페이지를 열지 못했습니다.',
  access_unknown: '플랫폼 접근 가능 여부를 확인하지 못했습니다.',
  access_unavailable: '현재 조건에서 플랫폼에 접근할 수 없습니다.',
  auth_required: '외부 플랫폼 로그인이 필요합니다.',
  precondition_failed: '실행 직전 조건을 다시 확인하는 과정에서 중단했습니다.',
  structure_changed: '등록 화면 또는 입력 요소가 확인한 구조와 일치하지 않습니다.',
  input_unavailable: '승인된 값을 입력하거나 읽어서 확인하지 못했습니다.',
  response_lost: '외부 입력 또는 저장 과정의 응답·확인 증거를 얻지 못했습니다.',
  save_unconfirmed: '저장 결과를 확정하지 못했습니다.',
  current_values_match_effect_unknown: '편집 화면의 현재 값은 승인값과 일치하지만, 이번 업무가 반영한 것인지는 확인하지 못했습니다.',
  approved_file_loader_unavailable: '등록에 필요한 자료를 가져오지 못했습니다.',
  reference_version_mismatch: '준비 검사 당시의 플랫폼 기준과 현재 기준이 일치하지 않습니다.',
  platform_not_supported: '현재 해당 플랫폼 작업을 지원하지 않습니다.',
  purpose_not_writable: '현재 이 작업을 외부 플랫폼에서 실행할 수 없습니다.',
  browser_write_disabled: '현재 외부 플랫폼 작업 실행이 비활성화되어 있습니다.',
  worker_failure: '외부 업무 처리 중 문제가 발생했습니다.',
  worker_unavailable: '외부 업무 실행기를 사용할 수 없었습니다.',
};
const referenceReason = (code) => typeof code === 'string' && (code.startsWith('reference_') || code.startsWith('approved_') || code === 'required_create_input_missing');
export function executionDetails(r) {
  const d = r.execution_diagnostic;
  if (!d || typeof d !== 'object') return [];
  const stage = Object.hasOwn(STAGES, d.stage) ? STAGES[d.stage] : STAGES.unknown;
  const reason = Object.hasOwn(REASONS, d.reason_code) ? REASONS[d.reason_code] : referenceReason(d.reason_code) ? '승인한 값 또는 플랫폼 입력 경로를 재확인하지 못했습니다.' : '정확한 중단 원인을 확인하지 못했습니다.';
  return [['중단 단계', stage], ['확인된 사유', reason]];
}
function nextGuidance(r, next) {
  if (next === 'look' && r.execution_diagnostic?.reason_code === 'current_values_match_effect_unknown') return '현재 값 일치는 확인되었지만 이전 작업이 반영됐다고 단정하지 않습니다. 다시 실행하지 마세요.';
  if (next === 'look') return r.external_effect === 'unknown'
    ? '외부 등록물의 현재 상태를 먼저 조회하세요. 이전 작업을 다시 실행하지 않습니다.'
    : '현재 외부 상태와 차자유 기록을 확인하세요.';
  if (next !== 'retry') return null;
  const code = r.execution_diagnostic?.reason_code;
  if (code === 'auth_required' || r.error?.code === 'EXTERNAL_AUTH_REQUIRED') return '외부 플랫폼에 로그인한 뒤 다시 준비 검사하세요.';
  if (code === 'approved_file_loader_unavailable') return '레슨에 첨부한 자료를 확인한 뒤 다시 준비 검사하세요.';
  if (referenceReason(code) || code === 'structure_changed') return '플랫폼 화면과 등록 조건을 다시 확인한 뒤 준비 검사하세요.';
  if (code === 'browser_write_disabled' || code === 'purpose_not_writable' || code === 'platform_not_supported') return '지원 상태가 바뀌기 전에는 다시 실행하지 마세요.';
  return '현재 플랫폼 상태와 레슨 입력을 확인한 뒤 다시 준비 검사하세요.';
}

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
  return { title, tone, next, guidance: r.execution_diagnostic || r.error?.code === 'EXTERNAL_AUTH_REQUIRED' ? nextGuidance(r, next) : null, retired: r.effects.includes('LESSON_RETIRE'), facts: [['플랫폼 반영', EXTERNAL[r.external_effect]], ['차자유 기록', RECORD[r.applied_update]], ...(r.error ? [['이유', r.error.message]] : []), ...executionDetails(r)] };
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

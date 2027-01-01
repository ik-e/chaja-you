import assert from 'node:assert/strict';
import test from 'node:test';
import { currentResolution, currentSummaryText, readResult, retryTargets, summaryText } from '../../src/core/work-results.js';
import { uuid } from '../support/sample-lessons.mjs';

const result = (external_effect, applied_update, code, more) => ({ lesson_id: uuid(1), platform_id: 1, external_effect, applied_update, effects: [], ...(code ? { error: { code, message: '서버 이유' } } : {}), ...more });

test('결과 조합마다 문구와 다음 행동이 하나로 정해진다', () => {
  const rows = [
    [['confirmed', 'confirmed'], 'CREATE', '등록했습니다', 'ok', null], [['confirmed', 'confirmed'], 'UPDATE', '수정했습니다', 'ok', null], [['confirmed', 'not_required'], 'DELETE', '삭제했습니다', 'ok', null],
    [['confirmed', 'failed', 'APPLIED_UPDATE_FAILED'], 'CREATE', '플랫폼에는 반영됐지만 올리오 기록에 남기지 못했습니다', 'warn', 'look'], [['confirmed', 'unknown', 'APPLIED_VALUE_UNCONFIRMED'], 'UPDATE', '플랫폼에는 반영됐지만 올리오 기록에 남기지 못했습니다', 'warn', 'look'],
    [['confirmed', 'failed', 'APPLIED_VALUE_MISMATCH'], 'CREATE', '플랫폼에 반영된 값이 승인한 값과 다릅니다', 'warn', 'look'], [['unknown', 'not_required', 'EXTERNAL_EFFECT_UNKNOWN'], 'CREATE', '반영됐는지 확인하지 못했습니다', 'warn', 'look'],
    [['not_reached', 'not_required', 'EXTERNAL_AUTH_REQUIRED'], 'CREATE', '시작하지 못했습니다', 'idle', 'retry'], [['failed', 'not_required', 'EXTERNAL_EFFECT_FAILED'], 'DELETE', '반영되지 않았습니다', 'idle', 'retry'],
  ];
  for (const [args, operation, title, tone, next] of rows) { const r = readResult(result(...args), operation); assert.deepEqual([r.title, r.tone, r.next], [title, tone, next], args.join('/')); }
});
test('반영 여부를 모르거나 이미 반영된 대상은 절대 다시 준비하지 않는다', () => {
  const all = ['confirmed', 'failed', 'not_reached', 'unknown'].flatMap((e) => (e === 'confirmed' ? ['confirmed', 'not_required', 'failed', 'unknown'] : ['not_required']).map((a, i) => ({ ...result(e, a, 'X'), platform_id: i + 1 })));
  assert.deepEqual(all.filter((r) => readResult(r, 'CREATE').next === 'retry').map((r) => r.external_effect), ['failed', 'not_reached']); assert.equal(retryTargets(all, 'CREATE').length, 2); assert.deepEqual(retryTargets([result('not_reached', 'not_required', 'X')], 'CREATE'), [{ lesson_id: uuid(1), platform_id: 1 }]);
});
test('플랫폼 반영과 올리오 기록을 두 줄로 나눈다', () => {
  const lines = (r) => readResult(r, 'CREATE').facts; assert.deepEqual(lines(result('confirmed', 'confirmed')), [['플랫폼 반영', '확인됨'], ['올리오 기록', '저장됨']]); assert.deepEqual(lines(result('unknown', 'not_required', 'X')), [['플랫폼 반영', '확인 못함'], ['올리오 기록', '바꾸지 않음'], ['이유', '서버 이유']]);
  assert.deepEqual(lines(result('not_reached', 'not_required', 'X')), [['플랫폼 반영', '시작 전에 멈춤'], ['올리오 기록', '바꾸지 않음'], ['이유', '서버 이유']]); assert.equal(lines(result('confirmed', 'failed', 'X'))[1][1], '저장하지 못함'); assert.equal(lines(result('confirmed', 'unknown', 'X'))[1][1], '확인 못함');
  assert.equal(readResult(result('confirmed', 'confirmed', null, { effects: ['EXTERNAL_DELETE', 'LESSON_RETIRE'] }), 'DELETE').retired, true);
});
test('한 줄 요약은 끝난 것, 확인할 것, 못 한 것을 센다', () => {
  assert.equal(summaryText([result('confirmed', 'confirmed'), result('unknown', 'not_required', 'X'), result('not_reached', 'not_required', 'X')], 'CREATE'), '3건 중 1건 등록 완료, 1건 확인 필요, 1건 반영 안 됨'); assert.equal(summaryText([result('confirmed', 'confirmed')], 'UPDATE'), '1건 중 1건 수정 완료');
});

test('이후 확인된 삭제 정합화는 현재 완료를 보여주되 과거 UNKNOWN과 재시도 금지를 유지한다', () => {
  const r = result('unknown', 'not_required', 'X', { url: 'https://platform.invalid/test/1' });
  const c = { lesson_id: r.lesson_id, platform_id: r.platform_id, url: r.url, presence: 'not_found', reconciled: true };
  assert.match(currentSummaryText([r], 'DELETE', [c]), /현재 삭제 상태 확인·연결 정리 완료/);
  assert.equal(readResult(r, 'DELETE').tone, 'warn');
  assert.equal(retryTargets([r], 'DELETE').length, 0);
  assert.equal(currentResolution(r, [{ ...c, url: 'https://platform.invalid/test/2' }], 'DELETE'), null);
  assert.equal(currentResolution(r, [{ ...c, reconciled: false }], 'DELETE'), null);
  assert.equal(currentResolution(r, [c], 'CREATE'), null);
});

test('QA #781 브라우저 경로 중단은 확인된 단계와 사유를 설명하고 실제 네트워크 장애로 단정하지 않는다', () => {
  const r = result('not_reached', 'not_required', 'EXTERNAL_EFFECT_NOT_REACHED', { execution_diagnostic: { stage: 'browser_creation', reason_code: 'platform_unreachable' } });
  const v = readResult(r, 'UPDATE');
  assert.equal(v.next, 'retry');
  assert.deepEqual(v.facts.slice(-2), [['중단 단계', '브라우저 실행 및 작업 경로 준비'], ['확인된 사유', '플랫폼에 접근하거나 작업 경로를 준비하지 못했습니다.']]);
  assert.match(v.guidance, /다시 준비 검사/);
});
test('QA #866 저장 불확실 진단은 상세 조회를 안내하고 승인 재실행을 절대로 노출하지 않는다', () => {
  const r = result('unknown', 'not_required', 'EXTERNAL_EFFECT_UNKNOWN', { execution_diagnostic: { stage: 'save', reason_code: 'response_lost' } });
  const v = readResult(r, 'UPDATE');
  assert.equal(v.next, 'look'); assert.equal(retryTargets([r], 'UPDATE').length, 0);
  assert.deepEqual(v.facts.slice(-2), [['중단 단계', '임시저장 및 저장 후 확인'], ['확인된 사유', '외부 입력 또는 저장 과정의 응답·확인 증거를 얻지 못했습니다.']]);
  assert.match(v.guidance, /다시 실행하지 않습니다/);
  const malformed = readResult({...r, execution_diagnostic:{stage:'constructor',reason_code:'https://secret.invalid'}} ,'UPDATE');
  assert.deepEqual(malformed.facts.slice(-2), [['중단 단계','중단 지점 확인 못함'],['확인된 사유','정확한 중단 원인을 확인하지 못했습니다.']]);
});


test('현재 값 일치와 과거 업무 효과 미확인을 분리해 표시한다', () => {
  const r = result('unknown', 'not_required', 'EXTERNAL_EFFECT_UNKNOWN', { execution_diagnostic: { stage: 'save', reason_code: 'current_values_match_effect_unknown' } });
  const v = readResult(r, 'UPDATE');
  assert.equal(v.tone, 'warn'); assert.equal(v.next, 'look');
  assert.match(v.facts.at(-1)[1], /현재 값은 승인값과 일치하지만/);
  assert.match(v.guidance, /다시 실행하지 마세요/);
  assert.equal(retryTargets([r], 'UPDATE').length, 0);
});

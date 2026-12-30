import assert from 'node:assert/strict';
import test from 'node:test';
import {accessFailure, accessFailureView, readSupportLock, LOCAL_LOOKUP_COOLDOWN_MS} from '../../src/core/lookup-failure.js';
const now = Date.parse('2026-12-30T00:00:00.000Z');
const failure = reason_code => ({code: reason_code.startsWith('read_support') ? 'OBSERVATION_BLOCKED' : 'OBSERVATION_UNKNOWN', reason_code});
test('QA 후보와 실제 READ 지원을 구분한다', () => {
  for (const read of ['unverified','unsupported',undefined]) assert.ok(readSupportLock({qa_enabled:true,operations:{READ:read}}));
  assert.equal(readSupportLock({qa_enabled:true,operations:{READ:'supported'}}),null);
});
test('429만 자체 최소 5분 동안 차단하고 서버 Retry-After를 만들어내지 않는다', () => {
  const value = accessFailure({...failure('http_429'),retry_after_seconds:1},'detail',now);
  assert.equal(value.retryNotBefore,now+LOCAL_LOOKUP_COOLDOWN_MS);
  assert.equal(accessFailureView(value,now).wait,300000);
  assert.equal(accessFailureView(value,now+299999).wait,1);
  assert.equal(accessFailureView(value,now+300000).wait,0);
  assert.match(accessFailureView(value,now).label,/상세 요청 제한/);
  assert.match(accessFailureView(value,now).note,/플랫폼의 실제 제한 시간은 확인되지/);
});
test('403·조회 지원 오류는 구체 원인을 표시하되 시간 제한을 부과하지 않는다', () => {
  for (const reason of ['http_403','read_support_unverified','read_support_unsupported']) {
    const value=accessFailure(failure(reason),'list',now);
    assert.equal(value.retryNotBefore,null); assert.equal(accessFailureView(value,now).wait,0);
    assert.doesNotMatch(accessFailureView(value,now).label,/로그인 필요/);
  }
});
test('실제 로그인 필요, 일반 오류, 임의 reason은 접근 제한으로 오분류하지 않는다', () => {
  assert.equal(accessFailure({code:'EXTERNAL_AUTH_REQUIRED',reason_code:'http_429'},'list',now),null);
  assert.equal(accessFailure({code:'OBSERVATION_UNKNOWN'},'list',now),null);
  assert.equal(accessFailure({code:'OBSERVATION_UNKNOWN',reason_code:'__proto__'},'list',now),null);
  assert.equal(accessFailureView({reason:'__proto__'},now),null);
});

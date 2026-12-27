import assert from 'node:assert/strict';
import test from 'node:test';
import { FILTERS, filterLessons, lessonLines } from '../../src/core/lesson-list.js';
import { FIELDS, checkedAt, failureOf, fieldText } from '../../src/core/observation.js';
import { groupListings, lastChecked, platformState } from '../../src/core/platform-list.js';
import { parseRoute, platformIdOf } from '../../src/core/routes.js';
import { applied, lesson, sampleLessons, short, uuid, watch } from '../support/sample-lessons.mjs';

const at = (time) => `2026-12-22T${time}:00Z`; const NOW = new Date(at('09:00'));
const ERROR = { code: 'OBSERVATION_UNKNOWN', message: '외부 조회 결과를 확인할 수 없습니다.' };
const present = (value, time, more) => ({ state: 'present', value, observed_at: at(time), ...more });

test('관측 4필드는 서버 값을 정해진 말로만 바꾼다', () => {
  assert.deepEqual(FIELDS.map(([, name]) => name), ['등록', '노출', '심사', '수강 요청']);
  assert.deepEqual([present('심사중', '01:00'), { state: 'absent' }, { state: 'not_applicable' }, { state: 'unsupported' }, { state: 'unknown' }].map((f) => fieldText('review', f)), ['심사중', '없음', '해당 없음', '확인할 수 없는 항목', '확인하지 못함']);
  assert.equal(fieldText('student_requests', present(0, '01:00')), '0건'); assert.equal(fieldText('student_requests', present(1200, '01:00')), '1,200건');
});
test('실패 뒤에 다시 확인했으면 지난 실패를 최근 실패로 표시하지 않는다', () => {
  const failed = watch(1, { review: present('심사중', '01:00'), error: ERROR, attempted_at: at('02:00') });
  assert.equal(checkedAt(failed), at('01:00')); assert.deepEqual(failureOf(failed), { at: at('02:00'), partial: false });
  assert.equal(failureOf({ ...failed, student_requests: present(1, '03:00') }), null); assert.equal(failureOf(watch(1)), null); assert.equal(checkedAt(watch(1)), null);
  assert.deepEqual(failureOf(watch(1, { error: { ...ERROR, code: 'OBSERVATION_PARTIAL' }, attempted_at: at('02:00') })), { at: at('02:00'), partial: true });
  // 시간대 표기가 달라도 시각으로 비교한다.
  assert.equal(failureOf(watch(1, { review: { ...present('x', '01:00'), observed_at: '2026-12-22T11:30:00+09:00' }, error: ERROR, attempted_at: at('02:00') })), null);
  const row = { lesson_id: uuid(1), title: 'x', snapshots: ['latest', 'applied'], observations: [{ ...failed, student_requests: present(1, '03:00') }] };
  assert.doesNotMatch(lessonLines(row, new Map([[1, '크몽']]), NOW).news, /실패/); assert.equal(filterLessons([row], { filter: FILTERS[1].id, query: '' }).length, 0);
});
test('등록물은 플랫폼별로 묶고 주소가 같은 관측만 붙인다', () => {
  const groups = groupListings(sampleLessons());
  assert.deepEqual(groups.get(1).map((x) => [x.lessonId, x.title, x.lessonTitle, x.hasLatest]), [[uuid(1), '힙합 기초 크몽판', '힙합 기초 1:1 레슨', true], [uuid(5), '보컬 코칭', '보컬 코칭', false]]);
  assert.equal(groups.get(1)[0].observation.review.value, '심사중'); assert.equal(groups.get(2).length, 1); assert.equal(groups.get(3), undefined);
  const other = groupListings([lesson(7, { applied: [applied(1, {})], observations: [{ ...watch(1), url: 'https://platform1.mock.example/items/2' }] })]).get(1)[0];
  assert.equal(other.observation, null); assert.equal(other.title, null);
});
test('플랫폼 상태: 등록 확인됨, 확인 필요, 조회 전을 나누고 없다고 단정하지 않는다', () => {
  const list = (...observations) => groupListings(observations.map((o, i) => lesson(i + 1, { applied: [applied(1, short('x'))], observations: o ? [o] : [] }))).get(1); const of = (l, more) => { const { kind, line } = platformState(l, { now: NOW, ...more }); return `${kind}: ${line}`; };
  const ok = watch(1, { review: present('승인', '01:20') }); const failed = watch(1, { error: ERROR, attempted_at: at('05:10') });
  assert.match(of(list(ok, ok)), /^ok: 등록 기록 2건 · 마지막 확인 \d\d:\d\d$/); assert.match(of(list(ok, failed)), /^check: 등록물 2건 가운데 1건을 확인하지 못했어요\. 마지막 확인 시도 \d\d:\d\d$/); assert.match(of(list(failed, failed)), /^check: 조회에 실패해 등록 여부를 확인하지 못했어요\. 전에 연결한 등록물 2건 · 마지막 확인 시도 \d\d:\d\d$/);
  assert.match(of([], { failedAt: at('05:10') }), /^check: 조회에 실패해 등록 여부를 확인하지 못했어요\. 마지막 확인 시도 \d\d:\d\d$/); assert.equal(of([]), 'before: 확인한 기록이 없어요.'); assert.match(of(list(null)), /^before: 연결된 등록물 1건/);
  assert.match(of([], { looked: { count: 3, partial: false } }), /^ok: 등록물 3건 · 방금/); assert.match(of([], { looked: { count: 3, partial: true } }), /^check: 등록물 3건을 찾았지만 일부를/); assert.match(of([], { looked: { count: 0, partial: false } }), /^empty: /); assert.match(of([], { looked: { count: 0, partial: true } }), /^check: /);
  assert.equal(lastChecked(list(ok, watch(1, { review: present('x', '03:00') }))), at('03:00')); assert.equal(lastChecked(list(null)), null);
});
test('플랫폼 주소는 양의 정수만 받는다', () => {
  assert.equal(parseRoute('#/platforms/3'), 'platform'); assert.equal(platformIdOf('#/platforms/3'), 3); assert.equal(platformIdOf('#/platforms'), null);
  for (const h of ['#/platforms/0', '#/platforms/-1', '#/platforms/1/x', '#/platforms/99999999999999999999', '#/platforms/a']) { assert.equal(parseRoute(h), 'entry', h); assert.equal(platformIdOf(h), null); }
});

test('정확한 외부 삭제 관측은 연결 기록과 실제 등록 상태를 구별한다', () => {
  const gone = watch(1, { registration_status: { state: 'absent', observed_at: at('03:00') } });
  const row = lesson(1, { applied: [applied(1, short('x'))], observations: [gone] });
  const groups = groupListings([row]);
  assert.equal(platformState(groups.get(1), { now: NOW }).kind, 'check');
  assert.match(platformState(groups.get(1), { now: NOW }).line, /외부에 없는 등록물 1건/);
  const summary = { lesson_id: uuid(1), title: 'x', snapshots: ['latest', 'applied'], observations: [gone] };
  assert.match(lessonLines(summary, new Map([[1, '크몽']]), NOW).news, /등록물 없음/);
  assert.equal(filterLessons([summary], { filter: 'check', query: '' }).length, 1);
});
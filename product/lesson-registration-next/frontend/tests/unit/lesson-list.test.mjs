import assert from 'node:assert/strict';
import test from 'node:test';
import { FILTERS, filterLessons, lessonLines, titleOf } from '../../src/core/lesson-list.js';
import { lessonIdOf, parseRoute } from '../../src/core/routes.js';
import { sampleLessons, summaryOf, uuid } from '../support/sample-lessons.mjs';

const list = sampleLessons().map(summaryOf); const names = new Map([[1, '크몽'], [2, '탈잉'], [3, '숨고']]); const NOW = new Date('2026-12-22T09:00:00Z');
test('목록은 저장본과 플랫폼 소식을 두 줄로 줄인다', () => {
  const lines = list.map((l) => lessonLines(l, names, NOW)); assert.deepEqual(lines.map((l) => l.saved), ['저장함 · 작성 중 · 등록 기록 있음', '저장함', '작성 중인 내용만 있음', '작성 중인 내용만 있음', '크몽에 올린 내용만 있음']); assert.equal(lines[0].news, '크몽 심사중 · 탈잉 요청 2건'); assert.match(lines[1].news, /^숨고 최근 조회 실패 \d\d:\d\d$/); assert.match(lessonLines(list[1], names, new Date('2026-12-25T00:00:00Z')).news, /실패 12\/22 \d\d:\d\d$/); assert.equal(lines[2].news, ''); assert.deepEqual(lines.map((l) => l.changed), [true, false, false, false, false]); assert.equal(titleOf(list[3]), '(제목 없는 레슨)'); assert.match(lessonLines(list[1], new Map(), NOW).news, /^플랫폼 3/);
});
test('필터와 제목 검색', () => {
  assert.deepEqual(FILTERS.map(f=>f.id), ['all','draft']); assert.equal(filterLessons(list, {filter:'check',query:''}).length,5);
  assert.deepEqual(FILTERS.map((f) => filterLessons(list, { filter: f.id, query: '' }).length), [5, 3]); assert.deepEqual(filterLessons(list, { filter: 'all', query: ' 피아노 ' }).map((l) => l.lesson_id), [uuid(2)]); assert.equal(filterLessons(list, { filter: 'draft', query: '제목 없는' }).length, 1); assert.equal(filterLessons(list, { filter: 'all', query: '없음' }).length, 0);
});
test('레슨 주소는 정해진 모양의 번호만 받는다', () => {
  assert.equal(parseRoute(`#/lessons/${uuid(1)}`), 'lesson'); assert.equal(lessonIdOf(`#/lessons/${uuid(1)}`), uuid(1)); for (const h of ['#/lessons/1', `#/lessons/${uuid(1)}/x`, '#/lessons/../x']) { assert.equal(parseRoute(h), 'entry'); assert.equal(lessonIdOf(h), null); } assert.equal(parseRoute('#/work'), 'work');
});

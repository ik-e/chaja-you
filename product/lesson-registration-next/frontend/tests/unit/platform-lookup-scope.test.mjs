import test from 'node:test';
import assert from 'node:assert/strict';
import { lookupTargets, omittedListings, lastChecked } from '../../src/core/platform-list.js';
import { importState } from '../../src/core/import-validator.js';
const cached = [
  {lessonId:'temp',url:'https://kmong.com/gig/1003605',observation:{registration_status:{state:'present',value:'승인 전',observed_at:'2026-12-28T01:00:00Z'}}},
  {lessonId:'slow-public',url:'https://kmong.com/gig/775029',observation:{registration_status:{state:'present',value:'판매중',observed_at:'2026-12-28T02:00:00Z'}}}
];
test('86초 조회 재발 방지: 느린 연결 상세가 있어도 보통 조회는 목록 목표 하나만 만든다', () => {
  assert.deepEqual(lookupTargets(1,cached),[{platform_id:1}]);
  assert.deepEqual(lookupTargets(1,cached,'slow-public'),[{platform_id:1,lesson_id:'slow-public'}]);
  assert.equal(lookupTargets(1,cached,'unlinked'),null);
  assert.equal(lookupTargets(1,[...cached,{...cached[0],lessonId:'slow-public'}],'slow-public'),null);
});
test('부분 목록의 누락 연결은 원본 관측과 시각으로 보존하며 목록·I01 후보에 추가하지 않는다', () => {
  const fresh = [{url:cached[0].url,lesson_id:'temp',observation:cached[0].observation}];
  const remembered = omittedListings(cached,fresh);
  assert.deepEqual(remembered,[cached[1]]);
  assert.equal(lastChecked(remembered),'2026-12-28T02:00:00Z');
  assert.equal(remembered[0].missing,undefined);
  assert.equal(fresh.length,1);
  assert.equal(importState(remembered[0],'supported').can,false);
});

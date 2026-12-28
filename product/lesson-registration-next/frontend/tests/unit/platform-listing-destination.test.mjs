import assert from 'node:assert/strict';
import test from 'node:test';
import { listingDestination, listingReview } from '../../src/ui/platform/listings.js';
const url = 'https://kmong.com/gig/1003605';
const state = (value) => ({state:'present',value,observed_at:'2026-12-28T00:00:00Z'});
const observe = (value) => ({registration_status:state(value),review:{state:'unsupported'}});
test('크몽 승인 전은 동일 등록물의 편집 경로, 판매중은 공개 페이지로 표시한다', () => {
  assert.equal(listingReview(url,observe('승인 전')).value,'승인 전');
  assert.deepEqual(listingDestination(url,observe('승인 전')),{href:'https://kmong.com/my-gigs/edit/1003605',kind:'edit'});
  assert.equal(listingReview(url,observe('판매중')).value,'승인됨');
  assert.deepEqual(listingDestination(url,observe('판매중')),{href:url,kind:'listing'});
});
test('미확인, 삭제된 등록물, 비정상 URL은 추측하여 열지 않는다', () => {
  assert.equal(listingDestination(url,null),null);
  assert.equal(listingDestination(url,observe('알 수 없음')),null);
  assert.equal(listingDestination(url,{registration_status:{state:'absent'}}),null);
  assert.equal(listingDestination('javascript:alert(1)',observe('승인 전')),null);
  assert.deepEqual(listingDestination('https://example.com/item/1',observe('승인 전')),{href:'https://example.com/item/1',kind:'listing'});
});

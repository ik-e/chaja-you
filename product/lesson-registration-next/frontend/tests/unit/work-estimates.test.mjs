import assert from 'node:assert/strict';
import test from 'node:test';
import {estimateWork,estimateTotalWork} from '../../src/core/work-estimates.js';
test('platform and operation estimate is distinct, unsupported is not guessed',()=>{
  assert.equal(estimateWork('크몽','CREATE'),'약 60초');
  assert.equal(estimateWork('크몽','UPDATE'),'약 35초');
  assert.equal(estimateWork('숨고','DELETE'),'약 15초');
  assert.equal(estimateWork('프람피','CREATE'),'약 15초');
  assert.equal(estimateWork('힙합플레이야','DELETE'),'약 10초');
  assert.equal(estimateWork('뮬','CREATE'),null);
  assert.equal(estimateWork('크몽','READ'),null);
});

test('total is sum of sequential per-target estimates, never guesses missing time',()=>{
 assert.equal(estimateTotalWork(['크몽','숨고','프람피'],'CREATE'),'약 1분 35초');
 assert.equal(estimateTotalWork(['크몽','크몽'],'DELETE'),'약 40초');
 assert.equal(estimateTotalWork(['크몽','뮬'],'CREATE'),null);
 assert.equal(estimateTotalWork([],'CREATE'),null);
});

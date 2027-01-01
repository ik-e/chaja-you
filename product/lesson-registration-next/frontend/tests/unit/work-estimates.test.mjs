import assert from 'node:assert/strict';
import test from 'node:test';
import {estimateWork} from '../../src/core/work-estimates.js';
test('platform and operation estimate is distinct, unsupported is not guessed',()=>{
  assert.equal(estimateWork('크몽','CREATE'),'약 60초');
  assert.equal(estimateWork('크몽','UPDATE'),'약 35초');
  assert.equal(estimateWork('숨고','DELETE'),'약 15초');
  assert.equal(estimateWork('프람피','CREATE'),'약 15초');
  assert.equal(estimateWork('힙합플레이야','DELETE'),'약 10초');
  assert.equal(estimateWork('뮬','CREATE'),null);
  assert.equal(estimateWork('크몽','READ'),null);
});

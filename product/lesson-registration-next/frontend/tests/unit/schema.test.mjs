import assert from 'node:assert/strict';
import test from 'node:test';
import { createValidator } from '../support/schema.mjs';
import { operations, validate, openapi } from '../support/contract.mjs';

test('제품 API와 W02/W03 로그인 취소 식별자는 겹치지 않고 A 계약 경로를 따른다', () => {
  assert.equal(operations.length, 22); assert.equal(new Set(operations.map((o) => o.id)).size, 22);
  assert.equal(operations.find(o=>o.id==="W02_CANCEL").path,"/works/{work_id}/cancel-login");
  assert.equal(operations.find(o=>o.id==="W03_CANCEL_TARGET_LOGIN").path,"/works/{work_id}/targets/{goal_index}/cancel-login");
});
test('계약의 모든 스키마를 검사기가 읽을 수 있다', () => {
  const walk = (node) => {
    if (Array.isArray(node)) node.forEach(walk);
    else if (node && typeof node === 'object') { if (node.schema) for (const v of [null, 1, 'a', [], {}, [{}]]) validate(node.schema, v); Object.values(node).forEach(walk); }
  };
  assert.doesNotThrow(() => { walk(openapi.paths); for (const s of Object.values(openapi.components.schemas)) for (const v of [null, 1, 'a', [], {}, [{}]]) validate(s, v); });
});
test('틀린 값을 찾아낸다', () => {
  const v = createValidator({});
  assert.equal(v({ type: 'object', properties: { a: { type: 'boolean' } }, required: ['a'], additionalProperties: false }, { a: true }).length, 0);
  assert.equal(v({ type: 'object', properties: { a: { type: 'boolean' } }, required: ['a'], additionalProperties: false }, { b: 1 }).length, 2);
  assert.equal(v({ oneOf: [{ const: 1 }, { type: 'integer' }] }, 1).length, 1);
  assert.equal(v({ type: 'array', uniqueItems: true }, [{ a: 1 }, { a: 1 }]).length, 1);
  assert.equal(v({ if: { required: ['a'] }, then: { required: ['b'] } }, { a: 1 }).length, 1);
  assert.throws(() => v({ unknownWord: 1 }, 1), /모르는 키워드/);
});

test('maxProperties is enforced', () => { const v = createValidator({}); assert.equal(v({type:'object',maxProperties:1},{a:1}).length,0); assert.equal(v({type:'object',maxProperties:1},{a:1,b:2}).length,1); });

test('contains uses draft 2020-12 minContains/maxContains count and defaults', () => {
 const check=createValidator({});
 const schema={type:'array',contains:{const:'A'},minContains:0,maxContains:1};
 assert.deepEqual(check(schema,[]),[]); assert.deepEqual(check(schema,['A','B']),[]); assert.notEqual(check(schema,['A','A']).length,0);
 assert.notEqual(check({contains:{const:'A'}},[]).length,0);
 assert.deepEqual(check({contains:false,minContains:0,maxContains:0},['A']),[]);
 assert.notEqual(check({contains:true,minContains:2},[1]).length,0);
 assert.deepEqual(check({minContains:2},[]),[]); // ignored without contains
});

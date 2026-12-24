import assert from 'node:assert/strict';
import test from 'node:test';
import { createValidator } from '../support/schema.mjs';
import { operations, validate, openapi } from '../support/contract.mjs';

test('계약의 API는 20개이고 식별자가 겹치지 않는다', () => {
  assert.equal(operations.length, 20); assert.equal(new Set(operations.map((o) => o.id)).size, 20);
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

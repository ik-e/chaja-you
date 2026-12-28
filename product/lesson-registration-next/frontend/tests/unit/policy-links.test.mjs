import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { policyLinks } from '../../src/core/policy-links.js';

const read = (values) => (name) => values[name];
const html = (name) => readFileSync(fileURLToPath(new URL(`../../${name}`, import.meta.url)), 'utf8');
const metas = (text) => Object.fromEntries([...text.matchAll(/<meta name="([\w-]+-url)" content="([^"]*)">/g)].map((m) => [m[1], m[2]]));

test('S62 https 주소만 링크로 쓰고, 순서는 이용약관 다음 개인정보 처리방침이다', () => {
  assert.deepEqual(policyLinks(read({ 'privacy-url': 'https://policy.example/privacy', 'terms-url': ' https://policy.example/terms ' })), [{ label: '이용약관', href: 'https://policy.example/terms' }, { label: '개인정보 처리방침', href: 'https://policy.example/privacy' }]);
});
test('S62 공식 주소가 없거나 안전하지 않으면 개발용 안내 링크를 유지한다', () => {
  for (const bad of ['', undefined, null, 'http://policy.example/terms', 'javascript:alert(1)', 'data:text/html,x', '/terms', '약관']) assert.deepEqual(policyLinks(read({ 'terms-url': bad, 'privacy-url': 'https://policy.example/privacy' })), [{ label: '이용약관', href: '/src/policies/terms.html' }, { label: '개인정보 처리방침', href: 'https://policy.example/privacy' }], String(bad));
  assert.deepEqual(policyLinks(read({})).map((x) => x.href), ['/src/policies/terms.html', '/src/policies/privacy.html']);
});
test('S62 두 문서에 같은 자리가 있고, 받지 않은 주소를 저장소에 적어 두지 않는다', () => {
  for (const name of ['index.html', 'login/index.html']) assert.deepEqual(metas(html(name)), { 'terms-url': '', 'privacy-url': '' }, name);
});

test('버전 고정 배포의 개발용 링크도 동일 릴리스 절대 경로를 사용한다', () => {
  const base = new URL('https://dev.example/__releases/abc123/src/');
  assert.deepEqual(policyLinks(read({}), base).map(x => x.href), ['https://dev.example/__releases/abc123/src/policies/terms.html', 'https://dev.example/__releases/abc123/src/policies/privacy.html']);
  assert.equal(policyLinks(read({ 'terms-url': 'https://policy.example/terms' }), base)[0].href, 'https://policy.example/terms');
});

import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import test from 'node:test';
import { USER_KEYS, claimTab, keepForRetireCheck, noteLessons, sessionMark, wantsLessons } from '../../src/core/session-owner.js';

const memory = (init = {}) => { const m = new Map(Object.entries(init)); return { m, getItem: (k) => m.get(k) ?? null, remember: (k, v) => m.set(k, v), forget: (k) => m.delete(k), clear: () => m.clear() }; };
const L = (...ids) => ids.map((lesson_id) => ({ lesson_id }));
const used = (...ids) => { const s = memory(); claimTab(s, 'm1', L(...ids)); s.remember('cju.edit', 'x'); s.remember('cju.works', 'y'); return s; };

test('로그인마다 다른 표시를 쓰고 토큰은 옮기지 않는다', () => {
  const a = sessionMark('x=1; XSRF-TOKEN=token-aaaa'); assert.equal(a, sessionMark('XSRF-TOKEN=token-aaaa; y=2')); assert.notEqual(a, sessionMark('XSRF-TOKEN=token-aaab')); assert.doesNotMatch(a, /token/); assert.equal(sessionMark(''), null); assert.equal(sessionMark('XSRF-TOKEN='), null);
});
test('같은 로그인이면 목록 없이도 이어 쓴다', () => { const s = used('a'); assert.equal(claimTab(s, 'm1', null), 'same'); assert.equal(s.getItem('cju.edit'), 'x'); assert.equal(wantsLessons(s, 'm1'), false); });
test('목록을 읽지 않은 로그인이면 한 번은 읽게 한다', () => { const s = memory(); assert.equal(wantsLessons(s, 'm1'), true); assert.equal(claimTab(s, 'm1', null), 'fresh'); assert.equal(wantsLessons(s, 'm1'), true); s.remember('cju.edit', 'x'); assert.equal(claimTab(s, 'm2', L('a')), 'other'); assert.equal(wantsLessons(s, 'm2'), false); });
test('다시 로그인하면 레슨 번호가 겹칠 때만 이어 쓴다', () => {
  let s = used('a', 'b'); assert.equal(wantsLessons(s, 'm2'), true); assert.equal(claimTab(s, 'm2', L('b', 'c')), 'same'); assert.equal(s.getItem('cju.edit'), 'x'); assert.equal(claimTab(s, 'm2', null), 'same');
  for (const now of [L('z'), []]) { s = used('a'); assert.equal(claimTab(s, 'm2', now), 'other'); assert.deepEqual([...s.m.keys()], ['cju.owner']); assert.doesNotMatch(s.getItem('cju.owner'), /"a"/); }
  s = used(); assert.equal(claimTab(s, 'm2', []), 'other', '둘 다 레슨이 없으면 같은 계정인지 알 수 없다');
});
test('목록을 못 읽으면 지우지도 쓰지도 않고 미룬다', () => { const s = used('a'); assert.equal(claimTab(s, 'm2', null), 'unsure'); assert.equal(s.getItem('cju.edit'), 'x'); assert.equal(claimTab(s, 'm2', L('a')), 'same'); });
test('주인을 모르는 값과 깨진 기록은 쓰지 않는다', () => { for (const bad of [null, '{', '{}', '{"mark":1,"lessons":[]}', '{"mark":"m1"}']) { const s = memory({ 'cju.edit': 'x', ...(bad ? { 'cju.owner': bad } : {}) }); assert.equal(claimTab(s, 'm1', L('a')), 'other', String(bad)); assert.equal(s.getItem('cju.edit'), null); } });
test('표시가 없는 로그인끼리는 같다고 보지 않는다', () => { const s = used('a'); s.forget('cju.owner'); assert.equal(claimTab(s, null, L('a')), 'other'); assert.equal(s.getItem('cju.owner'), null); });
test('쓰는 동안 새로 만든 레슨도 확인에 쓰고, 지운 뒤에 온 답은 적지 않는다', () => { const s = used(); noteLessons(s, 'm1', L('n')); assert.equal(claimTab(s, 'm2', L('n')), 'same'); s.clear(); noteLessons(s, 'm2', L('n')); assert.equal(s.m.size, 0); });
test('탈퇴 확인 중에는 확인할 번호만 남긴다', () => { const s = used('a'); keepForRetireCheck(s); assert.deepEqual([...s.m.keys()].sort(), ['cju.owner', 'cju.retire-check']); assert.equal(claimTab(s, 'm2', L('b')), 'other'); assert.equal(s.getItem('cju.retire-check'), null); });
test('탭에 저장하는 값은 모두 격리 목록에 있다', () => {
  const src = new URL('../../src/', import.meta.url); const PREFS = /accent|panel|steps|fold/;
  const keys = readdirSync(src, { recursive: true }).filter((f) => f.endsWith('.js')).flatMap((f) => [...readFileSync(new URL(f, src), 'utf8').matchAll(/['"`](cju\.[\w-]+)/g)].map((m) => m[1]));
  assert.ok(keys.length > 5); assert.deepEqual([...new Set(keys)].filter((k) => k !== 'cju.owner' && !USER_KEYS.includes(k) && !PREFS.test(k)), []);
});

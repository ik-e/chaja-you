import assert from 'node:assert/strict';
import test from 'node:test';
import { loadEntry } from '../../src/core/entry.js';
import { parseRoute } from '../../src/core/routes.js';

const ok = (data) => ({ ok: true, data });
const no = (status, code) => ({ ok: false, status, code, effect: 'none', data: null });
const api = (answers) => { const calls = []; return { calls, call: async (id) => { calls.push(id); return answers[id]; } }; };
const ACCOUNT = ok({ settings: { background_access: false } });

test('S36 / 화면 판단: 비로그인, 레슨 0개, 1개 이상, 조회 실패', async () => {
  const cases = [
    [{ A02: no(401, 'AUTH_REQUIRED') }, 'guest', ['A02']], [{ A02: ACCOUNT, L02: ok([]) }, 'first', ['A02', 'L02']],
    [{ A02: ACCOUNT, L02: ok([{}]) }, 'lessons', ['A02', 'L02']], [{ A02: ACCOUNT, L02: no(503, 'UNAVAILABLE') }, 'lessons-failed', ['A02', 'L02']],
    [{ A02: no(403, 'ACCOUNT_RETIRED') }, 'retired', ['A02']], [{ A02: ACCOUNT, L02: no(403, 'ACCOUNT_RETIRED') }, 'retired', ['A02', 'L02']],
    [{ A02: ACCOUNT, L02: no(401, 'AUTH_REQUIRED') }, 'guest', ['A02', 'L02']], [{ A02: no(500, 'INTERNAL_ERROR') }, 'failed', ['A02']], [{ A02: no(null, 'NO_RESPONSE') }, 'failed', ['A02']],
  ];
  for (const [answers, kind, calls] of cases) { const a = api(answers); assert.equal((await loadEntry(a, { lessons: true })).kind, kind, kind); assert.deepEqual(a.calls, calls); }
});
test('레슨 목록이 필요 없는 화면은 L02를 부르지 않는다', async () => {
  const a = api({ A02: ACCOUNT }); const r = await loadEntry(a, { lessons: false });
  assert.equal(r.kind, 'member'); assert.deepEqual(r.settings, { background_access: false }); assert.deepEqual(a.calls, ['A02']);
});
test('화면 주소는 정해진 것만 받고 나머지는 첫 화면 판단으로 보낸다', () => {
  assert.deepEqual(['', '#', '#/', '#/lessons', '#/lessons/new', '#/platforms', '#/platforms/2', '#/settings', '#/none', '#/videos', '#//evil.example', '#javascript:alert(1)', '#/constructor'].map(parseRoute),
    ['entry', 'entry', 'home', 'lessons', 'lesson-new', 'platforms', 'platform', 'settings', 'entry', 'entry', 'entry', 'entry', 'entry']);
});

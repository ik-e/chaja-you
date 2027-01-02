import assert from 'node:assert/strict';
import test from 'node:test';
import { forgetLookup, keepLookup, readLookups } from '../../src/core/lookups.js';
import { durationText, nextDelay, secondsLeft, watchWork } from '../../src/core/work-state.js';
import { urlAt } from '../support/sample-lessons.mjs';

const ok = (data) => ({ ok: true, data }); const no = (status, code) => ({ ok: false, effect: 'none', status, code, data: null });
const turn = () => new Promise((r) => { setImmediate(r); });
/** 시간을 직접 넘기는 감시. waits에는 다음 확인까지의 시간이 쌓인다. */
function rig(answers, more) {
  const seen = []; const waits = []; let calls = 0; let due = null;
  const watch = watchWork({ call: async (id, { params }) => { calls += 1; assert.equal(id, 'W04'); assert.equal(params.work_id, 7); return answers.length > 1 ? answers.shift() : answers[0]; }, workId: 7, onChange: (s) => seen.push(s), setTimer: (f, ms) => { waits.push(ms); due = f; return f; }, clearTimer: () => { due = null; }, ...more });
  return { seen, waits, watch, calls: () => calls, idle: () => due === null, async tick() { const f = due; due = null; f?.(); await turn(); } };
}

test('업무 상태를 차례로 알리고 끝나면 멈춘다', async () => {
  const interaction = { platform_id: 1, url: 'https://viewer.example/a', expires_at: '2026-12-22T01:00:00Z' }; const end = { operation: 'READ', status: 'ended', results: [] };
  const r = rig([ok({ operation: 'READ', status: 'accepted' }), ok({ operation: 'READ', status: 'running' }), ok({ operation: 'READ', status: 'interaction_required', interaction }), ok(end)]);
  await turn(); for (let i = 0; i < 3; i += 1) await r.tick();
  assert.deepEqual(r.seen.map((s) => s.phase), ['accepted', 'running', 'login', 'ended']); assert.equal(r.seen[2].interaction, interaction); assert.equal(r.seen[3].work, end); assert.equal(r.idle(), true); assert.equal(r.calls(), 4);
});
test('503은 정리 중, 응답 없음은 확인 못함, 404는 없는 업무다. 실패로 단정하지 않는다', async () => {
  const r = rig([no(503, 'UNAVAILABLE'), no(null, 'NO_RESPONSE'), no(500, 'INTERNAL_ERROR'), no(404, 'NOT_FOUND')]); await turn(); for (let i = 0; i < 3; i += 1) await r.tick();
  assert.deepEqual(r.seen.map((s) => s.phase), ['settling', 'lost', 'lost', 'gone']); assert.equal(r.idle(), true);
});
test('계속 확인하지 못하면 스스로 멈추고, 직접 확인하면 다시 이어 간다', async () => {
  const answers = [no(503, 'UNAVAILABLE')]; const r = rig(answers); await turn(); for (let i = 0; i < 40 && !r.idle(); i += 1) await r.tick();
  assert.equal(r.idle(), true); assert.equal(r.seen.at(-1).phase, 'settling'); assert.equal(r.seen.at(-1).paused, true); const before = r.calls(); assert.ok(before <= 20);
  answers[0] = ok({ operation: 'READ', status: 'running' }); await r.watch.check(); assert.equal(r.calls(), before + 1); assert.deepEqual([r.seen.at(-1).phase, r.seen.at(-1).paused], ['running', false]); assert.equal(r.idle(), false);
});
test('확인하는 중에 또 눌러도 한 번만 묻고, 그만두면 알리지 않는다', async () => {
  let release; const r = rig([ok({ operation: 'READ', status: 'running' })], { call: () => new Promise((f) => { release = f; }) }); const first = r.watch.check(); assert.equal(first, r.watch.check());
  r.watch.stop(); release(ok({ operation: 'READ', status: 'running' })); await turn(); assert.deepEqual(r.seen, []); assert.equal(r.idle(), true);
});
test('확인 간격은 1.5초에서 5초까지 늘고 가려진 탭에서는 더 뜸하다', () => {
  assert.equal(nextDelay(1), 1500); assert.ok(nextDelay(5) > nextDelay(2)); assert.equal(nextDelay(100), 5000); assert.ok(nextDelay(1, true) > 5000);
  assert.equal(secondsLeft('2026-12-22T01:01:20Z', Date.parse('2026-12-22T01:00:00Z')), 80); assert.equal(secondsLeft('2026-12-22T01:00:00Z', Date.parse('2026-12-22T02:00:00Z')), 0); assert.deepEqual([80, 60, 5, 0].map(durationText), ['1분 20초', '1분', '5초', '0초']);
});
test('진행 중인 조회는 플랫폼마다 이 탭에만 남고, 깨진 값은 버린다', () => {
  const values = new Map(); const store = { getItem: (k) => values.get(k) ?? null, remember: (k, v) => values.set(k, v), forget: (k) => values.delete(k) };
  assert.equal(readLookups(store).size, 0); keepLookup(store, 1, { op: 'READ', id: 7 }); keepLookup(store, 2, { op: 'IMPORT', source: 7, id: null, targets: [{ platform_id: 2, url: urlAt(2, 1), lesson_id: null }] });
  assert.deepEqual(readLookups(store).get(1), { op: 'READ', id: 7 }); assert.equal(readLookups(store).get(2).id, null); forgetLookup(store, 1); assert.deepEqual([...readLookups(store).keys()], [2]); forgetLookup(store, 2); assert.equal(values.size, 0);
  for (const bad of ['{', '1', 'null', '{"1":{"op":"READ","id":"x"}}', '{"1":{"op":"DELETE","id":1}}', '{"a":{"op":"READ","id":1}}', '{"1":{"op":"IMPORT","source":1,"id":null}}']) { values.set('cju.lookups', bad); assert.equal(readLookups(store).size, 0, bad); }
});

test('returning to a visible tab checks W04 immediately without starting new work', async () => {
  let hidden = true; const visibilityTarget = new EventTarget();
  const interaction = { platform_id: 3, url: 'https://viewer.example/b', expires_at: '2027-01-02T02:30:00Z' };
  const r = rig([ok({ operation: 'READ', status: 'running' }), ok({ operation: 'READ', status: 'interaction_required', interaction }), ok({ operation: 'READ', status: 'ended', results: [] })], { isHidden: () => hidden, visibilityTarget });
  await turn(); assert.equal(r.waits[0], 15000);
  visibilityTarget.dispatchEvent(new Event('visibilitychange')); assert.equal(r.calls(), 1);
  hidden = false; visibilityTarget.dispatchEvent(new Event('visibilitychange')); visibilityTarget.dispatchEvent(new Event('visibilitychange'));
  await turn(); assert.equal(r.calls(), 2); assert.equal(r.seen.at(-1).interaction, interaction);
  await r.tick(); assert.equal(r.calls(), 3); assert.equal(r.idle(), true);
  visibilityTarget.dispatchEvent(new Event('visibilitychange')); await turn(); assert.equal(r.calls(), 3);
});
test('a paused watcher stays paused on tab return and stop removes the listener', async () => {
  let hidden = true; const visibilityTarget = new EventTarget();
  const r = rig([no(503, 'UNAVAILABLE')], { isHidden: () => hidden, visibilityTarget });
  await turn(); for (let i = 0; i < 40 && !r.idle(); i += 1) await r.tick();
  const calls = r.calls(); hidden = false; visibilityTarget.dispatchEvent(new Event('visibilitychange')); await turn();
  assert.equal(r.calls(), calls); assert.equal(r.seen.at(-1).paused, true);
  r.watch.stop(); visibilityTarget.dispatchEvent(new Event('visibilitychange')); await turn();
  assert.equal(r.calls(), calls);
});

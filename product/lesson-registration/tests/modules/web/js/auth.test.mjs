import test from "node:test";
import assert from "node:assert/strict";
import { createAuthSession, judge } from "../../../../web/js/auth.js";
import { loadViewer } from "../../../../web/js/viewer-host.js";

const cur = (state, access) => ({ state, access: { availability: "USABLE", access_block: "UNBLOCKED", account_check: "MATCHED", permission: "GRANTED", ...access } });

test("완료 판정: VERIFIED+USABLE+MATCHED+GRANTED일 때만", () => {
  assert.equal(judge(cur("VERIFIED")).done, true);
  assert.equal(judge(cur("VERIFIED", { availability: "UNVERIFIED" })).done, false);
  assert.equal(judge(cur("VERIFIED", { permission: "UNVERIFIED" })).done, false, "쓰기에는 GRANTED 필요");
  assert.equal(judge(cur("VERIFIED", { permission: "UNVERIFIED" }), { write: false }).done, true);
  assert.equal(judge(cur("VERIFIED", { account_check: "MISMATCHED" })).code, "mismatch");
  assert.equal(judge(cur("VERIFIED", { permission: "DENIED" })).code, "denied");
  assert.equal(judge(cur("VERIFIED", { access_block: "BLOCKED" })).done, false);
  for (const st of ["HUMAN", "BLOCKED", "CLOSED", "UNKNOWN"]) assert.equal(judge(cur(st)).done, false);
  assert.equal(judge(null).done, false);
});

const WORK = { work_id: "W", selection_change_no: 2, goals: [{ item: { goal_id: "G" } }] };
function fakeApi() {
  const calls = []; let mode = "ok";
  const view = (state) => ({ access_id: "A", generation: 1, state, access: { availability: state === "VERIFIED" ? "USABLE" : "UNVERIFIED", access_block: "UNBLOCKED", account_check: "MATCHED", permission: "GRANTED" } });
  return { calls, set mode(v) { mode = v; },
    async post(path, body) {
      calls.push(body);
      if (mode === "drop" && body.action === "OPEN") { mode = "replay"; return { ok: false, unknown: true, status: 0 }; }
      if (body.action === "OPEN") {
        const grant = mode === "replay" ? undefined : { viewer_grant: "GRANT-1", generation: 1, expires_at: "x" };
        return { ok: true, status: 200, data: { receipt: { access_id: "A", generation: 1 }, current: view("HUMAN"), ...(grant ? { grant } : {}) } };
      }
      if (body.action === "REFRESH") return { ok: true, status: 200, data: { receipt: { access_id: "A", generation: 1 }, current: view("HUMAN"), grant: { viewer_grant: "GRANT-2", generation: 1, expires_at: "x" } } };
      if (body.action === "FINISH") return { ok: true, status: 200, data: { receipt: { access_id: "A", generation: 1 }, current: view("VERIFIED") } };
      if (body.action === "STATUS") return { ok: true, status: 200, data: { current: view("HUMAN") } };
      return { ok: true, status: 200, data: { receipt: { access_id: "A", generation: 1 }, current: view("CLOSED") } };
    } };
}

test("OPEN: 범위에 업무·목표·선택 번호를 담고 grant는 한 번만 꺼낼 수 있음", async () => {
  const api = fakeApi(); const a = createAuthSession(api);
  assert.equal((await a.open(WORK)).kind, "ok");
  assert.deepEqual(api.calls[0].scope, { purpose: "WORK_GOAL", work_id: "W", goal_id: "G", expected_selection_change_no: 2 });
  assert.equal(a.scopeNo, 2);
  assert.equal(a.takeGrant().viewer_grant, "GRANT-1");
  assert.equal(a.takeGrant(), null, "grant는 다시 꺼낼 수 없음");
});

test("OPEN 응답 유실: 같은 키·내용으로 재시도하면 grant가 없고 REFRESH로 새로 받음", async () => {
  const api = fakeApi(); const a = createAuthSession(api);
  api.mode = "drop";
  assert.equal((await a.open(WORK)).kind, "unknown");
  assert.equal((await a.open(WORK)).pending, true, "그 사이 새 OPEN 차단");
  const r = await a.retryPending();
  assert.equal(r.kind, "ok"); assert.equal(a.hasGrant, false);
  assert.deepEqual(api.calls[0], api.calls[1]);
  assert.equal((await a.refresh()).kind, "ok");
  assert.equal(a.takeGrant().viewer_grant, "GRANT-2");
});

test("FINISH: 서버 결과로만 완료, grant는 비워짐", async () => {
  const api = fakeApi(); const a = createAuthSession(api);
  await a.open(WORK);
  await a.finish();
  assert.equal(a.hasGrant, false);
  assert.equal(judge(a.current).done, true);
  assert.equal(api.calls.at(-1).generation, 1);
});

test("Viewer 모듈이 없으면 null, 있으면 mount를 가진 모듈", async () => {
  assert.equal(await loadViewer(async () => { throw new Error("404"); }), null);
  assert.equal(await loadViewer(async () => ({})), null);
  const mod = { mount() {} };
  assert.equal(await loadViewer(async () => mod), mod);
});

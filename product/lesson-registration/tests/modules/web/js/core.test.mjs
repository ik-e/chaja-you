import test from "node:test";
import assert from "node:assert/strict";
import { createApi } from "../../../../web/js/api.js";
import { parseLoopbackOrigin } from "../../../../web/js/config.js";
import { createProgress } from "../../../../web/js/progress.js";

const cfg = { apiBase: "http://127.0.0.1:8000", owner: "11111111-1111-4111-8111-111111111111" };
const reply = (status, body) => async () => ({ ok: status < 400, status, json: async () => body });

test("loopback http 주소만 허용", () => {
  assert.equal(parseLoopbackOrigin("http://127.0.0.1:8000"), "http://127.0.0.1:8000");
  assert.equal(parseLoopbackOrigin("http://localhost:5173"), "http://localhost:5173");
  for (const bad of ["https://127.0.0.1:8000", "http://example.com", "http://127.0.0.1:8000/x", "javascript:1", "http://127.0.0.1:8000?a=1"]) {
    assert.equal(parseLoopbackOrigin(bad), null, bad);
  }
});

test("요청은 no-store, owner 헤더, 쿠키 미전송이며 owner를 본문에 넣지 않음", async () => {
  let seen;
  const api = createApi(cfg, async (url, init) => { seen = { url, init }; return reply(200, {})(); });
  await api.post("/v1/lessons/x/latest", { mode: "CREATE" });
  assert.equal(seen.init.cache, "no-store");
  assert.equal(seen.init.credentials, "omit");
  assert.equal(seen.init.headers["X-Mock-Owner"], cfg.owner);
  assert.equal(seen.init.body, JSON.stringify({ mode: "CREATE" }));
});

test("서버 거절은 problem으로, 응답 없음은 unknown으로 구분", async () => {
  const rejected = await createApi(cfg, reply(409, { code: "STALE_REVISION", message: "다른 창에서 저장됨", current_revision: 3 })).get("/v1/lessons");
  assert.equal(rejected.ok, false);
  assert.equal(rejected.unknown, false);
  assert.equal(rejected.problem.code, "STALE_REVISION");
  assert.equal(rejected.problem.current_revision, 3);

  const lost = await createApi(cfg, async () => { throw new TypeError("network"); }).put("/v1/lessons/x/draft", {});
  assert.equal(lost.ok, false);
  assert.equal(lost.unknown, true, "응답 유실을 실패로 단정하지 않는다");
  assert.equal(lost.problem, null);
});

test("쿼리는 값이 있는 것만 붙임", async () => {
  let url;
  const api = createApi(cfg, async (u) => { url = u; return reply(200, {})(); });
  await api.get("/v1/lessons", { query: { view: "ALL", limit: 1, cursor: undefined } });
  assert.equal(url, "http://127.0.0.1:8000/v1/lessons?view=ALL&limit=1");
});

test("앞 단계를 되돌리면 뒤 단계 완료도 해제(다섯 단계)", () => {
  const p = createProgress();
  assert.equal(p.open("basic"), true, "첫 단계는 항상 열림");
  assert.equal(p.open("plan"), false, "① 전에는 ② 잠김");
  p.mark("basic"); p.mark("plan"); p.mark("login"); p.mark("review");
  p.unmark("login");
  assert.equal(p.done("plan"), true);
  assert.equal(p.done("login"), false);
  assert.equal(p.done("review"), false);
  assert.equal(p.open("login"), true, "② 확정·규격 확인이 끝나면 로그인이 열림");
  assert.equal(p.open("review"), false, "로그인이 풀리면 미리보기도 잠김");
  p.unmark("plan");
  assert.equal(p.open("plan"), true, "②를 되돌려도 ①은 그대로");
  assert.equal(p.open("login"), false);
});

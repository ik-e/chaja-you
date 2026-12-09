import test from "node:test";
import assert from "node:assert/strict";
import { createLessonSession, toContent, fromContent, sameJson } from "../../../../web/js/lessons.js";
import { validate } from "../../../../web/js/lesson-fields.js";

// R03 v03 서버의 저장 규칙을 실제 호출로 확인한 대로 흉내 낸 가짜 서버(2026-12-03).
function fakeServer() {
  const st = { draft: null, gen: 0, base: 0, latest: null, latestRev: 0, receipts: new Map(), commits: new Map(), drop: null };
  const ok = (data, status = 200) => ({ ok: true, unknown: false, status, data, problem: null });
  const bad = (status, problem) => ({ ok: false, unknown: false, status, data: problem, problem });
  const conflict = () => bad(409, { code: "DRAFT_BASIS_CONFLICT", has_open_draft: !!st.draft, draft_generation: st.gen, current_latest_revision: st.latestRev, edit_id: st.draft ? "E1" : null });
  const draftView = () => ({ lesson_id: "L", base_revision: st.base, draft_generation: st.gen, edit_id: st.draft ? "E1" : null, content: st.draft, current_latest_revision: st.latestRev });
  const calls = [];
  const lost = { ok: false, unknown: true, status: 0, data: null, problem: null };
  const api = {
    calls,
    async get(path, { query } = {}) {
      calls.push(["GET", path]);
      if (path.endsWith("/draft")) return st.gen === 0 && !st.latest ? bad(404, { code: "NOT_FOUND" }) : ok(draftView());
      if (path.startsWith("/v1/commands/DRAFT_SAVE")) {
        const r = st.receipts.get(query.request_key);
        return r ? ok({ kind: "DRAFT_SAVE", state: "COMMITTED", ...r }) : bad(404, { code: "NOT_FOUND", message: "명령 기록이 없습니다." });
      }
      if (path.startsWith("/v1/lessons/")) {
        if (!st.latest && st.gen === 0) return bad(404, { code: "NOT_FOUND" });
        return ok({ lesson_id: "L", copies: { latest: !!st.latest, draft: !!st.draft, applied: false }, latest: st.latest ? { revision: st.latestRev, content: st.latest } : undefined });
      }
      throw new Error("unexpected GET " + path);
    },
    async put(path, body) {
      calls.push(["PUT", path, body]);
      const dropReply = st.drop === "reply";
      const dropAll = st.drop === "request";
      st.drop = null;
      if (dropAll) return lost;
      if (st.receipts.has(body.save_token)) return ok({ receipt: { ...st.receipts.get(body.save_token) }, current_draft: draftView() });
      if (body.mode === "CREATE") {
        if (st.gen !== 0 || st.latest) return conflict();
      } else {
        const open = !!st.draft;
        const expectBase = body.rebase ? st.latestRev : (open ? st.base : st.latestRev);
        if (body.draft_generation !== st.gen || body.edit_id !== (open ? "E1" : null) || body.base_revision !== expectBase) return conflict();
        if (body.rebase && !open) return conflict();
      }
      st.gen += 1;
      st.draft = body.content;
      st.base = body.mode === "CREATE" ? 0 : body.base_revision;
      st.receipts.set(body.save_token, { changed: true, draft_generation: st.gen });
      return dropReply ? lost : ok({ receipt: { changed: true }, current_draft: draftView() });
    },
    async post(path, body) {
      calls.push(["POST", path, body]);
      if (st.commits.has(body.request_key)) return ok(st.commits.get(body.request_key));
      if (body.draft_generation !== st.gen || body.base_revision !== st.base || body.edit_id !== "E1") return conflict();
      st.latestRev += 1; st.latest = st.draft;
      const receipt = { state: "COMMITTED", latest_change_no: st.latestRev };
      st.commits.set(body.request_key, receipt);
      return ok(receipt);
    },
  };
  return { api, st };
}

const C = (title, price) => toContent({ "lesson.title": title, "lesson.price": price });

test("새 레슨: CREATE 저장 → 확정 → 세 값 갱신", async () => {
  const { api, st } = fakeServer();
  const s = createLessonSession(api);
  s.setLesson("L");
  const saved = await s.save(C("피아노", 200000), "EXPLICIT");
  assert.equal(saved.kind, "saved");
  assert.equal(api.calls.find((c) => c[0] === "PUT")[2].mode, "CREATE");
  const done = await s.commit();
  assert.equal(done.kind, "committed");
  assert.equal(s.view().latest.revision, 1);
  assert.equal(st.latest["common"]["lesson.price"].value, 200000);
});

test("확정 응답을 받아도 최신본 재조회가 실패하면 같은 명령으로 다시 확인한다", async () => {
  const { api, st } = fakeServer();
  const session = createLessonSession(api);
  session.setLesson("L");
  await session.save(C("피아노", 200000));
  const read = api.get.bind(api);
  api.get = (path, options) => path === "/v1/lessons/L"
    ? Promise.resolve({ ok: false, unknown: true }) : read(path, options);
  assert.equal((await session.commit()).kind, "unknown");
  assert.equal(session.view().latest, null);
  assert.equal(st.latestRev, 1);
  api.get = read;
  assert.equal((await session.retryCommit()).kind, "committed");
  assert.equal(session.view().latest.revision, 1);
  const posts = api.calls.filter(([method]) => method === "POST");
  assert.deepEqual(posts[0], posts[1]);
});

test("다른 레슨 불러오기가 실패하면 현재 레슨의 저장 대상을 유지한다", async () => {
  const { api } = fakeServer();
  const session = createLessonSession(api);
  session.setLesson("L");
  await session.save(C("피아노", 200000));
  api.get = async () => ({ ok: false, status: 503 });
  assert.equal((await session.load("unavailable")).ok, false);
  assert.equal(session.lessonId, "L");
  assert.deepEqual(session.view().draft.content, C("피아노", 200000));
});

test("확정 뒤 첫 저장은 편집본이 최신본과 같을 때 자동으로 기준을 올림(rebase)", async () => {
  const { api } = fakeServer();
  const s = createLessonSession(api);
  s.setLesson("L");
  await s.save(C("피아노", 200000));
  await s.commit();
  assert.equal(s.lagsLatest(), true, "확정 뒤 편집본 base는 최신본보다 뒤처짐");
  const r = await s.save(C("피아노", 220000));
  assert.equal(r.kind, "saved");
  const put = api.calls.filter((c) => c[0] === "PUT").at(-1)[2];
  assert.equal(put.rebase, true);
  assert.equal(put.base_revision, 1);
  assert.equal(s.lagsLatest(), false);
  // 확정 저장이 편집본/최신본을 따로 유지: 최신본은 아직 20만, 편집본은 22만
  assert.equal(s.view().latest.content.common["lesson.price"].value, 200000);
  assert.equal(s.view().draft.content.common["lesson.price"].value, 220000);
});

test("UI-02: 다른 창이 먼저 저장하면 409, 내 입력 보존, 선택 전 쓰기 없음", async () => {
  const { api, st } = fakeServer();
  const a = createLessonSession(api); a.setLesson("L");
  await a.save(C("피아노", 200000));
  const b = createLessonSession(api); await b.load("L");   // 다른 창
  await b.save(C("피아노", 220000));                       // 다른 창이 먼저 22만 저장
  const writesBefore = api.calls.filter((c) => c[0] !== "GET").length;
  const r = await a.save(C("피아노", 210000));             // 오래된 기준으로 저장
  assert.equal(r.kind, "conflict");
  assert.equal(api.calls.filter((c) => c[0] !== "GET").length, writesBefore + 1, "충돌 응답 외에 추가 쓰기 없음");
  assert.equal(st.draft.common["lesson.price"].value, 220000, "서버 값은 그대로");
  const server = await a.readServerDraft();
  assert.equal(server.data.content.common["lesson.price"].value, 220000);
});

test("UI-03: 선택 직전에 또 바뀌면 다시 충돌, 자동 병합 없음", async () => {
  const { api, st } = fakeServer();
  const a = createLessonSession(api); a.setLesson("L");
  await a.save(C("피아노", 200000));
  const b = createLessonSession(api); await b.load("L");
  await b.save(C("피아노", 220000));
  assert.equal((await a.save(C("피아노", 210000))).kind, "conflict");
  // 사용자가 덮어쓰기를 고르기 직전, 다른 창이 다시 저장
  const origGet = api.get.bind(api);
  api.get = async (p, o) => { const r = await origGet(p, o); if (p.endsWith("/draft") && !api._bumped) { api._bumped = true; await b.save(C("피아노", 230000)); } return r; };
  const r = await a.overwriteWithMine(C("피아노", 210000));
  assert.equal(r.kind, "conflict", "읽은 직후 또 바뀌면 덮어쓰지 않고 다시 충돌");
  assert.equal(st.draft.common["lesson.price"].value, 230000);
});

test("덮어쓰기를 명시적으로 고르면 서버 기준을 다시 읽어 rebase로 저장", async () => {
  const { api, st } = fakeServer();
  const a = createLessonSession(api); a.setLesson("L");
  await a.save(C("피아노", 200000));
  const b = createLessonSession(api); await b.load("L");
  await b.save(C("피아노", 220000));
  assert.equal((await a.save(C("피아노", 210000))).kind, "conflict");
  const r = await a.overwriteWithMine(C("피아노", 210000));
  assert.equal(r.kind, "saved");
  assert.equal(st.draft.common["lesson.price"].value, 210000);
});

test("UI-04: 응답 유실 — 같은 키로 영수증 확인, 영수증이 있어야만 저장됨", async () => {
  const { api, st } = fakeServer();
  const s = createLessonSession(api); s.setLesson("L");
  st.drop = "reply"; // 서버는 저장했지만 응답이 유실
  const r = await s.save(C("피아노", 200000));
  assert.equal(r.kind, "unknown");
  assert.ok(s.view().pending);
  assert.equal((await s.save(C("피아노", 999))).kind, "unknown", "미확인 저장이 있으면 새 저장을 막음");
  const res = await s.resolvePending();
  assert.equal(res.kind, "confirmed");
  assert.equal(s.view().pending, null);
  assert.equal(s.view().draft.content.common["lesson.price"].value, 200000);
});

test("UI-04: 요청이 서버에 닿지 않은 경우 영수증 없음(404)은 '반영 안 됨'이 아니며 같은 키로 재시도", async () => {
  const { api, st } = fakeServer();
  const s = createLessonSession(api); s.setLesson("L");
  st.drop = "request";
  assert.equal((await s.save(C("피아노", 200000))).kind, "unknown");
  const token = s.view().pending.token;
  assert.equal((await s.resolvePending()).kind, "no_receipt");
  assert.ok(s.view().pending, "기록 없음만으로 pending을 풀지 않는다");
  const again = await s.retryPending();
  assert.equal(again.kind, "saved");
  assert.equal(api.calls.filter((c) => c[0] === "PUT").every((c) => c[2].save_token === token), true, "같은 키로만 재시도");
});

test("UI-05: 서버에 닿지 않으면 완료로 표시하지 않음", async () => {
  const { api } = fakeServer();
  const s = createLessonSession(api); s.setLesson("L");
  const down = { ok: false, unknown: true, status: 0, data: null, problem: null };
  api.put = async () => down;
  api.get = async () => down;
  assert.equal((await s.save(C("피아노", 1))).kind, "unknown");
  assert.equal((await s.resolvePending()).kind, "unreachable");
  assert.ok(s.view().pending);
});

test("확정 응답 유실: 같은 키·같은 내용으로 다시 보내면 이중 반영되지 않음", async () => {
  const { api, st } = fakeServer();
  const s = createLessonSession(api); s.setLesson("L");
  await s.save(C("피아노", 200000));
  const origPost = api.post.bind(api);
  let first = true;
  api.post = async (p, b) => { const r = await origPost(p, b); if (first) { first = false; return { ok: false, unknown: true, status: 0, data: null, problem: null }; } return r; };
  assert.equal((await s.commit()).kind, "unknown");
  const r = await s.retryCommit();
  assert.equal(r.kind, "committed");
  assert.equal(st.latestRev, 1, "최신본은 한 번만 확정");
  const keys = api.calls.filter((c) => c[0] === "POST").map((c) => c[2].request_key);
  assert.equal(new Set(keys).size, 1);
});

test("서버 기준값을 쓰므로 편집본이 닫힌 레슨(edit_id=null)도 저장 가능(UI-21)", async () => {
  const { api, st } = fakeServer();
  const s = createLessonSession(api); s.setLesson("L");
  await s.save(C("피아노", 200000));
  await s.commit();
  st.draft = null; st.gen += 1; // 다른 창이 편집본을 닫음
  await s.load("L");
  assert.equal(s.hasOpenDraft(), false);
  const r = await s.save(C("피아노", 250000));
  assert.equal(r.kind, "saved");
  const put = api.calls.filter((c) => c[0] === "PUT").at(-1)[2];
  assert.equal(put.edit_id, null);
  assert.equal(put.base_revision, 1);
});

test("입력 검증: 저장은 빈 칸 허용, 확정은 필수 칸 필요, 숫자만", () => {
  const raw = { "lesson.title": "피아노", "lesson.price": "20만" };
  assert.equal(validate(raw).ok, false);
  assert.match(validate(raw).errors["lesson.price"], /숫자/);
  assert.equal(validate({ "lesson.title": "피아노" }).ok, true);
  assert.equal(validate({ "lesson.title": "피아노" }, { forCommit: true }).ok, false);
  const full = { "lesson.title": "a", "lesson.sessions_per_month": "4", "lesson.minutes_per_session": "50", "lesson.price": "200000" };
  const v = validate(full, { forCommit: true });
  assert.equal(v.ok, true);
  assert.equal(v.values["lesson.minutes_per_session"], 50, "50분은 서버/R02가 판단하므로 화면이 바꾸지 않는다");
  assert.deepEqual(fromContent(toContent({ "lesson.title": "x", "lesson.description": null })), { "lesson.title": "x" });
});

test("서버 jsonb처럼 키 순서가 달라도 같은 내용으로 본다(저장됨이 미저장으로 보이는 오류 방지)", () => {
  const mine = toContent({ "lesson.title": "a", "lesson.price": 1 }).common;
  const server = { "lesson.price": { value: 1, presence: "VALUE" }, "lesson.title": { value: "a", presence: "VALUE" } };
  assert.equal(sameJson(mine, server), true);
  assert.equal(sameJson(mine, { ...server, "lesson.price": { value: 2, presence: "VALUE" } }), false);
});

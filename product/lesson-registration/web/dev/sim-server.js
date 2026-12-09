// 브라우저 안에서 도는 모의 서버(시연용). 팀원이 서버 없이 화면을 직접 눌러 볼 수 있게 fetch를 대신한다.
// 실제 R03·R02·R05를 흉내 낸 것이며 실제 서버가 아니다. 규칙은 R03 v03 서버와 R02 모의 프로필을 호출로 확인한 대로 옮겼다.
// 상태는 이 탭의 sessionStorage에만 남고, 어디에도 전송되지 않는다.
const STORE = "lr.sim";
const MOCK_BASE = "http://127.0.0.1:8000";
const TIMELINE = { exec: 1500, verify: 3000, end: 4500 }; // 승인 뒤 실행이 진행되는 시각(ms), 시연용
// 크몽 명시 거부(KM-T06)의 사유 코드. 실제 R03 서버처럼 이력 항목 최상위 reason_code에 둔다(judgment에는 verdict만).
const REJECT_REASON_CODE = "VALIDATION_FAILED";
/** R03 후보 3a305ad7의 요금제 투영(_review_packages)과 같은 형태. 기간(period)은 계약에 자리가 없어 담지 않는다. */
const reviewPackages = (packages) => ({
  field_key: "platform.packages", path: "/packages", presence: "VALUE",
  value: packages.map((p) => ({ key: p.tier, title: p.title, description: p.description,
    price: { amount: p.amount_vat_included_krw, currency: "KRW", basis: "PACKAGE", tax: "INCLUDED", sessions: p.sessions, minutes_per_session: p.minutes_per_session },
    work_days: p.work_days, revision_count: p.revision_count })),
});
/** 시연 조건 KM-T06(크몽 명시 거부)이 걸려 있으면 한 번만 꺼낸다. 화면의 시연 조건 패널과 같은 저장 키를 쓴다. */
function takeRejected() {
  try {
    const v = JSON.parse(sessionStorage.getItem("lr.scenario") || "null");
    if (v?.id === "rejected" && v.armed) { sessionStorage.setItem("lr.scenario", JSON.stringify({ id: "rejected", armed: false })); return true; }
  } catch { /* 저장 값이 깨졌으면 조건 없음으로 본다 */ }
  return false;
}

const uid = () => crypto.randomUUID();
const hash = (o) => { const s = JSON.stringify(o); let h = 5381; for (let i = 0; i < s.length; i++) h = ((h * 33) ^ s.charCodeAt(i)) >>> 0; return h.toString(16).padStart(8, "0").repeat(8); };
const sorted = (v) => Array.isArray(v) ? v.map(sorted) : v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sorted(v[k])])) : v;

const KMONG = {
  required: ["title", "category_path", "description", "recruitment", "delivery", "main_images", "process", "preparation", "packages"],
  categories: ["lesson/music/vocal_mock", "lesson/music/rap_mock"],
};

/** R02 모의 프로필 규칙(글자 수·허용 값). 판정은 서버 쪽이며 화면은 이슈만 보여 준다. */
function prepare(answers) {
  const v = (k) => answers["platform." + k]?.value;
  const issues = [];
  const bad = (path, code = "invalid") => issues.push({ code, field_path: path, blocking: true, gate: "PREPARATION" });
  const text = (k, min, max) => { const x = v(k); if (x === undefined || x === "") bad("/" + k, "missing"); else if (typeof x !== "string" || x.length < min || x.length > max) bad("/" + k); };
  text("title", 10, 30);
  const cat = v("category_path");
  if (!cat) bad("/category_path", "missing"); else if (!KMONG.categories.includes(cat.join("/"))) bad("/category_path");
  text("description", 100, 20000); text("process", 50, 20000); text("preparation", 50, 20000);
  for (const [k, ok] of [["recruitment", ["individual", "group", "corporate"]], ["delivery", ["offline", "online"]]]) {
    const x = v(k); if (x === undefined) bad("/" + k, "missing"); else if (!ok.includes(x)) bad("/" + k);
  }
  if (v("delivery") === "offline") { const r = v("region"); if (!r) bad("/region", "missing"); else if (r.region_key !== "mock_region" || r.district_key !== "mock_district" || !r.detail_address || r.public_scope_confirmed !== true) bad("/region"); }
  const im = v("main_images"); if (!im || !im.length) bad("/main_images", "missing"); else if (im.length > 4) bad("/main_images");
  const pk = v("packages");
  if (!pk) bad("/packages", "missing");
  else {
    const byTier = Object.fromEntries(pk.map((p) => [p.tier, p]));
    ["STANDARD", "DELUXE", "PREMIUM"].forEach((t, i) => {
      const p = byTier[t]; const P = (k) => `/packages/${i}/${k}`;
      if (!p) return bad(`/packages/${i}`, "missing");
      const str = (k, max) => { if (p[k] === undefined || p[k] === "") bad(P(k), "missing"); else if (p[k].length > max) bad(P(k)); };
      str("title", 20); str("description", 60);
      const num = (k, ok) => { if (p[k] === undefined) bad(P(k), "missing"); else if (!Number.isInteger(p[k]) || !ok(p[k])) bad(P(k)); };
      num("amount_vat_included_krw", (n) => n >= 0); num("work_days", (n) => n >= 1 && n <= 90); num("revision_count", (n) => n >= 0 && n <= 15);
      num("minutes_per_session", (n) => n >= 30 && n <= 540 && n % 15 === 0); num("sessions", (n) => n === 4);
    });
  }
  return issues;
}

export function createSimFetch({ latencyMs = 120, now = () => Date.now() } = {}) {
  let S = JSON.parse(sessionStorage.getItem(STORE) || "null") || { lessons: {}, works: {}, accesses: {}, commands: {} };
  const save = () => sessionStorage.setItem(STORE, JSON.stringify(S));
  const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
  const problem = (status, code, message, extra = {}) => json(status, { code, message, ...extra });
  const replay = (key) => S.commands[key];
  const remember = (key, body, status = 200) => { S.commands[key] = { body, status }; return json(status, body); };

  // ---------- 레슨 ----------
  const L = (id) => (S.lessons[id] ||= { gen: 0, draft: null, base: 0, latest: null, rev: 0, receipts: {}, commits: {} });
  const exists = (l) => l.gen > 0 || !!l.latest;
  const titleOf = (c) => c?.common?.["lesson.title"]?.value || "";
  const edit = (l) => (l.draft ? l.editId : null);
  const view = (id, l) => ({ lesson_id: id, base_revision: l.base, draft_generation: l.gen, edit_id: edit(l), content: l.draft, current_latest_revision: l.rev });
  const conflict = (l) => problem(409, "DRAFT_BASIS_CONFLICT", "다른 곳에서 먼저 저장했습니다.", { has_open_draft: !!l.draft, draft_generation: l.gen, current_latest_revision: l.rev, edit_id: edit(l) });

  // ---------- 업무 ----------
  const phaseAt = (w) => {
    if (!w.acceptedAt) return "PREPARING";
    const t = now() - w.acceptedAt;
    return t < TIMELINE.exec ? "ACCEPTED" : t < TIMELINE.verify ? "EXECUTING" : t < TIMELINE.end ? "VERIFYING" : "ENDED";
  };
  const ended = (w) => phaseAt(w) === "ENDED";
  const resultOf = (w) => (ended(w) ? (w.rejected ? "FAILED" : "CONFIRMED") : "UNDETERMINED");
  const workView = (w) => {
    const phase = phaseAt(w); const g = w.goal;
    const started = w.acceptedAt && now() - w.acceptedAt >= TIMELINE.exec;
    return { work_id: w.id, environment: "MOCK", selection_change_no: w.sel, lesson_id: w.lessonId, goals: [{
      item: { work_id: w.id, goal_id: g.id, phase, accepted: !!w.acceptedAt, result: resultOf(w) },
      intent: { platform_id: "PL01", goal_key: "kmong.product", operation: "REGISTER", target: { kind: "NEW", new_slot: "main", path: "/product" }, external_account_id: w.accountId },
      disposition: w.acceptedAt ? "ACCEPTED" : "SELECTED", access: { availability: "UNVERIFIED" }, prep_token: g.prep_token, issues: g.issues,
      effects: w.acceptedAt ? [{ effect_id: g.effectId, attempt: started ? "ATTEMPTED" : "NOT_ATTEMPTED", result: resultOf(w) }] : undefined,
      review: { ready: !w.acceptedAt && g.issues.every((i) => !i.blocking) && g.prepared, eligible: true,
        values: g.prepared && g.issues.every((i) => !i.blocking) && Array.isArray(w.answers["platform.packages"]?.value) ? [reviewPackages(w.answers["platform.packages"].value)] : [], effects: [], consents: [], shared_impact: [], preview_kind: "EXPECTED",
        information_required: true, scope_approval_required: true, rule_ref: "mock-rule-kmong.product",
        basis: { prep_token: g.prep_token, info_digest: g.info_digest, scope_digest: g.scope_digest } },
    }] };
  };
  const history = (w) => {
    const items = []; const g = w.goal; const at = (ms) => new Date(w.acceptedAt + ms).toISOString();
    const src = (rev) => ({ kind: "INTERNAL_RECORD", revision: rev, environment: "INTERNAL" });
    if (w.acceptedAt) items.push({ record_id: uid(), record_kind: "ACCEPTANCE", recorded_at: at(0), evidence_refs: [], goal_id: g.id, source: src("r03-stage5"), acceptance_event: { decisions: [{ goal_id: g.id, decision: "ACCEPTED" }] } });
    if (w.acceptedAt && now() - w.acceptedAt >= TIMELINE.exec) items.push({ record_id: uid(), record_kind: "ATTEMPT", recorded_at: at(TIMELINE.exec), evidence_refs: [], goal_id: g.id, source: src("r03-stage6"), attempt_event: { kind: "WRITE", stage: "STARTED", attempt_verdict: "UNKNOWN" } });
    if (ended(w)) {
      items.push({ record_id: uid(), record_kind: "ATTEMPT", recorded_at: at(TIMELINE.verify), evidence_refs: [], goal_id: g.id, source: src("r03-stage6"), attempt_event: { kind: "WRITE", stage: "ENDED", attempt_verdict: "ATTEMPTED" } });
      items.push({ record_id: uid(), record_kind: "JUDGMENT", recorded_at: at(TIMELINE.end), evidence_refs: [uid()], goal_id: g.id, source: src("r03-stage7"), ...(w.rejected ? { reason_code: REJECT_REASON_CODE, judgment: { verdict: "FAILED" } } : { judgment: { verdict: "CONFIRMED" } }) });
    }
    return items.reverse(); // 서버는 최신순
  };

  const accessView = (a) => ({ access_id: a.id, generation: 1, state: a.state, access: {
    availability: a.state === "VERIFIED" ? "USABLE" : "UNVERIFIED", access_id: a.id, generation: 1, access_block: a.state === "BLOCKED" || a.state === "CLOSED" ? "BLOCKED" : "UNBLOCKED",
    account_check: a.state === "VERIFIED" ? "MATCHED" : "UNVERIFIED", permission: a.state === "VERIFIED" ? "GRANTED" : "UNVERIFIED", cleanup: "NOT_STARTED", session_usage: a.state === "VERIFIED" ? "USABLE" : null },
    ...(a.state === "VERIFIED" ? { account_hint: "mo***" } : {}) });

  async function route(method, url, body) {
    const u = new URL(url); const p = u.pathname; const q = u.searchParams; let m;
    if (method === "GET" && p === "/v1/lessons") {
      const items = Object.entries(S.lessons).filter(([, l]) => exists(l)).map(([id, l]) => ({ lesson_id: id, copies: { latest: !!l.latest, draft: !!l.draft }, latest: l.latest ? { title: titleOf(l.latest) } : undefined, draft: l.draft ? { title: titleOf(l.draft) } : undefined }));
      return json(200, { items });
    }
    if ((m = p.match(/^\/v1\/lessons\/([^/]+)\/draft$/))) {
      const l = L(m[1]);
      if (method === "GET") return exists(l) ? json(200, view(m[1], l)) : problem(404, "NOT_FOUND", "레슨이 없습니다.");
      if (method === "PUT") {
        if (l.receipts[body.save_token]) return json(200, { receipt: l.receipts[body.save_token], current_draft: view(m[1], l) });
        if (body.mode === "CREATE") { if (exists(l)) return conflict(l); }
        else {
          const open = !!l.draft; const expect = body.rebase ? l.rev : open ? l.base : l.rev;
          if (body.draft_generation !== l.gen || body.edit_id !== edit(l) || body.base_revision !== expect || (body.rebase && !open)) return conflict(l);
        }
        l.gen += 1; l.draft = body.content; l.base = body.mode === "CREATE" ? 0 : body.base_revision; l.editId = l.editId || "E-" + uid().slice(0, 8);
        const receipt = { changed: true, draft_generation: l.gen }; l.receipts[body.save_token] = receipt;
        return json(200, { receipt, current_draft: view(m[1], l) });
      }
    }
    if ((m = p.match(/^\/v1\/lessons\/([^/]+)\/latest$/)) && method === "POST") {
      const l = L(m[1]);
      if (l.commits[body.request_key]) return json(200, l.commits[body.request_key]);
      if (body.draft_generation !== l.gen || body.base_revision !== l.base || body.edit_id !== edit(l)) return conflict(l);
      l.rev += 1; l.latest = l.draft; const r = { state: "COMMITTED", latest_change_no: l.rev }; l.commits[body.request_key] = r; return json(200, r);
    }
    if ((m = p.match(/^\/v1\/lessons\/([^/]+)$/)) && method === "GET") {
      const l = L(m[1]); if (!exists(l)) return problem(404, "NOT_FOUND", "레슨이 없습니다.");
      return json(200, { lesson_id: m[1], copies: { latest: !!l.latest, draft: !!l.draft, applied: false }, latest: l.latest ? { revision: l.rev, content: l.latest } : undefined });
    }
    if (method === "GET" && p === "/v1/commands/DRAFT_SAVE") {
      for (const l of Object.values(S.lessons)) if (l.receipts[q.get("request_key")]) return json(200, { kind: "DRAFT_SAVE", state: "COMMITTED", ...l.receipts[q.get("request_key")] });
      return problem(404, "NOT_FOUND", "명령 기록이 없습니다.");
    }
    // 업무
    if (method === "POST" && p === "/v1/works") {
      if (replay(body.request_key)) return json(replay(body.request_key).status, replay(body.request_key).body);
      const l = S.lessons[body.lesson_id];
      if (!l || !l.latest) return problem(409, "INVALID_PHASE", "확정한 레슨이 있어야 합니다.");
      const g = body.goals[0]; const id = uid();
      const w = { id, lessonId: body.lesson_id, sel: 1, accountId: g.external_account_id, answers: {}, goal: { id: uid(), effectId: uid(), prep_token: uid(), issues: [], prepared: false, info_digest: "", scope_digest: "" } };
      w.goal.issues = prepare({}); S.works[id] = w;
      return remember(body.request_key, { receipt: { work_id: id, state: "COMMITTED" }, current_work: workView(w) });
    }
    if ((m = p.match(/^\/v1\/works\/([^/]+)$/))) {
      const w = S.works[m[1]]; if (!w) return problem(404, "NOT_FOUND", "업무를 찾을 수 없습니다.");
      if (method === "GET") return json(200, workView(w));
      if (method === "PATCH") {
        if (replay(body.request_key)) return json(replay(body.request_key).status, replay(body.request_key).body);
        if (w.acceptedAt) return problem(409, "INVALID_PHASE", "이미 수락된 업무는 바꿀 수 없습니다.");
        if (body.expected_selection_change_no !== w.sel) return problem(409, "STALE_REVISION", "선택 내용이 바뀌었습니다.", { current_revision: w.sel });
        const e = body.edits[0];
        if (e.prep_token !== w.goal.prep_token) return problem(409, "STALE_REVISION", "준비 내용이 바뀌었습니다.");
        w.answers = { ...w.answers, ...e.answers };
        const issues = prepare(w.answers);
        Object.assign(w.goal, { issues, prep_token: uid(), prepared: true, info_digest: hash(sorted(w.answers)), scope_digest: hash([w.id, w.goal.id]) });
        return remember(body.request_key, { current_work: workView(w) });
      }
    }
    if ((m = p.match(/^\/v1\/works\/([^/]+)\/acceptance$/)) && method === "POST") {
      const w = S.works[m[1]]; if (!w) return problem(404, "NOT_FOUND", "업무를 찾을 수 없습니다.");
      if (replay(body.request_key)) return json(replay(body.request_key).status, replay(body.request_key).body);
      if (body.expected_selection_change_no !== w.sel) return problem(409, "STALE_REVISION", "선택 내용이 바뀌었습니다.", { current_revision: w.sel });
      if (w.acceptedAt) return problem(409, "INVALID_PHASE", "이미 수락된 업무입니다.");
      const it = body.goals[0]; const g = w.goal; let reason = null;
      if (!g.prepared || g.issues.some((i) => i.blocking)) reason = "NOT_READY";
      else if (it.review_scope_digest !== g.scope_digest || it.review_info_digest !== g.info_digest || it.prep_token !== g.prep_token) reason = "REVIEW_CHANGED";
      if (reason) return remember(body.request_key, { state: "COMMITTED", work_id: w.id, accepted_goal_ids: [], not_accepted: [{ goal_id: g.id, reason_code: reason }], selection_change_no: w.sel });
      w.acceptedAt = now(); w.sel += 1; w.rejected = takeRejected();
      return remember(body.request_key, { state: "COMMITTED", work_id: w.id, accepted_goal_ids: [g.id], not_accepted: [], selection_change_no: w.sel });
    }
    if ((m = p.match(/^\/v1\/works\/([^/]+)\/history$/)) && method === "GET") {
      const w = S.works[m[1]]; return w ? json(200, { items: history(w), coverage: "RETAINED_ONLY" }) : problem(404, "NOT_FOUND", "업무를 찾을 수 없습니다.");
    }
    if ((m = p.match(/^\/v1\/lessons\/([^/]+)\/work-summary$/)) && method === "GET") {
      const ws = Object.values(S.works).filter((w) => w.lessonId === m[1] && w.acceptedAt);
      const done = ws.filter(ended).length; const failed = ws.filter((w) => ended(w) && w.rejected).length;
      return json(200, { accepted_count: ws.length, running_count: ws.length - done, terminal_count: done, not_accepted_count: 0, all_accepted_terminal: ws.length === done,
        verdict_counts: { confirmed: done - failed, failed, unknown: 0, not_reached: 0 },
        items: ws.map((w) => ({ work_id: w.id, goal_id: w.goal.id, phase: phaseAt(w), accepted: true, result: resultOf(w) })), environment: "MOCK" });
    }
    if ((m = p.match(/^\/v1\/lessons\/([^/]+)\/applied$/)) && method === "GET") {
      const w = Object.values(S.works).filter((x) => x.lessonId === m[1] && x.acceptedAt && ended(x) && !x.rejected).pop();
      const src = { kind: "MOCK", revision: "mock-observer-1", environment: "MOCK" };
      const facts = w ? [["/title", w.answers["platform.title"]?.value], ["/native_id", "mock-" + w.id.slice(0, 8)], ["/submission", "SUBMITTED"]].map(([path, value]) => ({ path, value, source: src, verdict: "PRESENT" })) : [];
      return json(200, { lesson_id: m[1], targets: w ? [{ platform_id: "PL01", environment: "MOCK", kind: "PRODUCT", facts }] : [], has_applied: !!w });
    }
    // 인증(W03)
    if (method === "POST" && p === "/v1/access-contexts/authentication") {
      const a = body.action;
      if (a === "STATUS") { const x = S.accesses[body.access_id]; return x ? json(200, { action: a, current: accessView(x) }) : problem(404, "NOT_FOUND", "접근을 찾을 수 없습니다."); }
      if (body.request_key && replay(body.request_key)) return json(replay(body.request_key).status, replay(body.request_key).body); // 다시 보낸 요청에는 grant가 없다
      const grant = () => ({ viewer_grant: "sim-" + uid(), generation: 1, expires_at: new Date(now() + 300000).toISOString() });
      if (a === "OPEN") {
        const w = S.works[body.scope.work_id]; if (!w) return problem(404, "NOT_FOUND", "업무를 찾을 수 없습니다.");
        // 유효한 보존 인증이 있으면 새 업무는 grant 없이 바로 확인된다(R03 TASK-068 동작을 흉내).
        const reuse = Object.values(S.accesses).some((s) => s.retainedUntil > now());
        const x = { id: uid(), state: reuse ? "VERIFIED" : "HUMAN", workId: w.id }; S.accesses[x.id] = x;
        const first = { action: a, receipt: { kind: "AUTH_OPEN", state: "COMMITTED", access_id: x.id, generation: 1 }, current: accessView(x) };
        S.commands[body.request_key] = { status: 200, body: first };
        return json(200, reuse ? first : { ...first, grant: grant() });
      }
      const x = S.accesses[body.access_id]; if (!x) return problem(404, "NOT_FOUND", "접근을 찾을 수 없습니다.");
      if (a === "FINISH" || a === "REFRESH") if (x.state !== "HUMAN") return problem(409, "INVALID_PHASE", "사용자 인증 단계가 아니거나 만료됐습니다.");
      if (a === "FINISH") x.state = "VERIFIED"; else if (a === "CLOSE") x.state = "CLOSED";
      const out = { action: a, receipt: { kind: "AUTH_" + a, state: "COMMITTED", access_id: x.id, generation: 1 }, current: accessView(x) };
      S.commands[body.request_key] = { status: 200, body: out };
      return json(200, a === "REFRESH" ? { ...out, grant: grant() } : out);
    }
    // 합성 인증 보존(시연본은 암호화 저장 없이 만료 시각만 흉내 낸다)
    if ((m = p.match(/^\/v2\/access-contexts\/([^/]+)\/retentions$/))) {
      const x = S.accesses[m[1]]; if (!x) return problem(404, "NOT_FOUND", "접근을 찾을 수 없습니다.");
      if (method === "POST") { if (x.state !== "VERIFIED") return problem(409, "AUTH_REQUIRED", "현재 인증된 합성 계정만 보존할 수 있습니다."); x.retainedUntil = now() + 900000; }
      if (method === "DELETE") { x.retainedUntil = 0; x.state = "CLOSED"; return json(200, { access_id: x.id, generation: 1, revoked: true }); }
      const kept = x.retainedUntil > now();
      return json(200, { access_id: x.id, generation: 1, retained: kept, expires_at: new Date(kept ? x.retainedUntil : now()).toISOString() });
    }
    return problem(404, "NOT_FOUND", "지원하지 않는 요청입니다: " + method + " " + p);
  }

  return async function simFetch(url, init = {}) {
    if (!String(url).startsWith(MOCK_BASE)) throw new TypeError("모의 서버 밖의 주소는 호출하지 않습니다.");
    await new Promise((r) => setTimeout(r, latencyMs));
    const body = init.body ? JSON.parse(init.body) : undefined;
    const res = await route((init.method || "GET").toUpperCase(), url, body);
    save();
    return res;
  };
}

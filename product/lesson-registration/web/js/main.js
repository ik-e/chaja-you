// 홈(시안 A 온보딩) + 다섯 단계 메뉴 화면. 주소의 #/단계 로 화면을 바꾸고, 앞 단계가 끝나야 다음 단계 화면이 열린다.
// 홈은 시안 A 한 페이지 구성 그대로 아래로 내리며 다섯 단계가 무엇을 하는지와 지금 어디까지 왔는지를 한눈에 보여 준다.
// 각 단계 화면 왼쪽에는 모의 진행 가이드(할 일·필수 입력 점검·자동 세팅·시연 팁)를 둔다.
import { loadConfig } from "./config.js";
import { createApi } from "./api.js";
import { createProgress } from "./progress.js";
import { createLessonSession } from "./lessons.js";
import { createWorkSession } from "./works.js";
import { createAuthSession } from "./auth.js";
import { createLog } from "./activity.js";
import { SCENARIOS, createScenario, mountScenarioPanel } from "./scenario.js";
import { STEPS, STEP_IDS, LOCK_REASON, stepOf } from "./steps.js";
import { attentionOf, guideHTML } from "./guide.js";
import { overviewHTML, stateOf } from "./overview.js";
import { createWriteStage } from "./write.js";
import { createLoginStage } from "./login.js";
import { createReviewStage } from "./review.js";
import { createResultStage } from "./result.js";
import { toast } from "./ui.js";

const $ = (id) => document.getElementById(id);
const config = loadConfig();
const sim = window.__LR_SIM__ === true;
const demo = config.demo || sim; // 공유용 시연본은 항상 시연 모드
const scenario = createScenario({ sim, enabled: demo });
const base = createApi(config);
// 시연 조건 KM-T07(시연 모드에서만): 제출 요청은 실제로 보내고, 응답만 받지 못한 것처럼 버린다.
// 기본 모드에서는 이 래퍼를 쓰지 않는다(실제 연결 검증 결과를 화면이 바꾸지 않게).
const api = !demo ? base : { ...base, post: async (path, body, opts) => {
  const res = await base.post(path, body, opts);
  return /\/acceptance$/.test(path) && res.ok && scenario.take("lost") ? { ok: false, unknown: true, timedOut: false, status: 0, data: null, problem: null } : res;
} };
const progress = createProgress();
const log = createLog();
const stages = { write: createWriteStage(), login: createLoginStage(), review: createReviewStage(), result: createResultStage() };
const panelBody = (panel) => document.querySelector(`[data-panel="${panel}"] [data-body]`);

const isOpen = (s) => progress.open(s) || config.unlockAll;
const furthest = () => STEP_IDS.reduce((n, s, i) => (isOpen(s) ? i : n), 0);
const routeOf = () => { const h = location.hash.replace(/^#\/?/, ""); return STEP_IDS.includes(h) ? h : "home"; };
let current = "home", last = null, booted = false, reach = 0;

const ctx = {
  config, api, progress, toast, log, scenario,
  lesson: createLessonSession(api), works: createWorkSession(api), auth: createAuthSession(api),
  stage: (id) => stages[id],
  go(step) {
    const h = step === "home" ? "#/home" : "#/" + step;
    if (location.hash !== h) location.hash = h; else render();
  },
  /** 거부된 뒤 보완: 같은 레슨으로 새 등록을 준비한다(이미 끝난 업무는 다시 준비할 수 없다). */
  restart() {
    ctx.works.reset(); ctx.auth.reset();
    sessionStorage.removeItem("lr.work"); sessionStorage.removeItem("lr.access");
    progress.unmark("plan");
    log.add("보완하러 가기 · 레슨을 고친 뒤 다시 최신본을 확정해 주세요");
    ctx.go("basic");
  },
  onForm: () => paintGuide(),
  onStatus: () => { if (!booted) return; paintNav(); if (current === "home") paintOverview(); else paintGuide(); },
};

const attention = (s) => attentionOf(s, { tone: stages.result.summary()?.headline.tone, acceptPending: ctx.works.pending?.kind === "accept" });

// ---------- 화면 전환 ----------
function render() {
  let r = routeOf();
  if (r !== "home" && !isOpen(r)) {
    toast(LOCK_REASON[r]);
    r = STEP_IDS[furthest()];
    history.replaceState(null, "", "#/" + r);
  }
  current = r;
  $("v-home").hidden = r !== "home";
  $("v-flow").hidden = r === "home";
  if (r !== "home") {
    const s = stepOf(r);
    $("flow-script").textContent = s.script;
    $("flow-title").textContent = s.label;
    $("flow-lead").textContent = s.lead;
    $("flow-no").textContent = `STEP ${s.n}/${STEPS.length}`;
    document.querySelectorAll("[data-panel]").forEach((p) => { p.hidden = p.dataset.panel !== s.panel; });
    if (s.panel === "write") stages.write.setPart(r);
    paintGuide();
    paintFlowNav();
  }
  paintNav();
  if (r !== last) { window.scrollTo({ top: 0 }); document.title = r === "home" ? "차자유 · 레슨 등록 (크몽 모의)" : `${stepOf(r).label} · 차자유 (크몽 모의)`; }
  last = r;
  if (r === "home") paintOverview();
}

// ---------- 홈: 한눈에 보는 진행 절차 ----------
function snapshot() {
  const st = stages.write.snapshot();
  const w = ctx.works;
  const blocking = w.workId ? w.issues().filter((i) => i.blocking !== false).length : 0;
  return {
    state: Object.fromEntries(STEP_IDS.map((s) => [s, stateOf({ done: progress.done(s), open: isOpen(s), attention: attention(s) })])),
    basic: { items: stages.write.checklist("basic"), st },
    plan: { items: stages.write.checklist("plan"), st, spec: !w.workId ? null : w.ready() || w.accepted() ? "ok" : blocking ? String(blocking) : null },
    login: { hint: ctx.auth.current?.account_hint || "" },
    review: { accepted: w.accepted(), pending: w.pending?.kind === "accept", rev: ctx.lesson.view().latest?.revision ?? null },
    result: stages.result.summary(),
  };
}

function paintOverview() {
  const snap = snapshot();
  $("overview").innerHTML = overviewHTML(snap);
  document.querySelectorAll("#home-steps button[data-step]").forEach((b) => {
    const st = snap.state[b.dataset.step];
    b.dataset.state = st;
    b.querySelector("[data-hs-state]").textContent = { done: "완료", now: "지금 할 차례", locked: "잠김", check: "확인 필요" }[st];
  });
  requestAnimationFrame(drawThread);
}

function paintNav() {
  $("nav").querySelectorAll("a[data-step]").forEach((a) => {
    const s = a.dataset.step, open = isOpen(s);
    a.classList.toggle("locked", !open);
    a.classList.toggle("done", progress.done(s) && !attention(s));
    a.classList.toggle("warn", !!attention(s));
    a.setAttribute("aria-disabled", String(!open));
    if (s === current) a.setAttribute("aria-current", "step"); else a.removeAttribute("aria-current");
  });
  document.querySelectorAll("#home-steps button[data-step]").forEach((b) => {
    b.classList.toggle("locked", !isOpen(b.dataset.step));
    b.classList.toggle("done", progress.done(b.dataset.step) && !attention(b.dataset.step));
    b.classList.toggle("warn", !!attention(b.dataset.step));
  });
  $("cnt").textContent = current === "home" ? "홈" : `${stepOf(current).n}/${STEPS.length}`;
  const f = furthest();
  $("start-note").textContent = f > 0 ? `이어서 STEP ${f + 1} · ${STEPS[f].label}부터 진행합니다 · 모의 환경` : "모의 환경 · 다섯 단계 · 실제 크몽에는 아무것도 올라가지 않습니다";
}

function paintFlowNav() {
  const i = STEP_IDS.indexOf(current);
  const prev = document.querySelector('[data-nav="prev"]'), next = document.querySelector('[data-nav="next"]');
  prev.textContent = i === 0 ? "← 홈" : `← ${STEPS[i - 1].label}`;
  next.hidden = i === STEP_IDS.length - 1;
  if (!next.hidden) {
    next.textContent = `${STEPS[i + 1].label} →`;
    next.classList.toggle("is-primary", progress.done(current));
  }
}

function paintGuide() {
  if (current === "home") return;
  const s = stepOf(current);
  $("guide").innerHTML = guideHTML(current, {
    items: s.panel === "write" ? stages.write.checklist(current) : null,
    done: progress.done(current),
    attention: attention(current),
    available: (id) => scenario.available(SCENARIOS.find((x) => x.id === id) || {}),
    active: scenario.id,
    demo,
  });
}

function drawThread() {
  const svg = $("thread"), box = svg.parentElement;
  if ($("v-home").hidden) return;
  svg.style.height = "0px"; // 선 자체 높이가 다음 측정에 들어가 페이지가 계속 길어지지 않게 먼저 줄인다
  const w = box.clientWidth, h = box.scrollHeight;
  svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
  svg.style.height = h + "px";
  // 시안 A의 빨간 실: 실뭉치에서 풀려 단계 섹션을 차례로 지난다(시안의 선 그리기 그대로).
  let d = `M ${w * 0.9} 220`;
  document.querySelectorAll("#overview section.ov").forEach((sec, i) => {
    const y = sec.offsetTop + 28, x = i % 2 ? w * 0.86 : w * 0.3;
    d += ` C ${w * 0.95} ${y - 120}, ${w * 0.05} ${y - 80}, ${x} ${y} c 40 -40, 90 -10, 60 20 s -70 10, -30 -30`;
  });
  svg.innerHTML = `<path d="${d}"/>`;
}

// ---------- 동작 ----------
$("nav").addEventListener("click", (e) => {
  const a = e.target.closest("a[data-step]"); if (!a) return;
  e.preventDefault();
  if (!isOpen(a.dataset.step)) return toast(LOCK_REASON[a.dataset.step]);
  ctx.go(a.dataset.step);
});
$("start").addEventListener("click", () => ctx.go(STEP_IDS[furthest()]));
// 진행 현황 카드 → 아래 단계 설명으로 내려간다. 설명 안의 버튼 → 그 단계 화면으로 간다.
$("home-steps").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-step]"); if (!b) return;
  $("ov-" + b.dataset.step)?.scrollIntoView({ behavior: "smooth", block: "start" });
});
$("overview").addEventListener("click", (e) => {
  const b = e.target.closest("[data-go]"); if (!b) return;
  if (!isOpen(b.dataset.go)) return toast(LOCK_REASON[b.dataset.go]);
  ctx.go(b.dataset.go);
});
document.querySelector(".flow-nav").addEventListener("click", (e) => {
  const b = e.target.closest("[data-nav]"); if (!b) return;
  const i = STEP_IDS.indexOf(current);
  if (b.dataset.nav === "prev") return ctx.go(i === 0 ? "home" : STEP_IDS[i - 1]);
  if (!progress.done(current)) return toast(LOCK_REASON[STEP_IDS[i + 1]]);
  ctx.go(STEP_IDS[i + 1]);
});
$("guide").addEventListener("click", (e) => {
  const t = e.target.closest("button"); if (!t) return;
  if (t.dataset.act === "autofill") return stages.write.autofill();
  if (t.dataset.gfocus) return stages.write.focusPath(t.dataset.gfocus);
  if (t.dataset.gsc && !t.disabled) scenario.set(scenario.is(t.dataset.gsc) ? "normal" : t.dataset.gsc);
});
window.addEventListener("hashchange", () => { if (booted) render(); });
window.addEventListener("resize", () => requestAnimationFrame(drawThread));

progress.onChange(async () => {
  paintNav();
  if (booted) {
    const f = furthest();
    // 새 단계가 열리면 그 화면으로 넘어간다. 지금 화면이 잠기면(앞 단계를 되돌림) 열린 곳으로 돌아간다.
    if (f > reach && current !== "home") ctx.go(STEP_IDS[f]);
    else if (current !== "home" && !isOpen(current)) render();
    else if (current !== "home") { paintGuide(); paintFlowNav(); }
    else paintOverview();
    reach = f;
  }
  stages.write.refresh();
  await stages.login.sync();
  await stages.review.sync();
  stages.result.sync();
});

// ---------- 시연 조건 ----------
if (demo) mountScenarioPanel(scenario);
document.body.dataset.mode = demo ? "demo" : "live";
scenario.onChange((id) => {
  const sc = SCENARIOS.find((s) => s.id === id);
  log.add(`시연 조건: ${sc.label}(${sc.ref})`);
  toast(sc.hint);
  if (id === "restore") stages.write.demoRestore();
  stages.result.sync();
  paintGuide();
});

// ---------- 시작 ----------
(async () => {
  const badge = $("conn-badge");
  const res = await api.ping();
  badge.dataset.state = res.ok ? "up" : "down";
  badge.textContent = res.ok ? "서버 연결됨" : "서버 연결 안 됨";
})();

for (const id of ["login", "review", "result"]) stages[id].mount(panelBody(id), ctx);
// 새로고침 뒤 단계 상태는 서버 조회로 다시 판단한다. 그 전에는 화면을 고르지 않는다(잠긴 것으로 오판하지 않게).
const first = routeOf();
if (STEP_IDS.includes(first) && stepOf(first).panel === "write") stages.write.setPart(first);
await stages.write.mount(panelBody("write"), ctx);
await stages.login.sync();
await stages.review.sync();
stages.result.sync();
booted = true;
reach = furthest();
render();
document.body.dataset.booted = "1"; // 시험이 첫 화면 판단(단계 잠김)을 끝난 뒤에 보게 하는 표시

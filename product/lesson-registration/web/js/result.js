// 5단계 진행·결과(P5). 읽기 전용: 이 화면은 실행을 시키지 않고 서버에 저장된 진행·결과만 읽는다(AH-01).
// 결과가 확인되지 않은 것(UNKNOWN 등)을 성공처럼 보이지 않게 하고, 실패와 구분해 안내한다.
import { esc, problemHTML } from "./ui.js";

export const PHASE_TEXT = { ACCEPTED: "승인됨 · 실행 대기", EXECUTING: "크몽에 올리는 중", VERIFYING: "올라간 내용을 확인하는 중", ENDED: "끝남" };
export const RESULT_TEXT = {
  UNDETERMINED: "아직 결과가 정해지지 않았습니다.",
  CONFIRMED: "크몽에 올라간 것을 확인했습니다.",
  FAILED: "올리지 못했습니다.",
  UNKNOWN: "올라갔는지 확인하지 못했습니다. 같은 내용을 다시 올리지 말고 크몽에서 먼저 확인해 주세요.",
  NOT_REACHED: "실행까지 가지 못했습니다.",
};

/** 화면 판정: 완료(done)는 서버가 CONFIRMED를 돌려준 경우뿐이다. */
export function describe(goal) {
  const phase = goal?.item?.phase, result = goal?.item?.result;
  const terminal = phase === "ENDED";
  return { phase, result, terminal, ok: terminal && result === "CONFIRMED", problem: terminal && result !== "CONFIRMED" };
}
/** 실행이 시작된 횟수(시도 기록 중 STARTED). 결과를 다시 읽어도 이 값은 늘면 안 된다. */
export const startedCount = (history) => (history?.items || []).filter((i) => i.record_kind === "ATTEMPT" && i.attempt_event?.stage === "STARTED").length;

export function createResultStage({ pollMs = 2000, maxPolls = 150 } = {}) {
  let ctx, root, works, alive = false, timer = null, seq = 0, polls = 0;
  let data = { summary: null, applied: null, history: null }, reread = null, alertHTML = "";

  const q = (s) => root.querySelector(s);
  const goal = () => works.goal();

  async function readAll() {
    const lessonId = works.work.lesson_id;
    const [summary, applied, history] = await Promise.all([
      ctx.api.get(`/v1/lessons/${lessonId}/work-summary`),
      ctx.api.get(`/v1/lessons/${lessonId}/applied`),
      ctx.api.get(`/v1/works/${works.workId}/history?limit=20`),
    ]);
    return { summary, applied, history };
  }

  function appliedHTML() {
    const a = data.applied; if (!a?.ok) return "";
    const facts = (a.data.targets || []).flatMap((t) => t.facts || []).filter((f) => f.verdict === "PRESENT");
    if (!facts.length) return `<p class="fine">확인된 반영 값이 아직 없습니다.</p>`;
    return `<table class="cmp"><thead><tr><th>항목</th><th>값</th></tr></thead><tbody>${facts.map((f) => `<tr><td>${esc(f.path)}</td><td>${esc(f.value)}</td></tr>`).join("")}</tbody></table>
      <p class="fine">모의 크몽에서 확인된 값입니다(${esc(facts[0].source?.environment || "")}).</p>`;
  }

  function render() {
    const d = describe(goal());
    const eff = goal().effects || [];
    const started = startedCount(data.history?.ok ? data.history.data : null);
    q("[data-alerts]").innerHTML = alertHTML;
    q("[data-main]").innerHTML = `<div class="card ${d.ok ? "" : "pink"}"><h3>진행 상태</h3>
      <p class="status ${d.ok ? "is-ok" : ""}" data-phase>${esc(PHASE_TEXT[d.phase] || d.phase || "")}</p>
      <p data-result>${esc(d.terminal ? RESULT_TEXT[d.result] || d.result : "결과를 기다리는 중입니다. 이 화면을 닫아도 진행은 멈추지 않습니다.")}</p>
      ${eff.length ? `<p class="fine" data-effects>실행: ${esc(eff.map((e) => e.attempt).join(", "))}</p>` : ""}
      ${d.terminal ? `<h3>크몽에 반영된 값</h3>${appliedHTML()}` : ""}
      <h3>기록</h3>${historyHTML()}
      <div class="btn-row"><button class="btn" data-act="reread">저장된 결과 다시 읽기</button></div>
      <p class="fine" data-reread>${reread ? esc(reread) : "다시 읽어도 크몽에 다시 올리지 않고, 저장된 결과만 읽습니다."}</p>
      <p class="fine" data-started>실행 시작 기록: ${started}건</p></div>`;
  }

  const KIND = { ACCEPTANCE: "승인", ATTEMPT: "실행", JUDGMENT: "확인" };
  function historyHTML() {
    const h = data.history; if (!h?.ok) return `<p class="fine">기록을 불러오지 못했습니다.</p>`;
    const items = [...h.data.items].reverse();
    return `<ol class="log" data-history>${items.map((i) => `<li>${esc(KIND[i.record_kind] || i.record_kind)}${i.attempt_event ? ` · ${esc(i.attempt_event.stage)}` : ""}${i.judgment ? ` · ${esc(i.judgment.verdict)}` : ""} <span class="fine">${esc(i.recorded_at)}</span></li>`).join("")}</ol>`;
  }

  async function refresh(mine) {
    const r = await works.reload();
    if (!alive || mine !== seq) return;
    if (r.kind !== "opened") { alertHTML = r.result ? problemHTML(r.result) : ""; if (r.kind === "notfound") alertHTML = `<div class="alert is-err" role="alert"><p>업무를 찾을 수 없습니다.</p></div>`; q("[data-alerts]").innerHTML = alertHTML; schedule(mine); return; }
    alertHTML = "";
    const d = describe(goal());
    if (d.terminal || polls === 0) data = await readAll();
    if (!alive || mine !== seq) return; // 늦게 온 응답이 새 화면을 덮지 않게 한다
    if (d.terminal) ctx.progress.mark("result");
    render();
    if (!d.terminal) schedule(mine);
  }

  function schedule(mine) {
    if (++polls > maxPolls) { alertHTML = `<div class="alert is-warn" role="alert"><p>오래 걸리고 있습니다. 나중에 이 화면을 다시 열어 확인해 주세요.</p></div>`; q("[data-alerts]").innerHTML = alertHTML; return; }
    timer = setTimeout(() => refresh(mine), pollMs);
  }

  async function doReread() {
    const before = startedCount(data.history?.ok ? data.history.data : null);
    const mine = seq;
    const r = await works.reload();
    if (!alive || mine !== seq) return;
    if (r.kind !== "opened") { alertHTML = r.result ? problemHTML(r.result) : ""; q("[data-alerts]").innerHTML = alertHTML; return; }
    data = await readAll();
    if (!alive || mine !== seq) return;
    const after = startedCount(data.history?.ok ? data.history.data : null);
    reread = after === before ? `다시 읽었습니다. 실행 시작 기록은 ${before}건 그대로입니다(다시 실행되지 않았습니다).` : `다시 읽었더니 실행 시작 기록이 ${before}건에서 ${after}건으로 바뀌었습니다. 진행 중이던 실행이 기록된 것입니다.`;
    render();
  }

  return {
    async mount(body, context) {
      ctx = context; root = body; alive = true; works = ctx.works; seq++; polls = 0; reread = null; alertHTML = ""; data = { summary: null, applied: null, history: null };
      if (!works.workId || !works.goal()) { root.innerHTML = `<div class="alert is-warn" role="alert"><p><b>확인할 업무가 없습니다.</b> 앞 단계를 먼저 마쳐 주세요.</p></div>`; return; }
      root.innerHTML = `<div data-alerts></div><div data-main></div>`;
      root.addEventListener("click", onClick);
      const mine = seq;
      await refresh(mine);
    },
    unmount() { alive = false; seq++; clearTimeout(timer); root?.removeEventListener("click", onClick); },
  };
  function onClick(e) { if (e.target.closest('[data-act="reread"]')) doReread(); }
}

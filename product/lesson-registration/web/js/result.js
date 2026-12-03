// 4단계 진행·결과(시안 A 'result'). 읽기 전용: 이 화면은 실행을 시키지 않고 서버에 저장된 진행·결과만 읽는다(AH-01).
// 제출 실행·심사 접수·심사 결과·공개 상태·반영된 내용을 나눠 보여 주고, 확인되지 않은 것(UNKNOWN 등)을 성공처럼 보이지 않게 한다.
import { esc, problemHTML } from "./ui.js";

export const PHASE_TEXT = { ACCEPTED: "승인됨 · 실행 대기", EXECUTING: "크몽에 올리는 중", VERIFYING: "올라간 내용을 확인하는 중", ENDED: "끝남" };
export const RESULT_TEXT = {
  UNDETERMINED: "아직 결과가 정해지지 않았습니다.",
  CONFIRMED: "크몽 심사 접수를 확인했습니다.",
  FAILED: "크몽이 접수를 거부했습니다.",
  UNKNOWN: "접수됐는지 확인하지 못했습니다. 같은 내용을 다시 올리지 말고 크몽에서 먼저 확인해 주세요.",
  NOT_REACHED: "실행까지 가지 못했습니다.",
};
const STATE_TEXT = { wait: "대기", doing: "진행 중", ok: "확인됨", err: "실패", unknown: "불명" };

/** 화면 판정: 완료(ok)는 서버가 ENDED+CONFIRMED를 돌려준 경우뿐이다. */
export function describe(goal) {
  const phase = goal?.item?.phase, result = goal?.item?.result;
  const terminal = phase === "ENDED";
  return { phase, result, terminal, ok: terminal && result === "CONFIRMED", problem: terminal && result !== "CONFIRMED" };
}
/** 실행이 시작된 횟수(시도 기록 중 STARTED). 결과를 다시 읽어도 이 값은 늘면 안 된다. */
export const startedCount = (history) => (history?.items || []).filter((i) => i.record_kind === "ATTEMPT" && i.attempt_event?.stage === "STARTED").length;

/** 다섯 줄 상태. 서버 값(phase·result·기록)에서만 만든다. 심사 결과·공개는 크몽이 정하므로 모의 범위에서는 대기로 둔다. */
export function linesOf({ goal, pending = false, started = 0, rev = null, nativeId = null } = {}) {
  const L = (id, label, state, text) => ({ id, label, state, text });
  if (pending) {
    return [L("exec", "제출 실행", "unknown", "요청 응답을 받지 못함"), L("receipt", "심사 접수", "unknown", "접수 여부 확인 중"),
      L("review", "심사 결과", "wait", "접수 후 크몽이 결정"), L("public", "공개 상태", "wait", "비공개"), L("content", "반영된 내용", "wait", "확인 전")];
  }
  const d = describe(goal);
  if (!goal?.item?.accepted) {
    return [L("exec", "제출 실행", "wait", "대기"), L("receipt", "심사 접수", "wait", "대기"), L("review", "심사 결과", "wait", "접수 후 크몽이 결정"),
      L("public", "공개 상태", "wait", "비공개"), L("content", "반영된 내용", "wait", "확인 전")];
  }
  const exec = d.phase === "ACCEPTED" ? ["wait", "실행 대기(승인됨)"] : d.phase === "EXECUTING" ? ["doing", "크몽 등록 화면에 입력 중"]
    : d.result === "NOT_REACHED" ? ["err", "실행까지 가지 못함"] : started ? ["ok", `실행됨 · 시작 기록 ${started}건`] : ["doing", "실행 기록 확인 중"];
  const receipt = !d.terminal ? (d.phase === "VERIFYING" ? ["doing", "접수 여부 확인 중"] : ["wait", "대기"])
    : d.result === "CONFIRMED" ? ["ok", "심사 접수 확인" + (nativeId ? ` · ${nativeId}` : "")]
    : d.result === "FAILED" ? ["err", "크몽이 접수 거부"] : d.result === "UNKNOWN" ? ["unknown", "접수 여부 확인 못 함"] : ["err", "실행되지 않음"];
  const content = d.ok ? ["ok", `최신본 ${rev ? "v" + rev : ""} 반영 확인`] : d.terminal && d.result === "UNKNOWN" ? ["unknown", "확인 못 함"] : d.terminal ? ["wait", "반영값으로 기록하지 않음"] : ["wait", "확인 전"];
  return [L("exec", "제출 실행", ...exec), L("receipt", "심사 접수", ...receipt), L("review", "심사 결과", "wait", d.ok ? "심사 중 · 크몽이 결정" : "접수 후 크몽이 결정"),
    L("public", "공개 상태", "wait", "비공개"), L("content", "반영된 내용", ...content)];
}

/** 결과 상단 한 줄 요약. 접수·승인·공개를 섞지 않는다(CD-06). */
export function headline({ goal, pending = false, rev = null } = {}) {
  const d = describe(goal);
  if (pending) return { tone: "unknown", title: "심사 접수 여부를 아직 확인하지 못했습니다", body: "제출 요청 뒤 응답이 끊겼습니다. 중복 등록을 막기 위해 다시 제출하지 않고, 접수 여부만 확인합니다." };
  if (!goal?.item?.accepted) return { tone: "idle", title: "아직 제출 요청이 없습니다", body: "미리보기에서 내용을 확인하고 승인하면 진행 상황이 여기 표시됩니다." };
  if (!d.terminal) return { tone: "doing", title: "제출을 진행하고 있습니다", body: `승인한 최신본 ${rev ? "v" + rev : ""}만 크몽 등록 화면에 입력합니다. 창을 닫아도 진행 기록은 남습니다.` };
  if (d.ok) return { tone: "ok", title: "크몽 심사 접수를 확인했습니다", body: "접수 확인일 뿐 심사 승인이나 공개가 아닙니다. 심사 결과는 크몽이 결정합니다." };
  if (d.result === "FAILED") return { tone: "err", title: "크몽이 접수를 거부했습니다", body: "크몽이 알려 준 사유를 보완한 뒤 새로 확정·승인해야 합니다. 이번 내용은 반영값으로 기록하지 않았습니다." };
  if (d.result === "UNKNOWN") return { tone: "unknown", title: "심사 접수 여부를 아직 확인하지 못했습니다", body: RESULT_TEXT.UNKNOWN };
  return { tone: "err", title: "실행까지 가지 못했습니다", body: "크몽에는 아무것도 올라가지 않았습니다. 레슨을 확인한 뒤 새로 확정·승인해 주세요." };
}

export function createResultStage({ pollMs = 2000, maxPolls = 150 } = {}) {
  let ctx, root, works, alive = false, timer = null, seq = 0, polls = 0, polling = false, busy = false;
  let data = { applied: null, history: null }, reread = null, alertHTML = "", dupNote = "", announced = "", endedFor = null;

  const q = (s) => root.querySelector(s);
  const goal = () => works.goal();
  const pending = () => works.pending?.kind === "accept";
  const rev = () => ctx.lesson.view().latest?.revision ?? null;
  const started = () => startedCount(data.history?.ok ? data.history.data : null);
  const nativeId = () => (data.applied?.ok ? (data.applied.data.targets || []).flatMap((t) => t.facts || []).find((f) => f.path === "/native_id" && f.verdict === "PRESENT")?.value : null);
  const failReason = () => (data.history?.ok ? data.history.data.items.find((i) => i.record_kind === "JUDGMENT" && i.judgment?.verdict === "FAILED")?.judgment?.reason : null);

  async function readAll() {
    const lessonId = works.work.lesson_id;
    const [applied, history] = await Promise.all([
      ctx.api.get(`/v1/lessons/${lessonId}/applied`),
      ctx.api.get(`/v1/works/${works.workId}/history`, { query: { limit: 20 } }),
    ]);
    return { applied, history };
  }

  function actionsHTML() {
    const d = describe(goal());
    if (pending()) {
      return `<button class="p-btn is-primary" data-act="recheck" ${busy ? 'disabled aria-busy="true"' : ""}>${busy ? '<span class="p-spin"></span>확인 중' : "접수 여부 다시 확인"}</button>
        <p class="p-hint" style="flex-basis:100%">다시 제출 버튼은 제공하지 않습니다. 같은 요청으로 접수 여부만 확인합니다.</p>`;
    }
    if (!works.workId || !goal()?.item?.accepted) return `<button class="p-btn" data-act="write">레슨 작성으로</button>`;
    const out = [`<button class="p-btn" data-act="reread" ${busy ? "disabled" : ""}>저장된 결과 다시 읽기</button>`];
    if (d.terminal && d.result === "FAILED") {
      out.unshift(`<div class="p-alert is-err" style="flex-basis:100%" data-reason><strong>크몽 제공 사유</strong><p>${esc(failReason() || "사유가 기록되지 않았습니다.")}</p></div>`);
      out.push(`<button class="p-btn is-primary" data-act="restart">보완하러 가기</button>`);
    } else if (d.terminal) {
      if (d.ok && ctx.scenario.is("duplicate") && works.canResend) out.push(`<button class="p-btn" data-act="dup" ${busy ? "disabled" : ""}>같은 내용 다시 제출해 보기</button>`);
      out.push(`<button class="p-btn" data-act="write">레슨 수정하기</button>`);
    }
    out.push(`<p class="p-hint" style="flex-basis:100%" data-reread>${esc(reread || "다시 읽어도 크몽에 다시 올리지 않고, 저장된 결과만 읽습니다.")}</p>`);
    out.push(`<p class="p-fine" style="flex-basis:100%;margin:0" data-started>실행 시작 기록: ${started()}건</p>`);
    if (dupNote) out.push(`<p class="p-state is-ok" style="flex-basis:100%" data-dup>${esc(dupNote)}</p>`);
    return out.join("");
  }

  /** 홈의 '한눈에 보는 진행 절차'에 쓰는 요약(결과 화면과 같은 판정). */
  function summary() {
    const g = goal(); const accepted = !!g?.item?.accepted; const p = pending();
    return {
      lines: linesOf({ goal: accepted ? g : null, pending: p, started: started(), rev: rev(), nativeId: nativeId() }),
      headline: headline({ goal: accepted ? g : null, pending: p, rev: rev() }),
    };
  }

  function render() {
    if (!alive) return;
    const g = goal(); const accepted = !!g?.item?.accepted; const p = pending();
    const lines = linesOf({ goal: accepted ? g : null, pending: p, started: started(), rev: rev(), nativeId: nativeId() });
    q("[data-lines]").innerHTML = alertHTML + `<ol class="p-lines">${lines.map((l) => `<li class="p-line is-${l.state}" data-line="${l.id}"><span class="p-line-label">${esc(l.label)}</span><span class="p-badge is-${l.state}">${STATE_TEXT[l.state]}</span><span class="p-line-text">${esc(l.text)}</span></li>`).join("")}</ol>`;
    q("[data-actions]").innerHTML = actionsHTML();
    const h = headline({ goal: accepted ? g : null, pending: p, rev: rev() });
    const v = q("[data-verdict]");
    v.className = "verdict tone-" + h.tone;
    const d = describe(g);
    v.innerHTML = `<div><h3 data-headline>${esc(h.title)}</h3><p>${esc(h.body)}</p></div><small data-phase="${esc(d.phase || "")}">${accepted || p ? `업무 ${esc(String(works.workId).slice(0, 8))} · 최신본 v${esc(rev())}${d.phase ? " · " + esc(PHASE_TEXT[d.phase] || d.phase) : ""}` : "chajayou · mock"}</small>`;
    renderLog();
    ctx.onStatus?.();
    if (accepted && d.terminal && announced !== works.workId + d.result) {
      announced = works.workId + d.result;
      ctx.log.add(h.title, d.ok ? "ok" : d.result === "UNKNOWN" ? "warn" : "err");
    }
  }
  function renderLog() {
    const items = ctx.log.items().slice(0, 7);
    q("[data-log]").innerHTML = items.length ? `<ul class="p-log">${items.map((l) => `<li class="is-${esc(l.kind)}"><time>${esc(l.at)}</time>${esc(l.text)}</li>`).join("")}</ul>` : '<p class="p-empty">아직 기록이 없습니다.</p>';
  }

  async function refresh(mine) {
    const r = await works.reload();
    if (!alive || mine !== seq) return;
    if (r.kind !== "opened") { alertHTML = r.kind === "notfound" ? `<div class="p-alert is-err" role="alert"><p>업무를 찾을 수 없습니다.</p></div>` : r.result ? problemHTML(r.result) : ""; render(); return schedule(mine); }
    alertHTML = "";
    const d = describe(goal());
    if (d.terminal || polls === 0 || d.phase === "VERIFYING") data = await readAll();
    if (!alive || mine !== seq) return; // 늦게 온 응답이 새 화면을 덮지 않게 한다
    if (d.terminal) ctx.progress.mark("result");
    render();
    if (!d.terminal) schedule(mine); else { polling = false; endedFor = works.workId; }
  }

  function schedule(mine) {
    if (++polls > maxPolls) { polling = false; alertHTML = `<div class="p-alert is-warn" role="alert"><p>오래 걸리고 있습니다. 나중에 이 화면을 다시 열어 확인해 주세요.</p></div>`; render(); return; }
    timer = setTimeout(() => refresh(mine), pollMs);
  }

  function startPolling() {
    if (polling) return;
    polling = true; polls = 0; seq++; clearTimeout(timer);
    refresh(seq);
  }

  async function act(fn) { if (busy) return; busy = true; render(); try { await fn(); } finally { busy = false; render(); } }

  const doReread = () => act(async () => {
    const before = started();
    const r = await works.reload();
    if (!alive) return;
    if (r.kind !== "opened") { alertHTML = r.result ? problemHTML(r.result) : ""; return; }
    data = await readAll();
    const after = started();
    reread = after === before ? `다시 읽었습니다. 실행 시작 기록은 ${before}건 그대로입니다(다시 실행되지 않았습니다).` : `다시 읽었더니 실행 시작 기록이 ${before}건에서 ${after}건으로 바뀌었습니다. 진행 중이던 실행이 기록된 것입니다.`;
    ctx.log.add("저장된 결과 다시 읽기 · " + (after === before ? "실행 횟수 그대로" : "새 실행 기록 반영"));
  });

  // KM-T07: 응답을 못 받은 제출 요청은 같은 키·같은 내용으로만 다시 보낸다(서버가 이미 받았으면 같은 영수증).
  const doRecheck = () => act(async () => {
    const r = await works.retryPending();
    if (!alive) return;
    if (r.kind === "unknown") { ctx.log.add("접수 여부 확인 실패 · 다시 제출하지 않음", "warn"); return; }
    await ctx.stage("review").settle(r);
    if (r.kind === "accepted") { ctx.log.add("같은 요청으로 확인: 제출 요청이 기록되어 있음(중복 제출 없음)", "ok"); startPolling(); }
  });

  // KM-T08: 같은 내용을 다시 제출해 본다. 같은 요청 키로 보내므로 서버는 기존 접수를 돌려주고 새로 실행하지 않는다.
  const doDup = () => act(async () => {
    const before = started();
    const r = await works.resendLastAccept();
    if (!alive) return;
    if (r.kind !== "accepted") { dupNote = ""; alertHTML = r.result ? problemHTML(r.result) : ""; return; }
    await works.reload(); data = await readAll();
    const after = started();
    dupNote = `중복 요청을 막았습니다: 같은 요청으로 확인되어 새로 제출하지 않았습니다(실행 시작 기록 ${before}건 → ${after}건).`;
    ctx.log.add("KM-T08 중복 요청 · 기존 접수로 확인, 새 제출 없음", "ok");
  });

  function onClick(e) {
    const b = e.target.closest("[data-act]"); if (!b) return;
    ({ reread: doReread, recheck: doRecheck, dup: doDup, write: () => ctx.go("basic"), restart: () => ctx.restart() })[b.dataset.act]?.();
  }

  return {
    mount(body, context) {
      ctx = context; root = body; alive = true; works = ctx.works;
      root.innerHTML = `<div class="grid"><div class="card"><div data-lines></div><div class="btn-row" data-actions style="margin-top:14px"></div></div>
        <div style="display:grid;gap:14px;align-content:start"><div class="verdict tone-idle" data-verdict></div><div class="card pink"><h3>지나온 기록</h3><div data-log></div></div></div></div>`;
      root.addEventListener("click", onClick);
      ctx.log.onChange(() => alive && renderLog());
      render();
    },
    /** 단계 상태가 바뀌면 다시 그리고, 제출 요청이 수락된 상태면 서버 결과를 읽기 시작한다. */
    sync() {
      if (!alive) return;
      if (!ctx.progress.open("result")) { clearTimeout(timer); polling = false; reread = null; dupNote = ""; data = { applied: null, history: null }; render(); return; }
      // 끝난 업무는 다시 폴링하지 않는다(다시 읽기는 사람이 버튼으로만).
      if (works.workId && goal()?.item?.accepted && endedFor !== works.workId) startPolling();
      else render();
    },
    summary: () => (alive ? summary() : null),
    unmount() { alive = false; seq++; clearTimeout(timer); root?.removeEventListener("click", onClick); },
  };
}

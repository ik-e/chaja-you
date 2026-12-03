// 4단계 미리보기·승인(P4). 서버가 준비한 검토 내용을 보여 주고, 사람이 직접 승인해야 수락된다.
// 승인은 실행이 아니다: 수락 직후에도 effect는 NOT_ATTEMPTED이며 크몽에는 아무것도 올라가지 않는다(다음 단계에서 실행).
import { TIERS, PKG_FIELDS, TOP_FIELDS } from "./kmong-form.js";
import { won } from "./lesson-fields.js";
import { esc, problemHTML } from "./ui.js";

export const REASON_TEXT = {
  GOAL_NOT_SELECTED: "이 업무 항목이 선택된 상태가 아닙니다.",
  APPROVAL_KIND_MISMATCH: "승인 종류가 맞지 않습니다.",
  NOT_READY: "아직 준비가 끝나지 않았습니다. 크몽 준비로 돌아가 확인해 주세요.",
  NOT_ELIGIBLE: "지금은 이 등록을 진행할 수 없는 상태입니다.",
  LATEST_CHANGED: "그 사이 레슨 내용이 바뀌었습니다. 크몽 준비부터 다시 확인해 주세요.",
  ACCOUNT_UNAVAILABLE: "연결한 크몽 계정을 쓸 수 없는 상태입니다.",
  NOT_APPROVABLE: "승인할 수 있는 검토 내용이 없습니다.",
  REVIEW_CHANGED: "검토한 뒤 내용이 바뀌었습니다. 다시 확인하고 승인해 주세요.",
  CONSENT_MISMATCH: "필요한 동의 항목이 맞지 않습니다. 다시 확인해 주세요.",
};

const optLabel = (f, v) => f.options?.find((o) => o.value === v)?.label || v;

/** 서버 검토 값이 비어 있을 때 보여 줄, 사람이 입력한 값 요약. 서버가 만든 값이 아님을 화면에 밝힌다. */
export function summarizeInput(st) {
  if (!st) return [];
  const rows = [];
  for (const f of TOP_FIELDS) {
    const v = st.top?.[f.key];
    if (v) rows.push([f.label, f.type === "select" ? optLabel(f, v) : String(v).length > 80 ? String(v).slice(0, 80) + "…" : v]);
  }
  return rows;
}

export function createReviewStage() {
  let ctx, root, works, alive = false, busy = false, alertHTML = "", checks = { scope: false, info: false, consents: {} }, done = null;

  const q = (s) => root.querySelector(s);
  const rv = () => works.goal().review;
  const savedInput = () => JSON.parse(sessionStorage.getItem(`lr.ans.${works.workId}`) || "null");

  function valuesHTML() {
    const r = rv();
    if (r.values?.length) {
      return `<table class="cmp"><tbody>${r.values.map((v) => `<tr><th>${esc(v.label || v.key || "")}</th><td>${esc(typeof v.value === "object" ? JSON.stringify(v.value) : v.value)}</td></tr>`).join("")}</tbody></table>`;
    }
    const st = savedInput();
    const top = summarizeInput(st).map(([k, v]) => `<tr><th>${esc(k)}</th><td>${esc(v)}</td></tr>`).join("");
    const pk = (st?.packages || []).map((p, i) => `<tr><td>${esc(TIERS[i].tier)}</td><td>${esc(p.title)}</td><td>${p.amount_vat_included_krw ? esc(won(Number(p.amount_vat_included_krw))) : ""}</td><td>${esc(p.minutes_per_session)}분 × ${esc(p.sessions)}회</td></tr>`).join("");
    return `<p class="fine" data-input-note>서버가 계산한 검토 값이 아직 비어 있어, 입력하신 값을 그대로 보여 드립니다.</p>
      <table class="cmp"><tbody>${top}</tbody></table>
      <table class="cmp"><thead><tr><th>요금제</th><th>제목</th><th>금액(월 총액)</th><th>시간·횟수</th></tr></thead><tbody>${pk}</tbody></table>`;
  }

  function approvalHTML() {
    const r = rv();
    const consent = (r.consents || []).map((c) => `<label class="check"><input type="checkbox" data-consent="${esc(c.kind)}" ${checks.consents[c.kind] ? "checked" : ""}> ${esc(c.kind)} 동의</label>`).join("");
    return `<label class="check"><input type="checkbox" data-scope ${checks.scope ? "checked" : ""}> 크몽에 새 서비스 1개를 등록하는 것을 승인합니다.</label>
      ${r.information_required ? `<label class="check"><input type="checkbox" data-info ${checks.info ? "checked" : ""}> 위 등록 내용을 확인했고 이 내용으로 올리는 것을 승인합니다.</label>` : ""}${consent}`;
  }

  const allChecked = () => checks.scope && (!rv().information_required || checks.info) && (rv().consents || []).every((c) => checks.consents[c.kind]);

  function render() {
    q("[data-alerts]").innerHTML = alertHTML + (works.pending ? `<div class="alert is-warn" role="alert" data-pending><p><b>서버 응답을 받지 못했습니다.</b> 승인이 반영됐는지 아직 알 수 없습니다.</p>
      <div class="btn-row"><button class="btn" data-act="retry">같은 내용으로 다시 시도</button></div><p class="fine">같은 요청으로 보내므로 두 번 승인되지 않습니다.</p></div>` : "");
    const r = rv(); const acc = auth_hint();
    if (works.accepted()) {
      const eff = works.goal().effects || [];
      q("[data-main]").innerHTML = `<div class="card pink"><h3>승인했습니다</h3>
        <p class="status is-ok" data-accepted>승인이 기록되었습니다. 아직 크몽에는 아무것도 올라가지 않았습니다.</p>
        <p class="fine" data-effects>실행 상태: ${esc(eff.map((e) => e.attempt).join(", ") || "기록 없음")}${eff.length && eff.every((e) => e.attempt === "NOT_ATTEMPTED") ? " (아직 실행 전)" : ""}</p>
        <div class="btn-row"><button class="btn is-primary" data-act="next">진행·결과로 →</button></div></div>`;
      return;
    }
    q("[data-main]").innerHTML = `<div class="grid"><div class="card"><h3>등록될 내용</h3>${valuesHTML()}</div>
      <div class="card pink"><h3>확인하고 승인</h3>
        <p class="fine" data-kind>${r.preview_kind === "EXPECTED" ? "예상 미리보기입니다. 실제 크몽 화면과 다를 수 있습니다." : esc(r.preview_kind || "")}</p>
        ${acc ? `<p class="fine">로그인한 계정: ${esc(acc)}</p>` : ""}
        <p class="fine">승인해도 바로 올라가지 않습니다. 승인 뒤 다음 단계에서 실행됩니다.</p>
        ${approvalHTML()}
        <div class="btn-row"><button class="btn is-primary" data-act="accept" ${allChecked() && !busy && !works.pending ? "" : "disabled"}>승인하기</button>
        <button class="btn" data-act="back">크몽 준비로 돌아가기</button></div></div></div>`;
  }
  const auth_hint = () => ctx.auth?.current?.account_hint || "";

  async function doAccept() {
    if (busy || !allChecked()) return;
    busy = true; alertHTML = ""; render();
    const r = await works.accept({ consents: checks.consents });
    busy = false;
    if (!alive) return;
    if (r.kind === "accepted") { await works.reload(); ctx.progress.mark("review"); ctx.toast("승인했습니다."); }
    else if (r.kind === "not_accepted") alertHTML = `<div class="alert is-err" role="alert"><p><b>승인되지 않았습니다.</b></p><ul>${r.reasons.map((c) => `<li>${esc(REASON_TEXT[c] || c)}</li>`).join("")}</ul></div>`;
    else if (r.kind === "stale") { await works.reload(); alertHTML = `<div class="alert is-err" role="alert"><p><b>업무 내용이 바뀌어 현재 상태를 다시 불러왔습니다.</b> 내용을 확인하고 다시 승인해 주세요.</p></div>`; }
    else if (r.kind === "rejected") alertHTML = problemHTML(r.result);
    else if (r.kind === "reserved") alertHTML = `<div class="alert is-warn" role="alert"><p>요청을 접수했습니다. 잠시 뒤 다시 확인해 주세요.</p></div>`;
    render();
  }

  async function doRetry() {
    busy = true; render();
    const r = await works.retryPending();
    busy = false;
    if (!alive) return;
    if (r.kind === "accepted") { await works.reload(); ctx.progress.mark("review"); }
    else if (r.kind === "not_accepted") alertHTML = `<div class="alert is-err" role="alert"><p><b>승인되지 않았습니다.</b></p><ul>${r.reasons.map((c) => `<li>${esc(REASON_TEXT[c] || c)}</li>`).join("")}</ul></div>`;
    else if (r.kind === "stale" || r.kind === "rejected") { await works.reload(); alertHTML = r.result ? problemHTML(r.result) : ""; }
    render();
  }

  function onChange(e) {
    const t = e.target;
    if (t.matches("[data-scope]")) checks.scope = t.checked;
    else if (t.matches("[data-info]")) checks.info = t.checked;
    else if (t.dataset.consent) checks.consents[t.dataset.consent] = t.checked;
    else return;
    q('[data-act="accept"]').disabled = !(allChecked() && !busy && !works.pending);
  }
  function onClick(e) {
    const b = e.target.closest("[data-act]"); if (!b) return;
    ({ accept: doAccept, retry: doRetry, back: () => ctx.go("ready"), next: () => ctx.go("result") })[b.dataset.act]?.();
  }

  return {
    async mount(body, context) {
      ctx = context; root = body; alive = true; works = ctx.works;
      checks = { scope: false, info: false, consents: {} }; alertHTML = ""; busy = false;
      if (!works.workId || !works.goal()) { root.innerHTML = `<div class="alert is-warn" role="alert"><p><b>검토할 준비 결과가 없습니다.</b> 앞 단계를 먼저 마쳐 주세요.</p></div>`; return; }
      root.innerHTML = `<div data-alerts></div><div data-main></div>`;
      root.addEventListener("click", onClick); root.addEventListener("change", onChange);
      // 서버의 현재 상태를 다시 읽어 낡은 화면으로 승인하지 않는다.
      const r = await works.reload();
      if (!alive) return;
      if (r.kind !== "opened") { alertHTML = r.result ? problemHTML(r.result) : ""; q("[data-alerts]").innerHTML = alertHTML; return; }
      if (works.accepted()) ctx.progress.mark("review");
      else if (!works.ready()) { root.innerHTML = `<div class="alert is-warn" role="alert"><p><b>준비가 끝나지 않았습니다.</b> 크몽 준비에서 확인해 주세요.</p></div>`; return; }
      render();
    },
    unmount() { alive = false; root?.removeEventListener("click", onClick); root?.removeEventListener("change", onChange); },
  };
}

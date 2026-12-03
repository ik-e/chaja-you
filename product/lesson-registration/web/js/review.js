// 3단계 미리보기·승인(시안 A 'review'). 크몽에 올라갈 내용을 보여 주고, 사람이 동의해야 제출 요청(수락)이 된다.
// 승인은 실행이 아니다: 수락 직후에도 effect는 NOT_ATTEMPTED이며, 실행·확인은 서버 작업자가 하고 결과 단계에서 읽는다.
import { TIERS, categoryLabel, deliveryLabel } from "./kmong-form.js";
import { esc, problemHTML, won } from "./ui.js";

export const REASON_TEXT = {
  GOAL_NOT_SELECTED: "이 업무 항목이 선택된 상태가 아닙니다.",
  APPROVAL_KIND_MISMATCH: "승인 종류가 맞지 않습니다.",
  NOT_READY: "아직 크몽 규격 확인이 끝나지 않았습니다. 레슨 작성에서 다시 확정 저장해 주세요.",
  NOT_ELIGIBLE: "지금은 이 등록을 진행할 수 없는 상태입니다.",
  LATEST_CHANGED: "그 사이 레슨 최신본이 바뀌었습니다. 레슨 작성에서 다시 확정 저장해 주세요.",
  ACCOUNT_UNAVAILABLE: "연결한 크몽 계정을 쓸 수 없는 상태입니다.",
  NOT_APPROVABLE: "승인할 수 있는 검토 내용이 없습니다.",
  REVIEW_CHANGED: "검토한 뒤 내용이 바뀌었습니다. 다시 확인하고 승인해 주세요.",
  CONSENT_MISMATCH: "필요한 동의 항목이 맞지 않습니다. 다시 확인해 주세요.",
};

const cut = (s, n) => (String(s || "").length > n ? String(s).slice(0, n) + "…" : String(s || ""));

/** 미리보기 카드 값. 서버 검토 값(review.values)이 비어 있어 강사 입력값을 그대로 보여 준다(만들어 내지 않음). */
export function previewOf(st) {
  if (!st) return null;
  const p0 = st.packages?.[0] || {};
  return {
    category: categoryLabel(st.category_path) || "카테고리 미선택",
    title: st.title || "(제목 없음)",
    desc: cut(st.description, 140),
    price: won(p0.amount_vat_included_krw),
    duration: p0.minutes_per_session ? `회당 ${p0.minutes_per_session}분 · 월 ${p0.sessions || "—"}회` : "—",
    place: deliveryLabel(st.delivery) || "—",
    packages: (st.packages || []).map((p, i) => ({ tier: TIERS[i]?.label, title: p.title, amount: won(p.amount_vat_included_krw), time: `${p.minutes_per_session || "—"}분 × ${p.sessions || "—"}회` })),
  };
}

export function createReviewStage() {
  let ctx, root, works, alive = false, busy = false, alertHTML = "", agree = false, consents = {};

  const q = (s) => root.querySelector(s);
  const rv = () => works.goal()?.review;
  const input = () => { try { return JSON.parse(sessionStorage.getItem(`lr.ans.${works.workId}`) || "null"); } catch { return null; } };
  const latest = () => ctx.lesson.view().latest;
  const sent = () => works.accepted() || works.pending?.kind === "accept";

  function previewHTML() {
    const d = previewOf(input()) || { category: "카테고리 미선택", title: "레슨을 작성하면 여기에 보입니다", desc: "", price: "—", duration: "—", place: "—", packages: [] };
    const L = latest();
    const serverValues = rv()?.values?.length;
    return `<article class="p-preview" aria-label="크몽 등록 미리보기"><div class="p-thumb" aria-hidden="true"><span>대표 이미지</span></div>
      <div class="p-preview-body"><p class="p-cat">${esc(d.category)}</p><h4 data-preview-title>${esc(d.title)}</h4><p class="p-desc">${esc(d.desc)}</p>
      <dl class="p-meta"><div><dt>기본 가격</dt><dd>${esc(d.price)}</dd></div><div><dt>진행 시간</dt><dd>${esc(d.duration)}</dd></div><div><dt>진행 방식</dt><dd>${esc(d.place)}</dd></div></dl>
      <p class="p-ver">올라갈 내용: 최신본 ${L ? "v" + L.revision : "없음"}</p></div></article>
      ${d.packages.length ? `<table class="p-pkgs-mini"><thead><tr><th>요금제</th><th>제목</th><th>월 총액</th><th>시간·횟수</th></tr></thead><tbody>${d.packages.map((p) => `<tr><td>${esc(p.tier)}</td><td>${esc(p.title)}</td><td>${esc(p.amount)}</td><td>${esc(p.time)}</td></tr>`).join("")}</tbody></table>` : ""}
      ${works.workId && !serverValues ? '<p class="p-fine" data-input-note>서버가 계산한 검토 값이 아직 비어 있어, 입력하신 값을 그대로 보여 드립니다.</p>' : ""}
      ${rv()?.preview_kind === "EXPECTED" ? '<p class="p-fine" data-kind>예상 미리보기입니다. 실제 크몽 화면과 다를 수 있습니다.</p>' : ""}`;
  }

  function approveHTML() {
    const L = latest(); const r = rv();
    const pend = works.pending?.kind === "accept";
    if (works.accepted()) {
      const eff = works.goal().effects || [];
      return `<h3>최종 승인</h3><div class="p-approve"><p class="p-state is-ok" data-accepted>제출 요청을 기록했습니다. 승인만으로는 아직 크몽에 아무것도 올라가지 않았습니다.</p>
        <p class="p-fine" data-effects>실행 상태: ${esc(eff.map((e) => e.attempt).join(", ") || "기록 없음")}${eff.length && eff.every((e) => e.attempt === "NOT_ATTEMPTED") ? " (아직 실행 전)" : ""}</p>
        <div class="btn-row"><button class="p-btn is-primary" data-act="next">진행·결과 보기</button></div></div>`;
    }
    const extra = (r?.consents || []).map((c) => `<label class="p-check is-sm"><input type="checkbox" data-consent="${esc(c.kind)}" ${consents[c.kind] ? "checked" : ""}><span>${esc(c.kind)} 동의</span></label>`).join("");
    const can = agree && (r?.consents || []).every((c) => consents[c.kind]) && !busy && !pend && works.ready();
    return `<h3>최종 승인</h3><p class="desc">로그인은 크몽 화면에서, 승인은 차자유 화면에서 합니다.</p>
      <div class="p-approve"><label class="p-check"><input type="checkbox" data-agree ${agree ? "checked" : ""}><span>위 미리보기 내용(최신본 ${L ? "v" + L.revision : ""})을 크몽 심사에 제출하는 데 동의합니다.</span></label>${extra}
      <button class="p-btn is-primary is-lg" data-act="submit" ${can ? "" : "disabled"} ${busy ? 'aria-busy="true"' : ""}>${busy ? '<span class="p-spin"></span>요청 중' : "크몽 심사 제출 요청"}</button>
      <p class="p-fine">승인한 내용만 제출합니다. 승인 뒤 레슨을 고치면 승인이 해제됩니다.</p>
      ${ctx.auth.current?.account_hint ? `<p class="p-fine">로그인한 계정: ${esc(ctx.auth.current.account_hint)}</p>` : ""}</div>`;
  }

  function render() {
    if (!alive) return;
    q("[data-preview]").innerHTML = previewHTML();
    q("[data-approve]").innerHTML = alertHTML + approveHTML();
  }

  async function submit() {
    if (busy || !agree) return;
    busy = true; alertHTML = ""; render();
    ctx.log.add(`크몽 심사 제출 요청(최신본 v${latest()?.revision})`);
    // 승인 항목: 범위 승인과 정보 승인을 사람이 동의한 한 번의 체크로 함께 보낸다(서버 digest를 그대로 싣는다).
    const r = await works.accept({ consents });
    busy = false;
    if (!alive) return;
    await settle(r);
  }

  async function settle(r) {
    if (r.kind === "accepted") {
      await works.reload(); ctx.progress.mark("review");
      ctx.log.add("제출 요청 기록됨 · 아직 실행 전(NOT_ATTEMPTED)", "ok"); ctx.toast("제출 요청을 기록했습니다.");
    } else if (r.kind === "unknown") {
      // 응답 유실: 서버가 받았는지 모른다. 다시 제출하지 않고 결과 단계에서 같은 요청으로 확인만 한다(KM-T07).
      ctx.progress.mark("review");
      ctx.log.add("제출 요청 응답을 받지 못함 · 접수 여부 확인 필요", "warn");
    } else if (r.kind === "not_accepted") {
      alertHTML = `<div class="p-alert is-err" role="alert"><strong>승인되지 않았습니다.</strong><ul>${r.reasons.map((c) => `<li>${esc(REASON_TEXT[c] || c)}</li>`).join("")}</ul></div>`;
      ctx.log.add("제출 요청이 승인되지 않음: " + r.reasons.join(", "), "err");
    } else if (r.kind === "stale") { await works.reload(); alertHTML = `<div class="p-alert is-err" role="alert"><strong>업무 내용이 바뀌어 현재 상태를 다시 불러왔습니다.</strong><p>내용을 확인하고 다시 승인해 주세요.</p></div>`; }
    else if (r.kind === "rejected") alertHTML = problemHTML(r.result);
    else if (r.kind === "reserved") alertHTML = `<div class="p-alert is-warn" role="alert"><p>요청을 접수했습니다. 잠시 뒤 다시 확인해 주세요.</p></div>`;
    render();
  }

  function onChange(e) {
    const t = e.target;
    if (t.matches("[data-agree]")) agree = t.checked;
    else if (t.dataset.consent) consents[t.dataset.consent] = t.checked;
    else return;
    render();
  }
  function onClick(e) {
    const b = e.target.closest("[data-act]"); if (!b) return;
    ({ submit, next: () => ctx.go("result") })[b.dataset.act]?.();
  }

  /** 앞 단계가 바뀌면(재확정·재로그인) 동의를 풀고 서버 상태를 다시 읽는다. */
  async function sync() {
    if (!alive) return;
    if (!ctx.progress.open("review")) { if (!sent()) { agree = false; consents = {}; } alertHTML = ""; render(); return; }
    if (works.workId && !works.pending) {
      const r = await works.reload(); // 낡은 화면으로 승인하지 않게 서버 상태를 다시 읽는다
      if (!alive) return;
      if (r.kind !== "opened" && r.result) alertHTML = problemHTML(r.result);
    }
    if (sent()) ctx.progress.mark("review");
    render();
  }

  return {
    mount(body, context) {
      ctx = context; root = body; alive = true; works = ctx.works;
      root.innerHTML = `<div class="grid"><div class="card" data-preview></div><div class="card pink" data-approve></div></div>`;
      root.addEventListener("click", onClick); root.addEventListener("change", onChange);
      render();
    },
    sync, settle, render,
    unmount() { alive = false; root?.removeEventListener("click", onClick); root?.removeEventListener("change", onChange); },
  };
}

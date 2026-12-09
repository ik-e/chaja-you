// 홈(온보딩) 아래로 이어지는 '한눈에 보는 진행 절차'. 시안 A 한 페이지 구성(단계별 섹션 + 빨간 선)을 그대로 쓰되,
// 여기서는 입력하지 않고 각 단계가 무엇을 하는지와 지금 어디까지 왔는지만 보여 준다. 실제 입력·승인은 단계 화면에서 한다.
// 화면 상태를 바꾸지 않는 순수 함수(HTML만 만든다).
import { STEPS, LOCK_REASON } from "./steps.js";
import { TIERS, categoryLabel } from "./kmong-form.js";
import { esc, won } from "./ui.js";

export const ABOUT = {
  basic: ["크몽 서비스 제목(10~30자)과 카테고리를 고릅니다.", "서비스 설명을 100자 이상 적고, 모의 대표 이미지 1장을 씁니다.", "'다음'은 편집본만 저장합니다. 크몽에는 아무것도 보내지 않습니다."],
  plan: ["모집 형태·진행 방식·제공 절차·준비사항을 채웁니다.", "요금제 STANDARD·DELUXE·PREMIUM의 월 금액·회당 시간·횟수를 정합니다.", "'최신본 확정하고 다음'은 최신본을 만들고 크몽 규격 확인까지 합니다."],
  login: ["크몽 공식 창에서 강사님이 직접 로그인합니다.", "차자유는 아이디·비밀번호를 받거나 저장하지 않습니다.", "서버가 계정을 따로 확인해야 다음 단계가 열립니다."],
  review: ["크몽에 올라갈 내용을 미리보기로 그대로 확인합니다.", "동의한 뒤 '크몽 심사 제출 요청'을 한 번만 누릅니다.", "승인은 실행이 아닙니다. 실제 제출은 서버 작업자가 합니다."],
  result: ["제출 실행·심사 접수·심사 결과·공개 상태·반영 내용을 나눠 봅니다.", "'다시 읽기'는 저장된 결과만 읽고 다시 실행하지 않습니다.", "응답이 끊기면 다시 제출하지 않고 접수 여부만 확인합니다."],
};
const BADGE = { done: "완료", now: "지금 할 차례", locked: "잠김", check: "확인 필요" };
const STATE_TEXT = { wait: "대기", doing: "진행 중", ok: "확인됨", err: "실패", unknown: "불명" };

/** 단계 상태: 끝냄(done) / 열려 있고 아직 안 끝냄(now) / 앞 단계가 남음(locked). */
export const stateOf = ({ done, open, attention }) => (attention ? "check" : done ? "done" : open ? "now" : "locked");

const count = (items) => `${items.filter((i) => i.done).length}/${items.length}칸 채움`;
const row = (k, v) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`;

function nowBody(step, s) {
  if (step === "basic") {
    const st = s.basic.st;
    return `<p class="ov-count">${count(s.basic.items)}</p><dl class="ov-kv">${row("제목", st.title || "아직 없음")}${row("카테고리", categoryLabel(st.category_path) || "아직 고르지 않음")}${row("대표 이미지", st.use_image ? "모의 이미지 1장" : "아직 없음")}</dl>`;
  }
  if (step === "plan") {
    const st = s.plan.st;
    const spec = s.plan.spec === "ok" ? "크몽 규격 확인 완료" : s.plan.spec ? `크몽 규격: 고칠 곳 ${s.plan.spec}곳` : "규격 확인 전";
    return `<p class="ov-count">${count(s.plan.items)} · ${esc(spec)}</p>
      <table class="p-pkgs-mini"><thead><tr><th>요금제</th><th>월 총액</th><th>회당 시간 × 횟수</th></tr></thead><tbody>${TIERS.map((t, i) => { const p = st.packages[i]; return `<tr><td>${esc(t.label)}</td><td>${esc(won(p.amount_vat_included_krw))}</td><td>${esc(`${p.minutes_per_session || "—"}분 × ${p.sessions || "—"}회`)}</td></tr>`; }).join("")}</tbody></table>`;
  }
  if (step === "login") {
    return `<p class="ov-count">${s.state.login === "done" ? "로그인 확인됨" + (s.login.hint ? ` · ${esc(s.login.hint)}` : "") : "로그인 전"}</p>`;
  }
  if (step === "review") {
    const r = s.review;
    const text = r.accepted ? `제출 요청 기록됨 · 최신본 v${r.rev ?? "—"} (승인만으로는 아직 실행 전)` : r.pending ? "제출 요청 응답 확인 중" : "승인 전";
    return `<p class="ov-count">${esc(text)}</p>`;
  }
  return `<ol class="p-lines">${(s.result?.lines || []).map((l) => `<li class="p-line is-${l.state}"><span class="p-line-label">${esc(l.label)}</span><span class="p-badge is-${l.state}">${STATE_TEXT[l.state]}</span><span class="p-line-text">${esc(l.text)}</span></li>`).join("")}</ol>`;
}

function sideHTML(step, s, state) {
  const btn = `<button class="p-btn ${state === "now" ? "is-primary" : ""}" type="button" data-go="${step}" ${state === "locked" ? 'aria-disabled="true"' : ""}>${state === "done" || state === "check" ? "이 화면 다시 보기" : "이 화면으로 가기"} →</button>`;
  const lock = state === "locked" ? `<p class="p-fine">${esc(LOCK_REASON[step] || "")}</p>` : "";
  if (step === "result" && s.result?.headline) {
    const h = s.result.headline;
    return `<div class="verdict tone-${h.tone}" data-ov-verdict><div><h3>${esc(h.title)}</h3><p>${esc(h.body)}</p></div><small>chajayou · mock</small></div>
      <div class="btn-row">${btn}</div>${lock}`;
  }
  const msg = { done: "이 단계를 마쳤습니다. 다시 열어 고칠 수 있습니다.", now: "지금 진행할 단계입니다.", locked: "앞 단계를 마치면 열립니다.", check: "성공으로 확인되지 않았습니다. 화면에서 상태를 확인해 주세요." }[state];
  return `<div class="card pink ov-side"><p class="ov-badge is-${state}">${BADGE[state]}</p><p class="desc">${esc(msg)}</p><div class="btn-row">${btn}</div>${lock}</div>`;
}

/** s: { state: {단계: done|now|locked}, basic, plan, login, review, result } */
export function overviewHTML(s) {
  return STEPS.map((st) => {
    const state = s.state[st.id];
    return `<section class="step ov is-${state}" id="ov-${st.id}" data-ov="${st.id}">
      <p class="script">${esc(st.script)}</p>
      <div class="sec-head"><div><h2><span class="ov-n">${st.n}</span>${esc(st.label)}</h2><p class="lead">${esc(st.lead)}</p></div><span class="ov-badge is-${state}" data-ov-state>${BADGE[state]}</span></div>
      <div class="grid"><div class="card"><h3>이 단계에서 하는 일</h3><ol class="ov-about">${ABOUT[st.id].map((t) => `<li>${esc(t)}</li>`).join("")}</ol>
        <div class="ov-now"><p class="ov-h">지금 상태</p>${nowBody(st.id, s)}</div></div>
        <div class="ov-right">${sideHTML(st.id, s, state)}</div></div>
    </section>`;
  }).join("");
}

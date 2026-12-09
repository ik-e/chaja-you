// 2단계 크몽 로그인(시안 A 'login'). '크몽 로그인 창 열기'를 누르면 사이트별 로그인 모달이 열리고,
// 모달 안의 공식 창 자리에 R05 Viewer를 붙인다. Viewer가 없으면 모의 공식 창(아이디·비밀번호 칸 없음)으로 대신한다.
// 완료 표시는 서버가 독립 확인한 결과(FINISH → VERIFIED·USABLE·MATCHED·GRANTED)일 때만 한다.
// 자격 증명은 이 화면·R03가 받지 않는다. viewer_grant는 메모리에서 Viewer로 넘기고 바로 비운다(저장 금지).
import { JUDGE_TEXT, judge, retentionText } from "./auth.js";
import { loadViewer } from "./viewer-host.js";
import { esc, problemHTML } from "./ui.js";

const KEY = "lr.access";
// 사이트 목록: 이번 모의 범위에서 로그인할 수 있는 곳은 크몽(PL01)뿐이다. 숨고(PL02)는 모의 포트만 있어 '준비 중'.
export const SITES = [
  { id: "PL01", name: "크몽", host: "kmong.com", ready: true },
  { id: "PL02", name: "숨고", host: "soomgo.com", ready: false },
];

const HEAD = {
  idle: ["크몽 로그인이 필요합니다", "크몽 공식 로그인 창에서 강사님이 직접 로그인합니다. 차자유는 아이디·비밀번호를 받거나 저장하지 않습니다."],
  opening: ["크몽 로그인 창을 확인하고 있어요", "열린 창에서 로그인을 마치면 서버가 계정을 따로 확인한 뒤 다음 단계가 열립니다."],
  ok: ["크몽 로그인을 확인했습니다", "로그인 완료는 제출 승인이 아닙니다. 다음 단계에서 올라갈 내용을 직접 확인하고 승인해 주세요."],
  expired: ["로그인 세션이 만료되었습니다", "안전을 위해 실행을 멈추고 로그인 창을 정리했습니다. 제출된 내용은 없습니다."],
  failed: ["로그인을 확인하지 못했습니다", ""],
};

export function createLoginStage({ viewerLoader = loadViewer } = {}) {
  let ctx, root, auth, alive = false, handle = null;
  let busy = false, viewerState = "none"; // none | loading | ready | absent | lost
  let modalOpen = false, alertHTML = "", seq = 0, expired = false, retentionMessage = "", retentionLoadedFor = null;

  const q = (s) => root.querySelector(s);
  const modal = () => document.getElementById("modal-root");
  const work = () => ctx.works;
  const judged = () => judge(auth.current, { write: true });

  const persist = () => auth.access && sessionStorage.setItem(KEY, JSON.stringify({ ...auth.access, workId: work().workId, scopeNo: auth.scopeNo }));
  const forget = () => sessionStorage.removeItem(KEY);
  function detach() { handle?.dispose?.(); handle = null; }

  function cardState() {
    const j = judged();
    if (j.done) return "ok";
    if (expired) return "expired";
    if (modalOpen || j.code === "human") return "opening";
    if (auth.access && ["mismatch", "denied", "unusable", "unknown", "blocked"].includes(j.code)) return "failed";
    return "idle";
  }

  // ---------- 카드(섹션 안) ----------
  // 크몽 가입과 본인·전문가 인증은 강사가 미리 끝내야 하는 선행 조건이다(서비스가 대행하지 않음, R02 의견 7).
  // 필수 절차와 선택 설정의 구분은 R02·R05 기록이 나오면 문구를 갱신한다.
  const PREREQ = '<p class="p-fine" data-prereq>크몽 가입과 본인·전문가 인증은 미리 마쳐 주세요. 차자유가 대신하지 않습니다.</p>';
  function render() {
    if (!alive) return;
    const st = cardState(); const [h, p] = HEAD[st];
    const body = st === "failed" ? JUDGE_TEXT[judged().code] : p;
    const win = st === "ok" ? "✓ 로그인됨" : st === "expired" ? "세션 만료" : st === "opening" ? "로그인 진행 중…" : "크몽 로그인 화면 자리";
    const btn = st === "ok" ? `<button class="p-btn is-primary" data-act="next">미리보기로 이동</button>`
      : st === "opening" ? `<button class="p-btn is-primary" data-act="reopen">로그인 창으로 돌아가기</button>`
      : `<button class="p-btn is-primary" data-act="open" ${busy ? "disabled" : ""}>${st === "idle" ? "크몽 인증 확인" : "다시 로그인"}</button>`;
    const hint = auth.current?.account_hint && st === "ok" ? `<p class="p-fine" data-account>로그인한 계정: ${esc(auth.current.account_hint)} · 연결한 계정과 같음(서버 확인)</p>` : "";
    const kept = retentionText(auth);
    const note = retentionMessage && retentionLoadedFor === `${auth.access?.accessId}:${auth.access?.generation}` ? `<p class="p-fine" role="status">${esc(retentionMessage)}</p>` : "";
    const retention = st !== "ok" ? "" : kept.state === "reused"
      ? `<p class="p-fine" role="status" data-reused data-retention-state="reused">${esc(kept.text)}</p>` : kept.state === "retained" || kept.state === "expired"
      ? `<p class="p-fine" role="status" data-retained data-retention-state="${kept.state}">${esc(kept.text)} Windows DPAPI로 암호화해 이 Windows 사용자 계정에만 둡니다.</p><button class="p-btn" data-act="revoke-retained" ${busy ? "disabled" : ""}>보존 철회 및 이후 실행 차단</button>`
      : `<div class="p-retention" data-retention-state="${kept.state}"><p class="p-fine">${esc(kept.text)}</p>${kept.state === "unknown" ? `<button class="p-btn" data-act="recheck-retention" ${busy ? "disabled" : ""}>보존 여부 다시 확인</button>` : ""}<label><input type="checkbox" data-retain-consent> (선택) 이 합성 시연을 위해 로그인 상태를 이 Windows 사용자 계정에 최대 15분 보존하는 데 동의합니다.</label><button class="p-btn" data-act="retain" ${busy ? "disabled" : ""}>동의하고 합성 로그인 상태 보존</button>${note}</div>`;
    q("[data-card]").innerHTML = `<div class="p-login is-${st === "failed" ? "expired" : st}" data-login-state="${st}"><div class="p-login-win" aria-hidden="true"><div class="p-win-bar"><i></i><i></i><i></i><span>kmong.com · 공식 로그인</span></div>
      <div class="p-win-body">${win}</div></div>
      <div class="p-login-copy"><h3>${esc(h)}</h3><p data-status>${esc(body)}</p>${btn}${hint}${retention}${PREREQ}</div></div>`;
    if (modalOpen) renderModal();
  }

  // ---------- 모달 ----------
  function screenHTML() {
    const j = judged();
    if (busy && !auth.access) return `<div class="cj-screen is-busy">로그인 창을 여는 중…</div>`;
    if (j.done) return `<div class="cj-screen is-ok">✓ 로그인됨</div>`;
    if (viewerState === "ready" || viewerState === "loading") return `<div class="cj-viewer" data-viewer id="viewer-container" data-testid="kmong-viewer-slot"></div>`;
    if (viewerState === "lost") return `<div class="cj-screen"><div><p class="cj-brand">kmong</p><p>로그인 화면 연결이 끊겼습니다. 새로 받아 주세요.</p><button class="p-btn" data-act="reconnect" ${busy ? "disabled" : ""}>다시 연결</button></div></div>`;
    // Viewer가 이 주소에 없을 때(IF-06 합의 전): 모의 공식 창. 아이디·비밀번호 입력칸은 만들지 않는다.
    return `<div class="cj-screen" data-mock-window><div><p class="cj-brand">kmong</p><p>모의 공식 로그인 화면입니다.<br>실제 크몽에서는 이 자리에 크몽 로그인 화면이 그대로 보입니다.</p>
      <button class="cj-mockbtn" data-act="finish" ${busy || j.code !== "human" ? "disabled" : ""}>${busy ? "확인 중…" : "모의 계정으로 로그인"}</button></div></div>`;
  }

  function renderModal() {
    const j = judged();
    const pend = auth.pending ? `<div class="p-alert is-warn" role="alert" data-pending><strong>서버 응답을 받지 못했습니다.</strong><p>처리 여부를 아직 알 수 없습니다.</p><div class="btn-row"><button class="p-btn" data-act="retry">같은 내용으로 다시 시도</button></div></div>` : "";
    const foot = viewerState === "ready" && j.code === "human"
      ? `<div class="btn-row"><button class="p-btn is-primary" data-act="finish" ${busy ? "disabled" : ""}>로그인 완료</button><button class="p-btn" data-act="cancel">취소</button></div>`
      : `<div class="btn-row"><button class="p-btn" data-act="cancel" ${busy ? "disabled" : ""}>취소</button></div>`;
    const keep = modal().querySelector("[data-viewer]"); // 붙어 있는 Viewer는 다시 그리지 않는다
    const html = `<div class="cj-modal" data-modal><div class="cj-dialog" role="dialog" aria-modal="true" aria-labelledby="cj-title">
      <header><h3 id="cj-title">플랫폼 로그인</h3><button class="cj-x" data-act="cancel" aria-label="닫기">×</button></header>
      <div class="cj-body"><p class="p-hint">이 서비스를 쓰려면 등록할 사이트마다 강사님이 직접 로그인해야 합니다. 차자유는 아이디·비밀번호를 받거나 저장하지 않습니다.</p>
        <div class="cj-sites" role="list">${SITES.map((s) => `<span role="listitem" class="cj-site ${s.ready ? "is-on" : ""}" data-site="${s.id}">${esc(s.name)}${s.ready ? "" : "<small>준비 중</small>"}</span>`).join("")}</div>
        ${alertHTML}${pend}
        <div class="p-login-win"><div class="p-win-bar"><i></i><i></i><i></i><span>kmong.com · 공식 로그인</span></div><div data-screen>${screenHTML()}</div></div>
        <p class="p-state" data-modal-status>${esc(modalStatus())}</p>${foot}
        ${viewerState === "absent" ? '<p class="p-fine" data-viewer-note>실제 로그인 화면(R05 Viewer)은 같은 주소에서 제공될 때 나타납니다(IF-06 합의 전). 지금은 모의 확인만 합니다.</p>' : ""}</div></div></div>`;
    if (keep && (viewerState === "ready" || viewerState === "loading")) {
      // Viewer 캔버스를 유지한 채 나머지만 바꾼다.
      const tmp = document.createElement("div"); tmp.innerHTML = html;
      const next = tmp.querySelector("[data-viewer]");
      if (next) next.replaceWith(keep);
      modal().replaceChildren(...tmp.childNodes);
    } else modal().innerHTML = html;
  }

  function modalStatus() {
    const j = judged();
    if (!auth.access) return busy ? "로그인을 준비하고 있습니다." : "";
    if (j.code !== "human") return JUDGE_TEXT[j.code] || "";
    if (viewerState === "loading") return "로그인 화면을 불러오는 중입니다…";
    if (viewerState === "ready") return "로그인 화면에서 직접 로그인한 뒤 '로그인 완료'를 눌러 주세요.";
    if (viewerState === "absent") return "모의 공식 창에서 '모의 계정으로 로그인'을 누르면 서버가 계정을 확인합니다.";
    return "";
  }

  function showModal() { modalOpen = true; renderModal(); modal().querySelector(".cj-x")?.focus(); document.addEventListener("keydown", onKey); }
  function hideModal() { modalOpen = false; modal().innerHTML = ""; document.removeEventListener("keydown", onKey); q('[data-act="open"],[data-act="next"],[data-act="reopen"]')?.focus(); }
  function onKey(e) { if (e.key === "Escape") cancel(); }

  async function attachViewer() {
    const grant = auth.takeGrant();
    if (!grant) { viewerState = "lost"; return; }
    viewerState = "loading"; render();
    const mine = ++seq;
    const mod = await viewerLoader();
    if (!alive || mine !== seq) return;
    if (!mod) { viewerState = "absent"; render(); return; }
    detach();
    try {
      handle = mod.mount(modal().querySelector("[data-viewer]"), grant, (ev) => {
        if (!alive || mine !== seq) return;
        if (ev === "ready") viewerState = "ready"; else { viewerState = "lost"; detach(); }
        render();
      });
    } catch { viewerState = "lost"; }
    render();
  }

  async function run(fn) {
    if (busy) return null;
    busy = true; alertHTML = ""; render();
    const r = await fn();
    busy = false;
    if (!alive) return r;
    if (r.kind === "rejected") alertHTML = problemHTML(r.result);
    else if (r.kind === "reserved") alertHTML = `<div class="p-alert is-warn" role="alert"><p>요청을 접수했습니다. 잠시 뒤 다시 확인해 주세요.</p></div>`;
    return r;
  }

  // ---------- 동작 ----------
  async function open() {
    if (!ctx.progress.open("login")) return ctx.toast("먼저 레슨 최신본을 확정하고 크몽 규격 확인을 마쳐 주세요.");
    expired = false;
    const j = judged();
    if (j.code === "human" && auth.access) {
      showModal();
      if (!auth.hasGrant && viewerState !== "absent") await reconnect();
      return;
    }
    detach(); viewerState = "none"; forget(); auth.reset(); ctx.progress.unmark("login");
    const r = await run(() => auth.open(work().work));
    if (r?.kind === "ok") {
      persist();
      if (judged().done) {
        await syncRetentionStatus();
        hideModal(); ctx.progress.mark("login");
        ctx.log.add("보존된 합성 인증으로 크몽 계정을 확인했습니다.", "ok");
      } else {
        ctx.log.add("크몽 로그인 창 열기");
        showModal();
        await attachViewer();
      }
    } else if (r) showModal();
    render();
  }

  async function reconnect() {
    detach();
    const r = await run(() => auth.refresh());
    if (r?.kind === "ok") await attachViewer();
    render();
  }

  async function finish() {
    // 시연 조건 KM-T04: 로그인을 마치기 전에 세션이 만료된 상황. 서버에 실제로 CLOSE를 보내 접근을 닫는다.
    if (ctx.scenario.take("authExpired")) {
      const r = await run(() => auth.close());
      if (r?.kind === "ok") {
        detach(); forget(); expired = true; hideModal();
        ctx.log.add("KM-T04 로그인 세션 만료 · 실행을 멈추고 로그인 창을 정리함(제출 없음)", "err");
        ctx.toast("로그인 세션이 만료되었습니다. 다시 로그인해 주세요.");
      }
      render(); return;
    }
    const r = await run(() => auth.finish());
    if (r?.kind === "ok") {
      detach();
      if (judged().done) {
        await syncRetentionStatus();
        hideModal(); ctx.progress.mark("login");
        ctx.log.add("크몽 로그인 확인(서버: VERIFIED · 계정 일치)", "ok");
        ctx.toast("크몽 로그인을 확인했습니다.");
      } else ctx.progress.unmark("login");
    }
    render();
  }

  async function syncRetentionStatus() {
    if (!auth.access || !judged().done) return;
    const key = `${auth.access.accessId}:${auth.access.generation}`;
    if (retentionLoadedFor === key) return;
    const r = await auth.retentionStatus();
    if (r.kind === "ok") {
      retentionLoadedFor = key;
      retentionMessage = "";
    }
    render();
  }

  async function recheckRetention() {
    retentionLoadedFor = null;
    await syncRetentionStatus();
    render();
  }

  async function retain() {
    if (!q("[data-retain-consent]")?.checked) {
      ctx.toast("합성 로그인 상태 보존에 동의해야 진행할 수 있습니다.");
      return;
    }
    retentionMessage = "";
    const r = await run(() => auth.retainSynthetic());
    if (r?.kind === "ok") {
      retentionMessage = "합성 로그인 상태를 암호화해 보존했습니다.";
      retentionLoadedFor = `${auth.access.accessId}:${auth.access.generation}`;
      ctx.log.add("합성 로그인 상태 보존에 별도 동의함(MOCK)");
    } else if (r?.kind === "rejected") {
      // 거절 사유는 모달이 닫힌 카드에서도 보여야 한다.
      retentionMessage = `보존하지 못했습니다: ${r.result?.problem?.message || "서버가 요청을 거절했습니다."}`;
      retentionLoadedFor = `${auth.access.accessId}:${auth.access.generation}`;
    } else if (r?.kind === "unknown") {
      const check = await auth.retentionStatus();
      if (check.kind === "ok" && check.retained) {
        retentionMessage = "합성 로그인 상태가 보존됐습니다.";
        retentionLoadedFor = `${auth.access.accessId}:${auth.access.generation}`;
      } else retentionMessage = "보존 결과를 확인하지 못했습니다. 서버 연결을 확인한 뒤 다시 조회해 주세요.";
    }
    render();
  }

  async function revokeRetained() {
    const r = await run(() => auth.revokeRetained());
    if (r?.kind === "ok") {
      retentionMessage = "보존 상태를 철회했고 이 접근의 이후 실행을 차단했습니다.";
      retentionLoadedFor = `${auth.access.accessId}:${auth.access.generation}`;
      forget();
      ctx.progress.unmark("login");
      ctx.log.add("합성 로그인 상태 보존 철회 · 접근 차단", "err");
      ctx.toast("보존 상태를 철회했고 이 인증 접근의 실행을 차단했습니다.");
    }
    render();
  }

  async function cancel() {
    if (busy) return;
    if (auth.access && judged().code === "human") {
      const r = await run(() => auth.close());
      if (r?.kind === "ok") { detach(); forget(); ctx.log.add("로그인 창 닫음(취소)"); }
    }
    hideModal(); render();
  }

  async function retry() {
    const r = await run(() => auth.retryPending());
    if (r?.kind === "ok") {
      persist();
      // 다시 보낸 OPEN/REFRESH 응답에는 grant가 없다. 로그인 중이면 새 grant를 받는다.
      if (judged().code === "human") {
        if (auth.hasGrant) await attachViewer();
        else await reconnect();
      }
      else if (judged().done) { ctx.progress.mark("login"); hideModal(); }
    }
    render();
  }

  function onClick(e) {
    const b = e.target.closest("[data-act]"); if (!b) return;
    ({ open, reopen: showModal, reconnect, finish, cancel, retry, retain, "revoke-retained": revokeRetained, "recheck-retention": recheckRetention,
      next: () => ctx.go("review") })[b.dataset.act]?.();
  }

  /** 단계 상태가 바뀔 때(앞 단계 재확정 등) 로그인 유효성을 다시 판단한다. */
  async function sync() {
    if (!alive) return;
    if (!ctx.progress.open("login") || !work().workId) {
      if (auth.access && !work().workId) { auth.reset(); forget(); }
      render(); return;
    }
    // 새로고침 뒤: 저장된 접근 번호로 서버 상태만 다시 읽는다. grant는 저장하지 않으므로 로그인 중이면 새로 받는다.
    const saved = (() => { try { return JSON.parse(sessionStorage.getItem(KEY) || "null"); } catch { return null; } })();
    if (!auth.access && saved && saved.workId === work().workId) {
      const r = await auth.status({ accessId: saved.accessId, generation: saved.generation, reused: saved.reused }, saved.scopeNo);
      if (!alive) return;
      if (r.kind === "notfound") forget();
    }
    // 로그인 뒤에 준비를 다시 해서 업무 선택 번호가 바뀌었다면 이전 로그인은 이 업무에 쓸 수 없다(수락 뒤는 제외).
    if (auth.access && !work().accepted() && auth.scopeNo !== work().work.selection_change_no) { auth.reset(); forget(); ctx.toast("크몽 규격 확인을 다시 해서 이전 로그인은 쓸 수 없습니다. 새로 로그인해 주세요."); }
    if (judged().done) ctx.progress.mark("login"); else ctx.progress.unmark("login");
    await syncRetentionStatus();
    if (judged().code === "human" && !auth.hasGrant && viewerState === "none") viewerState = "lost";
    render();
  }

  return {
    mount(body, context) {
      ctx = context; root = body; alive = true; auth = ctx.auth; seq++;
      root.innerHTML = `<div class="grid" style="grid-template-columns:1fr"><div class="card" data-card></div></div>`;
      root.addEventListener("click", onClick);
      modal().addEventListener("click", onClick);
      render();
    },
    sync,
    unmount() { alive = false; seq++; detach(); hideModal(); root?.removeEventListener("click", onClick); modal().removeEventListener("click", onClick); },
  };
}

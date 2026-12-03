// 3단계 크몽 로그인(P3). 사람이 로그인 화면(Viewer)에서 직접 로그인하고, 서버가 독립 확인한 결과(FINISH)로만 완료를 표시한다.
// 자격 증명은 이 화면·R03가 받지 않는다. viewer_grant는 메모리에서 Viewer로 넘기고 바로 비운다.
import { JUDGE_TEXT, createAuthSession, judge } from "./auth.js";
import { loadViewer } from "./viewer-host.js";
import { esc, problemHTML } from "./ui.js";

const KEY = "lr.access";

export function createLoginStage({ viewerLoader = loadViewer } = {}) {
  let ctx, root, auth, alive = false, handle = null;
  let busy = false, viewerState = "none"; // none | loading | ready | absent | lost
  let alertHTML = "", seq = 0;

  const q = (s) => root.querySelector(s);
  const work = () => ctx.works;
  const judged = () => judge(auth.current, { write: true });

  function persist() {
    if (auth.access) sessionStorage.setItem(KEY, JSON.stringify({ ...auth.access, workId: work().workId, scopeNo: auth.scopeNo }));
  }
  function forget() { sessionStorage.removeItem(KEY); }

  function detach() { handle?.dispose?.(); handle = null; }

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
      handle = mod.mount(q("[data-viewer]"), grant, (ev) => {
        if (!alive || mine !== seq) return;
        if (ev === "ready") viewerState = "ready";
        else { viewerState = "lost"; detach(); }
        render();
      });
    } catch {
      viewerState = "lost";
    }
    render();
  }

  function stateText() {
    const j = judged();
    if (!auth.access) return "아직 로그인을 시작하지 않았습니다.";
    if (j.code !== "human") return JUDGE_TEXT[j.code];
    if (viewerState === "loading") return "로그인 화면을 불러오는 중입니다…";
    if (viewerState === "ready") return "로그인 화면에서 직접 로그인한 뒤 '로그인 완료'를 눌러 주세요.";
    if (viewerState === "absent") return "로그인 화면(Viewer)이 이 주소에 없어 표시하지 못했습니다. 모의 확인만 진행할 수 있습니다.";
    if (viewerState === "lost") return "로그인 화면 연결이 끊겼습니다. '다시 연결'을 눌러 새로 받아 주세요.";
    return JUDGE_TEXT.human;
  }

  function render() {
    const j = judged(); const started = !!auth.access; const human = j.code === "human";
    const canFinish = human && (viewerState === "ready" || viewerState === "absent") && !busy;
    q("[data-alerts]").innerHTML = alertHTML + (auth.pending ? `<div class="alert is-warn" role="alert" data-pending><p><b>서버 응답을 받지 못했습니다.</b> 처리 여부를 아직 알 수 없습니다.</p>
      <div class="btn-row"><button class="btn" data-act="retry">같은 내용으로 다시 시도</button></div></div>` : "");
    q("[data-status]").textContent = stateText();
    q("[data-status]").className = "status" + (j.done ? " is-ok" : "");
    q("[data-viewer-note]").hidden = !(human && viewerState === "absent");
    q("[data-controls]").innerHTML = j.done
      ? `<div class="btn-row"><button class="btn is-primary" data-act="next">미리보기·승인으로 →</button></div>`
      : !started || ["blocked", "closed", "mismatch", "denied", "unknown", "unusable"].includes(j.code)
        ? `<div class="btn-row"><button class="btn is-primary" data-act="start" ${busy ? "disabled" : ""}>${started ? "새로 시작" : "크몽 로그인 시작"}</button></div>`
        : `<div class="btn-row">
            <button class="btn is-primary" data-act="finish" ${canFinish ? "" : "disabled"}>로그인 완료</button>
            ${viewerState === "lost" ? `<button class="btn" data-act="reconnect" ${busy ? "disabled" : ""}>다시 연결</button>` : ""}
            <button class="btn" data-act="cancel" ${busy ? "disabled" : ""}>취소</button></div>`;
  }

  async function run(fn) {
    if (busy) return;
    busy = true; alertHTML = ""; render();
    const mine = seq;
    const r = await fn();
    busy = false;
    if (!alive) return r;
    if (r.kind === "rejected") alertHTML = problemHTML(r.result);
    else if (r.kind === "unknown") alertHTML = "";
    else if (r.kind === "reserved") alertHTML = `<div class="alert is-warn" role="alert"><p>요청을 접수했습니다. 잠시 뒤 다시 확인해 주세요.</p></div>`;
    void mine;
    return r;
  }

  async function start() {
    detach(); viewerState = "none"; forget(); auth.reset(); ctx.progress.unmark("login");
    const r = await run(() => auth.open(work().work));
    if (r?.kind === "ok") { persist(); await attachViewer(); }
    render();
  }

  async function reconnect() {
    detach();
    const r = await run(() => auth.refresh());
    if (r?.kind === "ok") await attachViewer();
    render();
  }

  async function finish() {
    const r = await run(() => auth.finish());
    if (r?.kind === "ok") {
      detach();
      if (judged().done) { ctx.progress.mark("login"); ctx.toast("크몽 로그인을 확인했습니다."); }
      else ctx.progress.unmark("login");
    }
    render();
  }

  async function cancel() {
    const r = await run(() => auth.close());
    if (r?.kind === "ok") { detach(); forget(); }
    render();
  }

  async function retry() {
    const r = await run(() => auth.retryPending());
    if (r?.kind === "ok") {
      persist();
      // 다시 보낸 OPEN/REFRESH 응답에는 grant가 없다. 로그인 중이면 새 grant를 받는다.
      if (judged().code === "human" && !auth.hasGrant) { const rr = await run(() => auth.refresh()); if (rr?.kind === "ok") await attachViewer(); }
      else if (judged().done) ctx.progress.mark("login");
    }
    render();
  }

  function onClick(e) {
    const b = e.target.closest("[data-act]"); if (!b) return;
    ({ start, reconnect, finish, cancel, retry, next: () => ctx.go("review") })[b.dataset.act]?.();
  }

  return {
    async mount(body, context) {
      ctx = context; root = body; alive = true; seq++;
      auth = ctx.auth;
      root.innerHTML = `<div data-alerts></div><div class="card pink"><h3>크몽 로그인</h3>
        <p class="desc">크몽 로그인은 사람이 직접 합니다. 비밀번호는 이 화면이나 서버가 받지 않고, 서버는 로그인된 계정이 연결한 계정과 같은지 따로 확인합니다.</p>
        <p class="status" data-status></p><p class="fine" data-viewer-note hidden>실제 로그인 화면은 R05 Viewer가 같은 주소에서 제공될 때 나타납니다(IF-06 합의 전). 지금은 모의 확인만 합니다.</p>
        <div data-viewer class="viewer"></div><div data-controls></div></div>`;
      root.addEventListener("click", onClick);
      if (!work().workId || !(work().ready() || work().accepted())) {
        root.innerHTML = `<div class="alert is-warn" role="alert"><p><b>크몽 준비가 끝나지 않았습니다.</b> 앞 단계에서 준비를 마쳐 주세요.</p></div>`;
        return;
      }
      // 새로고침 뒤: 저장된 접근 번호로 서버 상태만 다시 읽는다. grant는 저장하지 않으므로 로그인 중이면 새로 받는다.
      const saved = JSON.parse(sessionStorage.getItem(KEY) || "null");
      if (!auth.access && saved && saved.workId === work().workId) {
        const r = await auth.status({ accessId: saved.accessId, generation: saved.generation }, saved.scopeNo);
        if (!alive) return;
        if (r.kind === "notfound") forget();
      }
      // 로그인 뒤에 준비를 다시 해서 업무 선택 번호가 바뀌었다면 이전 로그인은 이 업무에 쓸 수 없다.
      // 수락되면 선택 번호가 하나 올라가지만 그 접근은 수락된 업무가 계속 쓰므로 버리지 않는다.
      if (auth.access && !work().accepted() && auth.scopeNo !== work().work.selection_change_no) { auth.reset(); forget(); alertHTML = `<div class="alert is-warn" role="alert"><p>크몽 준비가 바뀌어 이전 로그인은 쓸 수 없습니다. 새로 로그인해 주세요.</p></div>`; }
      if (judged().done) ctx.progress.mark("login");
      else ctx.progress.unmark("login");
      render();
      if (judged().code === "human" && !auth.hasGrant) viewerState = "lost", render();
    },
    unmount() {
      alive = false; seq++; detach();
      root?.removeEventListener("click", onClick);
    },
  };
}

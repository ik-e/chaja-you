// 해시 기반 단계 라우터. 새로고침·뒤로가기·재진입 시 같은 단계 화면으로 돌아온다(AH-01).
// 단계 잠금: 앞 단계가 끝나야 다음 단계가 열린다. 완료 여부는 각 단계 모듈이 progress에 기록한다.

export const STAGES = ["write", "ready", "login", "review", "result"];
export const LOCK_REASON = {
  ready: "레슨을 확정 저장하면 크몽 준비가 열립니다.",
  login: "크몽 준비를 마치면 로그인이 열립니다.",
  review: "크몽 로그인을 확인하면 미리보기·승인이 열립니다.",
  result: "승인하고 제출하면 진행·결과가 열립니다.",
};

export function createRouter({ progress, unlockAll = false, onEnter, onLeave, onLocked, doc = document, win = window }) {
  const isOpen = (stage) => {
    if (unlockAll) return true;
    const i = STAGES.indexOf(stage);
    return i <= 0 || progress.done(STAGES[i - 1]);
  };

  function parse() {
    const name = win.location.hash.replace(/^#/, "");
    return STAGES.includes(name) ? name : "write";
  }

  let current = null;

  function render() {
    const wanted = parse();
    let stage = wanted;
    if (!isOpen(wanted)) {
      // 잠긴 단계: 이유를 알리고 열린 마지막 단계로 돌려보낸다.
      onLocked?.(wanted, LOCK_REASON[wanted]);
      stage = [...STAGES].reverse().find(isOpen) || "write";
      if (win.location.hash !== "#" + stage) win.history.replaceState(null, "", "#" + stage);
    }
    if (stage === current) return refresh();
    if (current) onLeave?.(current);
    current = stage;
    for (const sec of doc.querySelectorAll(".stage")) sec.hidden = sec.dataset.stage !== stage;
    refresh();
    onEnter?.(stage, doc.querySelector(`#stage-${stage} [data-body]`));
    doc.querySelector(`#stage-${stage} h2`)?.focus({ preventScroll: true });
    win.scrollTo(0, 0);
  }

  /** 탭 표시·진행 선·n/5를 현재 상태에 맞춘다. */
  function refresh() {
    const idx = STAGES.indexOf(current);
    for (const a of doc.querySelectorAll("#steps a")) {
      const s = a.dataset.stage;
      const locked = !isOpen(s);
      a.classList.toggle("locked", locked);
      a.classList.toggle("done", !locked && progress.done(s) && s !== current);
      a.setAttribute("aria-disabled", locked ? "true" : "false");
      if (s === current) a.setAttribute("aria-current", "step");
      else a.removeAttribute("aria-current");
    }
    const fill = doc.getElementById("thread-fill");
    if (fill) fill.style.width = (idx / (STAGES.length - 1)) * 100 + "%";
    const cnt = doc.getElementById("step-count");
    if (cnt) cnt.textContent = `${idx + 1}/${STAGES.length}`;
  }

  function go(stage) {
    win.location.hash = "#" + stage;
  }

  doc.getElementById("steps")?.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-stage]");
    if (a && !isOpen(a.dataset.stage)) {
      e.preventDefault();
      onLocked?.(a.dataset.stage, LOCK_REASON[a.dataset.stage]);
    }
  });
  win.addEventListener("hashchange", render);

  return { start: render, go, refresh, isOpen, get current() { return current; } };
}

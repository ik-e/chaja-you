/** 다음 확인까지의 시간(ms). checks는 지금까지 확인한 횟수. */
export const nextDelay = (checks, hidden = false) => (hidden ? 15_000 : Math.min(5000, 1500 + (checks - 1) * 350));
export const secondsLeft = (expiresAt, now = Date.now()) => Math.max(0, Math.round((Date.parse(expiresAt) - now) / 1000));
export const durationText = (s) => [s >= 60 && `${Math.floor(s / 60)}분`, (s % 60 > 0 || s < 60) && `${s % 60}초`].filter(Boolean).join(' ');

const PHASES = { accepted: 'accepted', running: 'running', interaction_required: 'login', ended: 'ended' };
const MAX_FAILURES = 12;
const phaseOf = (r) => (r.ok ? PHASES[r.data.status] : r.code === 'NOT_FOUND' ? 'gone' : r.code === 'UNAVAILABLE' ? 'settling' : 'lost');

/**
 * W04로 업무가 끝날 때까지 지켜본다. 확인만 하며 업무를 다시 시작시키지 않는다.
 * phase: accepted | running | login(플랫폼 로그인 필요) | settling(결과 정리 중, 503) | lost(확인하지 못함) | gone(없는 업무) | ended
 * 계속 확인하지 못하면 paused로 알리고 멈춘다. check()로 직접 확인하면 다시 이어 간다.
 */
export function watchWork({ call, workId, onChange, setTimer = setTimeout, clearTimer = clearTimeout, isHidden = () => globalThis.document?.hidden ?? false, visibilityTarget = globalThis.document }) {
  let timer = null; let running = null; let stopped = false; let checks = 0; let failures = 0; let terminal = false; let pausedByFailure = false;
  async function ask() {
    const r = await call('W04', { params: { work_id: workId } }); running = null; if (stopped) return;
    checks += 1; const phase = phaseOf(r); failures = r.ok ? 0 : failures + 1;
    const over = phase === 'ended' || phase === 'gone'; const paused = !over && failures >= MAX_FAILURES;
    terminal = over; pausedByFailure = paused;
    if (over) visibilityTarget?.removeEventListener('visibilitychange', onVisibility);
    else if (!paused) timer = setTimer(check, nextDelay(checks, isHidden()));
    onChange({ phase, paused, interaction: r.data?.interaction ?? null, progress: r.data?.target_progress ?? [], work: phase === 'ended' ? r.data : null });
  }
  function check() { if (!running && !stopped && !terminal) { if (timer !== null) clearTimer(timer); timer = null; running = ask(); } return running; }
  // Returning from an authentication viewer or another tab should not wait for the hidden-tab timer.
  function onVisibility() { if (!isHidden() && !stopped && !terminal && !pausedByFailure) check(); }
  visibilityTarget?.addEventListener('visibilitychange', onVisibility);
  check();
  return { check, stop() { stopped = true; visibilityTarget?.removeEventListener('visibilitychange', onVisibility); if (timer !== null) clearTimer(timer); timer = null; } };
}

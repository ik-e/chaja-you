import { durationText, secondsLeft } from '../../core/work-state.js';
import { el } from '../dom.js';
import { progressBar } from '../progress.js';

/** 업무를 기다리는 카드. 끝나는 때를 모르므로 %를 쓰지 않고, 로그인 창만 서버의 만료 시각으로 남은 시간을 보인다. */
export function createWaiting(label) {
  let timer = null; let until = null; let total = 1; const left = el('p'); const slot = el('div'); const element = el('section', { class: 'ui-card waiting', 'aria-label': label }, slot, el('p', { class: 'ui-sub' }, `다른 화면으로 가도 ${label}는 계속됩니다.`));
  const endless = progressBar({ label }); const clock = progressBar({ label: '로그인 남은 시간', value: 0, max: 1, unit: '초' });
  function tick() { const s = secondsLeft(until); left.textContent = s > 0 ? `남은 시간 ${durationText(s)}` : '로그인 시간이 끝났을 수 있습니다. 지금 상태를 확인해 주세요.'; clock.set(Math.min(s, total), total); }
  const stop = () => { clearInterval(timer); timer = null; };
  return {
    element, stop,
    /** expiresAt이 있으면 남은 시간, 없으면 끝을 모르는 막대. 같은 시각이면 막대의 기준을 바꾸지 않는다. */
    show(expiresAt, { moving = true } = {}) {
      if (!expiresAt) { stop(); until = null; slot.replaceChildren(...(moving ? [endless.element] : [])); slot.hidden = !moving; return; }
      if (expiresAt === until) return; stop(); slot.hidden = false; until = expiresAt; total = Math.max(1, secondsLeft(until)); tick(); timer = setInterval(tick, 1000); slot.replaceChildren(left, clock.element);
    },
  };
}

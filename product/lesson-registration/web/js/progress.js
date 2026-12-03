// 단계 완료 상태. 화면 메모리에만 두며 서버 사실을 대신하지 않는다:
// 새로고침 뒤에는 각 단계가 서버 조회로 다시 판단해 mark()한다(저장된 값과 서버 값을 혼동하지 않기 위함).
import { STEP_IDS } from "./steps.js";

export function createProgress() {
  const state = new Set();
  const listeners = new Set();
  return {
    done: (s) => state.has(s),
    /** 앞 단계가 모두 끝나야 그 단계가 열린다. */
    open: (s) => STEP_IDS.indexOf(s) <= 0 || state.has(STEP_IDS[STEP_IDS.indexOf(s) - 1]),
    mark(s) { if (STEP_IDS.includes(s) && !state.has(s)) { state.add(s); listeners.forEach((f) => f()); } },
    unmark(s) {
      // 앞 단계를 되돌리면 뒤 단계도 다시 확인해야 한다.
      const from = STEP_IDS.indexOf(s);
      let changed = false;
      for (const x of STEP_IDS.slice(from)) changed = state.delete(x) || changed;
      if (changed) listeners.forEach((f) => f());
    },
    onChange(f) { listeners.add(f); },
  };
}

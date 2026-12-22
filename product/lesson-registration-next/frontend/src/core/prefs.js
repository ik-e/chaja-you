// 저장소가 막힌 브라우저에서는 localStorage에 접근하는 것만으로 예외가 난다. 이때는 이번 화면에서만 기억한다.
function open() { try { return globalThis.localStorage ?? null; } catch { return null; } }

export const prefs = {
  getItem(key) { try { return open()?.getItem(key) ?? null; } catch { return null; } },
  setItem(key, value) { const store = open(); if (!store) throw new Error('저장소를 쓸 수 없음'); store.setItem(key, value); },
  /** 실패해도 화면 동작을 막지 않는 저장. 접힘 상태처럼 잃어도 되는 값에만 쓴다. */
  remember(key, value) { try { this.setItem(key, value); } catch { /* 다음 방문에 기본 상태로 열린다 */ } },
};

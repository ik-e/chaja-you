// 저장소가 막힌 브라우저에서는 localStorage에 접근하는 것만으로 예외가 난다. 이때는 이번 화면에서만 기억한다.
function createStore(kind) {
  const open = () => { try { return globalThis[kind] ?? null; } catch { return null; } };
  return {
    getItem(key) { try { return open()?.getItem(key) ?? null; } catch { return null; } },
    setItem(key, value) { const store = open(); if (!store) throw new Error('저장소를 쓸 수 없음'); store.setItem(key, value); },
    /** 실패해도 화면 동작을 막지 않는 저장. 접힘 상태처럼 잃어도 되는 값에만 쓴다. */
    remember(key, value) { try { this.setItem(key, value); } catch { /* 다음 방문에 기본 상태로 열린다 */ } },
    forget(key) { try { open()?.removeItem(key); } catch { /* 위와 같다 */ } },
    clear() { try { open()?.clear(); } catch { /* 저장소가 막혔으면 남은 값도 없다 */ } },
  };
}
/** 강조색, 접힘 상태처럼 이 브라우저의 취향만 둔다. 로그아웃해도 남는다. */
export const prefs = createStore('localStorage');
/** 이 탭에서만 쓰는 값. 로그아웃과 탈퇴 때 모두 지운다. */
export const tabStore = createStore('sessionStorage');
/** 탈퇴 결과를 몰라 다시 로그인으로 확인하는 중이라는 표시. Google에 다녀와야 해서 메모리에 둘 수 없다. */
export const RETIRE_CHECK = 'cju.retire-check';
/** 대행 업무로 넘기는 값. 어느 레슨에서 왔는지만 둔다. */
export const WORK_FROM = 'cju.work.lesson';
/** 플랫폼 화면에서 넘기는 값. { operation, platform_id, lesson_id }의 JSON이며 WORK_FROM과 함께 있지 않다. */
export const WORK_START = 'cju.work.start';

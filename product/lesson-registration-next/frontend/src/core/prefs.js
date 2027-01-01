// 저장소가 막힌 브라우저에서는 localStorage에 접근하는 것만으로 예외가 난다. 이때는 이번 화면에서만 기억한다.
function createStore(kind) {
  const open = () => { try { return globalThis[kind] ?? null; } catch { return null; } };
  return {
    getItem(key) { try { return open()?.getItem(key) ?? null; } catch { return null; } },
    setItem(key, value) { const store = open(); if (!store) throw new Error('저장소를 쓸 수 없음'); store.setItem(key, value); },
    /** 실패해도 화면 동작을 막지 않는 저장. 접힘 상태처럼 잃어도 되는 값에만 쓴다. */
    remember(key, value) { try { this.setItem(key, value); } catch { /* 다음 방문에 기본 상태로 열린다 */ } },
    forget(key) { try { open()?.removeItem(key); } catch { /* 위와 같다 */ } },
    forgetPrefix(prefix) { try { const store=open(); if(!store)return; const keys=Array.from({length:store.length},(_,i)=>store.key(i)); for(const key of keys) if(key?.startsWith(prefix)) store.removeItem(key); } catch { /* 위와 같다 */ } },
    entries(prefix) { try {const store=open();if(!store)return [];const keys=Array.from({length:store.length},(_,i)=>store.key(i));return keys.filter(k=>k?.startsWith(prefix)).map(k=>[k,store.getItem(k)]);}catch{return [];} },
    clear() { try { open()?.clear(); } catch { /* 저장소가 막혔으면 남은 값도 없다 */ } },
  };
}
/** 강조색, 접힘 상태처럼 이 브라우저의 취향만 둔다. 로그아웃해도 남는다. */
export const prefs = createStore('localStorage');
/** 이 탭에서만 쓰는 값. 로그아웃, 만료, 탈퇴 때와 로그인 화면이 열릴 때 모두 지운다. */
export const tabStore = createStore('sessionStorage');

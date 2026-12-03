// '지나온 기록'(시안 A): 이 탭에서 일어난 일을 시간순으로 남긴다. 서버 사실을 대신하지 않으며 sessionStorage에만 둔다.
const KEY = "lr.log";
const hhmmss = (d = new Date()) => [d.getHours(), d.getMinutes(), d.getSeconds()].map((n) => String(n).padStart(2, "0")).join(":");
export { hhmmss };

export function createLog(store = sessionStorage) {
  let items = JSON.parse(store.getItem(KEY) || "[]");
  const listeners = new Set();
  return {
    add(text, kind = "info") {
      items.unshift({ at: hhmmss(), text, kind });
      if (items.length > 40) items.pop();
      store.setItem(KEY, JSON.stringify(items));
      listeners.forEach((f) => f());
    },
    items: () => items,
    onChange: (f) => listeners.add(f),
  };
}

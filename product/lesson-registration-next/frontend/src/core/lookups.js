const KEY = 'cju.lookups';
const isId = (v) => Number.isSafeInteger(v) && v > 0;
const isTarget = (t) => t !== null && typeof t === 'object' && isId(t.platform_id) && typeof t.url === 'string' && (t.lesson_id === null || typeof t.lesson_id === 'string');
const isLookup = (r) => r !== null && typeof r === 'object' && (r.op === 'READ' ? isId(r.id) : r.op === 'IMPORT' && isId(r.source) && (r.id === null || isId(r.id)) && Array.isArray(r.targets) && r.targets.length > 0 && r.targets.every(isTarget));

/**
 * 플랫폼마다 진행 중인 조회나 불러오기를 이 탭에만 둔다. 다른 화면에 다녀오거나 새로고침해도 이어서 본다.
 * { op: 'READ', id } | { op: 'IMPORT', source: 조회 번호, targets, id: 접수됐는지 모르면 null }
 */
export function readLookups(store) {
  try { return new Map(Object.entries(JSON.parse(store.getItem(KEY)) ?? {}).map(([k, v]) => [Number(k), v]).filter(([k, v]) => isId(k) && isLookup(v))); } catch { return new Map(); }
}
const write = (store, map) => { if (map.size > 0) store.remember(KEY, JSON.stringify(Object.fromEntries(map))); else store.forget(KEY); };
export const keepLookup = (store, platformId, lookup) => write(store, readLookups(store).set(platformId, lookup));
export function forgetLookup(store, platformId) { const map = readLookups(store); map.delete(platformId); write(store, map); }

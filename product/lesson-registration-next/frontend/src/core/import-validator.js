import { titleOf } from './lesson-list.js';
import { FIELDS } from './observation.js';

const NOT_FOUND = 'TARGET_NOT_FOUND';
/**
 * 한 플랫폼의 조회 결과를 한 목록으로 합친다. 플랫폼 목록(lesson_id 없음)이 바탕이고, 연결된 등록물의 결과는 목록에 없는 것만 더한다.
 * failure: 아무것도 확인하지 못함, partial: 확인하지 못한 부분이 있음, missing: 플랫폼에 없는 것이 확인됨
 */
export function readView(results, platformId) {
  const own = results.filter((r) => r.platform_id === platformId); const items = own.filter((r) => r.lesson_id === undefined).flatMap((r) => r.items);
  let conflict = false;
  for (const r of own.filter((x) => x.lesson_id !== undefined)) {
    for (const i of r.items) {
      const at = items.findIndex((x) => x.url === i.url);
      const missing = r.error?.code === NOT_FOUND;
      if (at < 0) items.push({ ...i, missing });
      else if (missing) { items[at] = { ...items[at], conflict: true }; conflict = true; }
    }
  }
  const errors = own.map((r) => r.error).filter((e) => e && e.code !== NOT_FOUND);
  const grouped = own.filter(r=>r.lesson_id===undefined && r.read_status==='confirmed' && Array.isArray(r.prompie_services));
  const serviceGroups = grouped.length===1 ? grouped[0].prompie_services : [];
  return { items, serviceGroups, failure: items.length === 0 && !serviceGroups.length ? errors[0] ?? null : null, partial: (items.length > 0 || serviceGroups.length > 0) && (errors.length > 0 || conflict) };
}

const AVAILABILITY = { unsupported: '이 플랫폼은 가져오기를 지원하지 않습니다', unverified: '가져오기를 지원하는지 확인 전입니다' };
/** 서버(import_work)가 받는 조건과 같다. 하나라도 확인하지 못했으면 고를 수 없다. */
export function importState(item, availability) {
  const no = (label, tone, reason) => ({ can: false, label, tone, reason });
  if (item.conflict) return no('조회 결과 불일치', 'warn', '목록과 대상 조회 결과가 달라 다시 확인해야 합니다');
  if (item.missing) return no('플랫폼에 없음', 'warn', '플랫폼에서 이 등록물을 찾을 수 없습니다');
  if (item.lesson_id) return no('연결됨', 'ok', '이미 연결된 등록물입니다');
  const unsure = '상태를 확인하지 못해 가져올 수 없습니다';
  if (item.lesson_id === undefined) return no('연결 확인 못함', 'warn', unsure);
  if (item.error || item.observation.error || FIELDS.some(([name]) => item.observation[name].state === 'unknown')) return no('미연결', 'outline', unsure);
  if (AVAILABILITY[availability]) return no('미연결', 'outline', AVAILABILITY[availability]);
  return { can: true, label: '미연결', tone: 'outline', reason: null };
}
/** linked: 이 플랫폼에 이미 연결된 레슨, unread: 연결을 읽지 못한 레슨 */
export const destinationsFor = (lessons, { linked, unread }) => lessons.map((l) => ({ lesson_id: l.lesson_id, title: titleOf(l), blocked: linked.has(l.lesson_id) ? '이미 연결됨' : unread.has(l.lesson_id) ? '연결 확인 못함' : null }));

/** 겹치는 선택은 서버가 전부 거절하므로 보내기 전에 막는다. clashes는 고쳐야 할 줄의 주소. */
export function checkPicks(picks) {
  const groups = new Map(); const add = (key, url) => groups.set(key, [...(groups.get(key) ?? []), url]);
  for (const { platform_id: p, url, lesson_id: to } of picks) { add(`url ${p} ${url}`, url); if (to) add(`lesson ${p} ${to}`, url); }
  const clashes = new Set([...groups.values()].filter((g) => g.length > 1).flat());
  return { targets: picks.length > 0 && clashes.size === 0 ? picks : null, clashes };
}
/** 새 레슨은 잘못 가져와도 지우면 되지만, 기존 레슨과의 연결은 따로 끊을 수 없다. */
export const needsConfirm = (targets) => targets.some((t) => t.lesson_id !== null);

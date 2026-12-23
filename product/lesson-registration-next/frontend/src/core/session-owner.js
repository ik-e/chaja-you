import { csrfToken } from './api-client.js';
import { RETIRE_CHECK } from './prefs.js';

const KEY = 'cju.owner';
/** 로그인한 사람의 것이라 다른 계정에 보이면 안 되는 탭 저장값. 새 값을 더하면 여기에도 넣는다. */
export const USER_KEYS = ['cju.edit', 'cju.work', 'cju.works', 'cju.lookups', RETIRE_CHECK];

/**
 * 로그인할 때마다 바뀌는 XSRF-TOKEN으로 로그인 한 번을 구분한다. 토큰을 저장소에 옮기지 않으려고 짧은 요약값만 쓴다.
 * 쿠키가 없으면 null이며, null끼리는 같은 로그인으로 보지 않는다.
 */
export function sessionMark(cookies = document.cookie) {
  const token = csrfToken(cookies); if (!token) return null;
  let a = 0x811c9dc5; let b = 0x1b873593;
  for (let i = 0; i < token.length; i += 1) { const c = token.charCodeAt(i); a = Math.imul(a ^ c, 0x01000193); b = Math.imul(b ^ c, 0x5bd1e995); }
  return `${(a >>> 0).toString(36)}-${(b >>> 0).toString(36)}`;
}

function readOwner(store) {
  try { const v = JSON.parse(store.getItem(KEY)); return typeof v?.mark === 'string' && (v.lessons === null || Array.isArray(v.lessons)) ? v : null; } catch { return null; }
}
const keep = (store, mark, lessons) => { if (mark) store.remember(KEY, JSON.stringify({ mark, lessons })); else store.forget(KEY); };
const idsOf = (lessons) => lessons?.map((l) => l.lesson_id) ?? null; // null은 아직 목록을 읽지 않음

export const sameLogin = (store, mark) => mark !== null && readOwner(store)?.mark === mark;
/** 다음 로그인 때 같은 계정인지 확인하려면 로그인마다 한 번은 레슨 목록을 읽어 두어야 한다. */
export const wantsLessons = (store, mark) => !sameLogin(store, mark) || readOwner(store).lessons === null;
const hasLeftover = (store) => USER_KEYS.some((k) => store.getItem(k) !== null);

/**
 * 탭에 남은 값을 지금 로그인한 계정이 이어 써도 되는지 정한다. A02가 계정을 구분할 값을 주지 않아,
 * 계정마다 고유한 레슨 번호가 하나라도 겹칠 때만 같은 계정으로 본다. 확인되지 않으면 모두 지운다.
 * same: 같은 계정, fresh: 남은 값 없음, unsure: 목록이 없어 아직 모름(남은 값을 쓰면 안 됨), other: 확인되지 않아 지움
 */
export function claimTab(store, mark, lessons) {
  const owner = readOwner(store);
  if (sameLogin(store, mark)) { if (lessons) keep(store, mark, idsOf(lessons)); return 'same'; }
  if (!hasLeftover(store)) { keep(store, mark, idsOf(lessons)); return 'fresh'; }
  if (!lessons) return 'unsure';
  const ids = idsOf(lessons); const same = ids.some((id) => owner?.lessons?.includes(id));
  if (!same) store.clear();
  keep(store, mark, ids); return same ? 'same' : 'other';
}
/** 쓰는 동안 새로 읽은 목록. 로그아웃으로 지운 뒤에 도착한 답은 다시 적지 않는다. */
export function noteLessons(store, mark, lessons) { if (sameLogin(store, mark)) keep(store, mark, idsOf(lessons)); }
/** 탈퇴 여부를 모를 때. 같은 계정인지 확인할 번호만 남기고 나머지는 지운다. */
export function keepForRetireCheck(store) { const owner = readOwner(store); store.clear(); if (owner) keep(store, owner.mark, owner.lessons); store.remember(RETIRE_CHECK, '1'); }

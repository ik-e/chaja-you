import { titleOf } from './lesson-list.js';
import { checkedAt, clock, failureOf } from './observation.js';

/** 연결된 등록물을 플랫폼별로 묶는다. lessons는 L03 응답. 주소까지 같은 관측만 그 등록물의 것으로 본다. */
export function groupListings(lessons) {
  const groups = new Map();
  for (const l of lessons) {
    const titles = [l.latest, l.draft, ...(l.applied ?? []).map((a) => a.content)].map((c) => c?.lesson?.title);
    for (const { platform_id: id, url, content } of l.applied ?? []) {
      const row = { lessonId: l.lesson_id, lessonTitle: titleOf({ title: titles.find((t) => typeof t === 'string') }), hasLatest: l.latest !== null, url, title: content.lesson?.title ?? null, observation: l.observations.find((o) => o.platform_id === id && o.url === url) ?? null };
      if (groups.has(id)) groups.get(id).push(row); else groups.set(id, [row]);
    }
  }
  return groups;
}
const latest = (times) => times.filter(Boolean).sort((a, b) => Date.parse(a) - Date.parse(b)).at(-1) ?? null;
export const lastChecked = (listings) => latest(listings.map((x) => x.observation && checkedAt(x.observation)));

/** 목록에서 나눠 보일 순서와 이름. 조회 실패를 '등록 안 됨'으로 읽지 않게 아직 확인 전과도 나눈다. */
export const PLATFORM_KINDS = [['check', '확인 필요'], ['ok', '등록 확인됨'], ['empty', '찾은 등록물 없음'], ['before', '아직 확인 전']];
/**
 * 플랫폼 하나의 상태와 설명 줄. 서버는 등록물이 있는 플랫폼의 실패만 기억하므로, 나머지 실패(failedAt)는 화면이 알려 준다.
 * looked: 이 화면에서 방금 조회해 확인한 { count, partial }
 */
export function platformState(listings, { looked = null, failedAt = null, now = new Date() } = {}) {
  if (looked?.partial) return { kind: 'check', line: `${looked.count > 0 ? `등록물 ${looked.count}건을 찾았지만 ` : ''}일부를 확인하지 못했어요.` };
  if (looked?.count > 0) return { kind: 'ok', line: `등록물 ${looked.count}건 · 방금 확인함` };
  if (looked) return { kind: 'empty', line: '방금 확인했을 때 등록물을 찾지 못했어요.' };
  const missing = listings.filter((x) => x.observation?.registration_status?.state === 'absent').length;
  const failures = listings.map((x) => x.observation && failureOf(x.observation)?.at).filter(Boolean); const failed = latest([failedAt, ...failures]); const checked = lastChecked(listings); const n = listings.length;
  // 몇 건만 확인하지 못했으면 플랫폼 전체의 조회가 실패한 것처럼 적지 않는다.
  if (failed && !failedAt && failures.length < n) return { kind: 'check', label: '일부 조회 실패', line: `등록물 ${n}건 가운데 ${failures.length}건을 확인하지 못했어요. 마지막 확인 시도 ${clock(failed, now)}` };
  if (failed) return { kind: 'check', label: '조회 실패', line: `조회에 실패해 등록 여부를 확인하지 못했어요. ${n > 0 ? `전에 연결한 등록물 ${n}건 · ` : ''}마지막 확인 시도 ${clock(failed, now)}` };
  if (missing) return { kind: 'check', line: `연결 기록 ${n}건 중 외부에 없는 등록물 ${missing}건 · 마지막 확인 ${clock(checked, now)}` };
  if (checked) return { kind: 'ok', line: `등록 기록 ${n}건 · 마지막 확인 ${clock(checked, now)}` };
  return { kind: 'before', line: n > 0 ? `연결된 등록물 ${n}건 · 지금 상태는 확인한 적이 없어요.` : '확인한 기록이 없어요.' };
}

/** A list read never expands into linked details. An explicit exact detail read
 * requires a single stored linkage for the selected lesson. */
export function lookupTargets(platformId, listings, lessonId = null) {
  if (lessonId === null) return [{platform_id:platformId}];
  return listings.filter((x) => x.lessonId === lessonId).length === 1 ? [{platform_id:platformId, lesson_id:lessonId}] : null;
}
/** Items omitted from this list response are merely unobserved, not missing.
 * Preserve their original row and timestamp; do not put them in I01 candidates. */
export function omittedListings(listings, items) {
  const urls = new Set(items.map((x) => x.url));
  return listings.filter((x) => !urls.has(x.url));
}

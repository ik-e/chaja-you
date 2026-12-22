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

/** 목록 한 줄. 연결된 등록물이 없어도 플랫폼에 등록물이 없다고 말하지 않는다. looked: 이 화면에서 방금 조회해 확인한 건수 */
export function platformLine(listings, { looked = null, now = new Date() } = {}) {
  if (looked !== null) return `방금 조회함 · ${looked}건`;
  const failed = latest(listings.map((x) => x.observation && failureOf(x.observation)?.at)); const checked = lastChecked(listings);
  const news = failed ? `최근 조회 실패 ${clock(failed, now)}` : checked ? `확인 ${clock(checked, now)}` : '아직 조회하지 않음';
  return listings.length > 0 ? `등록물 ${listings.length}건 · ${news}` : news;
}

export const FILTERS = [{ id: 'all', name: '전체' }, { id: 'check', name: '확인 필요' }, { id: 'draft', name: '임시저장' }];
const SNAPSHOTS = [['latest', '최신본'], ['draft', '임시저장본'], ['applied', '반영본']];
const MATCH = { all: () => true, check: (l) => l.observations.some((o) => o.error || isChanged(o)), draft: (l) => l.snapshots.includes('draft') };
const isChanged = (o) => Boolean(o.review.changed || o.student_requests.changed);

export const titleOf = (l) => l.title ?? '(제목 없는 레슨)';
export const platformName = (names, id) => names.get(id) ?? `플랫폼 ${id}`;
export function filterLessons(lessons, { filter, query }) { const word = query.trim().toLowerCase(); return lessons.filter((l) => MATCH[filter](l) && titleOf(l).toLowerCase().includes(word)); }

const two = (n) => String(n).padStart(2, '0');
function clock(iso, now) { const d = new Date(iso); const time = `${two(d.getHours())}:${two(d.getMinutes())}`; return d.toDateString() === now.toDateString() ? time : `${d.getMonth() + 1}/${d.getDate()} ${time}`; }
/** 목록 한 줄: 가진 저장본, 플랫폼 소식, 바뀐 소식이 있는지. 서버가 준 값만 쓴다. */
export function lessonLines(l, names, now = new Date()) {
  const kinds = SNAPSHOTS.filter(([id]) => l.snapshots.includes(id)).map(([, name]) => name);
  const from = l.snapshots.length === 1 && l.snapshots[0] === 'applied' ? [...new Set(l.observations.map((o) => platformName(names, o.platform_id)))].join('·') : '';
  const news = l.observations.flatMap((o) => {
    const name = platformName(names, o.platform_id);
    if (o.error) return [`${name} 최근 조회 실패 ${clock(o.attempted_at, now)}`];
    return [o.review.state === 'present' && `${name} ${o.review.value}`, o.student_requests.state === 'present' && o.student_requests.value > 0 && `${name} 요청 ${o.student_requests.value}건`].filter(Boolean);
  });
  return { saved: kinds.length === 1 && kinds[0] !== '최신본' ? `${from} ${kinds[0]}만 있음`.trim() : kinds.join(' · '), news: news.join(' · '), changed: l.observations.some(isChanged) };
}

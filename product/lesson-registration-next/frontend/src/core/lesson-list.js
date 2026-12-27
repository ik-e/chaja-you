import { clock, failureOf } from './observation.js';

export const FILTERS = [{ id: 'all', name: '전체' }, { id: 'check', name: '확인 필요' }, { id: 'draft', name: '임시저장' }];
const SNAPSHOTS = [['latest', '저장함'], ['draft', '작성 중'], ['applied', '플랫폼에 올림']];
const MATCH = { all: () => true, check: (l) => l.observations.some((o) => failureOf(o) || isChanged(o) || o.registration_status?.state === 'absent'), draft: (l) => l.snapshots.includes('draft') };
const isChanged = (o) => Boolean(o.review.changed || o.student_requests.changed);

export const titleOf = (l) => l.title ?? '(제목 없는 레슨)';
export const platformName = (names, id) => names.get(id) ?? `플랫폼 ${id}`;
export function filterLessons(lessons, { filter, query }) { const word = query.trim().toLowerCase(); return lessons.filter((l) => MATCH[filter](l) && titleOf(l).toLowerCase().includes(word)); }

/** 목록 한 줄: 가진 저장본, 플랫폼 소식, 바뀐 소식이 있는지. 서버가 준 값만 쓴다. */
export function lessonLines(l, names, now = new Date()) {
  const missing = l.observations.some((o) => o.registration_status?.state === 'absent');
  const kinds = SNAPSHOTS.filter(([id]) => l.snapshots.includes(id)).map(([id, name]) => id === 'applied' ? (missing ? '연결 상태 확인 필요' : '등록 기록 있음') : name);
  const from = l.snapshots.length === 1 && l.snapshots[0] === 'applied' ? [...new Set(l.observations.map((o) => platformName(names, o.platform_id)))].join('·') : '';
  const news = l.observations.flatMap((o) => {
    const name = platformName(names, o.platform_id);
    const failure = failureOf(o); if (failure) return [`${name} 최근 조회 실패 ${clock(failure.at, now)}`];
    if (o.registration_status?.state === 'absent') return [`${name} 등록물 없음 (마지막 확인 ${clock(o.registration_status.observed_at, now)})`];
    return [o.review.state === 'present' && `${name} ${o.review.value}`, o.student_requests.state === 'present' && o.student_requests.value > 0 && `${name} 요청 ${o.student_requests.value}건`].filter(Boolean);
  });
  return { saved: l.snapshots.includes('latest') || kinds.length > 1 ? kinds.join(' · ') : l.snapshots[0] === 'draft' ? '작성 중인 내용만 있음' : `${from || '플랫폼'}에 올린 내용만 있음`, news: news.join(' · '), changed: l.observations.some(isChanged) };
}

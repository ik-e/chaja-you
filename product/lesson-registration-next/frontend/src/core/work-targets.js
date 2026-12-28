import { stable } from './draft-recovery.js';

export const OPERATIONS = [['CREATE', '등록'], ['UPDATE', '수정'], ['DELETE', '외부 등록물 삭제']];
const NAMES = { CREATE: '등록', UPDATE: '수정', DELETE: '삭제' };
const SUPPORT = { unsupported: '지원하지 않음', unverified: '지원 여부 확인 전' };
export const operationName = (operation) => NAMES[operation];
export const keyOf = (t) => `${t.lesson_id} ${t.platform_id}`;
export const idsOf = ({ lesson_id, platform_id }) => ({ lesson_id, platform_id });

/**
 * 이 업무로 이 대상을 고를 수 있는지. 화면의 안내일 뿐이고 최종 판단은 W01과 W03이 한다.
 * next: UPDATE | CREATE(업무 바꾸기) | manual(직접 등록용 작성안) | lesson(레슨 저장하기) | null
 */
export function targetState(operation, platform, lesson) {
  const links = (lesson.applied ?? []).filter((a) => a.platform_id === platform.platform_id); const url = links.length === 1 ? links[0].url : null;
  const no = (text, next = null) => ({ can: false, text, next, url }); const noLatest = lesson.latest === null;
  if (url && (lesson.observations ?? []).some((o) => o.platform_id === platform.platform_id && o.url === url && o.registration_status?.state === 'absent')) return no('외부 등록물 없음 · 연결 상태 확인 필요');
  if (operation === 'CREATE' && links.length > 0) return no('이미 연결된 등록물이 있음', 'UPDATE');
  if (operation !== 'CREATE' && links.length === 0) return no('연결된 등록물이 없음', operation === 'UPDATE' ? 'CREATE' : null);
  if (links.length > 1) return no('연결된 등록물이 여러 개라 진행할 수 없음');
  if (operation !== 'DELETE' && noLatest) return no('저장한 레슨이 없음', 'lesson');
  const support = SUPPORT[platform.operations[operation]]; if (support && platform.qa_enabled) return { can: true, text: '개발 QA 대상 · 준비 검사에서 검증', next: null, url }; if (support) return no(support, operation === 'CREATE' ? 'manual' : null);
  return { can: true, text: `${NAMES[operation]}할 수 있음`, next: null, url };
}
export const targetRows = (operation, platforms, lessons) => lessons.flatMap((lesson) => platforms.map((platform) => ({ lesson_id: lesson.lesson_id, platform_id: platform.platform_id, lesson, platform, ...targetState(operation, platform, lesson) })));
export function keepPicks(picks, rows) { const can = new Set(rows.filter((r) => r.can).map(keyOf)); return picks.filter((p) => can.has(keyOf(p))); }
export const startOperation = (platforms, lesson) => (platforms.length > 0 && platforms.every((p) => (lesson.applied ?? []).some((a) => a.platform_id === p.platform_id)) ? 'UPDATE' : 'CREATE');

/** 준비에 쓰이는 내용만 비교한다. 임시저장이나 상태 조회로는 준비를 버리지 않는다. */
export const fingerprint = ({ latest, applied, materials }) => JSON.stringify([stable(latest), stable(applied ?? []), materials.map((m) => [m.url, m.targets.filter((t) => t.startsWith('/latest/')).sort()]).filter(([, t]) => t.length > 0)]);
export const hasFiles = (lesson) => lesson.materials.some((m) => m.targets.some((t) => t.startsWith('/latest/')));

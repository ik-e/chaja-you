import { sameView, viewOf, stable } from './draft-recovery.js';

export const OPERATIONS = [['CREATE', '등록'], ['UPDATE', '수정'], ['DELETE', '외부 등록물 삭제']];
const NAMES = { CREATE: '등록', UPDATE: '수정', DELETE: '삭제', APPLY:'등록·수정' };
const SUPPORT = { unsupported: '지원하지 않음', unverified: '지원 여부 확인 전' };
export const operationName = (operation) => NAMES[operation];
export const keyOf = (t) => `${t.lesson_id} ${t.platform_id}`;
export const idsOf = ({ lesson_id, platform_id }) => ({ lesson_id, platform_id });

export const KMONG_PRICE_FIELD = 'KMONG-P08.3.1-F04';
export const hasUpdateFields = (target) => Object.hasOwn(target, 'update_fields');
export const priceOnly = (target) => Array.isArray(target.update_fields) && target.update_fields.length === 1 && target.update_fields[0] === KMONG_PRICE_FIELD;
export function pickOf(target) {
  if (hasUpdateFields(target) && !priceOnly(target)) throw new TypeError('지원하지 않는 수정 범위입니다.');
  return { ...idsOf(target), ...(priceOnly(target) ? {update_fields:[KMONG_PRICE_FIELD]} : {}) };
}
export const pickKey = (target) => keyOf(target) + (priceOnly(target) ? ' price-only' : '');
/** Read the real linked Kmong identity and observed preapproval status, never
 * a platform label or an unknown/cached absence alone. Backend rechecks on W01. */
export function canPriceOnly(platform, url, observation) {
  return platform.name === '크몽' && (!platform.homepage_url || /^https:\/\/kmong\.com\/?$/.test(platform.homepage_url)) &&
    /^https:\/\/kmong\.com\/gig\/[0-9]+$/.test(url ?? '') &&
    observation?.registration_status?.state === 'present' &&
    observation.registration_status.value === '승인 전' &&
    (!observation.review || observation.review.state !== 'present' || observation.review.value === '승인 전') &&
    (platform.operations.UPDATE==='supported'||(platform.qa_enabled===true&&platform.operations.UPDATE!=='unsupported'));
}
// Narrow scope is derived only from a verified observation of the exact target and the final saved values.
export function observedPriceOnly(platform, lesson, detail) {
  const links = (lesson.applied ?? []).filter(a => a.platform_id===platform.platform_id);
  if (links.length!==1 || detail?.url!==links[0].url || !detail.priceEligible || !Number.isSafeInteger(detail.work_id)) return false;
  const strip = content => { const copy=structuredClone(content); for (const pkg of copy?.lesson?.packages??[]) if (pkg.pricing) delete pkg.pricing.amount; return copy; };
  const before=viewOf(lesson,'applied',lesson.applied.indexOf(links[0])), after=viewOf(lesson,'latest');
  return Boolean(before && after && sameView({...before,content:strip(before.content)},{...after,content:strip(after.content)}));
}
export function priceOnlyState(platform, lesson) {
  const links=(lesson.applied ?? []).filter((a)=>a.platform_id===platform.platform_id);
  if (links.length !== 1 || lesson.latest === null) return false;
  const observation=(lesson.observations ?? []).find((o)=>o.platform_id===platform.platform_id && o.url===links[0].url);
  return canPriceOnly(platform,links[0].url,observation) && targetState('UPDATE',platform,lesson).can;
}
export function scopeResponseMatches(operation, picks, targets) {
  if (!Array.isArray(targets)) return false;
  const requested = new Map(picks.map((p)=>[keyOf(p),p]));
  if (picks.some(priceOnly) && operation !== 'UPDATE') return false;
  if (picks.some(priceOnly) && (targets.length!==picks.length || targets.some((t)=>!requested.has(keyOf(t))) || new Set(targets.map(keyOf)).size!==targets.length)) return false;
  if (targets.some((t)=>hasUpdateFields(t) && (!priceOnly(t) || !priceOnly(requested.get(keyOf(t)) ?? {})))) return false;
  return picks.filter(priceOnly).every((p)=>targets.filter((t)=>keyOf(t)===keyOf(p)).length===1 && targets.some((t)=>keyOf(t)===keyOf(p)&&priceOnly(t)));
}
/** W01 is the only wire command accepting scope. W03 consumes its pinned id. */
export function preparationTarget(pick, supplement) {
  if (priceOnly(pick)) return pickOf(pick);
  return {...pickOf(pick), ...(supplement?.supplement ? {supplement:supplement.supplement} : {}), ...(supplement && Object.hasOwn(supplement,'omit_materials') ? {omit_materials:supplement.omit_materials} : {})};
}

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
export const operationFor = (lesson,platformId) => (lesson.applied??[]).some(a=>a.platform_id===platformId)?'UPDATE':'CREATE';
export const targetRows = (operation, platforms, lessons) => lessons.flatMap((lesson) => platforms.map((platform) => {
  const actual=operation==='APPLY'?operationFor(lesson,platform.platform_id):operation;
  const row=targetState(actual,platform,lesson);
  return { lesson_id:lesson.lesson_id,platform_id:platform.platform_id,lesson,platform,operation:actual,...row,
    ...(operation==='APPLY'?{text:`${operationName(actual)} · ${row.text}`}: {}) };
}));
export function operationGroups(picks, lessons){
  const byOp=new Map();
  for(const pick of picks){
    const lesson=lessons.find(l=>l.lesson_id===pick.lesson_id);if(!lesson)continue;
    const op=operationFor(lesson,pick.platform_id);
    if(!byOp.has(op))byOp.set(op,[]);
    byOp.get(op).push(pickOf(pick));
  }
  return ['CREATE','UPDATE'].filter(op=>byOp.has(op)).map(operation=>({operation,picks:byOp.get(operation)}));
}
export function keepPicks(picks, rows) { const can = new Set(rows.filter((r) => r.can).map(keyOf)); return picks.filter((p) => can.has(keyOf(p))); }
export const startOperation = (platforms, lesson) => (platforms.length > 0 && platforms.every((p) => (lesson.applied ?? []).some((a) => a.platform_id === p.platform_id)) ? 'UPDATE' : 'CREATE');

/** 준비에 쓰이는 내용만 비교한다. 임시저장이나 상태 조회로는 준비를 버리지 않는다. */
export const fingerprint = ({ latest, applied, materials }) => JSON.stringify([stable(latest), stable(applied ?? []), materials.map((m) => [m.url, m.targets.filter((t) => t.startsWith('/latest/')).sort()]).filter(([, t]) => t.length > 0)]);
export const hasFiles = (lesson) => lesson.materials.some((m) => m.targets.some((t) => t.startsWith('/latest/')));

/** Retrying an already-scoped work must not silently become a full update.
 * If neither the server nor our tab-local accepted record can establish the
 * scope for a Kmong update, ask for the operation explicitly instead. */
export function retrySelection(operation, targets, results, prior, nameOf) {
  let explicit=false;
  const picks=targets.map((target)=>{
    const result=results.find((r)=>keyOf(r)===keyOf(target));
    const previous=prior?.find((r)=>keyOf(r)===keyOf(target));
    if (operation!=='UPDATE') return idsOf(target);
    if (result&&hasUpdateFields(result)) {
      if (!priceOnly(result) || nameOf(target.platform_id)!=='크몽' || (previous && !priceOnly(previous))) { explicit=true; return idsOf(target); }
      return pickOf(result);
    }
    if (previous) return pickOf(previous);
    if (nameOf(target.platform_id)==='크몽') explicit=true;
    return idsOf(target);
  });
  return {targets:picks,explicit};
}

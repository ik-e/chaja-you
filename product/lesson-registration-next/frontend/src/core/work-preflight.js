import { operationFor, keyOf } from './work-targets.js';

const normalize = value => typeof value==='string'?value.normalize('NFKC').trim().replace(/\s+/g,' ').toLocaleLowerCase('ko-KR'):'';
export const readTargetFor = (pick,lesson) => operationFor(lesson,pick.platform_id)==='UPDATE' ? {platform_id:pick.platform_id,lesson_id:lesson.lesson_id} : {platform_id:pick.platform_id};
export function matchesReadPick(read,pick,lesson){
  return read.platform_id===pick.platform_id&&(operationFor(lesson,pick.platform_id)==='UPDATE'?read.lesson_id===lesson.lesson_id:read.lesson_id===undefined);
}
/** Only current, exact confirmed evidence is a valid basis. No missing/blocked result is registration. */
export function checkExternalTarget(pick,lesson,results) {
  const op=operationFor(lesson,pick.platform_id);
  const blocked=(message)=>({key:keyOf(pick),operation:op,ok:false,message});
  const rows=results.filter(r=>matchesReadPick(r,pick,lesson));
  if(rows.length!==1)return blocked('요청한 등록물 조회 결과를 확인하지 못했습니다.');
  const r=rows[0];
  if(r.error||r.read_status!=='confirmed'||!Array.isArray(r.items))return blocked(r.error?.message??'등록물 조회가 완료되지 않았습니다.');
  if(op==='UPDATE'){
    const links=(lesson.applied??[]).filter(a=>a.platform_id===pick.platform_id);
    const items=r.items.filter(i=>i.url===links[0]?.url&&i.lesson_id===lesson.lesson_id&&!i.error&&!i.conflict&&!i.missing&&i.observation?.registration_status?.state!=='absent');
    if(links.length!==1||items.length!==1||r.items.length!==1)return blocked('현재 계정에서 정확한 기존 등록물을 확인하지 못했습니다.');
    return {key:keyOf(pick),operation:op,ok:true,message:'기존 등록물 확인 · 수정',item:items[0]};
  }
  // A same-title or unidentified unlinked item may be a previously registered lesson.
  // Do not infer that absence of a DB link grants permission to duplicate it.
  const title=normalize(lesson.latest?.lesson?.title);
  const candidates=r.items.filter(i=>i.target_kind!=='soomgo_public_profile');
  if(candidates.some(i=>i.error||i.conflict||i.missing||i.lesson_id===undefined||i.lesson_id===lesson.lesson_id||(!i.lesson_id&&(!normalize(i.title)||title&&normalize(i.title)===title))))
    return blocked('연결되지 않은 등록물의 동일 여부를 확인해야 합니다. 플랫폼 목록에서 먼저 확인해 주세요.');
  return {key:keyOf(pick),operation:op,ok:true,message:`현재 등록물 목록 ${r.items.length}건 확인 · 신규 등록 예정`};
}

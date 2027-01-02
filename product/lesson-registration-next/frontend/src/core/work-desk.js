import { fingerprint, hasUpdateFields, idsOf, keyOf, pickKey, pickOf, priceOnly } from './work-targets.js';

const SESSION = 'cju.work'; const WORKS = 'cju.works';
const isId = (v) => Number.isSafeInteger(v) && v > 0;
const isTarget = (t) => t !== null && typeof t === 'object' && typeof t.lesson_id === 'string' && isId(t.platform_id) && (!hasUpdateFields(t) || priceOnly(t));
const isTargets = (v) => Array.isArray(v) && v.every(isTarget);
const isOperation = (v) => ['CREATE', 'UPDATE', 'DELETE'].includes(v);
const isFrom = (v) => v !== null && typeof v === 'object' && (typeof v.lesson_id === 'string' || isId(v.platform_id));
const isGroup = g=>g&&['CREATE','UPDATE'].includes(g.operation)&&isTargets(g.picks)&&g.picks.length>0&&(g.operation==='UPDATE'||!g.picks.some(hasUpdateFields));
const isBatch = b=>b&&Array.isArray(b.plan)&&b.plan.every(isGroup)&&Array.isArray(b.remaining)&&b.remaining.every(isGroup)&&Array.isArray(b.completed)&&b.completed.every(x=>isId(x.id)&&['CREATE','UPDATE'].includes(x.operation));
const isReadCheck=c=>c&&isId(c.id)&&isTargets(c.picks)&&typeof c.at==='number'&&typeof c.done==='boolean';
const isSession = (s) => s !== null && typeof s === 'object' && isFrom(s.from) && (s.operation === null || s.operation==='APPLY' || isOperation(s.operation)) && Array.isArray(s.lessons) && s.lessons.every((x) => typeof x === 'string') && isTargets(s.picks) && (['UPDATE','APPLY',null].includes(s.operation) || !s.picks.some(hasUpdateFields)) && (s.submit === undefined || (isId(s.submit?.preparation_id) && isTargets(s.submit.targets) && !s.submit.targets.some(hasUpdateFields))) && (s.work === undefined || isId(s.work)) && (s.batch===undefined||isBatch(s.batch))&&(s.readCheck===undefined||isReadCheck(s.readCheck));
const isWork = (w) => w !== null && typeof w === 'object' && isId(w.id) && isOperation(w.operation) && isTargets(w.targets) && (w.operation==='UPDATE'||!w.targets.some(hasUpdateFields)) && isFrom(w.from);
const same = (a, b) => JSON.stringify(a.map(pickKey).sort()) === JSON.stringify(b.map(pickKey).sort());

/**
 * 대행 업무 한 건을 고르고 승인하는 동안의 기억. 탭에는 번호와 고른 대상만 두고(새로고침 복원용),
 * 준비한 입력값은 메모리에만 두어 새로고침이나 로그아웃으로 사라지게 한다.
 */
export function createDesk(store, onWorks = () => {}) {
  const read = (key, ok) => { try { const v = JSON.parse(store.getItem(key)); return ok(v) ? v : null; } catch { return null; } };
  let session = read(SESSION, isSession); let works = read(WORKS, (v) => Array.isArray(v) && v.every(isWork)) ?? []; let prep = null; const approved = new Map(); const records = new Map(works.map((w) => [w.id, w]));
  let lostPrep = session?.prepared === true && session.work === undefined;
  const save = () => { if (session) store.remember(SESSION, JSON.stringify(session)); else store.forget(SESSION); };
  const saveWorks = () => { if (works.length > 0) store.remember(WORKS, JSON.stringify(works)); else store.forget(WORKS); onWorks(works); };
  const begin = (next) => { session = { operation: null, lessons: [], picks: [], ...next }; prep = null; lostPrep = false; desk.fix = null; desk.pendingPreparation = null; desk.selectionView=null; desk.reviewView=null; desk.reviewChoices.clear(); save(); };
  const desk = {
    /** 준비가 끝나면 바로 준비 검사를 하라는 표시(보완하고 돌아올 때, 못 한 대상만 다시 할 때). 한 번 쓰면 지운다. */
    auto: false,
    // Explicit W01 supplements remain in this account's in-memory review only.
    pendingPreparation: null,
    // Presentation state for the current intent only; never persisted in storage.
    // Restoring a view is not authorization, nor does it renew a preparation.
    selectionView: null,
    reviewView: null,
    // These are user choices, not preparation results or approval authority.
    reviewChoices: new Map(),
    /** 보완하러 갈 레슨과 입력칸. { lesson_id, path } */
    fix: null,
    /** 결과가 불명이라 조회하러 갈 플랫폼. 플랫폼 화면이 열리면 바로 조회하고 지운다. */
    look: null,
    /** 기존 대상만 확인할 때의 상세 조회. { platform_id, lesson_id } */
    detailLook: null,
    // W01 Prompie UPDATE is pinned to a confirmed same-target W02 detail read.
    detailObservations: new Map(),
    externalApply: null,
    get session() { return session; }, get prep() { return prep; }, get works() { return works; }, get lostPrep() { return lostPrep; },
    // 접수 여부를 모르는 승인이 있으면 새로 시작하지 않는다. 번호를 되찾을 길이 이 기록뿐이다.
    fromLesson(id, operation = null) {
      if(session?.submit)return;
      const active=session&&!session.work;
      // A normal platform-selection button must never inherit an abandoned DELETE workflow.
      const preparingWrite=active&&operation!=='DELETE'&&session.operation!=='DELETE'&&this.fix?.lesson_id===id&&session.lessons.includes(id);
      if(preparingWrite)return;
      // Entering work from the lesson editor is a new observation intent,
      // not reopening the still-active approval screen.
      const unfinishedRead=active&&session.readCheck&&!session.readCheck.done;
      if(unfinishedRead&&session.from.lesson_id===id)return;
      for(const key of this.detailObservations.keys())if(key.startsWith(id+':'))this.detailObservations.delete(key);
      if(active&&!unfinishedRead){this.drop();delete session.readCheck;save();}
      const sameOrigin=active&&session.from.lesson_id===id;
      const sameIntent=operation===null?(session?.operation===null||session?.operation==='APPLY'||Boolean(['CREATE','UPDATE'].includes(session?.operation)&&(!session.fixedOperation||session.batch))):session?.operation===operation;
      if(sameOrigin&&sameIntent){if(operation===null&&!session.fixedOperation&&['CREATE','UPDATE'].includes(session.operation)){session={...session,operation:'APPLY'};save();}return;}
      begin({from:{lesson_id:id},lessons:[id],operation,...(operation?{fixedOperation:true}:{})});
    },
    fromPlatform({ operation, platform_id, lesson_id, lesson_ids, update_fields, target_url }) { if (session?.submit) return; const lessons = [...new Set(lesson_ids ?? (lesson_id ? [lesson_id] : []))]; const picks=lessons.map((id)=>pickOf({lesson_id:id,platform_id,...(update_fields!==undefined ? {update_fields} : {})})); if (picks.some(priceOnly) && operation!=='UPDATE') throw new TypeError('수정 범위는 수정 업무에만 적용됩니다.'); begin({ from:{platform_id,...(typeof target_url==='string'?{target_url}:{})},operation,lessons,picks,fixedOperation:true }); },
    retry({ workId, from, operation, targets, explicit = false }) {
      if(session?.submit)return false;
      for(const t of targets)this.detailObservations.delete(`${t.lesson_id}:${t.platform_id}`);
      const picks=explicit?[]:targets.map(pickOf);
      // Retrying only failed goals is a new preparation. Retain the unfinished
      // groups and historical results of this exact mixed batch, never reuse
      // its earlier approval or read evidence.
      if(isId(workId)&&session?.work===workId&&session.operation===operation&&session.batch?.plan.length>1){
        const completed=[...session.batch.completed,{id:workId,operation}];
        const batch={...session.batch,completed};
        begin({from:session.from,operation,fixedOperation:true,lessons:session.lessons,picks,batch,...(explicit?{reviewScope:true}:{})});
      }else begin({from,operation,fixedOperation:true,lessons:[...new Set(targets.map(t=>t.lesson_id))],picks,...(explicit?{reviewScope:true}:{})});
      this.auto=!explicit;return true;
    },
    change(next) { session = { ...session, ...next }; save(); },
    /** Migrates the old auto-created price scope only before approval.
     * An accepted or uncertain submission is immutable; it is not widened. */
    clearLegacyScope() {
      if(!session||session.submit||session.work)return false;
      const groups=[...(session.batch?.plan??[]),...(session.batch?.remaining??[])];
      if(!session.picks.some(priceOnly)&&!groups.some(g=>g.picks.some(priceOnly)))return false;
      const ordinary=g=>({...g,picks:g.picks.map(idsOf)});
      session={...session,picks:session.picks.map(idsOf)};
      if(session.batch)session.batch={...session.batch,plan:session.batch.plan.map(ordinary),remaining:session.batch.remaining.map(ordinary)};
      if(session.readCheck)session.readCheck={...session.readCheck,picks:session.readCheck.picks.map(idsOf)};
      prep=null;lostPrep=false;this.pendingPreparation=null;this.selectionView=null;this.reviewView=null;this.reviewChoices.clear();this.auto=false;
      delete session.prepared;save();return true;
    },
    startBatch(groups,{reuse=false}={}){
      if(session?.submit||session?.work||!groups.length||!groups.every(isGroup))return false;
      const [first,...remaining]=groups;
      const kept=reuse&&prep?.operation===first.operation&&same(prep.picks,first.picks);
      if(!kept){prep=null;this.reviewView=null;}lostPrep=false;
      session={...session,operation:first.operation,picks:first.picks.map(pickOf),fixedOperation:true,batch:{plan:groups,remaining,completed:[]}};
      if(!kept)delete session.prepared;save();return true;
    },
    backToSelection(){
      if(!session?.batch||session.submit||session.work||session.batch.completed.length)return false;
      const picks=session.batch.plan.flatMap(g=>g.picks);
      delete session.batch;
      session={...session,operation:'APPLY',picks,fixedOperation:true};save();return true;
    },
    continueBatch(id){
      if(session?.work!==id||session.submit||!session.batch?.remaining.length)return false;
      const batch=session.batch;const [next,...remaining]=batch.remaining;
      const completed=[...batch.completed,{id,operation:session.operation}];
      session={...session,operation:next.operation,picks:next.picks.map(pickOf),batch:{...batch,remaining,completed}};
      delete session.work;delete session.prepared;delete session.readCheck;prep=null;this.selectionView=null;this.reviewView=null;this.reviewChoices.clear();lostPrep=false;this.auto=true;save();return true;
    },
    prepared({ operation, picks, lessons, preparation, supplements = [] }) { prep = { operation, supplements, picks: picks.map(pickOf), marks: new Map(lessons.map((l) => [l.lesson_id, fingerprint(l)])), id: preparation.preparation_id ?? null, targets: preparation.targets, stale: false }; this.reviewView=null;lostPrep = false; session = { ...session, prepared: true }; save(); },
    reusable({ operation, picks, lessons }) { return Boolean(prep) && !prep.stale && prep.operation === operation && same(prep.picks, picks) && [...prep.marks].every(([id, mark]) => { const l = lessons.find((x) => x.lesson_id === id); return l && fingerprint(l) === mark; }); },
    drop({keepChoices=false} = {}) { if(!keepChoices)this.reviewChoices.clear(); prep = null; this.pendingPreparation = null; this.selectionView=null;this.reviewView=null;lostPrep = false; if (session) { session = { ...session }; delete session.prepared; save(); } },
    lessonSaved(lesson) { const marks=prep?.marks??this.selectionView?.marks;if(marks?.has(lesson.lesson_id)&&marks.get(lesson.lesson_id)!==fingerprint(lesson))this.drop({keepChoices:this.fix?.lesson_id===lesson.lesson_id}); },
    /** 응답을 못 받아도 같은 요청으로 업무 번호를 되찾을 수 있게 보내기 전에 적는다. */
    submitting(targets) { session = { ...session, submit: { preparation_id: prep.id, targets: targets.map(idsOf) } }; save(); },
    refused() { session = { ...session }; delete session.submit; if (prep) prep.stale = true; this.selectionView=null;this.reviewView=null;this.reviewChoices.clear();save(); },
    /** 보내지 않은 것이 확인되면 같은 준비로 다시 승인할 수 있다. */
    notSent() { session = { ...session }; delete session.submit; save(); },
    accepted(id, requestId = null) {
      const { operation, from, submit } = session; const keys = new Set(submit.targets.map(keyOf));
      if (prep?.id === submit.preparation_id) approved.set(id, { operation, requestId, targets: prep.targets.filter((t) => keys.has(keyOf(t))) });
      const recordedTargets=submit.targets.map((t)=>pickOf(session.picks.find((p)=>keyOf(p)===keyOf(t)) ?? t));
      const record = { id, operation, targets: recordedTargets, from, ...(session.soomgoCompanion&&['CREATE','UPDATE'].includes(operation)?{soomgoCompanion:session.soomgoCompanion}:{}) }; records.set(id, record); works = [...works.filter((w) => w.id !== id), record]; saveWorks(); prep = null; this.selectionView=null;this.reviewView=null;this.reviewChoices.clear();session = { ...session, picks: recordedTargets, work: id }; delete session.submit; delete session.prepared; if(session.batch?.plan.length===1)delete session.batch;save();
    },
    approved: (id) => approved.get(id) ?? null,
    workOf: (id) => records.get(id) ?? null,
    /** 이 레슨의 등록을 요청했지만 결과를 아직 확인하지 않은 플랫폼 */
    registering: (lessonId) => works.filter((w) => w.operation === 'CREATE').flatMap((w) => w.targets).filter((t) => t.lesson_id === lessonId).map((t) => t.platform_id),
    /** 이 레슨을 담은 업무 가운데 가장 나중에 시작한 것. 결과를 확인한 업무는 기록에서 빠지므로 여럿이면 하나씩 이어서 볼 수 있다. */
    lastWorkOf: (lessonId) => works.findLast((w) => w.targets.some((t) => t.lesson_id === lessonId))?.id ?? null,
    /** 이 레슨을 담은 준비 결과가 아직 쓸 만한지 */
    covers: (lesson) => Boolean(prep) && !prep.stale && prep.marks.get(lesson.lesson_id) === fingerprint(lesson),
    /** 결과를 확인했거나 없는 업무다. 탭에 남긴 값을 지운다. */
    seen(id) { works = works.filter((w) => w.id !== id); saveWorks(); if(session?.work===id){if(session.batch?.plan.length>1)save();else store.forget(SESSION);} },
  };
  return desk;
}

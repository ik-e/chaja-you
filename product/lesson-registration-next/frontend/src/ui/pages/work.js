import { countProgress } from '../../core/lesson-progress.js';
import { toForm } from '../../core/lesson-schema.js';
import { lessonPlatformPrecheck } from '../../core/lesson-platform-precheck.js';
import { platformName, titleOf } from '../../core/lesson-list.js';
import { viewOf, stable } from '../../core/draft-recovery.js';
import { approveLabel, readPrepared } from '../../core/preparation.js';
import { stepStates } from '../../core/work-steps.js';
import { OPERATIONS, KMONG_PRICE_FIELD, canPriceOnly, fingerprint, hasFiles, idsOf, keepPicks, keyOf, operationName, operationGroups, preparationTarget, priceOnly, scopeResponseMatches, selectionSupport, targetRows } from '../../core/work-targets.js';
import { checkExternalTarget, readTargetFor } from '../../core/work-preflight.js';
import { accessFailure, accessFailureView, readSupportLock } from '../../core/lookup-failure.js';
import { keepLookup, readLookups, forgetLookup } from '../../core/lookups.js';
import { tabStore } from '../../core/prefs.js';
import { watchWork } from '../../core/work-state.js';
import { createLogin } from '../overlays/login.js';
import { button, linkButton, setButtonBusy } from '../button.js';
import { prompiePrerequisite,sameApprovedCreate } from '../../core/prompie-approval.js';
import { el } from '../dom.js';
import { askUnknown } from '../overlays/unknown.js';
import { askRemoval, openDraft } from '../overlays/work.js';
import { statusIndicatorLine } from '../progress.js';
import { createWorkStepCards } from '../step-cards.js';
import { createFrame } from '../work/frame.js';
import { reviewCard } from '../work/review.js';
import { correctionRows, resolveCorrectionOptions } from '../work/corrections.js';
import { soomgoProfileCompanion } from '../work/soomgo-profile.js';
import { createEditView } from '../lesson/edit-view.js';
import { createSide } from '../lesson/side.js';
import { createShell } from '../shell.js';
import { createList } from './lessons.js';

/** 다시 보내도 답이 바뀌지 않는 거절. 이때만 승인이 접수되지 않았다고 말할 수 있다. */
const REFUSED = ['CONFLICT', 'UNPROCESSABLE', 'NOT_FOUND'];
const OBSERVATION_ERRORS = ['EXTERNAL_OBSERVATION_REQUIRED','EXTERNAL_OBSERVATION_UNCONFIRMED','EXTERNAL_OBSERVATION_TARGET_MISMATCH','EXTERNAL_OBSERVATION_INCOMPLETE','EXTERNAL_OBSERVATION_CONFLICT'];
const CHECK = '대상, 내용, 실행 효과를 확인했습니다';

/** SCR-020의 ① 등록할 플랫폼 고르기와 ② 확인하고 승인. review면 ②를 연다. */
export async function workPage({ api, desk, toast, review, lessons, failed, go, onRetry }) {
  const steps = createWorkStepCards({ onOpen: openStep, onLocked: (_, note) => toast.show(`아직 열 수 없습니다. ${note}`, 'warn') });
  const staleScopes = desk.clearLegacyScope();
  let { session } = desk;
  if(!review&&session?.batch&&!session.batch.completed.length&&!session.work&&!session.submit&&!desk.auto){desk.backToSelection();session=desk.session;}
  const unsure = Boolean(session?.submit); let gone = false; let busy = false; let stopCheck=null; let editingCorrection=false;
  const page = (frame, title, more) => ({ element: frame.element, title: `${title} · 올리오`, dispose() { gone = true; stopCheck?.(); }, ...more });
  function openStep(id) { if(editingCorrection){toast.show('보완 내용을 저장하거나 취소한 뒤 이동해 주세요.','warn');return;} if(id==='lesson'){if(busy)return;const ids=session?.lessons??[];if(ids.length===1&&session?.operation!=='DELETE')desk.fix={lesson_id:ids[0],beforeSelection:true};go(ids.length===1?`#/lessons/${ids[0]}`:'#/lessons');return;} if (id === 'approve' && !review) go('#/work/review'); else if (id === 'write' && review) {if(session.batch&&!session.batch.completed.length)desk.backToSelection();go('#/work');} else scrollTo({ top: 0 }); }
  const plain = (content, end = []) => { const frame = createFrame({ steps }); steps.update(stepStates({ stage: 'write', view: 'write' })); frame.draw({ script: 'write', title:'플랫폼 선택', content, end, guide: 'work-write' }); return page(frame,'플랫폼 선택'); };
  if (!session) return plain([el('p', { class: 'ui-card' }, '먼저 레슨을 골라 주세요. 레슨 화면에서 플랫폼 선택을 누르면 여기로 옵니다.')], [linkButton('레슨 목록 보기', { grade: 'primary', href: '#/lessons' })]);
  const trouble = (text) => plain([el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, text), button('다시 조회', { grade: 'tertiary', onClick: onRetry }))]);
  if (failed) return trouble('레슨 목록을 불러오지 못했습니다. 저장한 레슨과 고른 내용은 그대로 있습니다.');

  const known = lessons.filter((l) => session.lessons.includes(l.lesson_id)).map((l) => l.lesson_id);
  const [listed, ...reads] = await Promise.all([api.call('P01'), ...known.map((id) => api.call('L03', { params: { lesson_id: id } }))]);
  if (!listed.ok) return trouble('플랫폼 목록을 불러오지 못했습니다. 고른 내용은 그대로 있습니다.');
  if (reads.some((r) => !r.ok && r.code !== 'NOT_FOUND')) return trouble('레슨 내용을 불러오지 못했습니다. 저장한 레슨과 고른 내용은 그대로 있습니다.');
  const platforms = listed.data; const names = new Map(platforms.map((p) => [p.platform_id, p.name])); const nameOf = (id) => platformName(names, id);
  const titles = new Map(lessons.map((l) => [l.lesson_id, titleOf(l)])); const lessonTitle = (id) => titles.get(id) ?? '(찾을 수 없는 레슨)';
  const chosen = reads.filter((r) => r.ok).map((r) => r.data); const state = { ...session, operation: session.operation ?? 'APPLY' };
  if (chosen.length < session.lessons.length && !unsure) state.lessons = chosen.map((l) => l.lesson_id);
  const unified=state.operation==='APPLY';
  const selectTitle = state.operation === 'DELETE' ? '삭제할 플랫폼 고르기' : unified?'플랫폼 선택':state.operation === 'UPDATE' ? '수정할 플랫폼 고르기' : '등록할 플랫폼 고르기';
  const directDelete = state.operation === 'DELETE' && Boolean(session.from.platform_id) && session.lessons.length===1;
  const fixed = unified || session.fixedOperation === true;
  const back = () => {
    if('platform_id' in session.from)return linkButton('플랫폼으로 돌아가기',{grade:'secondary',href:`#/platforms/${session.from.platform_id}`});
    const link=linkButton('레슨 내용 고치기',{grade:'secondary',href:chosen[0]?`#/lessons/${session.from.lesson_id}`:'#/lessons'});
    link.addEventListener('click',()=>{if(chosen[0]&&state.operation!=='DELETE')desk.fix={lesson_id:session.from.lesson_id,beforeSelection:true};});return link;
  };
  // An explicit preference is keyed to the same operation and exact connected
  // target. Material omissions additionally require the same latest attachments.
  const choiceKey=(t,op)=>JSON.stringify([op,keyOf(t),chosen.find(l=>l.lesson_id===t.lesson_id)?.applied?.find(a=>a.platform_id===t.platform_id)?.url??null]);
  const materialMark=t=>JSON.stringify(stable((chosen.find(l=>l.lesson_id===t.lesson_id)?.materials??[]).map(m=>[m.url,m.targets.filter(x=>x.startsWith('/latest/')).sort()]).filter(([,x])=>x.length)));
  const preference=(t,op)=>desk.reviewChoices.get(choiceKey(t,op));
  function saveChoice(t,op,patch){const key=choiceKey(t,op);desk.reviewChoices.set(key,{...desk.reviewChoices.get(key),...patch});}

  // Manual draft fallback is available only after preparation reports it.
  const manual = (lessonId, platformId) => openDraft({ linked: state.operation === 'UPDATE', name: nameOf(platformId), lesson: chosen.find((l) => l.lesson_id === lessonId), onPlatform: () => go(`#/platforms/${platformId}`) });
  const groupsOf=()=>operationGroups(state.picks,chosen);
  function refreshReads(picks){
    // A completed read and the per-lesson detail cache are separate reuse paths.
    // Explicitly refresh both, but never forget an in-flight request.
    if(desk.session?.readCheck&&!desk.session.readCheck.done)return false;
    desk.change({readCheck:undefined});
    for(const p of picks)desk.detailObservations.delete(`${p.lesson_id}:${p.platform_id}`);
    return true;
  }
  const usable=()=>{
    const first=state.operation==='APPLY'?groupsOf()[0]:state;
    const check=desk.session?.readCheck;
    if(state.operation==='APPLY'&&(!check?.done||Date.now()-check.at>=300000||state.picks.some(p=>!check.picks.some(q=>keyOf(p)===keyOf(q)))))return false;
    return Boolean(first)&&desk.reusable({operation:first.operation,picks:first.picks,lessons:chosen});
  };
  function activateGroups(reuse=false){
    if(state.operation!=='APPLY')return true;
    if(!desk.startBatch(groupsOf(),{reuse}))return false;
    session=desk.session;state.operation=session.operation;state.picks=session.picks;return true;
  }
  if(unsure||review&&usable()&&activateGroups(true))return reviewPage();
  if (review) { review = false; history.replaceState(null, '', '#/work'); }
  return writePage();

  // ---------- ① 등록할 플랫폼 고르기 ----------
  function writePage() {
    const list = !fixed && createList({ lessons, names, currentId: chosen[0]?.lesson_id, openAtFirst: false }); const frame = createFrame({ steps, left: list?.panel ?? null }); let rows = []; let marks = []; let readBadges = []; let prepIndicators=[];
    // Only this exact lesson snapshot within the same desk intent can retain
    // the last preparation display. These maps never grant write authority.
    const priorView=desk.selectionView;
    const restorable=priorView&&chosen.length===priorView.marks.size&&chosen.every(l=>priorView.marks.get(l.lesson_id)===fingerprint(l));
    let restored=Boolean(restorable);const loginStates=restorable?priorView.loginStates:new Map(),prepStates=restorable?priorView.prepStates:new Map();
    if(!restorable)desk.selectionView=null;
    if(restored&&desk.session?.readCheck?.done)for(const [key,value] of prepStates)if(value.rules==='checking')prepStates.set(key,{...value,rules:'unconfirmed'});
    const goButton = button('준비 검사', { grade: 'primary', onClick: () => (usable()&&activateGroups(true) ? go('#/work/review') : prepare()) }); const unit = () => (chosen.length > 1 ? '건' : '곳');
    const scopeFor = p => idsOf(p);
    const picked = () => new Set(state.picks.map(keyOf)); const save = () => desk.change({ operation: state.operation, lessons: state.lessons, picks: state.picks });
    const choices = OPERATIONS.map(([id, name]) => ({ id, node: el('button', { type: 'button', class: 'ui-choice', on: { click: () => change(id) } }, name) }));
    const lessonRow = el('div', { class: 'ui-row' }); const area = el('div', { class: 'platform-stage' }); const statusArea=el('div',{class:'platform-stage'});
    const footNote=null; const backButton=back();
    function change(operation, extra = []) { prepStates.clear();loginStates.clear();restored=false;desk.selectionView=null; if (operation!==state.operation) state.picks=state.picks.filter((p)=>!priceOnly(p)); state.operation = operation; state.picks = [...state.picks, ...extra]; build(); choices.find((c) => c.id === operation).node.focus({ preventScroll: true }); }
    /** 업무나 레슨이 바뀌었을 때만 표를 다시 만든다. 체크할 때는 초점을 지키려고 숫자만 고친다. */
    function build() {
      rows = targetRows(state.operation, platforms, chosen).filter(r => unified || !fixed || (directDelete ? r.platform_id===session.from.platform_id : state.operation==='CREATE' ? !(r.lesson.applied??[]).some(a=>a.platform_id===r.platform_id) : (r.lesson.applied??[]).some(a=>a.platform_id===r.platform_id))); rows=rows.map(r=>state.operation!=='DELETE'&&readSupportLock(r.platform)?{...r,can:false,text:readSupportLock(r.platform),next:null}:r); rows=rows.map(r=>unified&&r.operation==='CREATE'&&desk.registering(r.lesson_id).includes(r.platform_id)?{...r,can:false,text:'등록 결과 확인 필요',next:null}:r); rows=rows.map(r=>session.from.target_url && r.platform_id===session.from.platform_id && r.url!==session.from.target_url?{...r,can:false,text:'선택한 외부 등록물의 연결이 변경됨 · 플랫폼에서 다시 선택',next:null}:r); state.picks = keepPicks(state.picks, rows).map(scopeFor); marks = []; readBadges = []; prepIndicators=[];
      for (const c of choices) c.node.setAttribute('aria-pressed', String(c.id === state.operation));
      lessonRow.replaceChildren(...chosen.map((l) => el('strong', {}, lessonTitle(l.lesson_id))));
      area.replaceChildren(...(chosen.length > 0 ? chosen.map(section) : [el('p', { class: 'ui-card' }, '선택된 레슨이 없습니다. 이전 화면으로 돌아가 등록할 레슨을 선택해 주세요.')])); update();
    }
    function section(lesson) {
      const mine = rows.filter((r) => r.lesson === lesson); const badge = el('span', { class: 'ui-badge ui-badge--accent' }); const name = lessonTitle(lesson.lesson_id);
      const all = (on) => () => { const keys = new Set(mine.map(keyOf)); state.picks = [...state.picks.filter((p) => !keys.has(keyOf(p))), ...(on ? mine.filter((r) => r.can).map((r)=>state.picks.find((p)=>keyOf(p)===keyOf(r)) ?? scopeFor(idsOf(r))) : [])]; update(); };
      const table = el('table', { class: 'targets', 'aria-label': `${name} 플랫폼` }, el('tbody', {}, mine.map((r) => {
        const box = el('input', { type: 'checkbox', disabled: !r.can || directDelete, 'aria-label': `${r.platform.name}${chosen.length > 1 ? ` · ${name}` : ''} 고르기`, on: { change: () => { state.picks = box.checked ? [...state.picks, scopeFor(idsOf(r))] : state.picks.filter((p) => keyOf(p) !== keyOf(r)); update(); } } }); marks.push([box, keyOf(r)]);
        const support=selectionSupport(r);
        const readBadge=el('span',{class:'ui-badge ui-badge--idle'},support==='지원'?(loginStates.get(r.platform_id)??'로그인 확인 전'):'—');
        readBadges.push([readBadge,r.platform_id,support]);
        const indicator=el('div',{class:'prep-indicator',hidden:true,'aria-live':'polite'});
        prepIndicators.push([indicator,keyOf(r)]);
        // Only declared support and observed login status belong here. Target
        // and format hints are deferred to current observation and preparation.
        const reason=!r.can&&support==='지원'?r.text:null;
        const supportText=el('span',{class:'ui-badge '+(support==='지원'?'ui-badge--ok':'ui-badge--idle'),title:reason},support);
        return el('tr',{class:r.can?null:'is-off'},el('td',{class:'pick__box'},el('label',{title:reason},box)),el('th',{scope:'row'},r.platform.name),el('td',{},supportText),el('td',{},readBadge,indicator));
      })));
      marks.push([badge, mine]);
      return el('section', { class: 'ui-card' }, el('div', { class: 'ui-row' }, el('h2', {}, chosen.length > 1 ? name : '플랫폼'), badge, el('span', { class: 'ui-push' }), !directDelete && button('가능한 곳 모두 선택', { grade: 'tertiary', onClick: all(true) }), !directDelete && button('모두 해제', { grade: 'tertiary', onClick: all(false) })), mine.length===0?el('p',{class:'ui-sub'},state.operation==='CREATE'?'새로 등록할 수 있는 미연결 플랫폼이 없습니다.':'연결된 외부 등록물이 없습니다.'):table);
    }
    function paintLogin() {
      for(const [badge,pid,support] of readBadges){
        const value=support==='지원'?(loginStates.get(pid)??'로그인 확인 전'):'—';
        badge.textContent=restored&&value==='로그인됨'?'로그인 확인됨':value;
        if(restored&&value!=='로그인 확인 전'&&value!=='—')badge.title='이전 준비 검사에서 확인한 상태입니다.';else badge.removeAttribute('title');
        badge.className='ui-badge '+(value==='로그인됨'?'ui-badge--ok':value==='로그인 필요'?'ui-badge--warn':'ui-badge--idle');
      }
    }
    // W04 exposes committed per-target READ progress. W01 still returns
    // the whole preparation. Never guess completion or percentages.
    const CHECK_LABELS={waiting:'대기',reading:'결과 대기',running:'확인 중',observed:'조회 완료',missing:'등록물 없음',partial:'일부 확인',login:'로그인 필요',done:'확인 완료',failed:'확인 못함',checking:'검사 중',review:'결과 확인 필요',unconfirmed:'결과 미확인',blocked:'중단'};
    function paintPreparation(){
      for(const [node,key] of prepIndicators){
        const value=prepStates.get(key);node.hidden=!value||!picked().has(key)&&!busy;
        if(node.hidden)continue;
        const rows=[...(value.read?[['로그인·등록물',value.read]]:[]),[value.delete?'삭제 대상·조건':'입력·플랫폼 조건',value.rules]];
        node.title=restored?'이전 준비 검사 결과입니다. 새 검사 시 현재 상태를 다시 확인합니다.':'';const signature=JSON.stringify(rows);if(node.dataset.signature===signature)continue;node.dataset.signature=signature;
        node.replaceChildren(...rows.map(([label,status])=>statusIndicatorLine(label,status,CHECK_LABELS[status])));
      }
    }
    function changePreparation(picks,patch){for(const p of picks){const key=keyOf(p);const old=prepStates.get(key);if(old)prepStates.set(key,{...old,...patch});}paintPreparation();}
    function stopPreparation(){
      for(const [key,value] of prepStates){prepStates.set(key,{...value,read:['reading','running','login','waiting'].includes(value.read)?'unconfirmed':value.read,rules:['waiting','checking'].includes(value.rules)?'blocked':value.rules});}paintPreparation();
    }
    function update() {
      paintPreparation();paintLogin(); const on = picked(); for (const [node, key] of marks) if (Array.isArray(key)) node.textContent = `${key.filter((r) => on.has(keyOf(r))).length}곳 선택`; else node.checked = on.has(key);
      const n = state.picks.length; const ready = usable(); if (!busy) { goButton.disabled = n === 0; goButton.textContent = n === 0 ? '준비 검사' : ready ? '준비 결과 보기' : `${n}${unit()} 준비 검사`; }
      const one = chosen.length === 1 && viewOf(chosen[0], 'latest'); const p = one && countProgress(toForm(one.content), one.links.length);
      steps.update(stepStates({ stage: 'write', view: 'write', readable: ready, lost: desk.lostPrep, notes: { write: [p && `입력 ${p.done}/${p.total}`, `${n}${unit()} 선택`].filter(Boolean).join(' · ') }, percents: { write: p ? p.percent : 100 } })); save(); frame.sync();
    }
    async function prepare() {
      if (busy) return;
      busy = true; setButtonBusy(goButton, true);
      restored=false;prepStates.clear();loginStates.clear();desk.selectionView={marks:new Map(chosen.map(l=>[l.lesson_id,fingerprint(l)])),loginStates,prepStates};for(const p of state.picks)prepStates.set(keyOf(p),{read:state.operation==='DELETE'?null:'reading',rules:'waiting',delete:state.operation==='DELETE'});paintPreparation();paintLogin();
      for(const node of area.querySelectorAll('input,button'))node.disabled=true;
      frame.say();
      // A new preparation must observe the current platform. Only resume
      // an unfinished read, or the exact initial platform-card observation.
      if(desk.session?.readCheck?.done)refreshReads(state.picks);
      if(state.operation!=='DELETE'&&!await verifySelected()){
        if(!gone){stopPreparation();busy=false;setButtonBusy(goButton,false);build();}
        return;
      }
      if(gone)return;
      if(state.operation==='APPLY'&&!activateGroups(false)){stopPreparation();busy=false;setButtonBusy(goButton,false);build();return;}
      if (state.operation==='UPDATE' && !usable()) {
        state.picks=state.picks.map(scopeFor); save();
      }
      const sent = { operation: state.operation, picks: state.picks, lessons: chosen };
      const explicit=desk.pendingPreparation;
      const supplements = sent.picks.filter(t=>{if(explicit!==null)return explicit.some(x=>keyOf(x)===keyOf(t)&&x.omit_materials);const pref=preference(t,sent.operation);return pref?.omit_materials===true&&pref.materialMark===materialMark(t);}).map(t=>({...idsOf(t),omit_materials:true}));
      desk.pendingPreparation = null;
      const byTarget = new Map(supplements.map((t) => [keyOf(t), t]));
      const preparedTargets = sent.picks.map((t) => {
        const target = preparationTarget(t, byTarget.get(keyOf(t)));
        const exactLink = chosen.find((lesson) => lesson.lesson_id === t.lesson_id)?.applied?.find((applied) => applied.platform_id === t.platform_id);
        const detail = desk.detailObservations?.get(`${t.lesson_id}:${t.platform_id}`);
        if (sent.operation === 'UPDATE' && ['크몽','숨고','프람피','힙합플레이야'].includes(nameOf(t.platform_id)) && detail?.url === exactLink?.url && Number.isSafeInteger(detail.work_id)) target.observation_work_id = detail.work_id;
        if (sent.operation === 'CREATE' && nameOf(t.platform_id) === '프람피' && Number.isSafeInteger(desk.session?.readCheck?.id)) target.observation_work_id = desk.session.readCheck.id;
        return target;
      });
      changePreparation(sent.picks,{rules:'checking'});
      const r = await api.call('W01', { body: { operation: sent.operation, targets: preparedTargets } }); if (gone) return; busy = false; setButtonBusy(goButton, false);
      for(const p of sent.picks){const matches=r.ok?r.data.targets.filter(t=>keyOf(t)===keyOf(p)):[];changePreparation([p],{rules:matches.length===1?(matches[0].executable?'done':'review'):'unconfirmed'});}
      // 기다리는 동안 고른 곳을 바꿨으면 이 결과는 지금 선택과 맞지 않는다.
      if(r.ok && usableNow(sent) && session.from.target_url && sent.picks.some(p=>p.platform_id===session.from.platform_id) && r.data.targets.some(t=>t.platform_id===session.from.platform_id&&t.executable&&t.target_url!==session.from.target_url)){changePreparation(sent.picks,{rules:'unconfirmed'});stopPreparation();desk.drop();build();frame.say('error','선택한 외부 등록물과 준비 결과의 대상이 다릅니다. 승인하지 않았습니다. 플랫폼에서 다시 선택해 주세요.');return;}
      if (r.ok && usableNow(sent) && (!scopeResponseMatches(sent.operation,sent.picks,r.data.targets) || (sent.picks.some(priceOnly)&&r.data.targets.some((t)=>t.executable)&&!Number.isSafeInteger(r.data.preparation_id)))) { changePreparation(sent.picks,{rules:'unconfirmed'});stopPreparation();desk.drop(); build(); frame.say('error','요청한 수정 범위와 준비 결과가 다릅니다. 승인하지 않았습니다. 다시 준비해 주세요.'); return; }
      if (r.ok && usableNow(sent)) { desk.prepared({ ...sent, preparation: r.data, supplements }); go('#/work/review', { replace: false }); return; }
      stopPreparation();if(unified&&desk.backToSelection()){state.operation='APPLY';state.picks=desk.session.picks;build();}else build(); if (r.ok) return; goButton.focus();
      frame.say('error', r.effect === 'unknown' ? '준비 결과를 받지 못했습니다. 플랫폼에는 아무것도 보내지 않았습니다. 다시 눌러 주세요.' : REFUSED.includes(r.code) || r.code === 'CSRF_INVALID' ? r.message : '준비 검사를 하지 못했습니다. 플랫폼에는 아무것도 보내지 않았습니다. 잠시 후 다시 눌러 주세요.');
    }
    function cooldown(pid){
      try{return accessFailureView(JSON.parse(tabStore.getItem('cju.lookup-history.'+pid)??'null')?.accessFailure)?.wait??0;}
      catch{return 0;}
    }
    function recordAccess(p,result){
      const key='cju.lookup-history.'+p.platform_id;let history={};try{history=JSON.parse(tabStore.getItem(key)??'{}')??{};}catch{/* invalid history */}
      const failure=accessFailure(result?.error, result?.lesson_id?'detail':'list');
      if(failure){tabStore.forget('cju.lookup-auth.'+p.platform_id);tabStore.remember(key,JSON.stringify({...history,accessFailure:failure,status:'failed',at:new Date().toISOString()}));}
      else if(result?.error?.code==='EXTERNAL_AUTH_REQUIRED'){tabStore.remember('cju.lookup-auth.'+p.platform_id,'required');}
      else if(result?.read_status==='confirmed'&&!result.error){tabStore.remember('cju.lookup-auth.'+p.platform_id,'confirmed');tabStore.remember(key,JSON.stringify({...history,accessFailure:null}));}
    }
    async function waitRead(id,picks,at){
      return new Promise(resolve=>{
        const poll=button('지금 상태 확인',{grade:'secondary',onClick:()=>job.check()});
        const cancel=async()=>{const r=await api.call('W02_CANCEL',{params:{work_id:id}});await job.check();return r;};
        const login=createLogin({note:'로그인과 등록물 확인만 진행합니다. 등록·수정은 승인하지 않았습니다.',onCheck:()=>job.check(),onCancel:cancel});
        const show=message=>statusArea.replaceChildren(el('section',{class:'ui-card'},el('h2',{},'플랫폼 선택 및 로그인'),el('p',{role:'status'},message),el('div',{class:'ui-row'},poll)));
        let loginName=null, activeId=null, footKey=null;
        const drawAwaitingLogin=(pid,name)=>{
          const key=pid==null?'checking':`login:${pid}:${login.active()}`;
          if(key===footKey)return;
          footKey=key;
          if(pid!=null)loginStates.set(pid,'로그인 필요');
          // Read progress is painted from W04 below, or from its exact login grant
          // when talking to an older server. Do not reset completed siblings.
          paintLogin();
          const one=chosen.length===1&&viewOf(chosen[0],'latest'); const p=one&&countProgress(toForm(one.content),one.links.length);
          steps.update(stepStates({stage:'write',view:'write',notes:{write:pid==null?'선택한 플랫폼 확인 중':`${name} 로그인 필요`},percents:{write:p?p.percent:100}}));
          if(pid==null)frame.foot([footNote],[backButton,goButton]);
          else frame.foot([el('span',{class:'ui-sub foot-note',role:'status'},`${name} 로그인 후 다음 플랫폼을 확인합니다.`)],[backButton,login.button(name)]);
        };
        for(const pick of picks)loginStates.set(pick.platform_id,'확인 중');
        paintLogin();
        show('선택한 플랫폼의 로그인과 등록물 상태를 확인하고 있습니다.');
        drawAwaitingLogin(null,null);
        const job=watchWork({call:api.call,workId:id,onChange({phase,paused,interaction,work,progress}){
          if(gone){job.stop();login.close();resolve(null);return;}
          if(['accepted','running','login'].includes(phase)){
            for(const p of picks){
              const target=readTargetFor(p,chosen.find(l=>l.lesson_id===p.lesson_id));
              const matches=progress.filter(x=>x.platform_id===target.platform_id&&(x.lesson_id??null)===(target.lesson_id??null));
              const row=matches.length===1?matches[0]:null;
              if(row){
                const stage=row.state==='ended'?({confirmed:'observed',not_found:'missing',partial:'partial',auth_required:'login',blocked:'failed',unknown:'unconfirmed'}[row.read_status]??'unconfirmed'):({pending:'waiting',running:'running',login_required:'login'}[row.state]??'reading');
                changePreparation([p],{read:stage});
                loginStates.set(p.platform_id,row.state==='ended'&&row.read_status==='confirmed'?'로그인됨':stage==='login'?'로그인 필요':row.state==='ended'?'확인 못함':row.state==='pending'?'로그인 확인 전':'확인 중');
              }else if(!progress.length){
                const required=phase==='login'&&interaction.platform_id===p.platform_id;changePreparation([p],{read:required?'login':'reading'});loginStates.set(p.platform_id,required?'로그인 필요':'확인 중');
              }
            }
            paintLogin();
          }
          if(phase==='login'){loginName=nameOf(interaction.platform_id);activeId=interaction.platform_id;}
          if(!['lost','settling'].includes(phase))login.sync(phase==='login'?interaction:null,loginName);
          if(phase==='login'){show(`${loginName} 로그인이 필요합니다. 하단 로그인 버튼을 누르세요. 로그인 후 등록물까지 확인합니다.`);drawAwaitingLogin(activeId,loginName);}
          else if(phase==='ended'||phase==='gone'){
            login.close();job.stop();stopCheck=null;drawAwaitingLogin(null,null);
            if(phase==='ended'){
              if(desk.session?.readCheck?.id===id)desk.change({readCheck:{id,picks,at,done:true}});
              for(const p of picks){const old=readLookups(tabStore).get(p.platform_id);if(old?.id===id)forgetLookup(tabStore,p.platform_id);}
            }
            resolve(phase==='ended'&&work.operation==='READ'?work:null);
          } else if(['lost','settling'].includes(phase)){
            show(paused?'조회 상태 확인을 멈췄습니다. 지금 상태 확인을 눌러 주세요.':'조회 결과를 아직 확인하지 못했습니다.');drawAwaitingLogin(login.active()?activeId:null,loginName);
          } else {show('선택한 플랫폼의 로그인과 등록물 상태를 확인하고 있습니다.');drawAwaitingLogin(null,null);}
        }});
        stopCheck=()=>{job.stop();login.close();resolve(null);};
      });
    }
    async function verifySelected(){
      const picks=state.picks.slice();
      if(!picks.length)return false;
      let prior=desk.session?.readCheck;
      const covered=prior&&picks.every(p=>prior.picks.some(q=>keyOf(p)===keyOf(q)));
      if(prior&&!prior.done&&!covered){frame.say('warn','이전에 시작한 등록물 확인을 먼저 끝내 주세요.');return false;}
      let id=covered&&(!prior.done||Date.now()-prior.at<300000)?prior.id:null;
      let at=prior?.at??Date.now();
      const only=picks.length===1&&picks[0];
      const detail=only&&desk.detailObservations.get(`${only.lesson_id}:${only.platform_id}`);
      if(!id&&!session.batch?.completed.length&&only&&detail&&Date.now()-detail.verifiedAt<300000&&Number.isSafeInteger(detail.work_id)){
        const l=chosen.find(x=>x.lesson_id===only.lesson_id);
        if(l?.applied?.some(a=>a.platform_id===only.platform_id&&a.url===detail.url)){id=detail.work_id;at=detail.verifiedAt;}
      }
      if(!id){
        if(picks.some(p=>cooldown(p.platform_id)>0)){frame.say('warn','요청 제한이 아직 끝나지 않았습니다. 해당 플랫폼은 다시 조회하지 않았습니다.');return false;}
        const seen=new Set();
        for(const [,old] of readLookups(tabStore)){
          if(old.id===null){frame.say('warn','접수 여부를 확인해야 하는 불러오기가 있습니다. 먼저 확인해 주세요.');return false;}
          if(seen.has(old.id))continue;seen.add(old.id);
          const got=await api.call('W04',{params:{work_id:old.id}});
          if(gone)return false;
          if(got.ok&&got.data.status!=='ended'||!got.ok&&got.code!=='NOT_FOUND'){frame.say('warn','진행 중이거나 상태를 모르는 플랫폼 업무가 있습니다. 먼저 확인해 주세요.');return false;}
        }
        const targets=picks.map(p=>readTargetFor(p,chosen.find(x=>x.lesson_id===p.lesson_id)));
        const requestSession=desk.session;
        const r=await api.call('W02',{body:{targets,allow_login:true}});
        if(!r.ok){if(!gone)frame.say('error',r.effect==='unknown'?'조회 접수 여부를 확인하지 못했습니다. 자동 재요청하지 않았습니다.':'등록물 확인을 시작하지 못했습니다. 등록·수정은 승인하지 않았습니다.');return false;}
        id=r.data.work_id;at=Date.now();prior={id,picks,at,done:false};
        if(desk.session===requestSession)desk.change({readCheck:prior});
        for(const target of targets)keepLookup(tabStore,target.platform_id,{op:'READ',id,...(target.lesson_id?{detailTarget:target.lesson_id}:{})});
      }
      if(gone)return false;
      const result=await waitRead(id,covered?prior.picks:picks,at);if(gone)return false;
      if(!result){frame.say('error','등록물 확인 결과를 찾지 못했습니다. 업무를 실행하지 않았습니다.');return false;}
      // W04 is evidence for that exact read, not a client-side account status label.
      const fresh=await Promise.all(chosen.map(l=>api.call('L03',{params:{lesson_id:l.lesson_id}})));
      if(gone)return false;
      if(fresh.some((r,i)=>!r.ok||fingerprint(r.data)!==fingerprint(chosen[i]))){
        const deleted=picks.find(p=>{
          const old=chosen.find(l=>l.lesson_id===p.lesson_id),next=fresh.find(r=>r.ok&&r.data.lesson_id===p.lesson_id)?.data;
          const link=old?.applied?.find(a=>a.platform_id===p.platform_id);
          return link&&next&&!(next.applied??[]).some(a=>a.platform_id===p.platform_id)&&result.results.some(r=>r.platform_id===p.platform_id&&r.lesson_id===p.lesson_id&&r.read_status==='not_found'&&r.error?.code==='TARGET_NOT_FOUND'&&r.items?.some(i=>i.url===link.url&&i.lesson_id===p.lesson_id));
        });
        if(deleted){
          // A new CREATE is a different intention. Drop the old UPDATE choice
          // and return to the source; never silently turn it into a registration.
          desk.drop();refreshReads(picks);desk.change({from:{lesson_id:deleted.lesson_id},operation:null,lessons:[deleted.lesson_id],picks:[],fixedOperation:false,batch:undefined,readCheck:undefined});desk.auto=false;
          busy=false;gone=true;toast.show('외부 등록물이 삭제되어 연결을 정리했습니다. 레슨 내용은 유지되며, 새 등록은 다시 선택해 주세요.','warn');go(`#/lessons/${deleted.lesson_id}`);return false;
        }
        frame.say('warn','레슨 저장값이나 연결이 바뀌었습니다. 다시 플랫폼 선택부터 확인해 주세요.');return false;
      }
      const checked=picks.map(p=>{
        const lesson=chosen.find(x=>x.lesson_id===p.lesson_id), ver=checkExternalTarget(p,lesson,result.results);
        const evidence=result.results.find(r=>r.platform_id===p.platform_id&&(r.lesson_id===p.lesson_id||r.lesson_id===undefined));recordAccess(p,evidence);
        loginStates.set(p.platform_id,evidence?.error?.code==='EXTERNAL_AUTH_REQUIRED'?'로그인 필요':evidence?.read_status==='confirmed'&&!evidence.error?'로그인됨':'확인 못함');paintLogin();
        if(ver.ok&&ver.operation==='UPDATE'){
          const platform=platforms.find(x=>x.platform_id===p.platform_id),item=ver.item;
          desk.detailObservations.set(`${p.lesson_id}:${p.platform_id}`,{lesson_id:p.lesson_id,platform_id:p.platform_id,url:item.url,work_id:id,verifiedAt:at,priceEligible:canPriceOnly(platform,item.url,item.observation)&&(item.platform_fields??[]).some(f=>f.field_id===KMONG_PRICE_FIELD&&f.state==='present')});
        }
        changePreparation([p],{read:ver.ok?'done':'failed',rules:ver.ok?'waiting':'blocked'});
        return {...ver,platform_id:p.platform_id};
      });
      const failed=checked.filter(x=>!x.ok);
      statusArea.replaceChildren(el('section',{class:'ui-card'},el('h2',{},'로그인 및 등록물 확인 결과'),el('ul',{class:'ui-list'},checked.map(x=>el('li',{},`${nameOf(x.platform_id)} · ${x.message}`,!x.ok&&linkButton('플랫폼에서 확인',{grade:'link',href:`#/platforms/${x.platform_id}`})))),
        failed.length>0&&el('p',{class:'ui-sub'},'확인하지 못한 곳은 제외하거나 직접 확인을 다시 요청해 주세요. 신규 등록으로 바꾸지 않았습니다.'),failed.length>0&&button('선택한 곳 다시 확인',{grade:'secondary',onClick:()=>{if(busy||!refreshReads(picks))return;prepare();}})));
      if(failed.length){frame.say('warn','선택한 플랫폼 중 등록 또는 수정 대상을 확정하지 못한 곳이 있습니다.');return false;}
      return true;
    }
    const usableNow = (sent) => sent.operation === state.operation && sent.picks === state.picks && sent.lessons === chosen;

    frame.draw({ script: 'write', title: directDelete ? '외부 등록물 삭제' : selectTitle, lead: state.operation==='DELETE' ? '선택한 외부 등록물만 삭제합니다. 내부 레슨 정리 여부는 승인 화면에서 확인합니다.' : '', guide: 'work-write', start: [footNote], end: [backButton, goButton],
      content: [el('section', { class: 'ui-card work-facts' }, el('span', {}, '할 일'), fixed ? el('strong',{},operationName(state.operation)) : el('div', { class: 'ui-row', role: 'group', 'aria-label': '할 일' }, choices.map((c) => c.node)), el('span', {}, '레슨'), lessonRow), area,statusArea] });
    if (staleScopes) frame.say('warn','이전에 선택한 금액 전용 범위를 해제했습니다. 실제 외부 값과 레슨 전체를 비교하도록 준비 검사를 다시 해 주세요.');
    else if (session.reviewScope) frame.say('warn','이전 크몽 수정 범위를 확인하지 못했습니다. 플랫폼 목록에서 해당 등록물의 수정을 다시 시작해 주세요.');
    else if (chosen.length < session.lessons.length) frame.say('warn', '고른 레슨 가운데 찾을 수 없는 레슨을 뺐습니다. 다른 곳에서 삭제되었을 수 있습니다.');
    else if (desk.lostPrep) frame.say('warn', '새로고침해서 준비 결과를 다시 볼 수 없습니다. 준비 검사를 다시 해 주세요. 플랫폼에는 아무것도 보내지 않았습니다.');
    build(); const again = desk.auto; desk.auto = false;
    return page(frame, directDelete ? '외부 등록물 삭제' : selectTitle, { shown() { if (!again&&!desk.session?.readCheck?.id) return; if(!again&&desk.session.readCheck.done)return; if (state.picks.length > 0) prepare(); else frame.say('warn', '다시 준비할 수 있는 곳이 없습니다. 아래에서 이유를 확인해 주세요.'); } });
  }

  // ---------- ② 확인하고 승인 ----------
  function reviewPage() {
    review = true; const frame = createFrame({ steps }); const { operation } = state; const title = operation==='DELETE' ? '삭제할 등록물 확인' : operation==='UPDATE' ? '수정 내용 확인' : '등록 내용 확인'; const removing = operation === 'DELETE';
    const originals=desk.prep?.targets??[];
    const rank=t=>t.state==='ready'?(t.prerequisite?1:0):t.state==='no_change'?2:t.state==='fix'?3:4;
    const targets=originals.map(t=>{const view=readPrepared(t,operation,chosen.find(l=>l.lesson_id===t.lesson_id)?.latest??null);const prerequisite=prompiePrerequisite(t,operation,nameOf(t.platform_id));return prerequisite?{...view,prerequisite,state:'ready',problems:[],guidance:[],effects:[]}:view;}).sort((a,b)=>rank(a)-rank(b));
    const ready = targets.filter((t) => t.state === 'ready');
    const remembered=desk.prep&&desk.reviewView?.prep===desk.prep?desk.reviewView:null;
    const on=remembered?.on??new Set(ready.filter(t=>preference(t,operation)?.excluded!==true).map(keyOf));
    const reviewMemory=remembered??{prep:desk.prep,on,corrections:new Map((desk.prep?.supplements??[]).filter(x=>x.omit_materials).map(x=>[keyOf(x),{...idsOf(x),omit_materials:true}])),profile:null};
    if(desk.prep)desk.reviewView=reviewMemory;
    const picks = () => ready.filter((t) => on.has(keyOf(t)));
    const quoteTarget=['CREATE','UPDATE'].includes(operation)&&chosen.length===1&&desk.session?.soomgoProfileIntent===chosen[0].lesson_id&&targets.find(t=>['ready','no_change'].includes(t.state)&&platforms.some(p=>p.platform_id===t.platform_id&&(p.homepage_url==='https://soomgo.com'||p.name==='숨고'))&&(t.inputs?.some(i=>i.field_id==='SOOMGO-QUOTE-TITLE')||/^https:\/\/api\.soomgo\.com\/v2\/quote\/bookmarks\/[1-9][0-9]*$/.test(t.target_url??'')));
    let companion=null;const profileIncluded=()=>Boolean(companion?.selected?.());const canApprove=()=>on.size>0||profileIncluded();
    const many = new Set(state.picks.map((p) => p.lesson_id)).size > 1; const label = () => profileIncluded()?(on.size?approveLabel(operation,picks().map(t=>nameOf(t.platform_id)))+' · 공개 프로필 포함':'숨고 공개 프로필 변경 승인'):!on.size&&quoteTarget?'숨고 공개 프로필 변경 승인':approveLabel(operation, picks().map((t) => nameOf(t.platform_id)));
    const toStep = (percent, note) => steps.update(stepStates({ stage: 'approve', view: 'approve', notes: { approve: note }, percents: { approve: percent } }));
    const prevButton = button('‹ 이전 단계', { grade: 'secondary', onClick: () => {if(session.batch&&!session.batch.completed.length)desk.backToSelection();go('#/work');} }); const again = () => button('다시 준비', { grade: 'primary', onClick: () => {
      if(targets.some(t=>t.errors?.some(e=>OBSERVATION_ERRORS.includes(e.code)))){
        if(!refreshReads(state.picks)){frame.say('warn','진행 중인 등록물 확인을 먼저 끝내 주세요.');return;}
        const supplements=desk.prep?.supplements??[];desk.drop();desk.pendingPreparation=supplements;
      }
      desk.auto = true; go('#/work', { replace: true });
    } });
    const checkBox = el('input', { type: 'checkbox', on: { change: () => { mainButton.disabled = !checkBox.checked || !canApprove(); frame.sync(); } } });
    let correctionView=null, correctionSide=null, resultPage=null;
    const fixAt = (t, more) => {
      if(busy||correctionView||unsure)return;
      const lesson=chosen.find(l=>l.lesson_id===t.lesson_id);if(!lesson)return;
      editingCorrection=true;checkBox.checked=false;stopCheck?.();stopCheck=null;
      const items=fixRows.filter(r=>r.lesson_id===t.lesson_id&&r.field);
      desk.fix={lesson_id:t.lesson_id,...more,items};
      const sheetButton=button('저장 및 다시 검사',{grade:'primary',onClick:()=>correctionView.next()});
      const side=createSide({guide:'work-correct',onGo:m=>correctionView.goTo(m),onUnlink:m=>correctionView.unlink(m),sheetAction:()=>sheetButton});
      side.syncAction=from=>{sheetButton.textContent=from.textContent;sheetButton.disabled=from.disabled;};
      correctionSide=side;
      const cancel=()=>{editingCorrection=false;side.panel.closeSheet();desk.fix=null;correctionView.dispose();correctionView=null;onRetry();};
      const back=button('취소',{grade:'secondary',onClick:()=>{const g=correctionView.guard();if(g==='busy')return;if(g==='unsaved')correctionView.leave(cancel);else cancel();}});
      correctionView=createEditView({api,toast,names,platforms:platforms.filter(p=>targets.some(t=>t.platform_id===p.platform_id&&t.lesson_id===lesson.lesson_id)),lesson,side,fix:desk.fix,inlineCorrection:true,lastWork:desk.lastWorkOf,onProgress:()=>{},onTitle:()=>{},onSaved:saved=>desk.lessonSaved(saved),onDeleted:()=>{},onNext:(id,_,intent)=>{
        if(intent.profileChanged)desk.change({soomgoProfileIntent:id});
        // Invalidate prior approval even when the user saved unchanged values.
        desk.drop({keepChoices:true});desk.fix=null;desk.auto=true;go('#/work',{replace:true});
      }});

      const shell=createShell({current:'lessons',steps,right:side.panel,main:[el('header',{class:'page-head'},el('h1',{},'레슨 보완'),el('p',{},lessonTitle(t.lesson_id))),...correctionView.main],footEnd:[back,...correctionView.footEnd]});
      frame.element.replaceWith(shell.element);resultPage.element=shell.element;resultPage.title='레슨 보완 · 올리오';document.title=resultPage.title;
      correctionView.showFix();
    };
    const checkPlatform = (t, code) => { const actions = []; if (code === 'EXTERNAL_SCOPE_UNRESOLVED') { const id = desk.lastWorkOf(t.lesson_id); const prior = id && desk.workOf(id); if (prior?.targets.some((x) => x.platform_id === t.platform_id && x.lesson_id === t.lesson_id)) actions.push(linkButton('이전에 접수한 업무 결과 확인', { grade: 'tertiary', href: `#/works/${id}` })); } const detailRequired = ['크몽','숨고','프람피'].includes(nameOf(t.platform_id)) && ['EXTERNAL_OBSERVATION_REQUIRED','EXTERNAL_OBSERVATION_UNCONFIRMED','EXTERNAL_OBSERVATION_TARGET_MISMATCH','EXTERNAL_OBSERVATION_INCOMPLETE','EXTERNAL_OBSERVATION_CONFLICT'].includes(code); const link=linkButton(detailRequired?'수정 준비 다시 확인':priceOnly(t)?'크몽 수정 준비 다시 확인':'플랫폼 등록물과 연결 확인',{grade:'tertiary',href:`#/platforms/${t.platform_id}`}); link.addEventListener('click',()=>{desk.look=t.platform_id;desk.detailLook=detailRequired||priceOnly(t)?{platform_id:t.platform_id,lesson_id:t.lesson_id}:null;});actions.push(link); return actions; };
    const noChanges = targets.length>0 && targets.every((t)=>t.state==='no_change');
    const localCorrectionCache=new Map();
    const fixRows=correctionRows(targets,{nameOf,lessonTitle,optionsFor:(t,p)=>optionsFor(chosen.find(l=>l.lesson_id===t.lesson_id),p,t.platform_id)});
    const firstFix = fixRows.find(r=>r.field); const firstManual = targets.find((t) => t.manual && chosen.some((l) => l.lesson_id === t.lesson_id && l.latest));
    const mainButton = ready.length > 0 || quoteTarget ? (removing ? button('외부 등록물 삭제', { grade: 'danger', onClick: () => askRemoval({ label: label(), targets: picks().map((t) => ({ name: nameOf(t.platform_id), title: removalTitle(t), url: t.target_url, effects: t.effects })), onConfirm: approve }) }) : button('', { grade: 'primary', onClick: () => approve() }))
      : firstFix ? button('보완하기', { grade: 'primary', onClick: () => {const row=fixRows.find(r=>r.field)??fixRows[0];if(row)fixAt(row,row);} }) : firstManual ? button('직접 등록용 작성안 열기', { grade: 'primary', onClick: () => manual(firstManual.lesson_id, firstManual.platform_id) }) : noChanges ? button('다시 준비',{grade:'secondary',onClick:()=>{desk.auto=true;go('#/work',{replace:true});}}) : again();
    const removalTitle = (t) => { const a = chosen.find((l) => l.lesson_id === t.lesson_id)?.applied?.find((x) => x.url === t.target_url); return a?.content?.lesson?.title ?? lessonTitle(t.lesson_id); };

    // Approval is read-only for lesson values. Only explicit per-execution
    // material exclusion remains a separate operation choice.
    const corrections=reviewMemory.corrections;
    const editors = [];
    function materialChoice(t) {
      if (priceOnly(t) || !t.material_exclusion_available) return null;
      const key=keyOf(t), value=corrections.get(key)??{...idsOf(t),omit_materials:false};
      corrections.set(key,value);
      const omit=el('input',{type:'checkbox','aria-label':`${nameOf(t.platform_id)} 이번 등록에서만 자료 제외`});
      omit.checked=value.omit_materials;omit.addEventListener('change',()=>{value.omit_materials=omit.checked;saveChoice(t,operation,{omit_materials:omit.checked,materialMark:materialMark(t)});});editors.push(()=>{value.omit_materials=omit.checked;});
      return el('section',{class:'ui-card'},el('h3',{},'자료 처리'),el('label',{class:'ui-check'},omit,el('span',{},'이번 등록에서만 사진·자료 제외 (원본 파일은 보존)')));
    }
    function prepareCorrections() {
      editors.forEach(read=>read());
      desk.pendingPreparation=[...corrections.values()].filter(v=>v.omit_materials);
      desk.auto=true;go('#/work',{replace:true});
    }
    function optionsFor(lesson,p,pid) {
      const key=lesson?.lesson_id+':'+pid;
      if(!localCorrectionCache.has(key)&&lesson?.latest){const view=viewOf(lesson,'latest');localCorrectionCache.set(key,lessonPlatformPrecheck(toForm(view.content),view.links,platforms,lesson,pid));}
      return resolveCorrectionOptions(lesson,p,nameOf(pid),localCorrectionCache.get(key)??[]);
    }
    // Service creation and dependent curriculum creation share the user's
    // common approval. Each external mutation still has its own server-pinned
    // preparation and durable result; no missing/unknown result authorizes the next.
    const serviceStatus=new Map();
    function serviceAction(t){
      if(!t.prerequisite)return null;
      const status=el('div',{role:'status',class:'ui-sub'});serviceStatus.set(keyOf(t),status);
      return el('div',{class:'ui-card'},el('p',{},t.prerequisite.pending?'필요한 서비스 준비를 마친 뒤 레슨을 등록합니다.':`서비스 ${t.prerequisite.label}도 함께 생성하고 레슨을 등록합니다.`),status);
    }
    function waitPrerequisite(id,read,status){
      return new Promise(resolve=>{
        const login=createLogin({note:'승인한 프람피 등록 업무를 진행합니다.',onCheck:()=>job.check(),onCancel:()=>read?api.call('W02_CANCEL',{params:{work_id:id}}):api.call('W03_CANCEL_TARGET_LOGIN',{params:{work_id:id,goal_index:0}})});
        const check=button('결과 다시 확인',{grade:'secondary',onClick:()=>job.check()});
        const job=watchWork({call:api.call,workId:id,onChange:({phase,interaction,work,paused})=>{
          if(gone){job.stop();login.close();resolve(null);return;}
          login.sync(phase==='login'?interaction:null,'프람피');
          if(phase==='ended'||phase==='gone'){job.stop();login.close();stopCheck=null;resolve(phase==='ended'?work:null);return;}
          status.replaceChildren(phase==='login'?'프람피 로그인이 필요합니다.':paused?'결과 확인이 일시 중단되었습니다.':'승인한 등록 준비 처리 중',...(phase==='login'?[login.button('프람피')]:[]),check);
        }});
        stopCheck=()=>{job.stop();login.close();resolve(null);};
      });
    }
    async function readService(pid,status){
      const r=await api.call('W02',{body:{targets:[{platform_id:pid}],allow_login:true}});
      if(gone||!r.ok||!Number.isSafeInteger(r.data.work_id))return null;
      const work=await waitPrerequisite(r.data.work_id,true,status);
      const matches=work?.operation==='READ'&&work.results?.filter(x=>x.platform_id===pid&&x.lesson_id==null&&x.read_status==='confirmed'&&!x.error);
      return matches?.length===1?{id:r.data.work_id,row:matches[0]}:null;
    }
    async function membership(pid,member,observation,status){
      const key='cju.prompie-membership.'+pid;if(tabStore.getItem(key)||gone)return null;
      const r=await api.call('W01',{body:{operation:'UPDATE',targets:[{lesson_id:null,platform_id:pid,observation_work_id:observation,prompie_membership:member}]}});
      if(gone)return null;
      const t=r.ok&&r.data.targets?.length===1&&r.data.targets[0];
      if(!t?.executable||t.platform_id!==pid||t.lesson_id!==null||JSON.stringify(stable(t.prompie_membership))!==JSON.stringify(stable(member))||t.effects?.length!==1||t.effects[0]!=='EXTERNAL_UPDATE'||!Number.isSafeInteger(r.data.preparation_id))return null;
      if(member.action==='CLEANUP'&&(t.affected_curricula?.length!==1||t.affected_curricula[0]!==member.clone_url))return null;
      const preparationId=r.data.preparation_id;tabStore.remember(key,JSON.stringify({preparationId,id:null}));
      const write=await api.call('W03',{body:{preparation_id:preparationId,targets:[{lesson_id:null,platform_id:pid}]}});
      if(write.ok)tabStore.remember(key,JSON.stringify({preparationId,id:write.data.work_id}));else if(write.effect==='none')tabStore.forget(key);
      if(gone||!write.ok)return null;
      const id=write.data.work_id,work=await waitPrerequisite(id,false,status);if(gone)return null;
      if(work?.status==='ended')tabStore.forget(key);
      const result=work?.operation==='UPDATE'&&work.results?.length===1&&work.results[0];
      if(result?.platform_id!==pid||result.lesson_id!==null||result.external_effect!=='confirmed'||JSON.stringify(stable(result.prompie_membership))!==JSON.stringify(stable(member)))return null;
      return {id,result};
    }
    async function freshLessons(){
      const read=await Promise.all(chosen.map(l=>api.call('L03',{params:{lesson_id:l.lesson_id}})));
      if(gone||read.some((r,i)=>!r.ok||fingerprint(r.data)!==fingerprint(chosen[i])))return null;
      return read.map(r=>r.data);
    }
    async function prepareApprovedServices(selected){
      const withPrereq=selected.filter(t=>t.prerequisite);if(!withPrereq.length)return true;
      if(!await freshLessons())return false;
      const done=new Set(),latestReads=new Map(),latestReadRows=new Map();
      for(const t of withPrereq){
        const pid=t.platform_id,{label,pending}=t.prerequisite,status=serviceStatus.get(keyOf(t));const key=pid+':'+label;
        if(done.has(key)){status.textContent='서비스 준비 완료';continue;}
        status.textContent='승인한 등록 준비 처리 중';let source,clones;
        if(pending){source=pending.source_work_id;clones=pending.clone_urls;}
        else{
          const prior=latestReads.get(pid)??desk.session?.readCheck?.id;if(!Number.isSafeInteger(prior))return false;
          const add=await membership(pid,{action:'ADD',label},prior,status);if(!add)return false;
          source=add.id;clones=add.result.prompie_membership_result?.created_children;
        }
        if(!Number.isSafeInteger(source)||!Array.isArray(clones)||new Set(clones).size!==clones.length||clones.some(x=>typeof x!=='string'))return false;
        for(const clone_url of clones){
          const read=await readService(pid,status);if(!read)return false;
          const group=read.row.prompie_services?.find(g=>g.label===label);if(!group?.curriculum_urls.includes(clone_url))return false;
          const clean=await membership(pid,{action:'CLEANUP',label,source_work_id:source,clone_url},read.id,status);
          if(!clean||clean.result.prompie_membership_result?.removed_children?.length!==1||clean.result.prompie_membership_result.removed_children[0]!==clone_url)return false;
        }
        const read=await readService(pid,status);if(!read)return false;latestReads.set(pid,read.id);latestReadRows.set(pid,read.row);done.add(key);status.textContent='서비스 준비 완료';
      }
      const fresh=await freshLessons();if(!fresh)return false;
      for(const t of selected){const row=latestReadRows.get(t.platform_id);if(row&&!checkExternalTarget(t,fresh.find(l=>l.lesson_id===t.lesson_id),[row]).ok)return false;}
      // Revalidate all selected values as an exact new W01 after the prerequisite.
      // A changed lesson, service, material route, or new blocker needs a new approval.
      const supplements=desk.prep?.supplements??[],prev=desk.prep?.targets??[];
      const requested=selected.map(t=>{const base=preparationTarget(t,supplements.find(x=>keyOf(x)===keyOf(t)));if(nameOf(t.platform_id)==='프람피')base.observation_work_id=latestReads.get(t.platform_id)??desk.session?.readCheck?.id;return base;});
      const next=await api.call('W01',{body:{operation:'CREATE',targets:requested}});
      if(gone||!next.ok||!Number.isSafeInteger(next.data.preparation_id)||next.data.targets.length!==selected.length||new Set(next.data.targets.map(keyOf)).size!==selected.length)return false;
      for(const t of selected){const after=next.data.targets.find(x=>keyOf(x)===keyOf(t)),before=prev.find(x=>keyOf(x)===keyOf(t));if(!after||!before||!sameApprovedCreate(before,after,t.prerequisite?.label??before.prompie_service?.label))return false;}
      desk.prepared({operation:'CREATE',picks:selected.map(idsOf),lessons:fresh,preparation:next.data,supplements});return true;
    }
    const cards = targets.map((t) => {
      const lesson = chosen.find((l) => l.lesson_id === t.lesson_id); const lessonFiles = t.manual && lesson && hasFiles(lesson);
      const extra = t.manual && lesson?.latest && el('div', { class: 'ui-row' }, lessonFiles && button('레슨에서 사진·자료 연결 확인', { grade: 'tertiary', onClick: () => fixAt(t, { files: true }) }), !(ready.length === 0 && t === firstManual && !firstFix) && button('직접 등록용 작성안', { grade: 'tertiary', onClick: () => manual(t.lesson_id, t.platform_id) }));
      const platformName=nameOf(t.platform_id);
      const platformFixes=fixRows.filter(r=>r.lesson_id===t.lesson_id&&r.reasons.some(x=>x.platforms.includes(platformName)));
      const primaryFix=platformFixes.find(r=>r.field);
      const correctionSummary=platformFixes.map(r=>r.title);
      return reviewCard(t, { name: nameOf(t.platform_id), title: many ? lessonTitle(t.lesson_id) : null, operation, grouped:true, correctionSummary, onPrimaryFix: primaryFix ? ()=>fixAt(primaryFix,primaryFix) : null, extra: [materialChoice(t), serviceAction(t), extra], fixOptions:p=>optionsFor(lesson,p,t.platform_id),onFix: (path,label,field) => fixAt(t, { path,label,field }), onPick: (yes) => { if (yes) on.add(keyOf(t)); else on.delete(keyOf(t)); saveChoice(t,operation,{excluded:!yes}); checkBox.checked = false; update(); }, onGuide: (code) => checkPlatform(t, code) });
    });
    for(const [i,c] of cards.entries())if(c.box)c.box.checked=on.has(keyOf(targets[i]));
    const warning = (ready.length > 0 || quoteTarget) && el('div', { class: 'ui-alert ui-alert--warn' }, el('span', {}, el('strong', {}, '승인하면 중간에 멈출 수 없습니다. '), removing ? '삭제한 등록물은 올리오에서 되돌릴 수 없습니다.' : '승인은 플랫폼의 심사 통과나 즉시 공개를 뜻하지 않습니다.'));
    const checkRow = (ready.length > 0 || quoteTarget) && !removing && el('label', { class: 'ui-check work-check' }, checkBox, el('span', {}, CHECK));
    const batchPlan=session.batch?.plan?.length>1&&el('section',{class:'ui-card'},el('h2',{},'선택한 플랫폼'),
      el('ul',{class:'ui-list'},session.batch.plan.map(g=>el('li',{},`${operationName(g.operation)} · ${(g.operation===operation?state.picks:g.picks).map(t=>nameOf(t.platform_id)).join(', ')}${g.operation===operation?' (이번 승인)':session.batch.completed.some(c=>c.operation===g.operation)?' (결과 확인 완료)':' (다음 준비)'}`))),
      el('p',{class:'ui-sub'},'업무 종류별로 준비하고 승인합니다. 앞선 업무가 끝나면 남은 플랫폼의 최신 상태를 다시 확인합니다.'));
    const kinds = [...new Set(state.picks.map((p) => p.lesson_id))]; const lead = `${kinds.length === 1 ? lessonTitle(kinds[0]) : `레슨 ${kinds.length}개`} → ${removing ? '외부 등록물 삭제' : `플랫폼 ${operationName(operation)}`}`;

    function update() { companion?.syncSelection?.(); if (ready.length > 0 || quoteTarget) { if (!removing) mainButton.textContent = label(); mainButton.disabled = !canApprove() || !removing && !checkBox.checked; } toStep(targets.length > 0 ? Math.round((ready.length / targets.length) * 100) : 0, noChanges ? '변경 없음 · 외부 저장하지 않음' : `${targets.length}${many ? '건' : '곳'} 중 ${ready.length}${many ? '건' : '곳'} 승인 가능`); frame.sync(); }
    function lock(yes) { busy = yes; for (const n of frame.element.querySelectorAll('.app-main :is(input, button), .app-foot .ui-btn--tertiary')) n.disabled = yes; if (!yes) for (const [i, c] of cards.entries()) if (c.box) c.box.disabled = targets[i].state !== 'ready'; prevButton.disabled = yes; setButtonBusy(mainButton, yes); if (!yes) update(); }

    async function approve(modal) {
      if (busy||!canApprove()||!removing&&!checkBox.checked) return; const selected=picks(),sent=selected.map(idsOf),withProfile=profileIncluded(); lock(true); modal?.setBusy(true, '승인을 보내고 있습니다.'); frame.say();
      if(selected.some(t=>t.prerequisite)){
        if(!await prepareApprovedServices(selected)){
          if(gone)return;lock(false);desk.drop();for(const n of frame.element.querySelectorAll('.app-main :is(input,button)'))n.disabled=true;frame.foot([], [prevButton,again()]);frame.guide('work-retry');frame.say('warn','서비스 준비 또는 승인 내용 일치를 확인하지 못했습니다. 후속 레슨 등록을 보내지 않았습니다. 이미 처리된 서비스는 플랫폼에서 확인 후 다시 준비해 주세요.');return;
        }
        if(gone)return;
      }
      if(withProfile){
        const outcome=await companion.executeApproved();if(gone)return;
        if(!outcome.done){lock(false);checkBox.checked=false;update();frame.say('warn','공개 프로필 업무의 결과를 확인하지 못했습니다. 후속 업무는 보내지 않았습니다.');return;}
        if(!sent.length){lock(false);if(outcome.id){go(`#/works/${outcome.id}`,{replace:true});}else{checkBox.checked=false;update();frame.say('warn','공개 프로필 변경을 시작하지 못했습니다. 다시 준비해 주세요.');}return;}
      }
      desk.submitting(sent); const r = await api.call('W03', { body: desk.session.submit });
      if (r.ok) desk.accepted(r.data.work_id, r.requestId); else if (REFUSED.includes(r.code)) desk.refused(); else if (r.effect === 'none') desk.notSent();
      modal?.setBusy(false); modal?.close('done'); if (gone) return; busy = false;
      if (r.ok) { go(`#/works/${r.data.work_id}`, { replace: true }); return; }
      if (REFUSED.includes(r.code)) { showRefused(r.message,withProfile||selected.some(t=>t.prerequisite)); return; }
      if (r.effect === 'none') { if(withProfile||selected.some(t=>t.prerequisite)){desk.drop();showRefused('후속 업무 요청을 보내지 못했습니다.',true);return;} lock(false); frame.say('error', r.code === 'CSRF_INVALID' ? r.message : '승인을 보내지 못했습니다. 실행된 작업은 없습니다. 다시 승인해 주세요.'); return; }
      showUnsure(r); ask(r);
    }
    function showRefused(text,priorEffects=false) {
      lock(false); for (const n of frame.element.querySelectorAll('.app-main :is(input, button)')) n.disabled = true; setButtonBusy(mainButton, false);
      frame.foot([], [prevButton, again()]); frame.guide('work-retry'); toStep(0, '다시 준비해야 함'); frame.say('error', `${text}${/다시 준비/.test(text) ? '' : ' 다시 준비해 주세요.'} ${priorEffects?'후속 레슨 등록은 실행되지 않았습니다. 선행 업무 결과를 확인해 주세요.':'실행된 작업은 없습니다.'}`);
    }
    /** 승인이 접수됐는지 모를 때. 누르기 전에는 다시 보내지 않고, 누르면 같은 요청으로 업무 번호를 찾는다. */
    function showUnsure(response = { requestId: null }) {
      const { targets: sent } = desk.session.submit; toStep(0, '접수됐는지 확인 필요'); frame.say();
      frame.draw({ script: 'approve', title, lead, guide: 'work-check', end: [button('현재 상태 확인', { grade: 'primary', onClick: () => ask(response) })],
        content: [el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, '승인이 접수됐는지 확인하지 못했습니다. 두 번 처리되지 않도록 다시 보내지 않았습니다. 현재 상태를 먼저 확인해 주세요.')), el('section', { class: 'ui-card' }, el('h2', {}, `승인을 보낸 곳 ${sent.length}곳`), el('ul', { class: 'ui-list' }, sent.map((t) => el('li', {}, `${nameOf(t.platform_id)} · ${lessonTitle(t.lesson_id)}`))))] });
    }
    function ask(response) {
      askUnknown({ response, onCheck: async (modal) => {
        modal.setBusy(true, '접수된 업무가 있는지 확인하고 있습니다.'); const r = await api.call('W03', { body: desk.session.submit });
        if (!r.ok && !REFUSED.includes(r.code)) { modal.setBusy(false, r.code === 'CSRF_INVALID' ? r.message : '현재 상태도 확인하지 못했습니다. 잠시 후 다시 확인해 주세요.', { error: true }); return; }
        if (r.ok) desk.accepted(r.data.work_id, r.requestId); else desk.refused(); modal.setBusy(false); modal.close('done'); if (gone) return;
        if (r.ok) { go(`#/works/${r.data.work_id}`, { replace: true }); return; }
        frame.draw({ script: 'approve', title, lead, guide: 'work-retry', content: [], end: [prevButton, again()] }); prevButton.disabled = false; toStep(0, '다시 준비해야 함'); frame.say('error', `승인이 접수되지 않은 것을 확인했습니다. 실행된 작업은 없습니다. ${r.message}`);
      } });
    }

    companion=quoteTarget&&soomgoProfileCompanion({api,desk,reviewMemory,source:chosen.find(l=>l.lesson_id===quoteTarget.lesson_id),platformId:quoteTarget.platform_id,readCheck:desk.session?.readCheck,lock,isGone:()=>gone,setStop:fn=>{stopCheck=fn;},onSelection:()=>{checkBox.checked=false;update();},isSelected:()=>(quoteTarget.state==='no_change'||on.has(keyOf(quoteTarget)))});
    if (unsure) showUnsure();
    else { frame.draw({ script: 'approve', title, lead, guide: ready.length||quoteTarget?'work-approve':firstFix?'work-fix':firstManual?'work-manual':editors.length?'work-material':noChanges?'work-no-change':'work-retry', end: [prevButton, editors.length > 0 && button('보완하고 다시 준비 검사', { grade: ready.length > 0 || firstFix || firstManual ? 'tertiary' : 'primary', onClick: prepareCorrections }), (ready.length > 0 || quoteTarget || !firstFix && (firstManual || editors.length === 0)) && mainButton], content: [batchPlan,el('div', { class: 'review-grid' }, cards.map(c=>c.element)), companion?.element, warning, checkRow] }); update(); }
    resultPage=page(frame,title,{guard:()=>correctionView?.guard()??null,leave:goNext=>correctionView?.leave(goNext),dispose(){gone=true;stopCheck?.();correctionSide?.panel.closeSheet();correctionView?.dispose();if(desk.fix&&correctionView)desk.fix=null;}});
    return resultPage;
  }
}

import { preparedChangeText } from '../../core/preparation.js';
import { button, linkButton } from '../button.js';
import { el } from '../dom.js';
import { createLogin } from '../overlays/login.js';
import { watchWork } from '../../core/work-state.js';
import { stable } from '../../core/draft-recovery.js';

const profileURL = url => /^https:\/\/soomgo\.com\/profile\/users\/[1-9][0-9]*(?:\?from=my_info_preview)?$/.test(url ?? '');
const label = status => ({confirmed:'공개 프로필 반영 확인',unknown:'공개 프로필 반영 여부 미확인',failed:'공개 프로필 반영 실패',not_reached:'공개 프로필 반영 전 중단',pending:'공개 프로필 결과 확인 중',accepted_unknown:'공개 프로필 요청 접수 여부 미확인',external_confirmed:'공개 프로필 외부 반영 확인 · 내부 기록 확인 필요'})[status] ?? '공개 프로필 결과 미확인';

export function companionResult(record) {
  if (!record) return null;
  return el('section',{class:'ui-card soomgo-profile-result'},el('h2',{},'숨고 공개 프로필'),
    el('p',{},label(record.status)),record.id&&linkButton('공개 프로필 결과 보기',{grade:'secondary',href:'#/works/'+record.id}),
    ['unknown','accepted_unknown','pending','external_confirmed'].includes(record.status)&&el('p',{class:'ui-sub'},'결과를 확인하기 전 다시 요청하지 않습니다. 견적 결과는 별도로 확인합니다.'));
}

/** Optional account-wide update, included explicitly in the common approval. No hidden form or implicit W03. */
export function soomgoProfileCompanion({api,desk,source,platformId,readCheck,lock,isGone,setStop,isSelected,onSelection,reviewMemory=null}) {
  const status=el('div',{class:'soomgo-profile-status',role:'status'},'공개 프로필 변경 없이 견적만 등록할 수 있습니다.');
  const panel=el('section',{class:'ui-card soomgo-profile-companion'},el('h2',{},'숨고 공개 프로필 변경'),
    el('p',{},'레슨에서 변경한 프로필 항목을 확인합니다. 공개 프로필은 계정 전체에 적용됩니다. 변경 사항을 확인한 뒤 이번 승인에 포함할 수 있습니다.'),status);
  const current=()=>desk.session?.soomgoCompanion;
  const sameSession=()=>["CREATE","UPDATE"].includes(desk.session?.operation)&&desk.session?.lessons?.includes(source.lesson_id);
  const remember=record=>{if(sameSession())desk.change({soomgoCompanion:{...record,source:source.lesson_id,platformId}});};
  const recordResult=record=>{remember(record);status.replaceChildren(companionResult(record));};
  const binding=()=>{const b=desk.session?.soomgoProfileBinding;return b?.source===source.lesson_id&&b.platformId===platformId?b:null;};
  const rememberBinding=record=>{if(sameSession())desk.change({soomgoProfileBinding:record?{...record,source:source.lesson_id,platformId}:undefined});};
  const ownedProfile=work=>{
    const rows=work?.operation==='READ'&&work.status==='ended'&&work.results?.filter(r=>r.platform_id===platformId&&r.lesson_id==null&&r.read_status==='confirmed'&&!r.error);
    const matches=rows?.length===1&&rows[0].items?.filter(i=>i.target_kind==='soomgo_public_profile'&&profileURL(i.url)&&!i.error&&!i.conflict&&!i.missing);
    return matches?.length===1?matches[0]:null;
  };
  function confirmedBinding(work,url){
    const row=work?.status==='ended'&&work.operation==='IMPORT'&&work.results?.length===1&&work.results[0];
    return row?.result==='confirmed'&&row.platform_id===platformId&&row.url===url&&typeof row.lesson_id==='string'&&row.lesson_id!==source.lesson_id?row.lesson_id:null;
  }
  async function freshList(){
    const r=await api.call('W02',{body:{targets:[{platform_id:platformId}],allow_login:true}});
    if(isGone()||!r.ok||!Number.isSafeInteger(r.data?.work_id))return null;
    const work=await wait(r.data.work_id,'read');
    return {id:r.data.work_id,profile:ownedProfile(work)};
  }
  async function bindFirst(profile,listId){
    if(profile.lesson_id!==null||!Number.isSafeInteger(listId)||binding()?.status==='pending'||binding()?.status==='accepted_unknown')return null;
    // Explicit first-update preparation: establish an independent applied baseline
    // for this account-wide target. Never replace the source lesson or send W03.
    rememberBinding({status:'accepted_unknown',url:profile.url});
    status.replaceChildren('처음 수정할 공개 프로필의 현재 정보를 연결하고 있습니다. 외부에는 변경하지 않습니다.');
    const r=await api.call('I01',{body:{work_id:listId,targets:[{platform_id:platformId,url:profile.url,lesson_id:null}]}});
    if(isGone())return null;
    if(!r.ok){if(r.effect==='none')rememberBinding({status:'failed',url:profile.url});return null;}
    if(!Number.isSafeInteger(r.data?.work_id))return null;
    rememberBinding({status:'pending',url:profile.url,id:r.data.work_id});
    const work=await wait(r.data.work_id,'import');
    if(isGone())return null;
    const id=confirmedBinding(work,profile.url);
    if(id){rememberBinding({status:'confirmed',url:profile.url,lessonId:id,id:r.data.work_id});return {...profile,lesson_id:id};}
    if(work?.status==='ended'&&work.operation==='IMPORT'&&work.results?.length===1&&work.results[0].result==='failed')rememberBinding({status:'failed',url:profile.url,id:r.data.work_id});
    return null;
  }
  const choiceKey=JSON.stringify(['profile',source.lesson_id,platformId]);
  const choiceMark=plan=>JSON.stringify(stable([plan.profile.url,plan.profile.lesson_id,plan.changes]));
  const rememberChoice=plan=>desk.reviewChoices.set(choiceKey,{mark:choiceMark(plan),included:plan.selected});
  let planned=null;
  const selected=()=>Boolean(planned?.opt.checked&&isSelected());
  const result={element:panel,selected,executeApproved,syncSelection(){if(planned&&!isSelected()){planned.opt.checked=false;planned.opt.disabled=true;if(reviewMemory?.profile){reviewMemory.profile.selected=false;rememberChoice(reviewMemory.profile);}}else if(planned&&!active)planned.opt.disabled=false;}};
  if(current()?.source===source.lesson_id&&current()?.platformId===platformId){status.replaceChildren(companionResult(current()));return result;}
  const check=button('공개 프로필 변경 확인',{grade:'secondary',onClick:preview});
  if(desk.reviewChoices.get(choiceKey)?.included)status.textContent='이전에 공개 프로필 변경을 포함했습니다. 현재 변경 내용을 다시 확인해 주세요.';
  status.append(check);
  let active=false;
  function showPlan(plan,restored=false){
    const opt=el('input',{type:'checkbox','aria-label':'공개 프로필 변경 포함'});opt.checked=Boolean(plan.selected&&isSelected());
    planned={profile:plan.profile,preparationId:plan.preparationId,opt};
    if(reviewMemory)reviewMemory.profile={...plan,selected:opt.checked};
    opt.addEventListener('change',()=>{if(!isSelected())opt.checked=false;if(reviewMemory?.profile){reviewMemory.profile.selected=opt.checked;rememberChoice(reviewMemory.profile);}onSelection();});
    status.replaceChildren(el('dl',{},plan.changes.flatMap(diff=>{const text=preparedChangeText(diff);return [el('dt',{},diff.label),el('dd',{},'현재: '+text.before),el('dd',{},'변경: '+text.after)];})),el('label',{class:'ui-check'},opt,'이번 승인에 공개 프로필 변경 포함'));
    if(!restored)onSelection();
  }
  // Same pinned preparation only; no browser credentials or confirmation stored.
  if(reviewMemory?.profile?.source===source.lesson_id&&reviewMemory.profile.platformId===platformId)showPlan(reviewMemory.profile,true);
  async function preview(){
    if(active||isGone()||!isSelected())return;
    active=true;lock(true);status.replaceChildren('공개 프로필 연결과 변경 사항 확인 중');
    let prior=binding();
    if(prior?.status==='pending'&&Number.isSafeInteger(prior.id)){
      const ended=await wait(prior.id,'import');if(isGone())return;
      const lessonId=confirmedBinding(ended,prior.url);
      if(lessonId)rememberBinding({...prior,status:'confirmed',lessonId});
      else if(ended?.operation==='IMPORT'&&ended.results?.length===1&&ended.results[0].result==='failed')rememberBinding({...prior,status:'failed'});
      prior=binding();
    }
    let listId=readCheck?.id;let profile;
    if(prior||desk.session?.operation==="UPDATE"){
      const fresh=await freshList();if(isGone())return;if(fresh){listId=fresh.id;profile=fresh.profile;}
      if(prior&&profile&&profile.url!==prior.url)return finish('프로필 계정이 변경되었습니다. 기존 연결 요청을 먼저 확인해 주세요.');
    }else{
      const found=listId&&await api.call('W04',{params:{work_id:listId}});
      if(isGone())return;
      profile=found?.ok&&ownedProfile(found.data);
    }
    if(!profile)return finish('공개 프로필을 정확히 확인하지 못했습니다. 견적 등록만 진행할 수 있습니다.');
    if(profile.lesson_id===null){
      if(prior&&['pending','accepted_unknown','confirmed'].includes(prior.status))return finish('공개 프로필 연결 결과를 아직 확인하지 못했습니다. 중복 연결하지 않고 최신 상태만 다시 확인합니다.');
      profile=await bindFirst(profile,listId);if(isGone())return;
      if(!profile)return finish('공개 프로필의 최초 연결을 확인하지 못했습니다. 외부 수정은 하지 않았습니다. 다시 확인할 수 있습니다.');
    }
    if(typeof profile.lesson_id!=='string'||profile.lesson_id===source.lesson_id)return finish('공개 프로필의 정확한 연결 대상을 확인하지 못했습니다. 견적 등록만 진행할 수 있습니다.');
    const target=await api.call('L03',{params:{lesson_id:profile.lesson_id}});
    if(isGone())return;
    const links=target.ok&&(target.data.applied??[]).filter(a=>a.platform_id===platformId);
    if(!links||links.length!==1||links[0].url!==profile.url)return finish('공개 프로필 연결이 변경되었습니다. 견적 등록만 진행할 수 있습니다.');
    const requested=await api.call('W02',{body:{targets:[{platform_id:platformId,lesson_id:profile.lesson_id}],allow_login:true}});
    if(isGone())return;
    if(!requested.ok)return finish('공개 프로필 최신 조회를 시작하지 못했습니다. 견적 등록은 가능합니다.');
    const read=await wait(requested.data.work_id,'read');
    if(isGone())return;
    const exact=read?.operation==='READ'&&read.results?.filter(r=>r.platform_id===platformId&&r.lesson_id===profile.lesson_id&&r.read_status==='confirmed'&&!r.error);
    if(!exact||exact.length!==1||exact[0].items?.length!==1||exact[0].items[0].url!==profile.url||exact[0].items[0].lesson_id!==profile.lesson_id||exact[0].items[0].target_kind!=='soomgo_public_profile')return finish('최신 공개 프로필을 확인하지 못했습니다. 변경하지 않습니다.');
    const preparation=await api.call('W01',{body:{operation:'UPDATE',targets:[{lesson_id:profile.lesson_id,platform_id:platformId,observation_work_id:requested.data.work_id,soomgo_profile_source_lesson_id:source.lesson_id}]}});
    if(isGone())return;
    const prepared=preparation.ok&&preparation.data.targets?.length===1&&preparation.data.targets[0];
    if(!prepared||prepared.lesson_id!==profile.lesson_id||prepared.platform_id!==platformId||prepared.target_url!==profile.url||!prepared.executable||!prepared.changes?.length||!Number.isSafeInteger(preparation.data.preparation_id))return finish(prepared?.errors?.map(e=>e.message).filter(Boolean).join(' · ')||'변경할 검증된 공개 프로필 항목이 없습니다. 견적 등록만 진행합니다.');
    active=false;lock(false);
    const next={source:source.lesson_id,platformId,profile,preparationId:preparation.data.preparation_id,changes:prepared.changes,selected:false};
    const priorChoice=desk.reviewChoices.get(choiceKey);next.selected=priorChoice?.included===true&&priorChoice.mark===choiceMark(next);
    showPlan(next);
  }
  function finish(message,extra=null) {active=false;planned=null;if(reviewMemory)reviewMemory.profile=null;lock(false);status.replaceChildren(...[message,extra,check].filter(Boolean));check.disabled=!isSelected();}
  function wait(id,kind) {
    return new Promise(resolve=>{
      const verb=kind==='read'?'조회':kind==='import'?'연결':'변경';
      const onCancel=kind==='read'?()=>api.call('W02_CANCEL',{params:{work_id:id}}):kind==='write'?()=>api.call('W03_CANCEL_TARGET_LOGIN',{params:{work_id:id,goal_index:0}}):undefined;
      const login=createLogin({note:'숨고 공개 프로필 '+verb+'를 위한 로그인입니다.',onCheck:()=>job.check(),onCancel});
      const poll=button('결과 다시 확인',{grade:'secondary',onClick:()=>job.check()});
      const job=watchWork({call:api.call,workId:id,onChange:({phase,interaction,work,paused})=>{
        if(isGone()){job.stop();login.close();resolve(null);return;}
        login.sync(phase==='login'?interaction:null,'숨고');
        if(phase==='ended'||phase==='gone'){job.stop();login.close();setStop(null);resolve(phase==='ended'?work:null);return;}
        status.replaceChildren(...[phase==='login'?'숨고 로그인이 필요합니다.':paused?'결과 확인이 일시 중단되었습니다.':'공개 프로필 '+verb+' 중',phase==='login'?login.button('숨고'):null,poll].filter(Boolean));
      }});
      setStop(()=>{job.stop();login.close();resolve(null);});
    });
  }
  async function executeApproved(){
    if(active||isGone()||!selected())return {done:false,id:null};
    const {profile,preparationId}=planned;active=true;planned=null;if(reviewMemory)reviewMemory.profile=null;remember({status:'accepted_unknown',preparationId});
    status.replaceChildren('승인한 공개 프로필 변경 처리 중');
    const result=await api.call('W03',{body:{preparation_id:preparationId,targets:[{lesson_id:profile.lesson_id,platform_id:platformId}]}});
    if(result.ok)remember({status:'pending',id:result.data.work_id,preparationId});
    else if(result.effect==='none'&&sameSession())desk.change({soomgoCompanion:undefined});
    if(isGone())return {done:false,id:null};
    if(!result.ok){
      active=false;
      if(result.effect==='none'){status.textContent='공개 프로필 변경이 시작되지 않았습니다.';return {done:true,id:null};}
      recordResult({status:'accepted_unknown',preparationId});return {done:false,id:null};
    }
    const id=result.data.work_id,ended=await wait(id,'write');
    if(isGone())return {done:false,id};
    const exact=ended?.operation==='UPDATE'&&ended.results?.length===1&&ended.results[0];
    const accepted=exact?.lesson_id===profile.lesson_id&&exact?.platform_id===platformId&&(!exact.url||exact.url===profile.url);
    const effect=accepted&&exact.external_effect;
    const outcome=effect==='confirmed'?(exact.applied_update==='confirmed'?'confirmed':'external_confirmed'):['failed','not_reached','unknown'].includes(effect)?effect:'unknown';
    active=false;recordResult({status:outcome,id,preparationId});return {done:ended?.status==='ended'&&Boolean(accepted),id};
  }
  return result;
}

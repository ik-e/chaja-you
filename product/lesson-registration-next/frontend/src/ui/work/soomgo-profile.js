import { button, linkButton } from '../button.js';
import { el } from '../dom.js';
import { createLogin } from '../overlays/login.js';
import { watchWork } from '../../core/work-state.js';

const profileURL = url => /^https:\/\/soomgo\.com\/profile\/users\/[1-9][0-9]*(?:\?from=my_info_preview)?$/.test(url ?? '');
const label = status => ({confirmed:'공개 프로필 반영 확인',unknown:'공개 프로필 반영 여부 미확인',failed:'공개 프로필 반영 실패',not_reached:'공개 프로필 반영 전 중단',pending:'공개 프로필 결과 확인 중',accepted_unknown:'공개 프로필 요청 접수 여부 미확인',external_confirmed:'공개 프로필 외부 반영 확인 · 내부 기록 확인 필요'})[status] ?? '공개 프로필 결과 미확인';

export function companionResult(record) {
  if (!record) return null;
  return el('section',{class:'ui-card soomgo-profile-result'},el('h2',{},'숨고 공개 프로필 (별도 업무)'),
    el('p',{},label(record.status)),record.id&&linkButton('공개 프로필 결과 보기',{grade:'secondary',href:'#/works/'+record.id}),
    ['unknown','accepted_unknown','pending','external_confirmed'].includes(record.status)&&el('p',{class:'ui-sub'},'결과를 확인하기 전 다시 요청하지 않습니다. 견적 결과는 별도로 확인합니다.'));
}

/** Independent optional account-wide update, using the same lesson source. No hidden form or implicit W03. */
export function soomgoProfileCompanion({api,desk,source,platformId,readCheck,lock,isGone,setStop,isSelected}) {
  const status=el('div',{class:'soomgo-profile-status',role:'status'},'공개 프로필 변경 없이 견적만 등록할 수 있습니다.');
  const panel=el('section',{class:'ui-card soomgo-profile-companion'},el('h2',{},'숨고 공개 프로필 (선택)'),
    el('p',{},'공개 프로필은 계정 전체에 표시됩니다. 같은 레슨에 입력한 지원 항목을 현재 공개 프로필과 비교하고, 변경이 있을 때만 별도 승인할 수 있습니다.'),status);
  const current=()=>desk.session?.soomgoCompanion;
  const sameSession=()=>desk.session?.operation==="CREATE"&&desk.session?.lessons?.includes(source.lesson_id);
  const remember=record=>{if(sameSession())desk.change({soomgoCompanion:{...record,source:source.lesson_id,platformId}});};
  const recordResult=record=>{remember(record);status.replaceChildren(companionResult(record));};
  if(current()?.source===source.lesson_id&&current()?.platformId===platformId){status.replaceChildren(companionResult(current()));return panel;}
  const check=button('공개 프로필 변경 확인',{grade:'secondary',onClick:preview});
  status.append(check);
  let active=false;
  async function preview(){
    if(active||isGone()||!isSelected())return;
    active=true;lock(true);status.replaceChildren('공개 프로필 연결과 변경 사항 확인 중');
    const found=readCheck?.id&&await api.call('W04',{params:{work_id:readCheck.id}});
    if(isGone())return;
    const rows=found?.ok&&found.data.operation==='READ'&&found.data.status==='ended'&&found.data.results.filter(r=>r.platform_id===platformId&&r.lesson_id==null&&r.read_status==='confirmed'&&!r.error);
    const profiles=rows?.length===1&&rows[0].items?.filter(i=>i.target_kind==='soomgo_public_profile'&&profileURL(i.url)&&!i.error&&!i.conflict&&!i.missing);
    if(!profiles||profiles.length!==1){return finish('공개 프로필을 정확히 확인하지 못했습니다. 견적 등록만 진행할 수 있습니다.');}
    const profile=profiles[0];
    if(typeof profile.lesson_id!=='string'||profile.lesson_id===source.lesson_id){return finish('공개 프로필과 연결된 레슨이 없습니다. 플랫폼에서 공개 프로필을 한 번 불러와 연결해 주세요. 견적 등록은 가능합니다.',linkButton('숨고 플랫폼 확인',{grade:'secondary',href:'#/platforms/'+platformId}));}
    const target=await api.call('L03',{params:{lesson_id:profile.lesson_id}});
    if(isGone())return;
    const links=target.ok&&(target.data.applied??[]).filter(a=>a.platform_id===platformId);
    if(!links||links.length!==1||links[0].url!==profile.url)return finish('공개 프로필 연결이 변경되었습니다. 견적 등록만 진행할 수 있습니다.');
    const requested=await api.call('W02',{body:{targets:[{platform_id:platformId,lesson_id:profile.lesson_id}],allow_login:true}});
    if(isGone())return;
    if(!requested.ok)return finish('공개 프로필 최신 조회를 시작하지 못했습니다. 견적 등록은 가능합니다.');
    const read=await wait(requested.data.work_id,true);
    if(isGone())return;
    const exact=read?.operation==='READ'&&read.results?.filter(r=>r.platform_id===platformId&&r.lesson_id===profile.lesson_id&&r.read_status==='confirmed'&&!r.error);
    if(!exact||exact.length!==1||exact[0].items?.length!==1||exact[0].items[0].url!==profile.url||exact[0].items[0].lesson_id!==profile.lesson_id||exact[0].items[0].target_kind!=='soomgo_public_profile')return finish('최신 공개 프로필을 확인하지 못했습니다. 변경하지 않습니다.');
    const preparation=await api.call('W01',{body:{operation:'UPDATE',targets:[{lesson_id:profile.lesson_id,platform_id:platformId,observation_work_id:requested.data.work_id,soomgo_profile_source_lesson_id:source.lesson_id}]}});
    if(isGone())return;
    const prepared=preparation.ok&&preparation.data.targets?.length===1&&preparation.data.targets[0];
    if(!prepared||prepared.lesson_id!==profile.lesson_id||prepared.platform_id!==platformId||prepared.target_url!==profile.url||!prepared.executable||!prepared.changes?.length||!Number.isSafeInteger(preparation.data.preparation_id))return finish(prepared?.errors?.map(e=>e.message).filter(Boolean).join(' · ')||'변경할 검증된 공개 프로필 항목이 없습니다. 견적 등록만 진행합니다.');
    active=false;lock(false);
    const opt=el('input',{type:'checkbox','aria-label':'공개 프로필 변경 승인'});
    const submit=button('공개 프로필 변경 승인 및 실행',{grade:'secondary',disabled:true,onClick:()=>execute(profile,preparation.data.preparation_id,opt)});
    opt.addEventListener('change',()=>submit.disabled=!opt.checked||!isSelected());
    status.replaceChildren(el('p',{},'다음 변경 사항은 견적 등록과 별개입니다.'),el('dl',{},prepared.changes.flatMap(diff=>[el('dt',{},diff.label),el('dd',{},'현재: '+String(diff.before)),el('dd',{},'변경: '+String(diff.after))])),
      el('label',{class:'ui-check'},opt,'공개 프로필 변경 내용을 확인했습니다.'),submit);
  }
  function finish(message,extra=null) {active=false;lock(false);status.replaceChildren(...[message,extra,check].filter(Boolean));}
  function wait(id,reading) {
    return new Promise(resolve=>{
      const login=createLogin({note:'숨고 공개 프로필 '+(reading?'조회':'변경')+'를 위한 로그인입니다.',onCheck:()=>job.check(),onCancel:()=>reading?api.call('W02_CANCEL',{params:{work_id:id}}):api.call('W03_CANCEL_TARGET_LOGIN',{params:{work_id:id,goal_index:0}})});
      const poll=button('결과 다시 확인',{grade:'secondary',onClick:()=>job.check()});
      const job=watchWork({call:api.call,workId:id,onChange:({phase,interaction,work,paused})=>{
        if(isGone()){job.stop();login.close();resolve(null);return;}
        login.sync(phase==='login'?interaction:null,'숨고');
        if(phase==='ended'||phase==='gone'){job.stop();login.close();setStop(null);resolve(phase==='ended'?work:null);return;}
        status.replaceChildren(...[phase==='login'?'숨고 로그인이 필요합니다.':paused?'결과 확인이 일시 중단되었습니다.':'공개 프로필 '+(reading?'조회':'변경')+' 중',phase==='login'?login.button('숨고'):null,poll].filter(Boolean));
      }});
      setStop(()=>{job.stop();login.close();resolve(null);});
    });
  }
  async function execute(profile,preparationId,opt){
    if(active||isGone()||!isSelected()||!opt.checked)return;
    active=true;lock(true);remember({status:'accepted_unknown',preparationId});
    status.replaceChildren('공개 프로필 변경 요청 중');
    const result=await api.call('W03',{body:{preparation_id:preparationId,targets:[{lesson_id:profile.lesson_id,platform_id:platformId}]}});
    if(result.ok)remember({status:'pending',id:result.data.work_id,preparationId});
    else if(result.effect==='none'&&sameSession())desk.change({soomgoCompanion:undefined});
    if(isGone())return;
    if(!result.ok){
      active=false;lock(false);
      if(result.effect==='none')return finish('공개 프로필 변경이 시작되지 않았습니다. 필요 시 다시 확인해 주세요.');
      return recordResult({status:'accepted_unknown',preparationId});
    }
    const id=result.data.work_id,ended=await wait(id,false);
    if(isGone())return;
    const exact=ended?.operation==='UPDATE'&&ended.results?.length===1&&ended.results[0];
    const accepted=exact?.lesson_id===profile.lesson_id&&exact?.platform_id===platformId&&(!exact.url||exact.url===profile.url);
    const effect=accepted&&exact.external_effect;
    const outcome=effect==='confirmed'?(exact.applied_update==='confirmed'?'confirmed':'external_confirmed'):['failed','not_reached','unknown'].includes(effect)?effect:'unknown';
    active=false;lock(false);recordResult({status:outcome,id,preparationId});
  }
  return panel;
}

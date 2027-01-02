import { button, linkButton } from '../button.js';
import { el } from '../dom.js';
import { openModal } from '../modal.js';
import { createLogin } from '../overlays/login.js';
import { createWorkStepCards } from '../step-cards.js';
import { createFrame, facts } from '../work/frame.js';
import { statusIndicatorLine } from '../progress.js';
import { watchWork } from '../../core/work-state.js';
import { stepStates } from '../../core/work-steps.js';
import { estimateTotalWork } from '../../core/work-estimates.js';

// A platform service is not an internal lesson. Keep its exact W01/W03
// contract (lesson_id:null) while using the same approval and result shell.
export function membershipWorkPage({api,store,platformId,workId,prepared,clearPrepared,onPendingChange=()=>{},go}) {
  const key='cju.prompie-membership.'+platformId;
  const platformURL=`#/platforms/${platformId}`;
  const route=`#/work/service/${platformId}`;
  let kept=null;try{kept=JSON.parse(store.getItem(key)??'null');}catch{/* stale tab state */}
  if(kept?.kind!=='platform-membership')kept=null;
  let preview=prepared?.platformId===platformId&&prepared?.action==='REMOVE'?prepared:null;
  let gone=false,submitting=false,watch=null,login=null,phase='approve';
  const back=()=>{if(submitting)return;clearPrepared();go(platformURL);};
  const steps=createWorkStepCards({includeLesson:false,onOpen:id=>{if(id==='write'&&phase==='approve')back();},onLocked:()=>{}});
  const frame=createFrame({steps,current:'platforms'});
  const title=(text)=>{page.title=text+' · 올리오';if(frame.element.isConnected)document.title=page.title;};
  const page={element:frame.element,title:'서비스 삭제 · 올리오',guard:()=>submitting?'busy':null,
    dispose(){gone=true;watch?.stop();login?.close();},shown(){if(workId||kept?.id)follow(workId??kept.id);}};
  function draw(stage,heading,body,buttons,guide='service-approve'){
    phase=stage; title(heading);
    steps.update(stepStates({stage,view:stage,readable:stage==='approve',notes:{write:'선택 완료',approve:'삭제 대상 확인',login:'처리 중',result:'결과 보기'}}));
    frame.draw({script:stage==='approve'?'approve':stage==='result'?'result':'login',title:heading,guide,meta:stage==='login'||stage==='result'?el('div',{class:'work-total-estimate'},el('span',{},'총 예상 시간'),el('strong',{},estimateTotalWork(['프람피'],'DELETE')),el('small',{},'대기·로그인 시간 제외')):null,content:body,end:buttons});
  }
  const platformBack=()=>linkButton('플랫폼으로 돌아가기',{grade:'secondary',href:platformURL});
  const targets=()=>el('dl',{class:'facts'},facts([['플랫폼','프람피'],['서비스',preview.label],['하위 커리큘럼',`${preview.affected.length}개`]]));
  function approval(){
    const list=preview.affected.length?el('ul',{class:'ui-list'},preview.affected.map(x=>el('li',{},x.title))):el('p',{class:'ui-sub'},'삭제할 하위 커리큘럼이 없습니다.');
    draw('approve','삭제할 서비스 확인',[el('article',{class:'ui-card'},el('h2',{},'프람피'),targets(),list,
      el('p',{},'선택한 서비스와 위 커리큘럼이 삭제됩니다. 다른 서비스는 유지됩니다.')),
      el('p',{class:'ui-alert ui-alert--warn'},'삭제한 서비스는 되돌릴 수 없습니다.')],
      [button('‹ 이전 단계',{grade:'secondary',onClick:back}),button('서비스 삭제',{grade:'danger',onClick:confirm})]);
  }
  function confirm(){
    if(!preview||submitting||gone)return;
    let approval;
    const check=el('input',{type:'checkbox',on:{change:()=>{approval.disabled=!check.checked;}}});
    const modal=openModal({title:'서비스를 삭제할까요?',focusCancel:true,body:[
      targets(),preview.affected.length?el('ul',{},preview.affected.map(x=>el('li',{},x.title))):null,
      el('p',{},'삭제하면 되돌릴 수 없습니다.'),el('label',{class:'ui-check'},check,'삭제 대상을 확인했습니다.')].filter(Boolean),
      actions:[{label:'취소',grade:'secondary',cancel:true},{label:'서비스 삭제 승인',grade:'danger',onClick:m=>submit(preview.preparationId,m)}]});
    approval=modal.element.querySelector('.ui-btn--danger');approval.disabled=true;
  }
  async function submit(preparationId,modal=null){
    if(gone||submitting||!Number.isSafeInteger(preparationId))return;
    submitting=true;modal?.setBusy(true,'삭제 요청 중');
    kept={kind:'platform-membership',preparationId,id:null,label:preview?.label??kept?.label,action:'REMOVE'};
    store.remember(key,JSON.stringify(kept));onPendingChange();
    const r=await api.call('W03',{body:{preparation_id:preparationId,targets:[{lesson_id:null,platform_id:platformId}]}});
    submitting=false;modal?.setBusy(false);modal?.close('done');
    if(r.ok&&Number.isSafeInteger(r.data?.work_id)){
      kept={...kept,id:r.data.work_id};store.remember(key,JSON.stringify(kept));onPendingChange();clearPrepared();
      if(!gone)go(route+'/'+kept.id,{replace:true});return;
    }
    if(r.effect==='none'){store.forget(key);onPendingChange();clearPrepared();if(!gone)draw('approve','삭제를 요청하지 못했습니다.',[el('p',{},r.message??'다시 조회해 주세요.')],[platformBack()]);return;}
    if(!gone){clearPrepared();uncertain();}
  }
  function uncertain(){
    draw('login','접수 여부 확인 필요',[el('p',{class:'ui-card'},'삭제 요청이 접수되었는지 확인하지 못했습니다. 자동으로 재요청하지 않습니다.')],
      [platformBack(),button('업무 접수 확인',{grade:'primary',onClick:()=>submit(kept.preparationId)})],'service-result');
  }
  function follow(id){
    if(gone||!Number.isSafeInteger(id))return;
    const check=button('지금 상태 확인',{grade:'tertiary',onClick:()=>watch?.check()});
    login=createLogin({note:'승인한 서비스 삭제를 이어서 진행합니다.',onCheck:()=>watch?.check(),onCancel:()=>api.call('W03_CANCEL_TARGET_LOGIN',{params:{work_id:id,goal_index:0}})});
    function progress(note,extra=[]){
      draw('login','결과 확인',[el('section',{class:'ui-card'},el('h2',{},kept?.label??'프람피 서비스'),el('div',{class:'prep-indicator work-indicator',role:'status'},statusIndicatorLine('',note==='처리 중'?'running':note==='로그인 필요'?'login':'waiting',note)))],[platformBack(),check,...extra],'service-result');
    }
    progress('처리 중');
    watch=watchWork({call:api.call,workId:id,onChange:({phase,interaction,work,paused})=>{
      if(gone)return;
      login.sync(phase==='login'?interaction:null,'프람피');
      if(phase==='ended'){
        const exact=work?.operation==='UPDATE'&&work.results?.length===1&&work.results[0];
        const match=exact?.platform_id===platformId&&exact.lesson_id===null&&exact.prompie_membership?.action==='REMOVE'&&(!kept?.label||exact.prompie_membership.label===kept.label);
        // The server confirms actual membership; an incomplete response is not success.
        const groups=exact?.prompie_membership_result?.groups;
        const confirmed=match&&exact.external_effect==='confirmed'&&Array.isArray(groups)&&!groups.some(g=>g.label===exact.prompie_membership.label);
        if(kept?.id===id){store.forget(key);onPendingChange();}
        const label=match?exact.prompie_membership.label:(kept?.label??'프람피 서비스');
        draw('result','결과 확인',[el('article',{class:'ui-card result-card'},el('h2',{},label),
          el('div',{class:`ui-badge ui-badge--${confirmed?'ok':'warn'} work-result-indicator`},statusIndicatorLine('',confirmed?'done':'unconfirmed',confirmed?'서비스 삭제 완료':'삭제 결과 확인 필요')),
          confirmed?el('p',{},'프람피 서비스 삭제를 확인했습니다.'):el('p',{},exact?.error?.message??'플랫폼 목록에서 현재 상태를 확인해 주세요.'))],
          [platformBack()],'service-result');return;
      }
      if(phase==='gone'){draw('result','결과 확인',[el('p',{class:'ui-card'},'업무 결과를 찾지 못했습니다. 플랫폼에서 현재 상태를 확인해 주세요.')],[platformBack()],'service-result');return;}
      if(phase==='login'){progress('로그인 필요',[login.button('프람피')]);return;}
      progress(paused?'자동 확인 중단 · 상태를 다시 확인하세요.':phase==='lost'?'상태 확인 중':'처리 중');
    }});
  }
  if(workId||kept?.id)draw('login','결과 확인',[el('p',{},'처리 중')],[platformBack()],'service-result');
  else if(kept?.preparationId)uncertain();
  else if(preview)approval();
  else draw('approve','삭제할 서비스 확인',[el('p',{class:'ui-card'},'삭제할 서비스를 플랫폼에서 다시 선택해 주세요.')],[platformBack()]);
  return page;
}

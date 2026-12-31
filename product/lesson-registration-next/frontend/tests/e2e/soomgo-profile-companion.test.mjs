import assert from 'node:assert/strict';
import test from 'node:test';
import {workSuite} from '../support/work-suite.mjs';
import {lesson,observed,uuid} from '../support/sample-lessons.mjs';
import {workHandlers} from '../support/mock-works.mjs';
import {MockError} from '../support/mock-server.mjs';

const profileURL='https://soomgo.com/profile/users/1?from=my_info_preview';
const obs=observed(undefined,{registration_status:{state:'present',value:'registered',observed_at:'2026-12-31T00:00:00Z'},exposure_status:{state:'not_applicable'},review:{state:'not_applicable'},student_requests:{state:'not_applicable'}});
const content={lesson:{title:'New quote',description:'Valid common lesson description with enough characters',packages:[{pricing:{amount:65000,price_time_unit:'TOTAL'}}]},profile:{activity_name:'Teacher',summary:'New introduction'}};
workSuite('Soomgo common lesson to separate optional profile and quote approval',(t,{page,open,press,prepare,seen,until,text,called,approve,heading,sent,clean,primary})=>{
  async function setup({linked=true}={}){
    const profile=t.server.state.platforms.find(x=>x.name==='숨고');const pid=profile.platform_id;
    await open(2,{lessons:[...(linked?[lesson(1,{latest:{profile:{activity_name:'Teacher',summary:'Old introduction'}},applied:[{platform_id:pid,url:profileURL,content:{profile:{activity_name:'Teacher',summary:'Old introduction'}}}],observations:[{platform_id:pid,url:profileURL,...obs}]})]:[]),lesson(2,{latest:content})]});
    const state=t.server.state;
    state.works.listings[pid]=[{url:profileURL,title:'Teacher',observation:obs}];
    const base=workHandlers(state,MockError);
    t.server.handle('W04',args=>{
      const result=base.W04(args);
      if(result.data.operation==='READ'&&result.data.status==='ended')for(const row of result.data.results)for(const item of row.items) if(item.url===profileURL)item.target_kind='soomgo_public_profile';
      return result;
    });
    t.server.handle('W01',({body})=>{
      assert.equal(body.targets.length,1);
      const target=body.targets[0],isProfile=body.operation==='UPDATE';
      if(isProfile){assert.equal(target.lesson_id,uuid(1));assert.equal(target.soomgo_profile_source_lesson_id,uuid(2));assert.ok(Number.isSafeInteger(target.observation_work_id));}
      else assert.equal(target.lesson_id,uuid(2));
      const changes=isProfile?[{field_id:'SOOMGO-P06.1-F02',label:'한 줄 소개',before:'Old introduction',after:'New introduction'}]:[];
      const row={lesson_id:target.lesson_id,platform_id:pid,executable:true,inputs:isProfile?[{field_id:'SOOMGO-P06.1-F02',label:'한 줄 소개',value:'New introduction'}]:[{field_id:'SOOMGO-QUOTE-TITLE',label:'견적 제목',value:'New quote'}],missing:[],errors:[],effects:['EXTERNAL_'+body.operation],changes,...(isProfile?{target_url:profileURL,update_status:'ready'}:{})};
      const id=state.works.next++;const mark=l=>JSON.stringify(l??null,(k,v)=>['draft','observations'].includes(k)?undefined:v);
      state.works.preparations.set(id,{operation:body.operation,targets:[row],expires:Date.now()+60000,marks:new Map([[target.lesson_id,mark(state.lessons.find(l=>l.lesson_id===target.lesson_id))]])});
      return {message:'prepared',data:{targets:[row],preparation_id:id}};
    });
    await prepare('숨고');await seen('.soomgo-profile-companion');return pid;
  }
  test('quote only, without checking profile, sends no profile W03',async()=>{
    await setup();
    await approve((await primary())[0][0]);await heading(/결과 확인|필요 시 로그인/);
    assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(2));clean();
  });
  test('real changed profile displayed, opt-in defaults off, approval separate, unknown preserved with successful quote',async()=>{
    const pid=await setup();
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    assert.equal(await page.run(()=>document.querySelector('.soomgo-profile-companion input').checked),false);
    assert.equal(await page.run(()=>[...document.querySelectorAll('.soomgo-profile-companion button')].find(b=>b.textContent==='공개 프로필 변경 승인 및 실행').disabled),true);
    assert.equal(called('W03'),0);
    await page.run(()=>document.querySelector('.soomgo-profile-companion input').click());
    t.server.state.works.outcomes[pid]='unknown';
    await press('공개 프로필 변경 승인 및 실행','.soomgo-profile-companion');
    await until('profile unknown',async()=>/반영 여부 미확인/.test(await text('.soomgo-profile-companion')));
    assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(1));
    t.server.state.works.outcomes[pid]='done';
    await approve((await primary())[0][0]);await until('result aggregate',async()=>/반영 여부 미확인/.test(await text('.soomgo-profile-result')));
    assert.equal(called('W03'),2);assert.equal(sent('W03')[1].targets[0].lesson_id,uuid(2));clean();
  });
  test('deselected profile change keeps quote-only approval',async()=>{
    await setup();
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    await page.run(()=>{const box=document.querySelector('.soomgo-profile-companion input');box.click();box.click();});
    assert.equal(await page.run(()=>[...document.querySelectorAll('.soomgo-profile-companion button')].find(b=>b.textContent==='공개 프로필 변경 승인 및 실행').disabled),true);
    await approve((await primary())[0][0]);await heading(/결과 확인|필요 시 로그인/);
    assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(2));clean();
  });
  test('both explicit approvals preserve both confirmed results',async()=>{
    await setup();
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    await page.run(()=>document.querySelector('.soomgo-profile-companion input').click());
    await press('공개 프로필 변경 승인 및 실행','.soomgo-profile-companion');
    await until('profile confirmed',async()=>/프로필 반영 확인/.test(await text('.soomgo-profile-companion')));
    await approve((await primary())[0][0]);
    await until('aggregate confirmed',async()=>/프로필 반영 확인/.test(await text('.soomgo-profile-result')));
    assert.equal(called('W03'),2);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(1));assert.equal(sent('W03')[1].targets[0].lesson_id,uuid(2));clean();
  });
  test('unlinked profile informs without forcing second form and quote can proceed',async()=>{
    await setup({linked:false});
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('unlinked',async()=>/연결된 레슨이 없습니다/.test(await text('.soomgo-profile-companion')));
    assert.equal(called('W01'),1);assert.equal(called('W03'),0);
    await approve((await primary())[0][0]);await heading(/결과 확인|필요 시 로그인/);
    assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(2));clean();
  });
});

import assert from 'node:assert/strict';
import test from 'node:test';
import {workSuite} from '../support/work-suite.mjs';
import {lesson,observed,uuid} from '../support/sample-lessons.mjs';
import {workHandlers} from '../support/mock-works.mjs';
import {MockError} from '../support/mock-server.mjs';

const quoteURL='https://api.soomgo.com/v2/quote/bookmarks/123';
const profileURL='https://soomgo.com/profile/users/1?from=my_info_preview';
const obs=observed(undefined,{registration_status:{state:'present',value:'registered',observed_at:'2026-12-31T00:00:00Z'},exposure_status:{state:'not_applicable'},review:{state:'not_applicable'},student_requests:{state:'not_applicable'}});
const content={lesson:{title:'New quote',description:'Valid common lesson description with enough characters',packages:[{pricing:{amount:65000,price_time_unit:'TOTAL'}}]},profile:{activity_name:'Teacher',summary:'New introduction'}};
workSuite('Soomgo common approval with independent optional profile and quote work',(t,{page,open,press,prepare,seen,until,text,called,approve,heading,sent,clean,primary,go,count})=>{
  async function setup({linked=true,noDiff=false,changed=true,linkedQuote=false,editField="profile.summary"}={}){
    const profile=t.server.state.platforms.find(x=>x.name==='숨고');const pid=profile.platform_id;
    await open(2,{lessons:[...(linked?[lesson(1,{latest:{profile:{activity_name:'Teacher',summary:'Old introduction'}},applied:[{platform_id:pid,url:profileURL,content:{profile:{activity_name:'Teacher',summary:'Old introduction'}}}],observations:[{platform_id:pid,url:profileURL,...obs}]})]:[]),lesson(2,{latest:changed&&editField==="profile.summary"?{...content,profile:{...content.profile,summary:"Previous introduction"}}:content,...(linkedQuote?{applied:[{platform_id:pid,url:quoteURL,content}],observations:[{platform_id:pid,url:quoteURL,...obs}]}:{})})]});
    const state=t.server.state;
    state.works.listings[pid]=[{url:profileURL,title:'Teacher',observation:obs},...(linkedQuote?[{url:quoteURL,title:'New quote',observation:obs}]:[])];
    const base=workHandlers(state,MockError);
    t.server.handle('W03',base.W03);
    t.server.handle('W04',args=>{
      const result=base.W04(args);
      if(result.data.operation==='READ'&&result.data.status==='ended')for(const row of result.data.results)for(const item of row.items) if(item.url===profileURL)item.target_kind='soomgo_public_profile';
      return result;
    });
    t.server.handle('W01',({body})=>{
      assert.equal(body.targets.length,1);
      const target=body.targets[0],isProfile=Boolean(target.soomgo_profile_source_lesson_id);
      if(isProfile){const linkedProfile=state.lessons.find(l=>l.applied?.some(a=>a.url===profileURL));assert.ok(linkedProfile);assert.equal(target.lesson_id,linkedProfile.lesson_id);assert.equal(target.soomgo_profile_source_lesson_id,uuid(2));assert.ok(Number.isSafeInteger(target.observation_work_id));}
      else assert.equal(target.lesson_id,uuid(2));
      const changes=isProfile&&!noDiff?[{field_id:'SOOMGO-P06.1-F02',label:'한 줄 소개',before:'Old introduction',after:'New introduction'}]:[];
      const row={lesson_id:target.lesson_id,platform_id:pid,executable:!isProfile||!noDiff,inputs:isProfile?[{field_id:'SOOMGO-P06.1-F02',label:'한 줄 소개',value:'New introduction'}]:[{field_id:'SOOMGO-QUOTE-TITLE',label:'견적 제목',value:'New quote'}],missing:[],errors:[],effects:isProfile&&noDiff?[]:['EXTERNAL_'+body.operation],changes,...(isProfile?{target_url:profileURL,update_status:noDiff?'no_change':'ready'}:{})};
      if(!isProfile&&linkedQuote)return {message:'prepared',data:{targets:[{...row,executable:false,target_url:quoteURL,effects:[],changes:[],update_status:'no_change'}]}};
      if(isProfile&&noDiff)return {message:"prepared",data:{targets:[row]}};
      const id=state.works.next++;const mark=l=>JSON.stringify(l??null,(k,v)=>['draft','observations'].includes(k)?undefined:v);
      state.works.preparations.set(id,{operation:body.operation,targets:[row],expires:Date.now()+60000,marks:new Map([[target.lesson_id,mark(state.lessons.find(l=>l.lesson_id===target.lesson_id))]])});
      return {message:'prepared',data:{targets:[row],preparation_id:id}};
    });
    if(changed){
      await go('#/lessons/'+uuid(2));await seen('.ed-section');
      await page.run(field=>{const input=document.querySelector('[data-field="'+field+'"] input, [data-field="'+field+'"] textarea');input.value=field==='profile.summary'?'New introduction':'Explicit changed description with enough characters';input.dispatchEvent(new Event('input',{bubbles:true}));},editField);
      await press('플랫폼 선택','.app-foot');await seen('.targets');
    }
    await prepare('숨고');
    if(changed&&editField.startsWith('profile.'))await seen('.soomgo-profile-companion');
    else assert.equal(await count('.soomgo-profile-companion'),0);
    return pid;
  }
  test('explicit instructor description edit offers a separate profile update',async()=>{
    await setup({editField:'profile.description'});
    assert.equal(await count('.soomgo-profile-companion'),1);
    assert.equal(called('W03'),0);clean();
  });
  test('ordinary lesson description edit never offers a companion profile update',async()=>{
    await setup({editField:'lesson.description'});
    assert.equal(await count('.soomgo-profile-companion'),0);
    assert.equal(called('W03'),0);clean();
  });
  test('quote only, without checking profile, sends no profile W03',async()=>{
    await setup({changed:false});
    await approve((await primary())[0][0]);await heading(/결과 확인|필요 시 로그인/);
    assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(2));clean();
  });
  test('profile edit with unchanged linked quote still allows only the profile update',async()=>{
    await setup({linkedQuote:true});
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    await page.run(()=>document.querySelector('.soomgo-profile-companion input').click());
    await approve((await primary())[0][0]);
    await heading(/결과 확인|필요 시 로그인/);
    assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(1));clean();
  });
  test('real changed profile displayed, opt-in defaults off, common approval, unknown preserved with successful quote',async()=>{
    const pid=await setup();
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    assert.equal(await page.run(()=>document.querySelector('.soomgo-profile-companion input').checked),false);
    assert.equal(await page.run(()=>[...document.querySelectorAll('.soomgo-profile-companion button')].some(b=>b.textContent.includes('승인 및 실행'))),false);
    assert.equal(called('W03'),0);
    await page.run(()=>document.querySelector('.soomgo-profile-companion input').click());
    const base=workHandlers(t.server.state,MockError);
    t.server.handle('W03',args=>{t.server.state.works.outcomes[pid]=args.body.targets[0].lesson_id===uuid(1)?'unknown':'done';return base.W03(args);});
    await approve((await primary())[0][0]);await until('result aggregate',async()=>/반영 여부 미확인/.test(await text('.soomgo-profile-result')));
    assert.equal(called('W03'),2);assert.equal(sent('W03')[1].targets[0].lesson_id,uuid(2));clean();
  });
  test('deselected profile change keeps quote-only approval',async()=>{
    await setup();
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    await page.run(()=>{const box=document.querySelector('.soomgo-profile-companion input');box.click();box.click();});
    assert.equal(await page.run(()=>[...document.querySelectorAll('.soomgo-profile-companion button')].some(b=>b.textContent.includes('승인 및 실행'))),false);
    await approve((await primary())[0][0]);await heading(/결과 확인|필요 시 로그인/);
    assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(2));clean();
  });
  test('single common approval preserves both confirmed results',async()=>{
    await setup();
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    await page.run(()=>document.querySelector('.soomgo-profile-companion input').click());
    await approve((await primary())[0][0]);
    try{await until('aggregate confirmed',async()=>/프로필 반영 확인/.test(await text('.soomgo-profile-result')));}catch(e){console.log({main:await text('.app-main'),called:called('W03'),errors:page.errors,contract:t.server.contractErrors});throw e;}
    assert.equal(called('W03'),2);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(1));assert.equal(sent('W03')[1].targets[0].lesson_id,uuid(2));clean();
  });
  test('unlinked profile first-update preparation creates its own confirmed binding; one common approval',async()=>{
    const pid=await setup({linked:false});
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('profile diff after first connection',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    assert.equal(called('I01'),1);
    assert.deepEqual(sent('I01')[0].targets,[{platform_id:pid,url:profileURL,lesson_id:null}]);
    assert.equal(called('W01'),2);assert.equal(called('W03'),0);
    const profile=t.server.state.lessons.find(l=>l.applied?.some(a=>a.url===profileURL));assert.ok(profile);assert.notEqual(profile.lesson_id,uuid(2));
    assert.equal(t.server.state.lessons.find(l=>l.lesson_id===uuid(2)).latest.profile.summary,content.profile.summary);
    await page.run(()=>document.querySelector('.soomgo-profile-companion input').click());
    await approve((await primary())[0][0]);
    try{await until('aggregate confirmed',async()=>/프로필 반영 확인/.test(await text('.soomgo-profile-result')));}catch(e){console.log({main:await text('.app-main'),called:called('W03'),errors:page.errors,contract:t.server.contractErrors});throw e;}
    assert.equal(called('W03'),2);assert.equal(sent('W03')[0].targets[0].lesson_id,profile.lesson_id);assert.equal(sent('W03')[1].targets[0].lesson_id,uuid(2));clean();
  });
  test('이전 단계 왕복에서 준비한 공개 프로필과 포함 선택을 유지하고 외부 쓰기는 아직 하지 않는다',async()=>{
    await setup();await press('공개 프로필 변경 확인','.soomgo-profile-companion');await until('profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    await page.run(()=>document.querySelector('.soomgo-profile-companion input').click());
    const callsBefore=[called('W02'),called('W01'),called('I01')];await press('‹ 이전 단계');await heading(/플랫폼 선택/);
    await press('준비 결과 보기','.app-foot');await heading(/등록 내용 확인/);
    assert.match(await text('.soomgo-profile-companion'),/Old introduction/);assert.equal(await page.run(()=>document.querySelector('.soomgo-profile-companion input').checked),true);
    assert.deepEqual([called('W02'),called('W01'),called('I01')],callsBefore);assert.equal((await primary())[0][1],true);assert.equal(called('W03'),0);clean();
  });
  test('레슨 보완 뒤 공개 프로필은 새 확인을 받고 동일한 변경일 때만 포함 선택을 복원한다',async()=>{
    await setup();await press('공개 프로필 변경 확인','.soomgo-profile-companion');await until('profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    await page.run(()=>document.querySelector('.soomgo-profile-companion input').click());await press('‹ 이전 단계');await heading(/플랫폼 선택/);await press('레슨 내용 고치기');await seen('.ed-section');
    await page.run(()=>{const input=document.querySelector('[data-field="lesson.title"] input');input.value='Edited quote';input.dispatchEvent(new Event('input',{bubbles:true}));});await press('플랫폼 선택','.app-foot');await heading(/플랫폼 선택/);await seen('.targets');await press('1곳 준비 검사','.app-foot');await heading(/등록 내용 확인/);await seen('.soomgo-profile-companion');
    assert.equal(await count('.soomgo-profile-companion input'),0);assert.match(await text('.soomgo-profile-companion'),/다시 확인/);await press('공개 프로필 변경 확인','.soomgo-profile-companion');await until('fresh profile diff',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    assert.equal(await page.run(()=>document.querySelector('.soomgo-profile-companion input').checked),true);assert.equal((await primary())[0][1],true);assert.equal(called('W03'),0);clean();
  });
  test('unlinked profile quote-only does not create a profile connection',async()=>{
    await setup({linked:false,changed:false});
    await approve((await primary())[0][0]);await heading(/결과 확인|필요 시 로그인/);
    assert.equal(called('I01'),0);assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(2));clean();
  });
  test('first connection double click and deselection keep one unchanged profile baseline',async()=>{
    const pid=await setup({linked:false});
    await page.run(()=>{const b=document.querySelector('.soomgo-profile-companion button');b.click();b.click();});
    await until('profile diff after first connection',async()=>/Old introduction/.test(await text('.soomgo-profile-companion')));
    assert.equal(called('I01'),1);assert.equal(called('W03'),0);
    const connected=()=>t.server.state.lessons.filter(l=>l.applied?.some(a=>a.platform_id===pid&&a.url===profileURL));
    assert.equal(connected().length,1);
    const baseline=structuredClone(connected()[0]);
    await page.run(()=>{const box=document.querySelector('.soomgo-profile-companion input');box.click();box.click();});
    await approve((await primary())[0][0]);await heading(/결과 확인|필요 시 로그인/);
    assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(2));
    assert.deepEqual(connected(),[baseline]);clean();
  });
  test('first connection with no profile diff has no approval and leaves one baseline',async()=>{
    const pid=await setup({linked:false,noDiff:true});
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('no profile changes',async()=>/변경할 검증된 공개 프로필 항목이 없습니다/.test(await text('.soomgo-profile-companion')));
    assert.equal(called('I01'),1);assert.equal(called('W03'),0);
    assert.equal(await page.run(()=>document.querySelectorAll('.soomgo-profile-companion input').length),0);
    const connected=()=>t.server.state.lessons.filter(l=>l.applied?.some(a=>a.platform_id===pid&&a.url===profileURL));
    assert.equal(connected().length,1);
    const baseline=structuredClone(connected()[0]);
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('no changes after fresh list',async()=>/변경할 검증된 공개 프로필 항목이 없습니다/.test(await text('.soomgo-profile-companion')));
    assert.equal(called('I01'),1);assert.equal(called('W03'),0);
    assert.deepEqual(connected(),[baseline]);clean();
  });
  test('unlinked profile failed connection cannot send external profile write',async()=>{
    await setup({linked:false});t.server.state.works.importErrors.add(profileURL);
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('connection not confirmed',async()=>/최초 연결을 확인하지 못했습니다/.test(await text('.soomgo-profile-companion')));
    assert.equal(called('I01'),1);assert.equal(called('W01'),1);assert.equal(called('W03'),0);
    await approve((await primary())[0][0]);await heading(/결과 확인|필요 시 로그인/);
    assert.equal(called('W03'),1);assert.equal(sent('W03')[0].targets[0].lesson_id,uuid(2));clean();
  });
  test('unknown first connection does not resubmit I01 or W03',async()=>{
    await setup({linked:false});t.server.fail('I01','before','MUTATION_UNKNOWN');
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('connection unknown',async()=>/최초 연결을 확인하지 못했습니다/.test(await text('.soomgo-profile-companion')));
    assert.equal(called('I01'),1);assert.equal(called('W03'),0);
    await press('공개 프로필 변경 확인','.soomgo-profile-companion');
    await until('fresh observation, no duplicate',async()=>/중복 연결하지 않고/.test(await text('.soomgo-profile-companion')));
    assert.equal(called('I01'),1);assert.equal(called('W03'),0);
    assert.equal(page.errors.length,1);assert.match(page.errors[0],/503.*\/imports/);assert.deepEqual(t.server.contractErrors,[]);
  });
});

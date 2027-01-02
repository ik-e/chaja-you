import assert from 'node:assert/strict';
import test from 'node:test';
import { FULL, SUPPORTED, lesson } from '../support/sample-lessons.mjs';
import { workSuite } from '../support/work-suite.mjs';

workSuite('프람피 서비스 삭제 공통 승인 및 결과',(t,{page,start,go,main,seen,until,text,called,press,heading,clean,count,at,steps})=>{
  test('빈 서비스 삭제는 공통 승인 화면, 정확한 W03 한 번, 결과 조회와 재로딩',async()=>{
    const pid=4, orig='https://prompie.com/partners/profile/me/lesson/original/';
    const rap={code:'rap',label:'랩 레슨',url:'https://prompie.com/partners/profile/me/service-intro/?service_code=rap',curriculum_urls:[orig],description:'Original'};
    const vocal={code:'vocal',label:'보컬 레슨',url:'https://prompie.com/partners/profile/me/service-intro/?service_code=vocal',curriculum_urls:[],description:''};
    let groups=[vocal,rap],seq=700,prepared,workId=null,complete=false,writes=0;
    const works=new Map(),member={action:'REMOVE',label:'보컬 레슨'};
    const ok=data=>({message:'ok',data});
    t.server.state.platforms.push({platform_id:pid,name:'프람피',operations:{...SUPPORTED},prompie_service_labels:['랩 레슨','보컬 레슨']});
    t.server.handle('W02',({body})=>{
      const id=++seq;
      const result=body.targets.map(x=>({platform_id:x.platform_id,read_status:'confirmed',...(x.platform_id===pid?{prompie_services:groups,items:groups.flatMap(g=>g.curriculum_urls.map(url=>({url,lesson_id:null,title:'원본 커리큘럼',observation:{registration_status:{state:'present',value:'등록됨',observed_at:new Date().toISOString()},exposure_status:{state:'unsupported'},review:{state:'unsupported'},student_requests:{state:'unsupported'}}})))}:{items:[]})}));
      works.set(id,{operation:'READ',status:'ended',results:result});return {...ok({work_id:id}),headers:{Location:'/works/'+id}};
    });
    t.server.handle('W01',({body})=>{
      assert.equal(body.operation,'UPDATE');assert.equal(body.targets.length,1);assert.equal(body.targets[0].lesson_id,null);assert.equal(body.targets[0].platform_id,pid);assert.deepEqual(body.targets[0].prompie_membership,member);
      prepared=++seq;return ok({preparation_id:prepared,targets:[{lesson_id:null,platform_id:pid,prompie_membership:member,affected_curricula:[],executable:true,inputs:[],missing:[],errors:[],effects:['EXTERNAL_UPDATE'],changes:[]}]});
    });
    t.server.handle('W03',({body})=>{
      assert.deepEqual(body,{preparation_id:prepared,targets:[{lesson_id:null,platform_id:pid}]});writes++;workId=++seq;return {...ok({work_id:workId}),headers:{Location:'/works/'+workId}};
    });
    t.server.handle('W04',({params})=>{
      const id=Number(params.work_id);
      if(id!==workId)return ok(works.get(id));
      if(!complete)return ok({operation:'UPDATE',status:'running',target_progress:[{lesson_id:null,platform_id:pid,state:'running',goal_index:0}]});
      groups=[rap];
      return ok({operation:'UPDATE',status:'ended',results:[{lesson_id:null,platform_id:pid,prompie_membership:member,external_effect:'confirmed',applied_update:'not_required',effects:['EXTERNAL_UPDATE'],prompie_membership_result:{groups,created_children:[],removed_children:[]}}]});
    });
    await start('#/lessons',{lessons:[lesson(11,{latest:FULL})]});
    await go('#/platforms/4');await main(/방금 조회한 결과/);
    await page.run(()=>{const card=[...document.querySelectorAll('.prompie-service-group')].find(g=>g.textContent.includes('보컬 레슨'));card.querySelector('button').click();});
    await heading(/삭제할 서비스 확인/);
    assert.equal(await count('dialog'),0);assert.equal(writes,0);
    assert.equal(await text('.panel--right .guide-box--now li'),'삭제할 서비스와 하위 커리큘럼 확인하기\n삭제 대상 확인 후 승인하기');assert.equal(await count('.panel--right details.guide-box'),1);
    assert.match(await text('.app-main'),/보컬 레슨[\s\S]*0개/);assert.doesNotMatch(await text('.app-main'),/랩 레슨/);
    assert.deepEqual(await steps(),'done now locked');
    // An unapproved preparation does not survive a page reload as a write.
    await page.run(()=>location.reload());await main(/삭제할 서비스를 플랫폼에서 다시 선택/);assert.equal(writes,0);
    await press('플랫폼으로 돌아가기','.app-foot');await main(/방금 조회한 결과/);
    await page.run(()=>{const card=[...document.querySelectorAll('.prompie-service-group')].find(g=>g.textContent.includes('보컬 레슨'));card.querySelector('button').click();});
    await heading(/삭제할 서비스 확인/);
    await press('서비스 삭제','.app-foot');await seen('dialog');
    await press('취소','dialog');await until('closed',async()=>await count('dialog')===0);assert.equal(writes,0);
    await press('서비스 삭제','.app-foot');await seen('dialog');
    await page.run(()=>document.querySelector('dialog:modal input').click());await until('confirm enabled',async()=>await page.run(()=>document.querySelector('dialog:modal .ui-btn--danger')?.disabled===false));await press('서비스 삭제 승인','dialog');
    await heading(/결과 확인/);await main(/처리 중/);assert.match(await text('.page-head__meta'),/총 예상 시간[\s\S]*약 10초/);assert.equal(writes,1);
    complete=true;await press('지금 상태 확인','.app-foot');await main(/서비스 삭제 완료/);assert.equal(writes,1);
    assert.equal(await text('.panel--right .guide-box--now li'),'서비스 삭제 결과 확인하기\n필요하면 플랫폼에서 현재 상태 조회하기');await page.click('.panel--right details.guide-box summary');assert.match(await text('.panel--right'),/다시 삭제하지 말고 플랫폼에서 조회/);
    await page.run(()=>location.reload());await main(/서비스 삭제 완료/);assert.equal(writes,1);
    await press('플랫폼으로 돌아가기','.app-foot');await main(/방금 조회한 결과/);assert.equal(await count('.prompie-service-group'),1);
    assert.match(await text('.app-main'),/랩 레슨/);assert.doesNotMatch(await text('.app-main'),/보컬 레슨/);assert.equal(called('W03'),1);clean();
  });
});

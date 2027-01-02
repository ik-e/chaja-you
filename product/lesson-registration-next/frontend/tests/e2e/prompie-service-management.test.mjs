import assert from 'node:assert/strict';
import test from 'node:test';
import { FULL, SUPPORTED, lesson } from '../support/sample-lessons.mjs';
import { workSuite } from '../support/work-suite.mjs';

workSuite('프람피 서비스와 커리큘럼: 단일 레슨 작성 흐름',(t,{page,open,go,main,seen,until,text,called,press,pick,heading,clean,count,approve})=>{
  for(const mode of ['success','unknown-add','unknown-cleanup','changed-input','deselected','existing'])test('단일 승인: '+mode,async()=>{
    const platform={platform_id:4,name:'프람피',operations:{...SUPPORTED},prompie_service_labels:['랩 레슨','보컬 레슨']};
    t.server.state.platforms.push(platform);
    const pid=4, orig='https://prompie.com/partners/profile/me/lesson/original/', clone='https://prompie.com/partners/profile/me/lesson/clone/';
    const rap={code:'rap',label:'랩 레슨',url:'https://prompie.com/partners/profile/me/service-intro/?service_code=rap',curriculum_urls:[orig],description:'Original'};
    const vocal={code:'vocal',label:'보컬 레슨',url:'https://prompie.com/partners/profile/me/service-intro/?service_code=vocal',curriculum_urls:[clone],description:''};
    let groups=mode==='existing'?[rap,{...vocal,curriculum_urls:[]}]:[rap],seq=500,next=null,writes=[],works=new Map(),source=null;
    const content=structuredClone(FULL);content.lesson.subject='보컬';const row=lesson(11,{latest:content});const lid=row.lesson_id;
    const ok=data=>({message:'ok',data});
    t.server.handle('W02',({body})=>{const id=++seq;works.set(id,{operation:'READ',status:'ended',results:body.targets.map(t=>t.platform_id!==pid?{platform_id:t.platform_id,read_status:'confirmed',items:[]}:{platform_id:pid,read_status:'confirmed',prompie_services:groups,items:groups.flatMap(g=>g.curriculum_urls.map(url=>({url,lesson_id:null,title:url===orig?'기존 레슨':'시험 복제본',observation:{registration_status:{state:'present',value:'등록됨',observed_at:new Date().toISOString()},exposure_status:{state:'unsupported'},review:{state:'unsupported'},student_requests:{state:'unsupported'}}})))})});return {...ok({work_id:id}),headers:{Location:'/works/'+id}};});
    t.server.handle('W01',({body})=>{
      if(body.operation==='UPDATE'){
        assert.equal(body.targets.length,1);const target=body.targets[0];assert.equal(target.platform_id,pid);assert.ok(Number.isSafeInteger(target.observation_work_id));
        const member=target.prompie_membership;assert.equal(target.lesson_id,null);
        if(member.action==='ADD')assert.deepEqual(member,{action:'ADD',label:'보컬 레슨'});
        else assert.deepEqual(member,{action:'CLEANUP',label:'보컬 레슨',source_work_id:source,clone_url:clone});
        next={id:++seq,member};
        return ok({preparation_id:next.id,targets:[{lesson_id:null,platform_id:pid,prompie_membership:member,affected_curricula:member.action==='CLEANUP'?[clone]:[],executable:true,inputs:[],missing:[],errors:[],effects:['EXTERNAL_UPDATE'],changes:[]}]});
      }
      assert.equal(body.operation,'CREATE');assert.equal(body.targets.length,2);assert.deepEqual(body.targets.map(t=>t.platform_id).sort(),[2,4]);assert.ok(body.targets.every(t=>t.lesson_id===lid));
      const required=groups.length===1;assert.ok(required||groups[1].curriculum_urls.length===0,'등록 승인 전에 자동 복제본 정리');next={id:++seq,member:null};
      const targets=body.targets.map(t=>t.platform_id!==pid?{lesson_id:lid,platform_id:t.platform_id,executable:true,inputs:[],missing:[],errors:[],effects:['EXTERNAL_CREATE'],changes:[]}:{lesson_id:lid,platform_id:pid,executable:!required,inputs:[{field_id:'PROMPIE-P18-F01',label:'제목',value:content.lesson.title+(!required&&mode==='changed-input'?' 변경':'')}],missing:[],errors:required?[{code:'PROMPIE_SERVICE_REGISTRATION_REQUIRED',message:'레슨 카테고리에 맞는 서비스를 먼저 등록해야 합니다.'}]:[],effects:required?[]:['EXTERNAL_CREATE'],changes:[],...(required?{prompie_service_required:'보컬 레슨'}:{prompie_service:{code:'vocal',label:'보컬 레슨'}})});
      return ok({preparation_id:next.id,targets});
    });
    t.server.handle('W03',({body})=>{
      assert.equal(body.preparation_id,next.id);const member=next.member;const id=++seq;
      if(!member){assert.deepEqual(body.targets.map(x=>x.platform_id).sort(),mode==='deselected'?[2]:[2,4]);assert.ok(body.targets.every(x=>x.lesson_id===lid));writes.push('CREATE');works.set(id,{operation:'CREATE',status:'ended',results:body.targets.map(x=>({...x,external_effect:'confirmed',applied_update:'confirmed',effects:['EXTERNAL_CREATE'],url:'https://prompie.com/partners/profile/me/lesson/registered/'}))});return {...ok({work_id:id}),headers:{Location:'/works/'+id}};}
      assert.deepEqual(body.targets,[{lesson_id:null,platform_id:pid}]);writes.push(member.action);
      if(member.action==='ADD'){groups=[rap,vocal];source=id;}else{groups=[rap,{...vocal,curriculum_urls:[]}];}
      works.set(id,{operation:'UPDATE',status:'ended',results:[{lesson_id:null,platform_id:pid,prompie_membership:member,external_effect:(mode==='unknown-add'&&member.action==='ADD'||mode==='unknown-cleanup'&&member.action==='CLEANUP')?'unknown':'confirmed',applied_update:'not_required',effects:['EXTERNAL_UPDATE'],...((mode==='unknown-add'&&member.action==='ADD'||mode==='unknown-cleanup'&&member.action==='CLEANUP')?{error:{code:'EXTERNAL_EFFECT_UNKNOWN',message:'결과를 확인하지 못했습니다.'}}:{}),prompie_membership_result:{groups,created_children:member.action==='ADD'?[clone]:[],removed_children:member.action==='CLEANUP'?[clone]:[]}}]});return {...ok({work_id:id}),headers:{Location:'/works/'+id}};
    });
    t.server.handle('W04',({params})=>ok(works.get(Number(params.work_id))));
    await open(11,{lessons:[row]});await pick('탈잉');await pick('프람피');await press('2곳 준비 검사','.app-foot');await heading(/등록 내용 확인/);
    assert.doesNotMatch(await text('.app-main'),/서비스 등록 및 계속|서비스 등록 승인/);assert.equal(await count('dialog'),0);assert.equal(writes.length,0);
    assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.review-card h2')].map(x=>x.textContent)),['탈잉','프람피']);
    if(mode==='existing')assert.doesNotMatch(await text('.review-card'),/함께 생성/);else assert.match(await text('.review-card'),/서비스 보컬 레슨도 함께 생성/);
    if(mode==='deselected')await page.run(()=>[...document.querySelectorAll('.review-card input')].find(x=>x.getAttribute('aria-label').includes('프람피')).click());
    await approve(mode==='deselected'?'탈잉 1곳에 등록 승인':'탈잉·프람피 2곳에 등록 승인');
    if(mode==='deselected'||mode==='existing'){
      await heading(/결과 확인|필요 시 로그인/);assert.deepEqual(writes,['CREATE']);assert.equal(called('W03'),1);
    }else if(mode==='success'){
      await heading(/결과 확인|필요 시 로그인/);assert.deepEqual(writes,['ADD','CLEANUP','CREATE']);assert.equal(called('W03'),3);assert.equal(await count('dialog'),0);
    }else{
      await main(/후속 레슨 등록을 보내지 않았습니다/);assert.deepEqual(writes,mode==='unknown-add'?['ADD']:['ADD','CLEANUP']);assert.equal(called('W03'),writes.length);
    }
    clean();
  });
});

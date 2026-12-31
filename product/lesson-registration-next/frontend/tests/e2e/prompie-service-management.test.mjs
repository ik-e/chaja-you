import assert from 'node:assert/strict';
import test from 'node:test';
import { FULL, SUPPORTED, lesson } from '../support/sample-lessons.mjs';
import { workSuite } from '../support/work-suite.mjs';

workSuite('프람피 서비스와 커리큘럼: 단일 레슨 작성 흐름',(t,{page,open,go,main,seen,until,text,called,press,pick,heading,clean,count,approve})=>{
  test('카테고리로 서비스 등록 후 같은 레슨 커리큘럼 준비, 플랫폼에는 별도 입력 없음',async()=>{
    const platform={platform_id:4,name:'프람피',operations:{...SUPPORTED},prompie_service_labels:['랩 레슨','보컬 레슨']};
    t.server.state.platforms.push(platform);
    const pid=4, orig='https://prompie.com/partners/profile/me/lesson/original/', clone='https://prompie.com/partners/profile/me/lesson/clone/';
    const rap={code:'rap',label:'랩 레슨',url:'https://prompie.com/partners/profile/me/service-intro/?service_code=rap',curriculum_urls:[orig],description:'Original'};
    const vocal={code:'vocal',label:'보컬 레슨',url:'https://prompie.com/partners/profile/me/service-intro/?service_code=vocal',curriculum_urls:[clone],description:''};
    let groups=[rap],seq=500,next=null,writes=[],works=new Map(),source=null;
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
      const targets=body.targets.map(t=>t.platform_id!==pid?{lesson_id:lid,platform_id:t.platform_id,executable:true,inputs:[],missing:[],errors:[],effects:['EXTERNAL_CREATE'],changes:[]}:{lesson_id:lid,platform_id:pid,executable:!required,inputs:[{field_id:'PROMPIE-P18-F01',label:'제목',value:content.lesson.title}],missing:[],errors:required?[{code:'PROMPIE_SERVICE_REGISTRATION_REQUIRED',message:'레슨 카테고리에 맞는 서비스를 먼저 등록해야 합니다.'}]:[],effects:required?[]:['EXTERNAL_CREATE'],changes:[],...(required?{prompie_service_required:'보컬 레슨'}:{prompie_service:{code:'vocal',label:'보컬 레슨'}})});
      return ok({preparation_id:next.id,targets});
    });
    t.server.handle('W03',({body})=>{
      assert.equal(body.preparation_id,next.id);assert.deepEqual(body.targets,[{lesson_id:null,platform_id:pid}]);const member=next.member;writes.push(member.action);const id=++seq;
      if(member.action==='ADD'){groups=[rap,vocal];source=id;}else{groups=[rap,{...vocal,curriculum_urls:[]}];}
      works.set(id,{operation:'UPDATE',status:'ended',results:[{lesson_id:null,platform_id:pid,prompie_membership:member,external_effect:'confirmed',applied_update:'not_required',effects:['EXTERNAL_UPDATE'],prompie_membership_result:{groups,created_children:member.action==='ADD'?[clone]:[],removed_children:member.action==='CLEANUP'?[clone]:[]}}]});return {...ok({work_id:id}),headers:{Location:'/works/'+id}};
    });
    t.server.handle('W04',({params})=>ok(works.get(Number(params.work_id))));
    await open(11,{lessons:[row]});await pick('탈잉');await pick('프람피');await press('2곳 준비 검사','.app-foot');await heading(/등록 내용 확인/);
    await press('서비스 등록 및 계속');await until('서비스 등록 승인',async()=> (await text('dialog')).includes('프람피 등록 승인'));
    assert.equal(await count('dialog textarea, dialog select, dialog input'),0);assert.equal(writes.length,0);
    assert.doesNotMatch(await text('dialog'),/복제/);await press('서비스 등록 승인','dialog');try{await until('자동 정리 후 두 곳 승인 가능',async()=>writes.length===2&&(await text('.review-card')).match(/승인할 수 있음/g)?.length===2);}catch(e){console.log({writes,main:await text('.app-main'),errors:page.errors,contract:t.server.contractErrors,calls:t.server.calls.map(c=>[c.id,c.status,c.body])});throw e;}
    assert.deepEqual(writes,['ADD','CLEANUP']);assert.equal(called('W03'),2);assert.match(await text('.review-card'),/서비스: 보컬 레슨/);
    await go('#/platforms/4');await main(/방금 조회한 결과/);assert.equal(await count('.prompie-service-group'),2);
    assert.doesNotMatch(await text('.app-main'),/서비스 추가|소개 수정|자동 생성된 커리큘럼|삭제된 커리큘럼/);assert.deepEqual(writes,['ADD','CLEANUP']);clean();
  });
});

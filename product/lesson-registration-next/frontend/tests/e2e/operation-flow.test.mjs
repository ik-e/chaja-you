import assert from 'node:assert/strict';
import test from 'node:test';
import {appSuite} from '../support/gallery-suite.mjs';
import {FULL, SUPPORTED, applied, lesson, uuid} from '../support/sample-lessons.mjs';
appSuite('업무별 진입·선택·확인', (t,{page,start,seen,until,text,count,called,at})=>{
 const main=re=>until(String(re),async()=>re.test(await text('.app-main')));
 const sent=id=>t.server.calls.filter(c=>c.id===id).map(c=>JSON.parse(c.body||'{}'));
 const press=(label,where='.app-foot')=>page.run((label,where)=>{const b=[...document.querySelectorAll(where+' button')].find(b=>b.checkVisibility()&&!b.disabled&&b.textContent.trim()===label);if(!b)throw Error(label);b.click();},label,where);
 const ready=async(links=[])=>{for(const p of t.server.state.platforms)p.operations={...SUPPORTED};await start('#/lessons/'+uuid(1),{lessons:[lesson(1,{latest:structuredClone(FULL),applied:links.length?links:null})]});await seen('.ed-section');};
 const rows=()=>page.run(()=>[...document.querySelectorAll('.targets tr')].map(r=>r.querySelector('th').textContent));
 const choose=()=>press('가능한 곳 모두 선택','.app-main');
 const check=()=>page.run(()=>document.querySelector('.work-check input').click());
 const primary=()=>page.run(()=>document.querySelector('.app-foot .ui-btn--primary').textContent);
 const selected=async()=>{assert.equal(await count('.ui-choice'),0);assert.equal(await count('.steps .step-card'),3);assert.equal(called('W01'),0);assert.equal(called('W03'),0);};
 test('등록: 저장한 레슨 한 개와 미연결 플랫폼 복수, 선택 전 W01 없음, 승인 후 한 업무',async()=>{
   await ready([applied(1,FULL)]); await press('등록할 플랫폼 고르기');await main(/등록할 플랫폼 고르기/);await selected();assert.deepEqual(await rows(),['탈잉','숨고']);await choose();await press('2곳 준비 검사');await main(/등록 내용 확인/);assert.equal(called('W01'),1);assert.deepEqual(sent('W01')[0],{operation:'CREATE',targets:[{lesson_id:uuid(1),platform_id:2},{lesson_id:uuid(1),platform_id:3}]});assert.equal(called('W03'),0);await check();await press(await primary());await main(/결과 확인/);assert.equal(called('W03'),1);
 });
 test('수정: 입력폼 수정·저장 후 연결 플랫폼 복수, 로그인 필요하면 기다림',async()=>{
   await ready([applied(1,FULL),applied(3,FULL)]);await page.run(()=>{const x=document.querySelector('[data-field="lesson.title"] input');x.value='수정한 레슨';x.dispatchEvent(new Event('input',{bubbles:true}));});await press('저장하고 수정할 플랫폼 고르기');await main(/수정할 플랫폼 고르기/);await selected();assert.equal(called('L05'),1);assert.deepEqual(await rows(),['크몽','숨고']);await choose();await press('2곳 준비 검사');await main(/수정 내용 확인/);assert.equal(sent('W01')[0].operation,'UPDATE');assert.equal(sent('W01')[0].targets.length,2);t.server.state.works.hold='login';await check();await press(await primary());await main(/로그인이 필요합니다/);assert.equal(called('W03'),1);assert.equal(await count('.modal--login'),0);
 });
 test('내부 레슨에서 외부 삭제: 입력 저장 없이 복수 연결 선택, 승인 전 W03/L06 없음',async()=>{
   await ready([applied(1,FULL),applied(3,FULL)]);await press('외부 등록물 삭제');await main(/삭제할 플랫폼 고르기/);await selected();assert.deepEqual(await rows(),['크몽','숨고']);assert.equal(called('L05')+called('L06'),0);await choose();await press('2곳 준비 검사');await main(/삭제할 등록물 확인/);assert.equal(sent('W01')[0].operation,'DELETE');assert.equal(sent('W01')[0].targets.length,2);assert.equal(called('W03')+called('L06'),0);await press('외부 등록물 삭제');await seen('dialog');assert.equal(called('W03'),0);t.server.state.works.hold='login';await page.run(()=>document.querySelector('dialog input[type=checkbox]').click());const label=await page.run(()=>document.querySelector('dialog .ui-btn--danger').textContent);await press(label,'dialog');await main(/로그인이 필요합니다/);assert.equal(called('W03'),1);assert.equal(called('L06'),0);assert.equal(t.server.state.lessons[0].applied.length,2);t.server.state.works.hold=null;await press('지금 상태 확인');await main(/결과 확인/);assert.equal(t.server.state.lessons[0].applied,null);assert.ok(t.server.state.lessons[0].latest);assert.equal(called('W03'),1);
 });
 test('내부 삭제: 로컬 레슨만 확인, 외부 W01/W03 없음',async()=>{
   await ready([applied(1,FULL)]);await press('내부 레슨 삭제');await seen('dialog');assert.match(await text('dialog'),/플랫폼에 올린|올린 등록물은 지워지지 않습니다/);await press('레슨 삭제','dialog');await until('internal delete',async()=>called('L06')===1);assert.equal(called('W01')+called('W02')+called('W03'),0);assert.deepEqual(page.errors,[]);assert.deepEqual(t.server.contractErrors,[]);
 });
});

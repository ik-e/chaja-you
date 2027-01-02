import assert from 'node:assert/strict';
import test from 'node:test';
import {appSuite,continuePlatformPrecheck} from '../support/gallery-suite.mjs';
import {FULL, SUPPORTED, applied, lesson, uuid, confirmedWorkListings, observed} from '../support/sample-lessons.mjs';
appSuite('업무별 진입·선택·확인', (t,{page,start,seen,until,text,count,called,at})=>{
 const main=re=>until(String(re),async()=>re.test(await text('.app-main')));
 const sent=id=>t.server.calls.filter(c=>c.id===id).map(c=>JSON.parse(c.body||'{}'));
 const press= async (label,where='.app-foot')=> {await page.run((label,where)=>{const b=[...document.querySelectorAll(where+' button')].find(b=>b.checkVisibility()&&!b.disabled&&b.textContent.trim()===label);if(!b)throw Error(label);b.click();},label,where);if(label==="플랫폼 선택")await continuePlatformPrecheck(page);};
 const ready=async(links=[])=>{for(const p of t.server.state.platforms)p.operations={...SUPPORTED};await start('#/lessons/'+uuid(1),{lessons:[lesson(1,{latest:structuredClone(FULL),applied:links.length?links:null})]});await seen('.ed-section');t.server.state.works.listings=confirmedWorkListings(t.server.state.lessons);};
 const rows=()=>page.run(()=>[...document.querySelectorAll('.targets tr')].map(r=>r.querySelector('th').textContent));
 const choose=()=>press('가능한 곳 모두 선택','.app-main');
 const check=()=>page.run(()=>document.querySelector('.work-check input').click());
 const primary=()=>page.run(()=>document.querySelector('.app-foot .ui-btn--primary').textContent);
 const selected=async()=>{assert.equal(await count('.ui-choice'),0);assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.steps-mini .mini-step__name')].map(x=>x.textContent)),['레슨 작성','플랫폼 선택 및 로그인','업무 확정 승인','결과 확인']);assert.equal(called('W01'),0);assert.equal(called('W03'),0);};
 test('등록: 저장한 레슨 한 개와 미연결 플랫폼 복수, 선택 전 W01 없음, 승인 후 한 업무',async()=>{
   await ready([applied(1,FULL)]); await press('플랫폼 선택');await main(/플랫폼 선택/);await selected();assert.deepEqual(await rows(),['크몽','탈잉','숨고']);await page.run(()=>{document.querySelector('[aria-label="탈잉 고르기"]').click();document.querySelector('[aria-label="숨고 고르기"]').click();});await press('2곳 준비 검사');await main(/등록 내용 확인/);assert.equal(called('W01'),1);assert.deepEqual(sent('W01')[0],{operation:'CREATE',targets:[{lesson_id:uuid(1),platform_id:2},{lesson_id:uuid(1),platform_id:3}]});assert.equal(called('W03'),0);await check();await press(await primary());await main(/결과 확인/);assert.equal(called('W03'),1);
 });
 test('수정: 입력폼 수정·저장 후 연결 플랫폼 복수, 로그인 필요하면 기다림',async()=>{
   await ready([applied(1,FULL),applied(3,FULL)]);await page.run(()=>{const x=document.querySelector('[data-field="lesson.title"] input');x.value='수정한 레슨';x.dispatchEvent(new Event('input',{bubbles:true}));});await press('플랫폼 선택');await main(/플랫폼 선택/);await selected();assert.equal(called('L05'),1);assert.deepEqual(await rows(),['크몽','탈잉','숨고']);await page.run(()=>{document.querySelector('[aria-label="크몽 고르기"]').click();document.querySelector('[aria-label="숨고 고르기"]').click();});await press('2곳 준비 검사');await main(/수정 내용 확인/);assert.equal(sent('W01')[0].operation,'UPDATE');assert.equal(sent('W01')[0].targets.length,2);t.server.state.works.hold='login';await check();await press(await primary());await main(/로그인이 필요합니다/);assert.equal(called('W03'),1);assert.equal(await count('.modal--login'),0);
 });
 test('등록·수정 혼합 선택은 동일 화면에서 분류하고 다음 그룹을 fresh W01로 준비한다',async()=>{
   await ready([applied(1,FULL)]);await press('플랫폼 선택');await main(/플랫폼 선택/);
   const by=await page.run(()=>[...document.querySelectorAll('.targets tr')].map(r=>[r.querySelector('th').textContent,r.children[2].textContent]));
   assert.deepEqual(by,[['크몽','지원'],['탈잉','지원'],['숨고','지원']]);
   await page.run(()=>{document.querySelector('[aria-label="크몽 고르기"]').click();document.querySelector('[aria-label="탈잉 고르기"]').click();});
   await press('2곳 준비 검사');await main(/등록 내용 확인/);assert.match(await text('.app-main'),/등록 · 탈잉[\s\S]*수정 · 크몽/);
   assert.equal(called('W01'),1);assert.equal(sent('W01')[0].operation,'CREATE');assert.equal(called('W03'),0);
   await check();await press(await primary());await main(/결과 확인/);assert.equal(called('W03'),1);
   const hash=await page.run(()=>location.hash);await page.go(t.server.origin+'/?r'+hash);await main(/남은 플랫폼/);assert.equal(called('W03'),1);
   await press('남은 플랫폼 준비');await main(/수정 내용 확인/);
   assert.equal(called('W01'),2);assert.equal(sent('W01')[1].operation,'UPDATE');assert.equal(sent('W01')[1].targets.length,1);assert.equal(sent('W01')[1].targets[0].lesson_id,uuid(1));assert.equal(sent('W01')[1].targets[0].platform_id,1);assert.ok(Number.isSafeInteger(sent('W01')[1].targets[0].observation_work_id));assert.equal(called('W03'),1);
   await check();await press(await primary());await main(/앞서 진행한 결과/);assert.equal(called('W03'),2);
 });
 test('내부 레슨에서 외부 삭제: 입력 저장 없이 복수 연결 선택, 승인 전 W03/L06 없음',async()=>{
   await ready([applied(1,FULL),applied(3,FULL)]);await press('외부 등록물 삭제');await main(/삭제할 플랫폼 고르기/);await selected();assert.deepEqual(await rows(),['크몽','숨고']);assert.equal(called('L05')+called('L06'),0);await choose();await press('2곳 준비 검사');await main(/삭제할 등록물 확인/);assert.equal(sent('W01')[0].operation,'DELETE');assert.equal(sent('W01')[0].targets.length,2);assert.equal(called('W03')+called('L06'),0);await press('외부 등록물 삭제');await seen('dialog');assert.equal(called('W03'),0);t.server.state.works.hold='login';await page.run(()=>document.querySelector('dialog input[type=checkbox]').click());const label=await page.run(()=>document.querySelector('dialog .ui-btn--danger').textContent);await press(label,'dialog');await main(/로그인이 필요합니다/);assert.equal(called('W03'),1);assert.equal(called('L06'),0);assert.equal(t.server.state.lessons[0].applied.length,2);t.server.state.works.hold=null;await press('지금 상태 확인');await main(/결과 확인/);assert.equal(t.server.state.lessons[0].applied,null);assert.ok(t.server.state.lessons[0].latest);assert.equal(called('W03'),1);
 });
 test('선택 후 로그인과 외부 확인이 끝나야 준비·승인할 수 있다',async()=>{
   await ready([applied(1,FULL)]);await press('플랫폼 선택');await main(/플랫폼 선택/);
   await page.run(()=>document.querySelector('[aria-label="크몽 고르기"]').click());t.server.state.works.readHold='login';
   await press('1곳 준비 검사');await main(/크몽 로그인이 필요합니다/);assert.equal(called('W02'),1);assert.equal(called('W01')+called('W03'),0);
   assert.match(await page.run(() => document.querySelector('.mini-step.is-now').title),/크몽 로그인 필요/);assert.match(await text('.app-foot'),/크몽 로그인 후 다음 플랫폼/);assert.equal(await count('dialog'),0);
   await press('크몽 로그인 열기','.app-foot');await seen('iframe');t.server.state.works.readHold=null;await press('지금 상태 확인','dialog');await main(/수정 내용 확인/);
   assert.equal(called('W01'),1);assert.equal(called('W03'),0);assert.equal(called('W02'),1);
 });
 test('복수 플랫폼 로그인 대기에서 현재 플랫폼과 하단 버튼을 즉시 바꾼다',async()=>{
   await ready([applied(1,FULL),applied(3,FULL)]);await press('플랫폼 선택');await main(/플랫폼 선택/);
   await page.run(()=>{document.querySelector('[aria-label="크몽 고르기"]').click();document.querySelector('[aria-label="숨고 고르기"]').click();});
   const works=t.server.state.works;works.readHold='login';works.loginAt=1;
   await press('2곳 준비 검사');await main(/크몽 로그인이 필요합니다/);assert.equal(await primary(),'크몽 로그인 열기');
   assert.equal(await page.run(()=>[...document.querySelectorAll('.targets tr')].filter(r=>r.lastElementChild.querySelector('.ui-badge')?.textContent==='로그인 필요').map(r=>r.querySelector('th').textContent).join(',')),'크몽');
   await press('크몽 로그인 열기','.app-foot');await seen('iframe');works.loginAt=3;await press('지금 상태 확인','dialog');
   await main(/숨고 로그인이 필요합니다/);await until('sticky login action',async()=>await primary()==='숨고 로그인 열기');
   await until('previous viewer closed',async()=>await count('dialog')===0);assert.match(await page.run(() => document.querySelector('.mini-step.is-now').title),/숨고 로그인 필요/);
   assert.equal(called('W02'),1);assert.equal(called('W01')+called('W03'),0);
   works.readHold=null;await press('지금 상태 확인','.app-main');await main(/수정 내용 확인/);assert.equal(called('W01'),1);
 });
 test('선택 확인 로그인 대기를 새로고침해도 같은 W02만 확인하고 취소하면 승인하지 않는다',async()=>{
    await ready([applied(1,FULL)]);await press('플랫폼 선택');await main(/플랫폼 선택/);
    await page.run(()=>document.querySelector('[aria-label="크몽 고르기"]').click());t.server.state.works.hold='login';
    await press('1곳 준비 검사');await main(/크몽 로그인이 필요합니다/);await page.go(t.server.origin+'/?r#/work');await main(/크몽 로그인이 필요합니다/);assert.equal(called('W02'),1);
    await press('크몽 로그인 열기','.app-foot');await seen('iframe');await press('로그인 취소','dialog');await main(/확정하지 못한 곳|로그인 취소/);
    assert.equal(called('W01')+called('W03'),0);assert.equal(called('W02'),1);
 });
 test('조회 실패나 등록물 누락은 신규 등록으로 바뀌지 않는다',async()=>{
   await ready([applied(1,FULL)]);await press('플랫폼 선택');await main(/플랫폼 선택/);
   await page.run(()=>document.querySelector('[aria-label="크몽 고르기"]').click());t.server.state.works.missing.add(t.server.state.lessons[0].applied[0].url);
   await press('1곳 준비 검사');await main(/확정하지 못한 곳|외부 등록물이 존재하지 않습니다/);assert.equal(called('W02'),1);assert.equal(called('W01')+called('W03'),0);
   assert.equal(sent('W02')[0].targets[0].lesson_id,uuid(1));
 });
 test('동일 제목 미연결 등록물이 있으면 자동 신규 등록을 막는다',async()=>{
    await ready([]);const title=t.server.state.lessons[0].latest.lesson.title;t.server.state.works.listings[2]=[{url:'https://platform2.mock.example/items/existing',title,observation:observed()}];
    await press('플랫폼 선택');await main(/플랫폼 선택/);await page.run(()=>document.querySelector('[aria-label="탈잉 고르기"]').click());await press('1곳 준비 검사');await main(/연결되지 않은 등록물의 동일 여부/);assert.equal(called('W01')+called('W03'),0);
 });
 test('포기한 외부 삭제 선택 뒤 플랫폼 선택은 삭제를 재사용하지 않는다',async()=>{
    await ready([applied(1,FULL)]);await press('외부 등록물 삭제');await main(/삭제할 플랫폼 고르기/);
    await page.run(()=>document.querySelector('.app-foot a[href^="#/lessons/"]').click());await seen('.ed-section');
    await press('플랫폼 선택');await main(/플랫폼 선택/);assert.doesNotMatch(await text('.app-main'),/선택한 외부 등록물만 삭제/);
    assert.deepEqual(await rows(),['크몽','탈잉','숨고']);assert.equal(called('W01')+called('W03')+called('L06'),0);
    await page.run(()=>document.querySelector('[aria-label="크몽 고르기"]').click());await press('1곳 준비 검사');await main(/수정 내용 확인/);assert.equal(sent('W01')[0].operation,'UPDATE');
 });
 test('내부 삭제: 로컬 레슨만 확인, 외부 W01/W03 없음',async()=>{
   await ready([applied(1,FULL)]);await press('내부 레슨 삭제');await seen('dialog');assert.match(await text('dialog'),/플랫폼에 올린|올린 등록물은 지워지지 않습니다/);await press('레슨 삭제','dialog');await until('internal delete',async()=>called('L06')===1);assert.equal(called('W01')+called('W02')+called('W03'),0);assert.deepEqual(page.errors,[]);assert.deepEqual(t.server.contractErrors,[]);
 });
});

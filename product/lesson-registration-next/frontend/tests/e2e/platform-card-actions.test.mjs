import assert from 'node:assert/strict';
import test from 'node:test';
import {appSuite,continuePlatformPrecheck} from '../support/gallery-suite.mjs';
import {SUPPORTED,lesson,short,applied,observed,sampleLessons,sampleListings,urlAt,uuid,FULL} from '../support/sample-lessons.mjs';
import {KMONG_PRICE_FIELD} from '../../src/core/work-targets.js';
appSuite('플랫폼 카드 단일 작업 및 내부 조회', (t,{page,start,seen,until,count,text,called,at})=>{
 const sent=id=>t.server.calls.filter(c=>c.id===id).map(c=>JSON.parse(c.body));
 const click= async (label,selector='.app-main')=> {await page.run((label,selector)=>{const b=[...document.querySelectorAll(selector+' button')].find(b=>b.checkVisibility()&&!b.disabled&&b.textContent.trim()===label);if(!b)throw Error(label);b.click();},label,selector);if(label==="플랫폼 선택")await continuePlatformPrecheck(page);};
 const main=re=>until(String(re),async()=>re.test(await text('.app-main')));
 async function open(lessons=sampleLessons(),listings=sampleListings()){
   for(const p of t.server.state.platforms)p.operations={...SUPPORTED};
   await start('#/settings',{lessons});await seen('.switch');
   t.server.state.works.listings=listings;
   await page.run(()=>{sessionStorage.setItem('cju.lookup-auth.1','confirmed');location.hash='#/platforms/1';});
   await main(/방금 조회한 결과/);
 }
 const sane=()=>{assert.deepEqual(page.errors,[]);assert.deepEqual(t.server.contractErrors,[]);assert.equal(called('W03'),0);};
 test('카드 단위 작업, 필터/체크박스 제거, 다시 조회만 스티키, 한 건 I01',async()=>{
   await open();await seen('.pick .listing');
   assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.app-foot button')].filter(b=>b.checkVisibility()).map(b=>b.textContent)),['다시 조회']);assert.equal(await count('.app-main input[type=checkbox]'),0);
   assert.doesNotMatch(await text('.app-main'),/연결된 등록물 보기|가져올 수 있는 항목 모두 선택|미연결 \d|전체 \d|상세 확인|금액만 수정|레슨 등록|선택한 항목 불러오기/);
   const buttons=await page.run(()=>[...document.querySelectorAll('.pick .listing')].map(card=>[...card.querySelectorAll('.listing__actions button,.listing__actions > a')].map(b=>[b.textContent,Boolean(b.disabled)])));
   assert.deepEqual(buttons[0],[['불러오기',false],['수정',true],['외부 등록물 삭제',true]]);
   assert.deepEqual(buttons[2],[['레슨으로 이동',false],['수정',false],['외부 등록물 삭제',false]]);
   await click('불러오기','.pick .listing:nth-child(1)');await seen('dialog');assert.match(await text('dialog'),/영상 원본 파일은 불러올 수 없습니다/);await click('불러오기','dialog');await main(/새 레슨 편집본을 만들었습니다/);
   assert.deepEqual(sent('I01'),[{work_id:100,targets:[{platform_id:1,url:urlAt(1,11),lesson_id:null}]}]);sane();
 });
 test('수정 버튼: 입력 위치만 확인한 뒤 선택된 업무 준비, 승인 전 쓰기 0',async()=>{
   await open();await click('수정','.pick .listing:nth-child(3)');await until('editor',async()=>(await at()).endsWith(uuid(1)));await seen('.ed-section');
   assert.equal(called('W01'),0);await click('플랫폼 선택','.app-foot');await main(/수정할 플랫폼 고르기/);
   assert.deepEqual(sent('W02'),[{targets:[{platform_id:1}],allow_login:false},{targets:[{platform_id:1,lesson_id:uuid(1)}],allow_login:false}]);
   assert.doesNotMatch(await text('.app-main'),/금액만 수정/);assert.equal(called('W01'),0);sane();
 });
 test('상세 실패는 수정 준비나 외부 쓰기를 시작하지 않음',async()=>{
   await open();t.server.state.works.readErrors[1]='OBSERVATION_UNKNOWN';await click('수정','.pick .listing:nth-child(3)');
   await main(/요청한 등록물 정보를 확인하지 못했습니다/);assert.ok((await at()).endsWith('#/platforms/1'));
   assert.equal(called('W01'),0);sane();
 });
 test('삭제 버튼: 업무 준비만 열고 외부 삭제 실행하지 않음',async()=>{
   await open();await click('외부 등록물 삭제','.pick .listing:nth-child(3)');await until('review',async()=>(await at()).endsWith('#/work/review'));await main(/삭제할 등록물 확인/);
   assert.equal(called('W02'),1);assert.equal(called('W01'),1);assert.equal(sent('W01')[0].operation,'DELETE');assert.equal(sent('W01')[0].targets.length,1);sane();
 });
 test('카드 삭제 준비 응답의 URL이 선택 대상과 다르면 승인 불가',async()=>{
   await open();t.server.state.works.prep.forced={1:{target_url:urlAt(1,999),executable:true}};await click('외부 등록물 삭제','.pick .listing:nth-child(3)');await main(/선택한 외부 등록물과 준비 결과의 대상이 다릅니다/);assert.equal(called('W01'),1);assert.equal(called('W03'),0);assert.ok((await at()).endsWith('#/work'));sane();
 });
 test('연결된 등록물은 레슨 편집본으로 직접 이동하고 외부 조회·저장을 추가로 하지 않는다',async()=>{
   const a=structuredClone(FULL),url=urlAt(1,1);
   await open([lesson(1,{draft:a,applied:[applied(1,a)],observations:[{...observed(),platform_id:1,url}]})],{1:[{url,title:'외부 제목',observation:observed()}]});
   const before=called('W02');assert.equal(await count('.pick .listing .listing__actions > a[href="#/lessons/'+uuid(1)+'"]'),1);
   assert.doesNotMatch(await text('.app-main'),/외부 변경 불러오기/);
   await page.run(()=>document.querySelector('.pick .listing .listing__actions > a').click());
   await until('lesson editor',async()=>(await at()).endsWith(uuid(1)));await seen('.ed-section');
   assert.equal(called('W02'),before);assert.equal(called('I01'),0);assert.equal(called('L04')+called('L05'),0);sane();
 });
 test('금액만 바뀌어도 일반 수정은 최신 관측값 기반 비교를 요청',async()=>{
   const url='https://kmong.com/gig/1003605', before=structuredClone(FULL), after=structuredClone(FULL);
   before.lesson.packages[0].pricing.amount=50000;after.lesson.packages[0].pricing.amount=55000;
   const obs={...observed(),registration_status:{state:'present',value:'승인 전',observed_at:'2026-12-28T00:00:00Z'},review:{state:'unsupported'}};
   await open([lesson(1,{latest:after,applied:[{platform_id:1,url,content:before}],observations:[{platform_id:1,url,...obs}]})],{1:[{url,title:'시험 임시등록물',observation:obs}]});
   t.server.state.works.platformFields[url]=[{field_id:KMONG_PRICE_FIELD,state:'present',value:[50000],observed_at:'2026-12-29T01:00:00Z'}];
   t.server.state.works.prep.forced={1:{target_url:url,update_status:'ready',executable:true,inputs:[{field_id:KMONG_PRICE_FIELD,label:'금액',value:[55000]}],missing:[],errors:[],changes:[{field_id:KMONG_PRICE_FIELD,label:'금액',before:[50000],after:[55000]}],effects:['EXTERNAL_UPDATE']}};
   await click('수정','.pick .listing');await until('editor',async()=>(await at()).endsWith(uuid(1)));await seen('.ed-section');await click('플랫폼 선택','.app-foot');await main(/수정할 플랫폼 고르기/);
   await click('1곳 준비 검사','.app-foot');await until('W01',async()=>called('W01')===1);
   assert.deepEqual(sent('W01'),[{operation:'UPDATE',targets:[{lesson_id:uuid(1),platform_id:1,observation_work_id:101}]}]);sane();
 });
 test('프람피 수정은 정확한 대상 W02 종료 번호를 W01에 전달',async()=>{
   const platform={platform_id:4,name:'프람피',operations:{...SUPPORTED}};t.server.state.platforms.push(platform);
   try{
     const url='https://prompie.com/partners/profile/me/lesson/eiexmxr/',a=structuredClone(FULL),o=observed();
     await start('#/settings',{lessons:[lesson(1,{latest:a,applied:[{platform_id:4,url,content:a}],observations:[{platform_id:4,url,...o}]})]});await seen('.switch');
     t.server.state.works.listings[4]=[{url,title:'프람피 시험',observation:o}];
     await page.run(()=>{sessionStorage.setItem('cju.lookup-auth.4','confirmed');location.hash='#/platforms/4';});await main(/방금 조회한 결과/);
     await click('수정','.pick .listing');await until('editor',async()=>(await at()).endsWith(uuid(1)));await seen('.ed-section');await click('플랫폼 선택','.app-foot');await main(/수정할 플랫폼 고르기/);
     await click('1곳 준비 검사','.app-foot');await until('W01',async()=>called('W01')===1);
     assert.deepEqual(sent('W02'),[{targets:[{platform_id:4}],allow_login:false},{targets:[{platform_id:4,lesson_id:uuid(1)}],allow_login:false}]);assert.deepEqual(sent('W01'),[{operation:'UPDATE',targets:[{lesson_id:uuid(1),platform_id:4,observation_work_id:101}]}]);sane();
   }finally{t.server.state.platforms.pop();}
 });

 test('불러오기 이중 클릭과 응답 유실: 새로고침 자동 재전송 없음, 같은 요청으로 확인',async()=>{
   await open();const n=t.server.state.lessons.length;t.server.fail('I01','after','drop');
   await page.run(()=>{const b=[...document.querySelectorAll('.pick .listing:first-child button')].find(x=>x.textContent==='불러오기');b.click();b.click();});await seen('dialog');assert.equal(await count('dialog'),1);await click('불러오기','dialog');
   await until('unknown',async()=>/처리됐는지 확인하지 못했습니다/.test(await text('dialog')));
   assert.equal(called('I01'),1);page.errors.length=0;
   await click('닫기','dialog');await page.go(t.server.origin+'/?card-reload#/platforms/1');
   await main(/접수됐는지 확인하지 못했습니다/);assert.equal(called('I01'),1);
   await click('현재 상태 확인');await until('confirm dialog',async()=>/처리됐는지/.test(await text('dialog')));
   await click('현재 상태 확인','dialog');await main(/새 레슨 편집본을 만들었습니다/);
   assert.equal(called('I01'),2);assert.deepEqual(sent('I01')[0],sent('I01')[1]);
   assert.equal(t.server.state.lessons.length,n+1);sane();
 });

 test('게시글형 플랫폼은 조회가 가능해도 역변환 불러오기를 요청하지 않는다',async()=>{
   const board={platform_id:4,name:'힙합LE',operations:{...SUPPORTED,IMPORT:'unsupported'}};t.server.state.platforms.push(board);
   try{await start('#/settings',{lessons:[]});
     t.server.state.works.listings[4]=[{url:'https://hiphople.com/lesson/123',title:'게시글 시험',observation:observed()}];
     await page.run(()=>{sessionStorage.setItem('cju.lookup-auth.4','confirmed');location.hash='#/platforms/4';});
     await main(/힙합LE/);assert.equal(called('W02'),0);await click('다시 조회','.app-foot');await seen('.pick .listing');
     const b=await page.run(()=>[...document.querySelectorAll('.pick .listing button')].find(x=>x.textContent==='불러오기').disabled);
     assert.equal(b,true);assert.equal(called('I01'),0);sane();
   }finally{t.server.state.platforms.pop();}
 });

 test('플랫폼 진입 시 실제 상태를 조회하고 로그인 상태가 있어도 임의 팝업 없음',async()=>{
   await open();assert.deepEqual(sent('W02'),[{targets:[{platform_id:1}],allow_login:false}]);assert.equal(await count('.modal--login'),0);assert.doesNotMatch(await text('.app-main'),/로그인 하기/);sane();
 });
 test('인증 만료는 로그인 하기만 표시, 클릭하기 전 viewer 없음, 명시 클릭은 로그인 창 열기',async()=>{
   for(const p of t.server.state.platforms)p.operations={...SUPPORTED};
   await start('#/settings',{lessons:sampleLessons()});const works=t.server.state.works;works.listings=sampleListings();works.hold='login';
   await page.run(()=>{sessionStorage.setItem('cju.lookup-auth.1','confirmed');location.hash='#/platforms/1';});
   await main(/로그인이 필요합니다/);assert.equal(await count('.modal--login'),0);assert.equal(await count('.listing'),0);assert.deepEqual(sent('W02'),[{targets:[{platform_id:1}],allow_login:false}]);
   await click('로그인 하기');await seen('.modal--login');assert.deepEqual(sent('W02'),[{targets:[{platform_id:1}],allow_login:false},{targets:[{platform_id:1}]}]);
   works.hold=null;await click('지금 상태 확인','dialog');await main(/방금 조회한 결과/);assert.equal(await count('.modal--login'),0);sane();
 });
 test('접근 차단은 로그인 필요로 둔갑하지 않고 재진입 자동 재요청 없음',async()=>{
   for(const p of t.server.state.platforms)p.operations={...SUPPORTED};
   await start('#/settings',{lessons:sampleLessons()});t.server.state.works.readErrors[1]={code:'OBSERVATION_UNKNOWN',reason_code:'http_429',message:'외부 플랫폼 요청 제한'};
   await page.run(()=>{location.hash='#/platforms/1';});await main(/요청 제한/);assert.equal(called('W02'),1);assert.equal(await count('.modal--login'),0);assert.doesNotMatch(await text('.app-main'),/로그인 하기/);
   await page.run(()=>{location.hash='#/platforms';});await until('overview',async()=>(await at()).endsWith('#/platforms'));
   await page.run(()=>{location.hash='#/platforms/1';});await main(/요청 제한/);assert.equal(called('W02'),1);sane();
 });

});

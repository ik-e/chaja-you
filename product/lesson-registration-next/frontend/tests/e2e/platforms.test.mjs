import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { SUPPORTED, applied, lesson, observed, sampleLessons, sampleListings, short, urlAt, uuid, watch } from '../support/sample-lessons.mjs';

const PRESENT = (value, more) => ({ state: 'present', value, observed_at: '2026-12-20T09:00:00Z', ...more });
appSuite('I3 플랫폼: 등록물과 인증 확인', (t, {page,count,text,until,seen,at,start,called,lowContrast}) => {
 const works=()=>t.server.state.works, sent=id=>t.server.calls.filter(c=>c.id===id).map(c=>JSON.parse(c.body));
 const press=(label,inside='#root')=>page.run((l,s)=>{const e=[...document.querySelectorAll(s+' button,'+s+' a')].find(x=>x.checkVisibility()&&(x.textContent.trim()===l||x.getAttribute('aria-label')===l));if(!e||e.disabled)throw Error('버튼 없음/비활성: '+l);e.click();},label,inside);
 const main=re=>until(String(re),async()=>re.test(await text('.app-main')));
 const clean=()=>{assert.deepEqual(page.errors,[]);assert.deepEqual(t.server.contractErrors,[]);};
 async function setup({lessons=sampleLessons(),ready=SUPPORTED,size=[1440,900],configure=()=>{}}={}){
   for(const p of t.server.state.platforms)p.operations={...ready};
   await start('#/settings',{lessons,size});
   // Wait for authenticated settings to finish mounting before changing the route.
   await seen('.switch');
   works().listings=sampleListings();configure(works());
 }
 async function enter(id=1){const old=called('P01');await page.run(id=>location.hash=id===null?'#/platforms':'#/platforms/'+id,id);await until('platform loaded',async()=>called('P01')>old);await seen('.platform-list');}
 const lookup=platform_id=>({targets:[{platform_id}],allow_login:false});
 async function fresh(opts={},id=1){await setup(opts);await enter(id);await main(/방금 조회한 결과/);}
 async function login(opts={}){await setup({...opts,configure:w=>{w.hold='login';opts.configure?.(w);}});await enter(1);await main(/로그인이 필요합니다/);assert.equal(await count('.modal--login iframe'),0);await press('로그인 하기');await seen('.modal--login iframe');}
 test('플랫폼별 카드와 상태, 실제 승인 전/판매중 링크, 확인 시각을 구분한다',async()=>{
   const d='https://kmong.com/gig/1003605',a='https://kmong.com/gig/775029';
   const obs=status=>observed('2026-12-20T09:00:00Z',{registration_status:PRESENT(status),review:{state:'unsupported'}});
   const lessons=[lesson(1,{latest:short('레슨 1'),applied:[{platform_id:1,url:d,content:short('임시등록물')}]}),lesson(2,{latest:short('레슨 2'),applied:[{platform_id:1,url:a,content:short('공개 등록물')}]})];
   await fresh({lessons,configure:w=>w.listings[1]=[{url:d,title:'임시등록물',observation:obs('승인 전')},{url:a,title:'공개 등록물',observation:obs('판매중')}]});
   const rows=await page.run(()=>[...document.querySelectorAll('.pick .listing')].map(card=>({title:card.innerText,href:card.querySelector('a[target]')?.href,rel:card.querySelector('a[target]')?.rel})));
   assert.match(rows[0].title,/레슨 1[\s\S]*승인 전/);assert.equal(rows[0].href,'https://kmong.com/my-gigs/edit/1003605');assert.equal(rows[1].href,a);assert.match(rows[1].title,/승인됨/);assert.ok(rows.every(x=>x.rel==='noopener noreferrer'));
   assert.deepEqual(sent('W02'),[lookup(1)]);assert.deepEqual(await lowContrast(),[]);clean();
 });
 test('플랫폼 전체 화면 진입은 조회하지 않는다. 지정 플랫폼 선택에만 조회 한 번',async()=>{
   await setup({lessons:[]});await enter(null);assert.equal(called('W02'),0);assert.doesNotMatch(await text('.app-main'),/등록물이 없음/);
   await press('크몽','.panel--left');await main(/방금 조회한 결과/);assert.deepEqual(sent('W02'),[lookup(1)]);
   await press('크몽','.panel--left');assert.equal(called('W02'),1);clean();
 });
 test('확인되지 않은 플랫폼과 read 미지원은 조회하지 않는다',async()=>{
   await setup({ready:{...SUPPORTED,READ:'unverified'}});await enter(1);await main(/조회를 지원하는지 확인 전/);assert.equal(called('W02'),0);
   assert.equal(await page.run(()=>document.querySelector('.platform-login-actions button').disabled),true);
   await enter(99);await main(/플랫폼을 찾을 수 없습니다/);assert.equal(called('W02'),0);clean();
 });
 test('목록 조회는 상세를 포함하지 않고 이전 누락 등록물을 삭제로 판단하지 않는다',async()=>{
   await fresh({configure:w=>w.missing.add(urlAt(1,1))});
   assert.deepEqual(sent('W02'),[lookup(1)]);await main(/이번 목록에서 확인하지 못한 연결된 등록물/);
   const omitted=await page.run(()=>[...document.querySelectorAll('.platform-stage > .listing')].filter(e=>e.checkVisibility()).map(e=>e.innerText).join(' '));
   assert.match(omitted,/이전 확인 내용/);assert.doesNotMatch(omitted,/외부 등록물 없음/);assert.match(await text('.panel--left'),/일부 등록물 미확인/);clean();
 });
 test('외부 삭제 목록 누락은 연결을 유지하고 명시적 대상 재조회만 정리한다',async()=>{
   const target=urlAt(1,1), source=short('source stays'), draft=short('draft stays');
   await fresh({lessons:[lesson(1,{latest:source,draft,applied:[applied(1,short('applied'))]})],configure:w=>{w.missing.add(target);w.reconciledAbsence.add(target);}});
   await main(/이번 목록에서 확인하지 못한 연결된 등록물/);
   assert.deepEqual(sent('W02'),[lookup(1)]);assert.equal(t.server.state.lessons[0].applied.length,1);
   await press('다시 조회','.platform-stage > .listing');
   await main(/외부 등록물이 삭제되어 연결을 정리했습니다/);
   assert.equal(sent('W02').length,2);assert.deepEqual(sent('W02')[1].targets,[{platform_id:1,lesson_id:uuid(1)}]);
   assert.equal(t.server.state.lessons[0].applied,null);
   assert.deepEqual(t.server.state.lessons[0].latest,source);assert.deepEqual(t.server.state.lessons[0].draft,draft);
   assert.equal(called('W03'),0);clean();
 });
 test('한 레슨에 같은 플랫폼 연결 두 건이면 수정/삭제 불가, 전체 목록은 조회 가능',async()=>{
   await fresh({lessons:[lesson(1,{latest:short('a'),applied:[applied(1,short('a')),applied(1,short('b'),2)]})]});
   assert.deepEqual(sent('W02'),[lookup(1)]);
   assert.equal(await page.run(()=>[...document.querySelectorAll('.listing')].filter(c=>c.checkVisibility()&&c.querySelector('.listing__actions > a[href^="#/lessons/"]')).every(c=>[...c.querySelectorAll('button')].filter(b=>['수정','외부 등록물 삭제'].includes(b.textContent)).every(b=>b.disabled))),true); clean();
 });
 test('정상 빈 목록과 조회 실패를 분리하여 플랫폼 이동 후 유지',async()=>{
   await setup({configure:w=>{w.readErrors[3]='OBSERVATION_UNKNOWN';}});await enter(3);await main(/조회를 끝내지 못했습니다/);
   assert.match(await text('.platform-item:has(a[href="#/platforms/3"])'),/조회 실패/);
   await enter(1);await main(/방금 조회한 결과/);assert.match(await text('.platform-item:has(a[href="#/platforms/3"])'),/조회 실패/);
   works().readErrors={};works().listings[3]=[];await enter(3);await main(/등록물을 찾지 못했습니다/);assert.match(await text('.platform-item:has(a[href="#/platforms/3"])'),/조회 결과 등록물 없음/);clean();
 });
 for(const code of [403,429])test('HTTP '+code+' 문제는 인증 상태 성공/필요로 오해하지 않고 자동 재시도 금지',async()=>{
   await setup({configure:w=>{w.readErrors[1]={code:'OBSERVATION_UNKNOWN',reason_code:'http_'+code,message:'접근 제한'};}});await enter(1);await main(code===429?/요청 제한 \(429\)/:/접근 거부 \(403\)/);
   assert.equal(called('W02'),1);assert.equal(await count('.modal--login'),0);assert.doesNotMatch(await text('.app-main'),/로그인 하기/);
   assert.equal(await page.run(()=>sessionStorage.getItem('cju.lookup-auth.1')),null);
   const again=()=>page.run(()=>[...document.querySelectorAll('button')].find(b=>b.textContent==='다시 조회'&&b.checkVisibility())?.disabled);
   assert.equal(await again(),code===429);await enter(null);await enter(1);assert.equal(called('W02'),1);assert.equal(await again(),code===429);clean();
 });
 test('기존 레슨 다시 읽기 실패에도 정상 빈 목록 상태 유지',async()=>{
   await setup({configure:w=>w.listings[3]=[]});await enter(3);await main(/등록물을 찾지 못했습니다/);
   // The first W02 result starts a background L02 refresh. Let it finish before injecting the next failure.
   await until('initial refresh',async()=>called('L02')===2);
   const previousRead=called('L02'),previousLookup=called('W02');
   t.server.fail('L02','before','UNAVAILABLE');await press('다시 조회');
   await until('new lookup and failed refresh received',async()=>called('W02')===previousLookup+1&&called('L02')===previousRead+1);await main(/등록물을 찾지 못했습니다/);assert.match(await text('.platform-item:has(a[href="#/platforms/3"])'),/등록물 없음/);page.errors.length=0;clean();
 });
 test('숨고 연결된 프로필은 레슨으로 이동하고 서버값을 변경하지 않는다',async()=>{
   const url='https://soomgo.com/profile/synthetic-1',v=lesson(88,{latest:{lesson:{title:'차자유 레슨 제목',description:'레슨 설명'},profile:{activity_name:'차자유 활동명',summary:'차자유 프로필 소개'}},applied:[{platform_id:3,url,content:short('숨고 프로필')}]});
   await fresh({lessons:[v],configure:w=>{w.listings[3]=[{url,title:'외부 프로필',observation:observed()}];}},3);
   const before=called('W02');await press('레슨으로 이동','.pick .listing');await until('lesson editor',async()=>(await at()).endsWith(uuid(88)));await seen('.ed-section');
   assert.equal(called('W02'),before);assert.equal(called('I01'),0);assert.equal(called('L05'),0);assert.equal(t.server.state.lessons[0].latest.profile.activity_name,'차자유 활동명');clean();
 });
 test('프람피 연결된 임시 저장본도 레슨으로 이동할 수 있다',async()=>{
   const url='https://prompie.com/partners/profile/me/lesson/synthetic-1/',draft={lesson:{title:'프람피 합성 레슨',packages:[{title:'상품 이름',pricing:{amount:65000,price_time_unit:'PER_CLASS',minutes_per_class:90},participants:{min:1,max:1}}]}};
   t.server.state.platforms.push({platform_id:4,name:'프람피',operations:{...SUPPORTED}});
   try{
     await fresh({lessons:[lesson(89,{draft,applied:[{platform_id:4,url,content:draft}]})],configure:w=>{w.listings[4]=[{url,title:'프람피 합성 레슨',observation:observed()}];}},4);
     const before=called('W02');await press('레슨으로 이동','.pick .listing');await until('editor',async()=>(await at()).endsWith(uuid(89)));await seen('.ed-section');
     assert.equal(called('W02'),before);assert.equal(called('I01'),0);assert.equal(called('L05'),0);assert.equal(t.server.state.lessons[0].latest,null);assert.equal(t.server.state.lessons[0].draft.lesson.packages[0].pricing.amount,65000);clean();
   }finally{t.server.state.platforms.pop();}
 });
 test('숨고 카드는 외부 관측 활동명을 표시',async()=>{
   const url=urlAt(3,1);await fresh({lessons:[lesson(9,{latest:short('차자유 레슨 제목'),applied:[applied(3,short('연결 제목'))]})],configure:w=>w.listings[3]=[{url,title:'합성 공개 프로필 활동명',observation:observed()}]},3);assert.match(await text('.listing h2'),/합성 공개 프로필 활동명/);assert.doesNotMatch(await text('.listing h2'),/차자유 레슨 제목/);clean();
 });
 test('명시적 로그인 창 주소는 저장소로 유출되지 않으며 닫으면 자동 재개하지 않는다',async()=>{
   await login();await main(/남은 시간/);const left=()=>page.run(()=>document.documentElement.outerHTML.includes('mock-grant')||JSON.stringify({...sessionStorage,...localStorage}).includes('mock-grant'));
   assert.equal(await left(),true);assert.doesNotMatch(await page.run(()=>JSON.stringify({...sessionStorage,...localStorage})),/mock-grant/);
   await press('닫기','.modal__foot');await until('주소 제거',async()=>!(await left()));await new Promise(r=>setTimeout(r,1800));assert.equal(await count('.modal--login iframe'),0);await press('로그인 하기');await seen('.modal--login iframe');works().hold=null;await press('지금 상태 확인','.modal--login');await main(/방금 조회한 결과/);assert.equal(called('W02'),2);clean();
 });
 test('로그인 중 W04 503은 뷰어를 닫지 않고 이어간다',async()=>{
   await login();const original=await page.run(()=>document.querySelector('.modal--login iframe').getAttribute('src'));t.server.fail('W04','before','UNAVAILABLE');await press('지금 상태 확인','.modal--login');await main(/로그인 상태를 확인하고 있습니다/);
   assert.equal(await count('.modal--login iframe'),1);assert.equal(await page.run(()=>document.querySelector('.modal--login iframe').getAttribute('src')),original);works().hold=null;await press('지금 상태 확인','.modal--login');await main(/방금 조회한 결과/);assert.equal(called('W02'),2);page.errors.length=0;clean();
 });
 test('다른 플랫폼 로그인 대기 중 같은 브라우저에서 W02를 중복 시작하지 않는다',async()=>{
   await login({lessons:[]});await press('닫기','.modal__foot');await enter(2);await main(/크몽의 로그인 대기 중인 조회가 있습니다/);assert.equal(called('W02'),2);await press('크몽 조회 보기');await main(/크몽 로그인이 필요합니다/);assert.equal(await count('.modal--login iframe'),0);await press('로그인 하기');await seen('.modal--login iframe');works().hold=null;await press('지금 상태 확인','.modal--login');await main(/방금 조회한 결과/);await enter(2);await main(/방금 조회한 결과/);assert.equal(called('W02'),3);clean();
 });
 test('로그인 취소 후 다른 플랫폼 조회 가능하며 중복 업무 없음',async()=>{
   await login({lessons:[]});await press('로그인 취소','.modal__head');await main(/로그인이 필요합니다/);await until('viewer closed',async()=>await count('.modal--login')===0);assert.equal(called('W02_CANCEL'),1);assert.equal(called('W02'),2);await enter(2);await main(/방금 조회한 결과/);assert.equal(called('W02'),3);clean();
 });
 test('진행 중 조회는 다른 탭과 새로고침 후 동일 업무를 이어간다',async()=>{
   await setup({configure:w=>w.hold='running'});await enter(1);await main(/로그인 상태와 등록물을 확인하고 있습니다/);await press('계정','.app-bar');await seen('.switch');const before=called('W04');await new Promise(r=>setTimeout(r,1800));assert.equal(called('W04'),before);await enter(1);await main(/로그인 상태와 등록물을 확인하고 있습니다/);await page.go(t.server.origin+'/?resume#/platforms/1');await main(/로그인 상태와 등록물을 확인하고 있습니다/);works().hold=null;await press('지금 상태 확인');await main(/방금 조회한 결과/);assert.equal(called('W02'),1);clean();
 });
 test('W02 접수 응답 유실은 자동으로 재전송하지 않고 W04 503 정리 중 표시',async()=>{
   await setup();t.server.fail('W02','after','drop');await enter(1);await main(/조회가 시작됐는지 확인하지 못했습니다/);assert.equal(called('W02'),1);page.errors.length=0;
   t.server.fail('W04','before','UNAVAILABLE');await press('다시 조회');await main(/결과를 정리하고 있습니다/);await main(/방금 조회한 결과/);page.errors.length=0;clean();
 });
 test('불러오기 미지원: 버튼 비활성 및 I01 0',async()=>{
   await fresh({ready:{...SUPPORTED,IMPORT:'unsupported'}});assert.match(await text('.pick'),/가져오기를 지원하지 않습니다/);assert.equal(await page.run(()=>[...document.querySelectorAll('.pick .listing button')].filter(b=>b.textContent==='불러오기').every(b=>b.disabled)),true);assert.equal(called('I01'),0);clean();
 });
 test('목록·플랫폼·레슨 정보 실패가 빈 등록물로 표시되지 않는다',async()=>{
   await setup();t.server.fail('L02','before','UNAVAILABLE');await page.run(()=>location.hash='#/platforms/1');await main(/레슨 목록을 불러오지 못했습니다/);await press('다시 조회');await main(/방금 조회한 결과/);page.errors.length=0;
   await enter(null);t.server.fail('P01','before','UNAVAILABLE');await page.run(()=>location.hash='#/platforms/2');await main(/플랫폼 목록을 불러오지 못했습니다/);await press('다시 조회');await main(/방금 조회한 결과/);page.errors.length=0;clean();
 });
 test('작은 화면에서 카드와 버튼이 가로로 넘치지 않고 등록물 상태가 읽힌다',async()=>{
   await setup({size:[360,740]});await enter(null);assert.equal(await count('.app-main'),0);assert.equal(await count('.app-foot'),0);await press('크몽','.panel--left');await main(/방금 조회한 결과/);assert.equal(await page.run(()=>document.documentElement.scrollWidth<=innerWidth),true);assert.deepEqual(await lowContrast(),[]);await press('플랫폼 목록으로');await until('목록',async()=>await count('.app-main')===0);clean();
 });
 test('외부 제목은 문자열이며 HTML을 실행하지 않는다',async()=>{
   await fresh({configure:w=>w.listings[1]=[{url:urlAt(1,11),title:'<img src=x onerror=alert(1)>',observation:observed()}]});await main(/<img src=x onerror=alert\(1\)>/);assert.equal(await count('.pick img'),0);clean();
 });
});


import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { FULL, lesson, uuid } from '../support/sample-lessons.mjs';
const field=path=>'[data-field="'+path+'"]';
const input=path=>field(path)+' input';
appSuite('Expanded lesson form', (t,{page,start,seen,until,type,called,count,text})=>{
 const press=(label,selector='#root')=>page.run((l,s)=>{const e=[...document.querySelectorAll(s+' button')].find(n=>n.checkVisibility()&&(n.textContent.trim()===l||n.getAttribute('aria-label')===l));if(!e)throw new Error(l+' not visible in '+s);e.click()},label,selector);
 const choose=async(path,value)=>page.run((sel,v)=>{const node=document.querySelector(sel+' select');if(!node)throw new Error(sel);node.value=v;node.dispatchEvent(new Event('change',{bubbles:true}));},field(path),value);
 const openProfile=()=>page.run(()=>document.querySelectorAll('.ed-section')[2].open=true);
 const openKmong=()=>page.run(()=>[...document.querySelectorAll('.ed-subsection')].find(d=>d.querySelector('summary').textContent.includes('크몽 추가 조건')).open=true);
 const clean=()=>{assert.deepEqual(t.server.contractErrors,[]);assert.deepEqual(page.errors,[])};
 test('입력란 hover·focus에서 설명과 플랫폼별 안내를 보이며 저장 자체를 막지 않는다',async()=>{
   await start('#/lessons/new',{lessons:1});await seen('.ed-section');
   const hint=async(path)=>{const host=field(path),selector=host+' .lesson-field-help';const b=await page.box(host+' :is(input,textarea,select,button)');await page.move(b.x+b.w/2,b.y+b.h/2);await seen(selector);return text(selector+' .platform-requirement');};
   assert.equal(await count('.lesson-field-help'),0);
   await hint('lesson.title'); assert.match(await text(field('lesson.title')+' .lesson-field-help'),/수강생이 레슨을 알아볼 수 있는 제목/);
   await page.key('Escape'); assert.equal(await count('.lesson-field-help'),0);
   await page.run(s=>document.querySelector(s).focus(),input('lesson.title')); await seen(field('lesson.title')+' .lesson-field-help');
   assert.match(await page.run(s=>document.querySelector(s).getAttribute('aria-describedby'),input('lesson.title')),/lesson-help-/);
   await page.key('Escape');
   assert.match(await hint('lesson.subject'),/조건부: 크몽 · 프람피\(서비스\)/);
   await hint('lesson.description');assert.deepEqual(await page.run(()=>[...document.querySelectorAll('[data-field="lesson.description"] .platform-requirement .help-value-line')].map(x=>x.textContent)),['필수: 숨고(견적) · 크몽 · 힙합플레이야','선택: 프람피(서비스 소개)']);
   assert.equal(await page.run(()=>getComputedStyle(document.querySelector('[data-field="lesson.description"] .field-help-row')).display),'grid');
   assert.ok(await page.run(()=>document.querySelector('[data-field="lesson.platformSource.kmong.service_process"] textarea')!==null));
   assert.deepEqual(await page.run(()=>[...document.querySelectorAll('[data-material-purpose] input[type="file"]')].map(x=>x.accept)),['image/png,image/jpeg','image/png,image/jpeg','video/mp4']);
   assert.doesNotMatch(await hint('lesson.description'),/뮬|힙합LE/);
   await openKmong();assert.equal(await hint('packages.0.workDays'),'필수: 크몽');
   assert.equal(await hint('packages.0.revisionCount'),'필수: 크몽');
   const cover='[data-material-purpose="cover_image"] .file-drop';await page.run(s=>document.querySelector(s).scrollIntoView({block:'center',behavior:'instant'}),cover);const b=await page.box(cover);await page.move(b.x+b.w/2,b.y+b.h/2);assert.equal(await page.run((s,x,y)=>document.querySelector(s).contains(document.elementFromPoint(x,y)),cover,b.x+b.w/2,b.y+b.h/2),true);await seen(cover+' .lesson-field-help');assert.match(await text(cover+' .platform-requirement'),/필수: 크몽/);
   await type(input('lesson.title'),'안내 검증');await press('저장');await until('L01',async()=>called('L01')===1);clean();
 });
 test('전체 입력 컨트롤의 도움말은 같은 세 분류와 근거 있는 형식으로 구성한다',async(ctx)=>{
   const full=structuredClone(FULL);full.profile.public_links=[{kind:'HOMEPAGE',url:'https://example.com'}];full.lesson.platform_source={kmong:{common_preparation:'준비 안내',service_process:'수업 절차',common_curriculum:['공통 과정']}};
   await start('#/lessons/'+uuid(1),{lessons:[lesson(1,{latest:full})]});await seen('.ed-section');
   await page.run(()=>document.querySelectorAll('.app-main details').forEach(d=>d.open=true));
   await page.run(()=>{const b=[...document.querySelectorAll('button[data-editor-add]')].find(e=>e.dataset.editorAdd==='packages.0:times');b.click();});
   await page.run(()=>document.querySelectorAll('.app-main details').forEach(d=>d.open=true));
   const scan=await page.run(()=>{
     const all=[...document.querySelectorAll('.app-main :is(input:not([type=hidden]):not([type=file]),select,textarea,.ui-choice)')].filter(e=>e.checkVisibility()||e.disabled);
     const missing=all.filter(e=>!e.getAttribute('aria-describedby')?.split(' ').some(id=>document.getElementById(id)?.classList.contains('lesson-field-help'))).map(e=>e.getAttribute('aria-label')??e.closest('[data-field]')?.dataset.field??e.outerHTML.slice(0,120));
     const hints=[...document.querySelectorAll('.app-main .lesson-field-help')];const malformed=hints.filter(h=>JSON.stringify([...h.querySelectorAll('[data-help-kind]')].map(e=>e.dataset.helpKind))!==JSON.stringify(['description','requirement','format'])||[...h.querySelectorAll('[data-help-kind] > span')].some(e=>!e.textContent.trim())).map(h=>h.id);
     return {controls:all.length,help:hints.length,missing,malformed};
   });
   ctx.diagnostic(JSON.stringify(scan));assert.ok(scan.controls>=45&&scan.help>=45,JSON.stringify(scan));assert.deepEqual(scan.missing,[]);assert.deepEqual(scan.malformed,[]);assert.doesNotMatch(await page.run(()=>[...document.querySelectorAll('.lesson-field-help .platform-requirement')].map(x=>x.textContent).join(' ')),/필수·조건부 없음|사용처 미확인/);
   const help=path=>page.run(p=>document.querySelector(`[data-field="${p}"] > .lesson-field-help`).textContent,path);
   assert.match(await help('lesson.description'),/공통 권장: 100~1,000자/);assert.match(await help('lesson.description'),/모든 상품에 공통/);assert.match(await help('packages.0.description'),/이 상품에서만/);assert.doesNotMatch(await help('packages.0.description'),/10,000자/);assert.match(await help('packages.0.minutes'),/크몽: 30~540분.*프람피: 15\/30\/45/);assert.match(await help('profile.activity_name'),/숨고 프로필: 1~30자/);assert.match(await help('lesson.keywords'),/키워드당 20자 이하/);
   assert.doesNotMatch(await page.run(()=>[...document.querySelectorAll('.lesson-field-help')].map(h=>h.textContent).join(' ')),/준비 검사|검사합니다|로그인·인증 정보 없는/);clean();
 });
 test('좁은 화면에서도 입력 도움말은 화면 밖으로 나가지 않고 레이아웃을 바꾸지 않는다',async()=>{
   for(const width of [360,860,1440]){
     await start('#/lessons/new',{lessons:1,size:[width,740]});await seen('.ed-section');
     const selector=input('lesson.title'), host=field('lesson.title'), tooltip=host+' .lesson-field-help';
     await page.run(s=>document.querySelector(s).scrollIntoView({block:'center',behavior:'instant'}),selector);
     const before=await page.run(s=>({height:document.querySelector(s).getBoundingClientRect().height,scroll:document.documentElement.scrollHeight}),host);
     await page.click(selector);await seen(tooltip);
     const check=await page.run((h,t)=>{const r=document.querySelector(t).getBoundingClientRect();return {height:document.querySelector(h).getBoundingClientRect().height,scroll:document.documentElement.scrollHeight,inBounds:r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight};},host,tooltip);
     assert.deepEqual({height:check.height,scroll:check.scroll},before);assert.equal(check.inBounds,true);
     await page.key('Escape');assert.equal(await count('.lesson-field-help'),0);
   }
 });
 test('신규 레슨 UI에서 확장 typed 계약을 저장·재조회·다시 저장한다',async()=>{
   await start('#/lessons/new',{lessons:1});await seen('.ed-section');
   await type(input('lesson.title'),'테스트 레슨');await choose('lesson.subject','랩');await press('보컬',field('lesson.keywords'));
   await press('취미',field('packages.0.purposes'));await press('공연',field('packages.0.purposes'));await press('초급',field('packages.0.levels'));
   await press('별도',field('packages.0.classroomIncluded'));await press('포함',field('packages.0.materialsIncluded'));
   assert.equal(await page.run(()=>[...document.querySelectorAll('.ed-subsection')].find(d=>d.querySelector('summary').textContent.includes('크몽 추가 조건')).open),false);
   await openKmong();await type(input('packages.0.workDays'),'30');await type(input('packages.0.revisionCount'),'0');
   await openProfile();await press('＋ 공개 링크 추가');await choose('publicLinks.0.kind','HOMEPAGE');await type(input('publicLinks.0.url'),'https://example.test/lesson');
   await press('저장');await until('L01',async()=>called('L01')===1&&t.server.state.lessons.length===2);
   const row=t.server.state.lessons.at(-1);
   const expected={lesson:{title:'테스트 레슨',subject:'랩',keywords:['보컬'],packages:[{participants:{purposes:['취미','공연'],levels:['초급']},pricing:{classroom_included:false,materials_included:true},platform_options:{kmong:{work_days:30,revision_count:0}}}]},profile:{public_links:[{kind:'HOMEPAGE',url:'https://example.test/lesson'}]}};
   assert.deepEqual(row.latest,expected);
   await page.go(t.server.origin+'/?schema-check#/lessons/'+row.lesson_id);await seen('.ed-section');
   await openKmong();assert.equal(await page.run(s=>document.querySelector(s).value,input('packages.0.revisionCount')),'0');
   assert.equal(await page.run(s=>document.querySelector(s+' button[aria-pressed=true]').textContent,field('packages.0.classroomIncluded')),'별도');
   await press('별도',field('packages.0.classroomIncluded')); // deselect: omit, not false
   await type(input('lesson.title'),'테스트 레슨 수정');await press('임시저장');await until('L04',async()=>called('L04')===1&&Boolean(row.draft));
   assert.equal(row.draft.lesson.packages[0].pricing.classroom_included,undefined);assert.equal(row.draft.lesson.packages[0].pricing.materials_included,true);
   await press('저장');await until('L05',async()=>called('L05')===1&&row.latest.lesson.title==='테스트 레슨 수정');
   assert.equal(row.latest.lesson.packages[0].pricing.classroom_included,undefined);assert.equal(row.latest.lesson.packages[0].platform_options.kmong.revision_count,0);clean();
 });
 test('기존 임의 항목·프람피 원본·다른 snapshot과 배열 자료 연결을 그대로 보존한다',async()=>{
   const source={prompie:{'PROMPIE-P18-F01':'원본','PROMPIE-P18-F02':'설명','PROMPIE-P18-F03':'음악','PROMPIE-P18-F04':'랩','PROMPIE-P18-F05':'수업 설명','PROMPIE-P18-F06':'private','PROMPIE-P18-F10':'조건','PROMPIE-P18-F07':['공연'],'PROMPIE-P18-F08':'초급','PROMPIE-P18-F11':['월'],'PROMPIE-P18-F12':['저녁']}};
   const content={lesson:{title:'기존 레슨',subject:'피아노',keywords:['기존 태그'],platform_source:source,packages:[{participants:{purposes:['기존 목적'],levels:['기존 수준']},pricing:{note:'원래 조건',materials_included:false},platform_options:{kmong:{revision_count:0}}}]},profile:{headline:'원래 소개',public_links:[{kind:'BLOG',url:'https://example.test/blog'},{kind:'SOUNDCLOUD',url:'https://soundcloud.com/example'}]}};
   const materials=[{url:'https://outside.mock.example/legacy.png',targets:['/latest/profile/public_links/0','/latest/profile/public_links/1','/draft/profile/public_links/0']}];
   await start('#/lessons/'+uuid(9),{lessons:[lesson(9,{latest:content,draft:content,materials})]});await seen('.ed-section');
   assert.match(await text(field('packages.0.purposes')),/기존 목적/);assert.match(await text(field('packages.0.levels')),/기존 수준/);assert.match(await text('.ed-section'),/프람피에서 확인한 원본/);
   await openProfile();await press('공개 링크 1 삭제');await type(input('lesson.title'),'수정 제목');await press('저장');
   await until('save',async()=>called('L05')===1&&t.server.state.lessons[0].latest.lesson.title==='수정 제목');
   const row=t.server.state.lessons[0];assert.deepEqual(row.latest.lesson.platform_source,source);assert.deepEqual(row.latest.lesson.packages,content.lesson.packages);assert.deepEqual(row.latest.lesson.keywords,content.lesson.keywords);
   assert.deepEqual(row.latest.profile,{headline:'원래 소개',public_links:[content.profile.public_links[1]]});assert.deepEqual(row.draft,content);
   assert.deepEqual([...row.materials[0].targets].sort(),['/draft/profile/public_links/0','/latest/profile/public_links/0'].sort());clean();
 });
 test('공개 링크를 모두 삭제하면 기존 설명을 유지하고 명시 빈 배열을 저장한다',async()=>{
   const content={lesson:{title:'테스트'},profile:{description:'홈페이지 https://example.test/old',public_links:[{kind:'HOMEPAGE',url:'https://example.test/old'}]}};
   await start('#/lessons/'+uuid(9),{lessons:[lesson(9,{latest:content})]});await seen('.ed-section');await openProfile();await press('공개 링크 1 삭제');await press('저장');await until('save clear',async()=>called('L05')===1&&t.server.state.lessons[0].latest.profile.public_links?.length===0);
   assert.deepEqual(t.server.state.lessons[0].latest,{...content,profile:{...content.profile,public_links:[]}});clean();
 });
 test('유형 중복 및 비밀 쿼리 URL/범위 밖 정수는 저장을 차단하고 오류 칸을 연다',async()=>{
   await start('#/lessons/new',{lessons:1});await seen('.ed-section');await type(input('lesson.title'),'테스트');await openKmong();await type(input('packages.0.workDays'),'91');await type(input('packages.0.revisionCount'),'16');
   await openProfile();await press('＋ 공개 링크 추가');await choose('publicLinks.0.kind','BLOG');await type(input('publicLinks.0.url'),'https://example.test/?token=secret');
   await press('＋ 공개 링크 추가');await choose('publicLinks.1.kind','BLOG');await type(input('publicLinks.1.url'),'https://example.test/other');
   await press('저장');assert.equal(called('L01'),0);assert.match(await text(field('packages.0.workDays')+' .ui-field__error'),/1~90/);
   assert.match(await text(field('packages.0.revisionCount')+' .ui-field__error'),/0~15/);
   assert.match(await text(field('publicLinks.0.url')+' .ui-field__error'),/인증 정보 없는/);assert.match(await text(field('publicLinks.1.kind')+' .ui-field__error'),/이미 추가/);
   clean();
 });
 test('크몽 공통 관측값이 별도 입력 영역에 있으며 상품 수정 후에도 정확히 저장된다',async()=>{
   const source={kmong:{service_process:'1. 상담\n\n2. 피드백',common_curriculum:['회차 1\n리듬','회차 2\n녹음'],common_preparation:'준비물 안내',public_location:['오프라인','서울대']}};
   const content={lesson:{title:'가져온 레슨',platform_source:source,packages:[{title:'첫 상품'},{title:'둘째 상품'}]}};
   await start('#/lessons/'+uuid(10),{lessons:[lesson(10,{latest:content})]});await seen('.ed-section');
   const procedure=field('lesson.platformSource.kmong.service_process')+' textarea';
   assert.equal(await page.run(s=>document.querySelector(s).value,procedure),source.kmong.service_process);
   assert.match(await text('[aria-label="크몽에서 불러온 공통 정보"]'),/서울대/);
   await type(procedure,'수정한 절차\n원문 보존');
   await press('저장');await until('edited common source stored',async()=>called('L05')===1&&t.server.state.lessons[0].latest.lesson.platform_source.kmong.service_process==='수정한 절차\n원문 보존');
   const row=t.server.state.lessons[0];
   assert.deepEqual(row.latest.lesson.platform_source,{kmong:{...source.kmong,service_process:'수정한 절차\n원문 보존'}});
   assert.deepEqual(row.latest.lesson.packages,content.lesson.packages);
   await page.go(t.server.origin+'/?kmong-source-check#/lessons/'+row.lesson_id);await seen('.ed-section');
   assert.equal(await page.run(s=>document.querySelector(s).value,procedure),'수정한 절차\n원문 보존');
   clean();
 });
});

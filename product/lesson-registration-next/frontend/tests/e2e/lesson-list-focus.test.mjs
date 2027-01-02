import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { FULL,lesson,uuid } from '../support/sample-lessons.mjs';
const field=p=>'[data-field="'+p+'"]';
appSuite('Lesson UI independent lists', (t,{page,start,seen,text,until,type,called})=>{
 const press=(label,where='#root')=>page.run((l,s)=>{const e=[...document.querySelectorAll(s+' button')].find(x=>x.checkVisibility()&&(x.textContent.trim()===l||x.getAttribute('aria-label')===l));if(!e)throw Error(l);e.scrollIntoView({block:'nearest'});e.focus({preventScroll:true});const y=e.getBoundingClientRect().top;e.click();return y},label,where);
 const open=async(size=[1280,800])=>{await start('#/lessons/'+uuid(1),{lessons:[lesson(1,{latest:FULL})],size});await seen('.ed-section');await page.run(()=>document.querySelectorAll('.ed-section').forEach(d=>d.open=true));};
 const current=()=>page.run(()=>{const a=document.activeElement,r=a.getBoundingClientRect();return {tag:a.tagName,field:a.closest('[data-field]')?.dataset.field,pack:a.closest('.ed-pack')?.getAttribute('aria-label'),text:a.textContent?.trim(),aria:a.getAttribute('aria-label'),editorAdd:a.dataset.editorAdd,y:r.top,bottom:r.bottom,scroll:window.scrollY,h:window.innerHeight,header:document.querySelector('.app-bar').getBoundingClientRect().bottom,footer:document.querySelector('.app-foot').getBoundingClientRect().top}});
 const visible=c=>assert.ok(c.y>=Math.max(0,c.header)-1&&c.bottom<=Math.min(c.h,c.footer)+1,JSON.stringify(c));
 const clean=()=>{assert.deepEqual(t.server.contractErrors,[]);assert.deepEqual(page.errors,[])};
 test('정상 준비물 입력 두 번째부터도 빨강 오류가 없어야 한다',async()=>{
   await open(); const prep=field('packages.0.preparations');
   await press('준비 내용 추가',prep);await page.send('Input.insertText',{text:'새 준비물 첫째'});await page.key('Enter');await page.key('Escape');
   await press('준비 내용 추가',prep);await page.send('Input.insertText',{text:'정상 준비물 둘째'});
   assert.equal(await text(prep+' .ui-field__error'),'');
   await page.key('Enter');await page.key('Escape');assert.equal(await text(prep+' .ui-field__error'),'');clean();
 });
 test('실제 준비물 중복·공백·저장 미완료는 빨강, 고친 뒤 중립',async()=>{
   await open();const prep=field('packages.0.preparations');await press('준비 내용 추가',prep);await page.send('Input.insertText',{text:'테스트 준비물'});await page.key('Enter');await page.key('Escape');
   await press('준비 내용 추가',prep);await page.send('Input.insertText',{text:'테스트 준비물'});await page.key('Enter');assert.match(await text(prep+' .ui-field__error'),/이미 넣은/);
   await page.key('Escape');await press('준비 내용 추가',prep);await page.send('Input.insertText',{text:'   '});await page.key('Enter');assert.match(await text(prep+' .ui-field__error'),/공백/);
   await page.key('Escape');await press('준비 내용 추가',prep);await page.send('Input.insertText',{text:'미완료 준비물'});
   assert.equal(await text(prep+' .ui-field__error'),'');
   await page.run(()=>[...document.querySelectorAll('.app-foot button')].find(b=>b.textContent.trim()==='저장').click());
   await until('저장 미완료 경고',async()=>/추가하거나 지워/.test(await text(prep+' .ui-field__error')));assert.equal(called('L05'),0);
   await page.key('Escape');assert.equal(await text(prep+' .ui-field__error'),'');clean();
 });
 test('장소와 가능 시간은 별도 목록에 표시되어야 한다',async()=>{
   await open();assert.equal(await page.run(()=>document.querySelectorAll('[data-schedule-list]').length),4);clean();
 });
 test('상품 삭제 후 옆 상품 헤더가 현재 위치를 유지하고 접혀 있던 상품을 강제로 열지 않는다',async()=>{
   await open();await press('＋ 상품 추가');await type(field('packages.2.title')+' input','셋째');
   await page.run(()=>document.querySelectorAll('.ed-pack > details.ed-more')[1].open=false);
   await press('상품 1 삭제');await seen('dialog');await press('상품 삭제','dialog');
   await until('상품 삭제',async()=>await page.run(()=>document.querySelectorAll('.ed-pack').length===2));
   const c=await current();assert.equal(c.pack,'상품 1');assert.equal(c.field,'packages');assert.equal(c.tag,'SUMMARY');assert.equal(await page.run(()=>document.querySelectorAll('.ed-pack > details.ed-more')[0].open),false);clean();
 });
 test('desktop/mobile 상품 추가·첫/중간/끝 삭제마다 인접 헤더 또는 추가 버튼, 화면 안 위치',async()=>{
   for(const size of [[1280,800],[390,760]]){
     for(const at of [0,1,2]){
       const content={...FULL,lesson:{...FULL.lesson,packages:[...Array.from({length:3},(_,i)=>({...FULL.lesson.packages[0],title:'상품 '+(i+1)}))]}};
       await start('#/lessons/'+uuid(1),{lessons:[lesson(1,{latest:content})],size});await seen('.ed-section');
       await page.run(()=>{document.querySelectorAll('.ed-section')[1].open=true;for(const d of document.querySelectorAll('.ed-pack > details.ed-more'))d.open=false;});
       await press('상품 '+(at+1)+' 삭제');await seen('dialog');await press('상품 삭제','dialog');
       await until('삭제',async()=>await page.run(()=>document.querySelectorAll('.ed-pack').length===2));
       const c=await current();visible(c);
       if(at===2)assert.equal(c.editorAdd,'package:add');else {assert.equal(c.pack,'상품 '+(at+1));assert.equal(c.field,'packages');assert.equal(c.tag,'SUMMARY');assert.equal(await page.run(i=>document.querySelectorAll('.ed-pack > details.ed-more')[i].open,at),false);}
       await press('＋ 상품 추가');const created=await current();assert.equal(created.field,'packages.2.title');visible(created);assert.equal(created.pack,'상품 3');
       await type(field('packages.2.title')+' input','새 상품');assert.equal(await page.run(()=>document.querySelector('[data-field="packages.2.title"] input').value),'새 상품');clean();
     }
   }
 });
 test('desktop/mobile 커리큘럼 단계·회차·항목과 FAQ·경력·연락처·링크 반복행 추가/삭제 초점 확인',async()=>{
   for(const size of [[1280,800],[390,760]]){
     await open(size);
     const exercise=async(label,prefix,first,scope='#root')=>{
       await press('＋ '+label+' 추가',scope);let c=await current();assert.match(c.field,new RegExp('^'+prefix.replaceAll('.','\\.')+'[0-9]+\\.'+first+'$'));visible(c);
       const index=Number(c.field.slice(prefix.length).split('.')[0]);await press(label+' '+(index+1)+' 삭제',scope);c=await current();visible(c);
       assert.ok(c.field?.startsWith(prefix)||c.editorAdd===prefix||c.field?.endsWith('.items'),JSON.stringify({label,c}));
     };
     const first='.ed-pack[aria-label="상품 1"]';
     await exercise('항목','packages.0.items.','title',first);
     await exercise('단계','packages.0.stages.','title',first);
     await exercise('회차','packages.0.classes.','title',first);
     await exercise('경력','credentials.','type');await exercise('연락처','contacts.','value');
     await exercise('공개 링크','publicLinks.','kind');await exercise('FAQ','faq.','question');
     clean();
   }
 });
 test('desktop/mobile 장소와 시간 추가/삭제는 독립 목록과 기존 결합 저장 row를 보존',async()=>{
   for(const size of [[1280,800],[390,760]]){
     await open(size);const first='.ed-pack[aria-label="상품 1"]';
     const places=first+' [data-schedule-list="location"]',times=first+' [data-schedule-list="times"]';
     assert.equal(await page.run(s=>document.querySelector(s).querySelectorAll('[data-schedule-part="location"]').length,places),1);
     assert.equal(await page.run(s=>document.querySelector(s).querySelectorAll('[data-schedule-part="times"]').length,times),2);assert.equal(await page.run(s=>[...document.querySelector(s).querySelectorAll('button')].filter(b=>b.textContent.trim()==='＋ 시간 추가').length,times),1);assert.doesNotMatch(await text(times),/가능 시간 [0-9]|일정 추가/);
     await press('＋ 장소 추가',places);let c=await current();assert.equal(c.field,'packages.0.places.2.mode');visible(c);
     await page.run(s=>{const e=document.querySelector(s+' button:nth-child(2)');e.click()},field('packages.0.places.2.mode'));await type(field('packages.0.places.2.online')+' input','Meet');
     await press('＋ 시간 추가',times);c=await current();assert.equal(c.field,'packages.0.places.3.times');visible(c);
     await type(field('packages.0.places.3.times')+' [aria-label="시작 시간"]','07:00');await type(field('packages.0.places.3.times')+' [aria-label="끝나는 시간"]','08:00');await press('추가',field('packages.0.places.3.times'));
     await press('장소 1 삭제',places);c=await current();assert.equal(c.field,'packages.0.places.2.mode');visible(c);
     await press('일 09:00~10:00 삭제',times);c=await current();assert.equal(c.editorAdd,'packages.0:times');visible(c);
     await press('저장');await until('저장',async()=>called('L05')===1);
     assert.deepEqual(t.server.state.lessons[0].latest.lesson.packages[0].schedule,[{available_times:FULL.lesson.packages[0].schedule[0].available_times},{location:{mode:'ONLINE',online_meeting_place:'Meet'}},{available_times:[{day:'MON',start:'07:00',end:'08:00'}]}]);clean();
   }
 });
});

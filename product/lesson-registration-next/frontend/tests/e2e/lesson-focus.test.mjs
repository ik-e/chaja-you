
import assert from 'node:assert/strict';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test, { after, before } from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { FULL, lesson, uuid } from '../support/sample-lessons.mjs';

appSuite('Lesson focus and scroll', (t,{page,start,seen,until,type,text})=>{
 let dir;before(async()=>{dir=await mkdtemp(join(tmpdir(),'lesson-focus-'));await writeFile(join(dir,'sample.png'),Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==','base64'));});after(()=>rm(dir,{recursive:true,force:true}));
 const field=p=>'[data-field="'+p+'"]';const input=p=>field(p)+' input';
 const open=async (size=[1280,800])=>{await start('#/lessons/'+uuid(1),{lessons:[lesson(1,{latest:FULL})],size});await seen('.ed-section');await page.run(()=>{for(const d of document.querySelectorAll('.ed-section,.ed-more,.ed-subsection')) if(!d.querySelector('summary')?.textContent.includes('크몽 추가 조건')) d.open=true;});};
 const position=async(sel)=>page.run(s=>{const e=document.querySelector(s);if(!e)throw Error(s);for(let p=e.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;window.scrollBy({top:e.getBoundingClientRect().top-180,behavior:'instant'});e.focus({preventScroll:true});return {scroll:window.scrollY,y:e.getBoundingClientRect().top,active:e===document.activeElement};},sel);
 const status=sel=>page.run(s=>{const e=document.querySelector(s);if(!e)throw Error(s);return {scroll:window.scrollY,y:e.getBoundingClientRect().top,active:e===document.activeElement};},sel);
 const stable=async(sel,action,tolerance=8)=>{const a=await position(sel);assert.ok(a.active,sel);await action();const b=await status(sel);assert.ok(b.active,'focus stays on '+sel);assert.ok(Math.abs(a.y-b.y)<=tolerance,JSON.stringify({sel,a,b}));assert.ok(Math.abs(a.scroll-b.scroll)<=tolerance,JSON.stringify({sel,a,b}));};
 const current=()=>page.run(()=>{const e=document.activeElement,r=e.getBoundingClientRect();return {tag:e.tagName,field:e.closest('[data-field]')?.dataset.field,aria:e.getAttribute('aria-label'),text:e.textContent.trim(),y:r.top,bottom:r.bottom,scroll:window.scrollY,height:window.innerHeight,header:document.querySelector('.app-bar')?.getBoundingClientRect().bottom??0,footer:document.querySelector('.app-foot')?.getBoundingClientRect().top??window.innerHeight};});
 const visible=({y,bottom,height,header,footer})=>assert.ok(y>=Math.max(header,0)-1&&bottom<=Math.min(height,footer)+1,JSON.stringify({y,bottom,height,header,footer}));
 const btn=label=>page.run(l=>{const b=[...document.querySelectorAll('#root button')].find(x=>x.checkVisibility()&&(x.textContent.trim()===l||x.getAttribute('aria-label')===l));if(!b)throw Error(l);b.focus({preventScroll:true});b.click();},label);
 const noErrors=()=>{assert.deepEqual(page.errors,[]);assert.deepEqual(t.server.contractErrors,[])};
 test('가격 안에 크몽 추가 조건과 미정·제한 없음·진행 중 체크의 포커스 및 스크롤 유지',async()=>{
   for(const size of [[1280,800],[390,760]]){
     await open(size);
     assert.ok(await page.run(()=>{const c=[...document.querySelectorAll('.ed-subsection')].find(d=>d.querySelector('summary').textContent.includes('크몽 추가 조건'));return c&&!c.open&&c.parentElement.closest('.ed-subsection').querySelector('summary').textContent==='가격'}));
     const check=field('packages.0.count')+' input[type=checkbox]';
     const original=await page.run(s=>{const e=document.querySelector(s+' input:not([type=checkbox])');return {disabled:e.disabled,value:e.value}},field('packages.0.count'));
     await stable(check,()=>page.key('Space'));
     assert.equal(await page.run(s=>document.querySelector(s+' input:not([type=checkbox])').disabled,field('packages.0.count')),!original.disabled);
     await stable(check,()=>page.key('Space'));
     assert.deepEqual(await page.run(s=>{const e=document.querySelector(s+' input:not([type=checkbox])');return {disabled:e.disabled,value:e.value}},field('packages.0.count')),original);
     const noMax='.ed-pack .ed-people input[type=checkbox]';await stable(noMax,()=>page.key('Space'));await stable(noMax,()=>page.key('Space'));
     const ongoing='.ed-period input[type=checkbox]';await stable(ongoing,()=>page.key('Space'));await stable(ongoing,()=>page.key('Space'));
     assert.doesNotMatch(await text('[data-schedule-row="0"]'),/연결된 장소|같은 기존 일정/);
   }
   noErrors();
 });
 test('방식 선택, 선택형 목적·수준, 연락처 공개, 링크 유형은 동일 위치/초점을 유지',async()=>{
   await open();
   const mode=field('packages.0.places.0.mode')+' button:nth-child(2)';
   const old=await position(mode);await page.key('Space');const now=await status(mode);assert.ok(now.active);assert.ok(Math.abs(old.y-now.y)<12,JSON.stringify({old,now}));
   const old2=await position(mode);await page.key('Space');const now2=await status(mode);assert.ok(now2.active);assert.ok(Math.abs(old2.y-now2.y)<12,JSON.stringify({old2,now2}));
   const purposeButton=field('packages.0.purposes')+' button:first-child';
   await page.run(s=>{document.querySelector(s).testIdentity='same';},purposeButton);
   await stable(purposeButton,()=>page.key('Space'));
   assert.equal(await page.run(s=>document.querySelector(s).testIdentity,purposeButton),'same');
   await stable(field('packages.0.levels')+' button:first-child',()=>page.key('Space'));
   await stable('[aria-label="연락처"] input[type=checkbox]',()=>page.key('Space'));
   await btn('＋ 공개 링크 추가');const c=await current();assert.equal(c.field,'publicLinks.0.kind');visible(c);
   await stable(field('publicLinks.0.kind')+' select',()=>page.run(s=>{const e=document.querySelector(s);e.value='HOMEPAGE';e.dispatchEvent(new Event('change',{bubbles:true}));},field('publicLinks.0.kind')+' select'));
   noErrors();
 });
 test('시간 추가·취소·저장·삭제, 칩 추가와 제거, 행 추가/삭제에서 가까운 컨트롤로 이동',async()=>{
   await open();const base='.ed-pack[aria-label="상품 1"] [data-schedule-list="times"]';
   const plus=await page.run(s=>[...document.querySelectorAll(s+' button')].find(b=>b.textContent.trim()==='＋ 시간 추가')?.outerHTML,base);assert.ok(plus);
   const pressIn=(label,selector)=>page.run((l,s)=>{const e=[...document.querySelectorAll(s+' button')].find(b=>b.textContent.trim()===l||b.getAttribute('aria-label')===l);if(!e)throw Error(l);window.scrollBy({top:e.getBoundingClientRect().top-200,behavior:'instant'});e.focus({preventScroll:true});e.click();},label,selector);
   await pressIn('＋ 시간 추가',base);let c=await current();assert.equal(c.aria,'요일');visible(c);
   await pressIn('취소',base);c=await current();assert.equal(c.text,'＋ 시간 추가');visible(c);
   await pressIn('＋ 시간 추가',base);await page.run(s=>{const x=document.querySelector(s+' select');x.value='FRI';x.dispatchEvent(new Event('change',{bubbles:true}));},base);
   await type(base+' [aria-label="시작 시간"]','08:00');await type(base+' [aria-label="끝나는 시간"]','09:00');await pressIn('추가',base);
   c=await current();assert.equal(c.text,'＋ 시간 추가');visible(c);
   await pressIn('금 08:00~09:00 삭제',base);c=await current();assert.equal(c.text,'＋ 시간 추가');visible(c);
   const prep=field('packages.0.preparations');await pressIn('준비 내용 추가',prep);c=await current();assert.equal(c.aria,'추가할 준비 내용');visible(c);
   await page.send('Input.insertText',{text:'테스트 준비물'});await page.key('Enter');c=await current();assert.equal(c.aria,'추가할 준비 내용');visible(c);
   await page.key('Escape');await pressIn('테스트 준비물 삭제',prep);c=await current();assert.equal(c.aria,'준비 내용 추가');visible(c);
   await btn('＋ 항목 추가');c=await current();assert.match(c.field,/packages\.0\.items\.\d+\.title/);visible(c);
   const index=Number(c.field.split('.')[3]);await btn('항목 '+(index+1)+' 삭제');c=await current();assert.match(c.field,/packages\.0\.items(?:\.\d+\.title)?/);visible(c);
   noErrors();
 });
 test('자료 행에서 업로드 완료와 삭제 후 초점이 가까운 컨트롤에 머문다',async()=>{
   await open();const panel='[data-material-purpose="cover_image"]';
   t.server.state.storage='hold';t.server.state.release=null;
   const {root}=await page.send('DOM.getDocument');const {nodeId}=await page.send('DOM.querySelector',{nodeId:root.nodeId,selector:panel+' input[type=file]'});
   await page.send('DOM.setFileInputFiles',{nodeId,files:[join(dir,'sample.png')]});await until('upload awaiting',async()=>Boolean(t.server.state.release));
   const action=panel+' [data-material-focus]';await position(action);const key=await page.run(s=>document.querySelector(s).dataset.materialFocus,action);
   t.server.state.release();await until('uploaded',async()=>/업로드 완료/.test(await text(panel)));
   assert.equal(await page.run(()=>document.activeElement.dataset.materialFocus),key);
   await page.key('Enter');await until('deleted',async()=>!await page.run(s=>Boolean(document.querySelector(s)),action));
   const c=await current();assert.equal(c.text,'이미지 추가');visible(c);noErrors();
 });
 test('파일 업로드가 끝나더라도 작업 중 다른 입력의 초점을 빼앗지 않는다',async()=>{
   await open();const panel='[data-material-purpose="cover_image"]';
   await page.run(s=>{const e=document.querySelector(s);for(let p=e;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;},panel);
   t.server.state.storage='hold';t.server.state.release=null;
   const {root}=await page.send('DOM.getDocument');const {nodeId}=await page.send('DOM.querySelector',{nodeId:root.nodeId,selector:panel+' input[type=file]'});
   await page.send('DOM.setFileInputFiles',{nodeId,files:[join(dir,'sample.png')]});await until('upload awaiting',async()=>Boolean(t.server.state.release));
   const target='[data-field="lesson.subject"] select' ;const old=await position(target);t.server.state.release();await until('uploaded',async()=>/업로드 완료/.test(await text(panel)));
   const now=await status(target);assert.ok(now.active);assert.ok(Math.abs(now.y-old.y)<=8,JSON.stringify({old,now}));noErrors();
 });
});

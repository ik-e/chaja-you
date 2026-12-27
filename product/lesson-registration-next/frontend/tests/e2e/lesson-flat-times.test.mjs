import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { lesson,uuid } from '../support/sample-lessons.mjs';

appSuite('Flat lesson time list',(t,{page,start,seen,until,type,text,called})=>{
const press=(label,where='#root')=>page.run((l,s)=>{const e=[...document.querySelectorAll(s+' button')].find(x=>x.checkVisibility()&&(x.textContent.trim()===l||x.getAttribute('aria-label')===l));if(!e)throw Error(l);e.scrollIntoView({block:'nearest'});e.focus({preventScroll:true});e.click();},label,where);
const active=()=>page.run(()=>{const a=document.activeElement,r=a.getBoundingClientRect();return {label:a.getAttribute('aria-label'),field:a.closest('[data-field]')?.dataset.field,add:a.dataset.editorAdd,top:r.top,bottom:r.bottom,header:document.querySelector('.app-bar').getBoundingClientRect().bottom,footer:document.querySelector('.app-foot').getBoundingClientRect().top,viewport:window.innerHeight}});
const visible=c=>assert.ok(c.top>=Math.max(0,c.header)-1&&c.bottom<=Math.min(c.viewport,c.footer)+1,JSON.stringify(c));
test('one time-add action, unnumbered cards, one-slot exact delete/rebase/cancel/new time-only save',async()=>{
 for(const size of [[1280,800],[390,760]]){
  const mon={day:'MON',start:'10:00',end:'11:00'},tue={day:'TUE',start:'12:00',end:'13:00'},wed={day:'WED',start:'14:00',end:'15:00'};
  const schedule=[{location:{mode:'IN_PERSON',region:'서울'},available_times:[mon,tue]},{available_times:[wed]},{location:{mode:'ONLINE',online_meeting_place:'Zoom'}}];
  const content={lesson:{title:'레슨',packages:[{title:'상품',schedule}]}};
  const base='/lesson/packages/0/schedule';
  const material={url:'https://outside.mock.example/image.jpg',targets:['/latest'+base+'/0/location','/latest'+base+'/0/available_times/0','/latest'+base+'/0/available_times/1','/latest'+base+'/1/available_times/0','/latest'+base+'/2/location','/draft'+base+'/0/available_times/0']};
  await start('#/lessons/'+uuid(9),{lessons:[lesson(9,{latest:content,draft:content,materials:[material]})],size});await seen('.ed-section');
  const places='[data-schedule-list="location"]',times='[data-schedule-list="times"]';
  assert.equal(await page.run(s=>document.querySelector(s).querySelectorAll('.ed-location-card').length,places),2);
  assert.equal(await page.run(s=>[...document.querySelector(s).querySelectorAll('.ed-location-card')].every(e=>parseFloat(getComputedStyle(e).borderTopWidth)>0),places),true);
  assert.doesNotMatch(await text(places),/수업 장소 [0-9]/);
  assert.doesNotMatch(await text(times),/가능 시간 [0-9]|일정 추가/);
  assert.equal(await page.run(s=>[...document.querySelector(s).querySelectorAll('button')].filter(b=>b.textContent.trim()==='＋ 시간 추가').length,times),1);
  assert.equal(await page.run(s=>document.querySelector(s).querySelectorAll('.ui-chip').length,times),3);
  await press('월 10:00~11:00 삭제',times);assert.match(await text(times),/화 12:00~13:00/);assert.doesNotMatch(await text(times),/월 10:00~11:00/);
  let focus=await active();assert.equal(focus.add,'packages.0:times');visible(focus);
  await press('수 14:00~15:00 삭제',times);assert.doesNotMatch(await text(times),/수 14:00~15:00/);
  await press('＋ 시간 추가',times);focus=await active();assert.equal(focus.field,'packages.0.places.2.times');assert.equal(focus.label,'요일');visible(focus);
  await press('취소',times);focus=await active();assert.equal(focus.add,'packages.0:times');visible(focus);
  await press('＋ 시간 추가',times);assert.equal((await active()).field,'packages.0.places.2.times'); // no cancelled empty row
  await page.run(s=>{const day=document.querySelector(s+' select');day.value='FRI';day.dispatchEvent(new Event('change',{bubbles:true}));},times);
  await type(times+' [aria-label="시작 시간"]','16:00');await type(times+' [aria-label="끝나는 시간"]','17:00');await press('추가',times);
  assert.equal(await page.run(s=>document.querySelector(s).querySelectorAll('.ui-chip').length,times),2);
  await press('저장');await until('save',async()=>called('L05')===1);
  const saved=t.server.state.lessons[0];
  assert.deepEqual(saved.latest.lesson.packages[0].schedule,[{location:schedule[0].location,available_times:[tue]},{location:schedule[2].location},{available_times:[{day:'FRI',start:'16:00',end:'17:00'}]}]);
  assert.deepEqual(saved.draft,content);
  assert.deepEqual([...saved.materials[0].targets].sort(),['/draft'+base+'/0/available_times/0','/latest'+base+'/0/location','/latest'+base+'/0/available_times/0','/latest'+base+'/1/location'].sort());
  assert.deepEqual(t.server.contractErrors,[]);assert.deepEqual(page.errors,[]);
 }
});
});

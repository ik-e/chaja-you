import { COMMON_IMAGE } from '../support/common-image.mjs';

import assert from 'node:assert/strict';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test, { after, before } from 'node:test';
import { appSuite, continuePlatformPrecheck } from '../support/gallery-suite.mjs';
import { FULL, lesson, uuid } from '../support/sample-lessons.mjs';
appSuite('Material purpose UI', (t, {page, until, seen, start, called, type, text}) => {
let dir;before(async()=>{dir=await mkdtemp(join(tmpdir(),'cju-purpose-'));await writeFile(join(dir,'sample.png'),COMMON_IMAGE);await writeFile(join(dir,'sample.mp4'),Buffer.from('00000018667479706d703432000000006d70343269736f6d','hex'));});after(()=>rm(dir,{recursive:true,force:true}));
const panel=(purpose,target='/lesson')=>'[data-material-purpose="'+purpose+'"][data-material-target="'+target+'"]';
const press= async (label,inside='#root')=> {await page.run((l,s)=>{const e=[...document.querySelectorAll(s+' button')].find(x=>x.checkVisibility() && x.textContent.trim()===l);if(!e)throw Error(l);e.click();},label,inside);if(label==="플랫폼 선택")await continuePlatformPrecheck(page);};
const choose=async(purpose,name,target='/lesson')=>{
const sel=panel(purpose,target);await page.run((s)=>{const box=document.querySelector(s);for(let n=box;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;if(box.querySelector('details'))box.querySelector('details').open=true;},sel);const {root}=await page.send('DOM.getDocument');const {nodeId}=await page.send('DOM.querySelector',{nodeId:root.nodeId,selector:sel+' input[type=file]'});await page.send('DOM.setFileInputFiles',{nodeId,files:[join(dir,name)]});await until('upload done',async()=>/업로드 완료/.test(await text(sel+' .file-list')));};
test('불러온 자료의 구조화된 용도와 Vimeo 주소가 각 입력 영역에 나타난다',async()=>{
 const urls=['https://files.mock.example/materials/'+uuid(901),'https://files.mock.example/materials/'+uuid(902),'https://player.vimeo.com/video/123456'];
 const roles=['cover_image','detail_image','intro_video']; const materials=urls.map((url,i)=>({url,purpose:roles[i],targets:['/draft/lesson','/applied/0/content/lesson']}));
 await start('#/lessons/'+uuid(10),{lessons:[lesson(10,{draft:FULL,applied:[{platform_id:1,url:'https://kmong.com/gig/1003605',content:FULL}],materials})]});await seen('.ed-section');
 assert.equal(await page.run(s=>document.querySelector(s).querySelectorAll('.file-row').length,panel('cover_image')),1);
 assert.equal(await page.run(s=>document.querySelector(s).querySelectorAll('.file-row').length,panel('detail_image')),1);
 assert.match(await text(panel('intro_video')), /Vimeo 영상 주소 123456[\s\S]*주소 저장됨/);
 assert.equal(await page.run(s=>document.querySelector(s).querySelectorAll('.file-row img').length,panel('intro_video')),0);
 assert.equal(await page.run(()=>document.querySelectorAll('.ed-material-legacy:not([hidden]) .file-row').length),0);
 assert.equal(called('L04')+called('L05'),0);
});
test('separate purposes and legacy preservation',async()=>{
const legacy={url:'https://outside.mock.example/old.png',targets:['/latest/profile','/latest/lesson','/draft/lesson']};
await start('#/lessons/'+uuid(9),{lessons:[lesson(9,{latest:FULL,draft:FULL,materials:[legacy]})]});await seen('.ed-section');
const locs=await page.run(()=>[...document.querySelectorAll('[data-material-purpose]')].map(e=>[e.dataset.materialPurpose,e.dataset.materialTarget]));
assert.deepEqual(locs,[['cover_image','/lesson'],['detail_image','/lesson'],['intro_video','/lesson'],...Array.from({length:3},(_,i)=>['curriculum_image','/lesson/packages/0/curriculum/items/'+i])]);
await choose('cover_image','sample.png');await choose('detail_image','sample.png');await choose('intro_video','sample.mp4');await choose('curriculum_image','sample.png','/lesson/packages/0/curriculum/items/0');const intro=panel('intro_video');await type(intro+' input[type=url]','https://youtu.be/abcdefghijk');await press('영상 추가',intro);
await press('플랫폼 선택');await until('saved',async()=>called('L05')===1 && t.server.state.lessons[0].materials.length===6).catch(async(e)=>{console.log('DEBUG',called('L05'),JSON.stringify(t.server.contractErrors),JSON.stringify(t.server.state.lessons[0].materials),await text('.app-main'),await text('.app-foot'));throw e});await until('work',()=>page.run(()=>location.hash==='#/work'));
const rows=t.server.state.lessons[0].materials;assert.deepEqual([...rows[0].targets].sort(),[...legacy.targets].sort());assert.equal(rows[0].purpose,undefined);assert.equal(new Set(rows.map(m=>m.url)).size,6);
assert.deepEqual(rows.slice(1).map(m=>[m.purpose,m.targets]),[['cover_image',['/latest/lesson']],['detail_image',['/latest/lesson']],['intro_video',['/latest/lesson']],['curriculum_image',['/latest/lesson/packages/0/curriculum/items/0']],['intro_video',['/latest/lesson']]]);assert.deepEqual(rows.slice(1).map(m=>m.original_filename),['sample.png','sample.png','sample.mp4','sample.png',undefined]);
await page.go('about:blank');await page.go(t.server.origin+'/#/lessons/'+uuid(9));await seen('.ed-section');
assert.match(await text(panel('cover_image')), /sample\.png/);
assert.match(await text(panel('detail_image')), /sample\.png/);
assert.match(await text(panel('intro_video')), /sample\.mp4/);
await page.run(s=>{for(let n=document.querySelector(s);n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;},panel('curriculum_image','/lesson/packages/0/curriculum/items/0'));
assert.match(await text(panel('curriculum_image','/lesson/packages/0/curriculum/items/0')), /sample\.png/);
assert.deepEqual(t.server.contractErrors,[]);assert.deepEqual(page.errors,[]);
});
});
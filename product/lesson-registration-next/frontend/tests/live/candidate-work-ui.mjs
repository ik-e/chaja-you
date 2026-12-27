import assert from 'node:assert/strict';import {openBrowser,sleep} from '../support/browser.mjs';
const origin='http://127.0.0.1:18182';const page=await openBrowser();const checkpoints=[];
const check=(name,data)=>{checkpoints.push({name,data});console.log('PASS',name,JSON.stringify(data));};
const until=async(l,fn)=>{for(let i=0;i<150;i++){try{if(await fn())return;}catch{}await sleep(100);}throw Error(l+' timeout');};
const press=async(l)=>until(l,()=>page.run(l=>{const e=[...document.querySelectorAll('button,a')].find(x=>x.checkVisibility()&&!x.disabled&&x.textContent.trim()===l);if(!e)return false;e.click();return true;},l));
const api=(path,method='GET',body=null)=>page.run(async(p,m,b)=>{const c=decodeURIComponent(document.cookie.split(';').map(x=>x.trim()).find(x=>x.startsWith('XSRF-TOKEN='))?.slice(11)||'');const r=await fetch(p,{method:m,headers:{'Content-Type':'application/json','X-CSRF-Token':c},...(b===null?{}:{body:JSON.stringify(b)})});return{status:r.status,body:await r.json()};},path,method,body);
try{
 await page.size(1440,900);await page.calm(true);await page.send('Network.setCookie',{name:'g_csrf_token',value:'fixture-gtok',url:origin});await page.go(origin+'/');
 await page.run(()=>{const f=document.createElement('form');f.method='POST';f.action='/auth/google';for(const [name,value] of [['credential','fixture-credential'],['g_csrf_token','fixture-gtok']]){const e=document.createElement('input');e.name=name;e.value=value;f.append(e);}document.body.append(f);f.submit();});
 await until('synthetic A01 auth',async()=> (await api('/account')).status===200);check('A01 A02 actual API with synthetic Google proof',{authenticated:true});
 const s=await api('/__fixture/state');assert.ok(s.body.synthetic&&s.body.app_source.includes('final-integration'));
 for(const platform_id of [1,2])assert.equal((await api('/__fixture/control','POST',{platform_id,login:'ok'})).status,200);
 await page.go('about:blank');await page.go(origin+'/#/lessons/new');await until('lesson form',()=>page.run(()=>!!document.querySelector('[data-field="lesson.title"] input')));await page.click('[data-field="lesson.title"] input');await page.send('Input.insertText',{text:'Two platform synthetic UAT'});await page.run(()=>document.activeElement.blur());
 await press('저장하고 등록할 플랫폼 고르기');await until('platform select',()=>page.run(()=>location.hash==='#/work'&&Boolean(document.querySelector('.targets input'))));
 for(const n of ['Synthetic Platform 고르기','Synthetic Platform 2 고르기']) await until(n,()=>page.run(n=>{const e=[...document.querySelectorAll('.targets input')].find(x=>x.getAttribute('aria-label')===n);if(!e||e.disabled)return false;if(!e.checked)e.click();return true;},n));
 await press('2곳 준비 검사');await until('two targets ready',()=>page.run(()=>[...document.querySelectorAll('.review-card input[type=checkbox]')].filter(e=>!e.disabled&&e.checked).length===2));
 check('W01 two actual targets executable through UI',{targets:2});
 await page.run(()=>[...document.querySelectorAll('label')].find(x=>x.textContent.trim()==='대상, 내용, 실행 효과를 확인했습니다').querySelector('input').click());
 await until('approve',()=>page.run(()=>{const e=[...document.querySelectorAll('.app-foot .ui-btn--primary')].find(x=>!x.disabled&&x.innerText.includes('2곳에 등록 승인'));if(!e)return false;e.click();return true;}));
 await until('W03 accepted',()=>page.run(()=>/^#\/works\/\d+$/.test(location.hash)));
 const workId=await page.run(()=>location.hash.split('/').at(-1));await until('W04 ended',async()=> (await api('/works/'+workId)).body.data?.status==='ended');
 const end=(await api('/works/'+workId)).body.data;assert.equal(end.results.length,2);assert.ok(end.results.every(r=>r.external_effect==='confirmed'&&r.applied_update==='confirmed'));
 const state=(await api('/__fixture/state')).body;assert.equal(state.external_effects.length,2);assert.ok(state.lessons[0].applied.length===2);check('W03 W04 two targets confirmed and exactly two synthetic effects',{workId,results:end.results.map(r=>({platform_id:r.platform_id,external_effect:r.external_effect,applied_update:r.applied_update})),effects:2});
 const read=await api('/external-targets/observe','POST',{targets:[{platform_id:1},{platform_id:2}]});assert.equal(read.status,202);await until('W02 fresh observation',async()=> (await api('/works/'+read.body.data.work_id)).body.data?.status==='ended');const fresh=(await api('/works/'+read.body.data.work_id)).body.data;assert.equal(fresh.results.length,2);check('W02 W04 two current read results',{targets:2});
 // I01 uses a new synthetic listing only; create fixture precondition, then read/choose through actual APIs.
 const newListing=(await api('/__fixture/control','POST',{create_listing:true,title:'Independent synthetic import'})).body;
 const r=await api('/external-targets/observe','POST',{targets:[{platform_id:1}]});assert.equal(r.status,202);await until('new W02 ended',async()=> (await api('/works/'+r.body.data.work_id)).body.data?.status==='ended');
 const imp=await api('/imports','POST',{work_id:r.body.data.work_id,targets:[{platform_id:1,url:newListing.listing_url,lesson_id:null}]});assert.equal(imp.status,202);await until('import ended',async()=> (await api('/works/'+imp.body.data.work_id)).body.data?.status==='ended');const i=(await api('/works/'+imp.body.data.work_id)).body.data;assert.equal(i.results[0].result,'confirmed');check('I01 real reverse projection with synthetic observation',{confirmed:true});
 console.log('RESULT',JSON.stringify(checkpoints));
}catch(e){console.log('FAIL',e.message);console.log('RESULT',JSON.stringify(checkpoints));console.log('UI',await page.run(()=>document.body.innerText.slice(0,1200)).catch(()=>''));process.exitCode=1;}finally{await page.close();}

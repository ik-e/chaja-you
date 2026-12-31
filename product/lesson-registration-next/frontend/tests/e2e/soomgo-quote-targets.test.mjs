import assert from 'node:assert/strict';
import test from 'node:test';
import {appSuite} from '../support/gallery-suite.mjs';
import {SUPPORTED,lesson,observed,uuid} from '../support/sample-lessons.mjs';

const profile='https://soomgo.com/profile/users/1?from=my_info_preview';
const linked='https://api.soomgo.com/v2/quote/bookmarks/2';
const unlinked='https://api.soomgo.com/v2/quote/bookmarks/3';
const native='https://soomgo.com/mypage/quote-template';
appSuite('Soomgo quote and public profile target boundaries',(t,{page,start,seen,until,text,called})=>{
  const press=(label,where)=>page.run((label,where)=>{const b=[...document.querySelectorAll(where+' button')].find(b=>b.checkVisibility()&&!b.disabled&&b.textContent.trim()===label);if(!b)throw Error(label);b.click();},label,where);
  test('quote links use native management, linked goes to editor, only unlinked imports',async()=>{
    const p=t.server.state.platforms.find(x=>x.name==='숨고');p.operations={...SUPPORTED};
    const id=p.platform_id;const content={lesson:{title:'Existing quote',description:'Existing description',packages:[{pricing:{amount:65000,price_time_unit:'TOTAL'}}]}};
    const obs=observed(undefined,{registration_status:{state:'present',value:'quote_template_exists',observed_at:'2026-12-31T00:00:00Z'},exposure_status:{state:'not_applicable'},review:{state:'not_applicable'},student_requests:{state:'not_applicable'}});
    const po=observed(undefined,{registration_status:{state:'present',value:'registered',observed_at:'2026-12-31T00:00:00Z'},exposure_status:{state:'not_applicable'},review:{state:'not_applicable'},student_requests:{state:'not_applicable'}});
    await start('#/settings',{lessons:[lesson(1,{latest:content,applied:[{platform_id:id,url:profile,content}],observations:[{platform_id:id,url:profile,...po}]}),lesson(2,{latest:content,applied:[{platform_id:id,url:linked,content}],observations:[{platform_id:id,url:linked,...obs}]})]});await seen('.switch');
    t.server.state.works.listings[id]=[{url:profile,title:'Profile',target_kind:'soomgo_public_profile',observation:po},{url:linked,title:'Linked quote',target_kind:'soomgo_quote',observation:obs},{url:unlinked,title:'Unlinked quote',target_kind:'soomgo_quote',observation:obs}];
    await page.run(id=>{sessionStorage.setItem('cju.lookup-auth.'+id,'confirmed');location.hash='#/platforms/'+id;},id);
    await until('fresh listing',async()=>/방금 조회한 결과/.test(await text('.app-main')));await seen('.pick .listing');
    const cards=await page.run(()=>[...document.querySelectorAll('.pick .listing')].map(c=>({title:c.querySelector('h2').textContent,links:[...c.querySelectorAll('a')].map(a=>[a.textContent,a.getAttribute('href')]),delete:[...c.querySelectorAll('button')].find(b=>b.textContent==='외부 등록물 삭제')?.disabled})));
    assert.equal(cards[0].links[0][1],profile);assert.equal(cards[0].delete,true);
    assert.ok(cards[1].links.some(([label,url])=>label==='견적 관리 열기 ↗'&&url===native));assert.ok(cards[1].links.some(([label,url])=>label==='레슨으로 이동'&&url===`#/lessons/${uuid(2)}`));
    assert.ok(cards[2].links.some(([label,url])=>label==='견적 관리 열기 ↗'&&url===native));
    assert.ok(cards.every(c=>c.links.every(([,url])=>!url.startsWith('https://api.soomgo.com/'))));
    await press('불러오기','.pick .listing:nth-child(3)');await seen('dialog');assert.match(await text('dialog'),/첨부파일 원본은 가져오기 검증이 되지 않았습니다/);await press('불러오기','dialog');await until('I01',async()=>called('I01')===1);
    assert.equal(called('W03'),0);assert.deepEqual(page.errors,[]);assert.deepEqual(t.server.contractErrors,[]);
  });
});

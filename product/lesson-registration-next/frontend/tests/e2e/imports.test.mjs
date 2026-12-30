import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { SUPPORTED, sampleLessons, sampleListings, urlAt } from '../support/sample-lessons.mjs';
appSuite('I3 플랫폼: 카드 단위 불러오기', (t,{page,count,text,until,seen,at,start,called,lowContrast})=>{
  const press=(l,s='#root')=>page.run((l,s)=>{const b=[...document.querySelectorAll(s+' button,'+s+' a')].find(e=>e.checkVisibility()&&!e.disabled&&e.textContent.trim()===l);if(!b)throw Error(l);b.focus();b.click();},l,s);
  const w=()=>t.server.state.works, sent=id=>t.server.calls.filter(c=>c.id===id).map(c=>JSON.parse(c.body));
  const main=re=>until(String(re),async()=>re.test(await text('.app-main'))),dialog=re=>until(String(re),async()=>re.test(await text('dialog'))),clean=()=>{assert.deepEqual(page.errors,[]);assert.deepEqual(t.server.contractErrors,[]);};
  const clickCard=async n=>{await press('불러오기','.pick .listing:nth-child('+n+')');await dialog(/불러오기 주의사항/);assert.match(await text('dialog'),/영상 원본 파일은 불러올 수 없습니다/);await press('불러오기','dialog');};
  async function open(){for(const p of t.server.state.platforms)p.operations={...SUPPORTED};await start('#/settings',{lessons:sampleLessons()});w().listings=sampleListings();await page.run(()=>location.hash='#/platforms/1');await main(/방금 조회한 결과/);}
  const target=n=>({platform_id:1,url:urlAt(1,n),lesson_id:null});
  test('한 건 불러오기 후 새 편집본을 바로 열고 저장은 별개다',async()=>{
    await open();await clickCard(1);await main(/새 레슨 편집본을 만들었습니다/);assert.equal(await count('dialog'),0);assert.deepEqual(sent('I01'),[{work_id:100,targets:[target(11)]}]);const fresh=t.server.state.lessons.at(-1);assert.equal(fresh.latest,null);assert.ok(fresh.draft);await press('레슨 열기');await until('레슨 편집',async()=>(await at()).endsWith(fresh.lesson_id));await seen('.ed-section');assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.title"] input').value),'재즈 화성학 1:1');assert.equal(called('L04')+called('L05'),0);clean();
  });
  test('두 카드 불러오기는 각각 독립 한 건이며 이전 레슨을 변경하지 않는다',async()=>{
    await open();const prev=structuredClone(t.server.state.lessons);const n=prev.length;
    await clickCard(1);await main(/새 레슨 편집본을 만들었습니다/);
    await clickCard(2);await until('second import complete',async()=>/새 레슨 편집본을 만들었습니다/.test(await text('.pick .listing:nth-child(2)')));assert.equal(called('W02'),1);
    assert.deepEqual(sent('I01').map(x=>x.targets),[[target(11)],[target(12)]]);const saved=rows=>rows.map(({observations,...record})=>record);assert.deepEqual(saved(t.server.state.lessons.slice(0,n)),saved(prev));assert.equal(t.server.state.lessons.length,n+2);clean();
  });
  test('processing spinner stays on selected card and other cards stay visible',async()=>{
    await open();
    const original=await count('.pick .listing');
    assert.equal(await page.run(()=>[...document.querySelectorAll('.app-foot button')].some(b=>b.textContent==='다시 조회'&&b.checkVisibility())),true);
    await page.run(()=>{window.otherCard=document.querySelector('.pick .listing:nth-child(2)');});
    w().hold='running';await clickCard(1);
    await until('inline busy button',async()=>await page.run(()=>{const b=document.querySelector('.pick .listing:first-child .listing__actions > button');return b.textContent==='불러오기 진행 중'&&b.getAttribute('aria-busy')==='true'&&b.disabled}));
    assert.equal(await count('.pick .listing'),original);
    assert.equal(await page.run(()=>window.otherCard===document.querySelector('.pick .listing:nth-child(2)')&&window.otherCard.checkVisibility()),true);
    w().hold=null;
    await until('inline result',async()=>/새 레슨 편집본을 만들었습니다/.test(await text('.pick .listing:first-child')));
    assert.equal(await count('.pick .listing'),original);
    assert.equal(await page.run(()=>window.otherCard===document.querySelector('.pick .listing:nth-child(2)')),true);
    assert.equal(called('I01'),1);assert.equal(called('W02'),1);clean();
  });
  test('서버 거절은 이유를 보여 주고 새 승인이나 외부 쓰기로 이어지지 않는다',async()=>{
    await open();t.server.fail('I01','before','CONFLICT');await clickCard(1);await main(/다른 작업이 진행 중입니다/);assert.equal(called('I01'),1);assert.equal(called('W03'),0);
    t.server.fail('I01','before','UNAVAILABLE');await clickCard(1);await main(/불러오지 못했습니다/);page.errors.length=0;await clickCard(1);await main(/새 레슨 편집본을 만들었습니다/);clean();
  });
  test('접수되지 않은 것이 확인되면 같은 목록으로 돌아가고 자동 재전송하지 않는다',async()=>{
    await open();t.server.fail('I01','before','drop');await clickCard(1);await dialog(/처리됐는지/);await page.go(t.server.origin+'/?r#/platforms/1');await main(/접수됐는지 확인하지 못했습니다/);assert.equal(called('I01'),1);await press('현재 상태 확인');t.server.fail('I01','before','CONFLICT');await press('현재 상태 확인','dialog');await main(/접수되지 않은 것을 확인했습니다/);assert.equal(called('W02'),1);assert.equal(called('I01'),2);assert.deepEqual(sent('I01')[0],sent('I01')[1]);assert.equal(t.server.state.lessons.length,5);page.errors.length=0;clean();
  });
  test('원격 가져오기에 실패하더라도 새 레슨이 생성되지 않고 재조회가 가능하다',async()=>{
    await open();w().importErrors.add(urlAt(1,11));await clickCard(1);await main(/가져오지 못했습니다/);assert.equal(t.server.state.lessons.length,5);await press('다시 조회');await main(/방금 조회한 결과/);assert.equal(called('W02'),2);assert.equal(called('I01'),1);clean();
  });
  test('불러오기 로그인 대기 중 새로고침해도 원래 요청으로 결과를 확인한다',async()=>{
    await open();w().hold='login';await clickCard(1);await main(/로그인이 필요합니다/);await page.go(t.server.origin+'/?r#/platforms/1');await main(/로그인이 필요합니다/);assert.equal(called('I01'),1);w().hold=null;await press('지금 상태 확인');await main(/재즈 화성학 1:1[\s\S]*새 레슨 편집본을 만들었습니다/);assert.equal(called('I01'),1);clean();
  });
  test('키보드로 카드의 불러오기를 실행한다',async()=>{
    await open();await page.run(()=>[...document.querySelectorAll('.pick .listing:first-child button')].find(b=>b.textContent==='불러오기').focus());await page.key('Enter');await dialog(/불러오기 주의사항/);await press('불러오기','dialog');await main(/새 레슨 편집본을 만들었습니다/);assert.notEqual(await page.run(()=>document.activeElement.tagName),'BODY');assert.deepEqual(await lowContrast(),[]);clean();
  });
});

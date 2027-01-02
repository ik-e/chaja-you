import test from 'node:test';
import assert from 'node:assert/strict';
import { FULL, SUPPORTED, lesson, observed, uuid } from '../support/sample-lessons.mjs';
import { workSuite } from '../support/work-suite.mjs';
import { KMONG_PRICE_FIELD } from '../../src/core/work-targets.js';

const url='https://kmong.com/gig/1003605', id=uuid(1), pick={lesson_id:id,platform_id:1};
const observations={...observed(),registration_status:{state:'present',value:'승인 전',observed_at:'2026-12-28T00:00:00Z'},review:{state:'unsupported'}};
const fixture=(broad=false)=>{const before=structuredClone(FULL),after=structuredClone(FULL);before.lesson.packages[0].pricing.amount=50000;after.lesson.packages[0].pricing.amount=55000;if(broad)after.lesson.title='다른 이름';return lesson(1,{latest:after,applied:[{platform_id:1,url,content:before}],observations:[{platform_id:1,url,...structuredClone(observations)}]});};
const input={field_id:KMONG_PRICE_FIELD,label:'금액',value:[55000]};
const response=(equal=false)=>({target_url:url,update_status:equal?'no_change':'ready',executable:!equal,inputs:[input],missing:[],errors:[],changes:equal?[]:[{field_id:KMONG_PRICE_FIELD,label:'금액',before:[50000],after:[55000]}],effects:equal?[]:['EXTERNAL_UPDATE']});

workSuite('크몽 일반 수정: 플랫폼→준비→승인 계약',(t,{page,start,press,heading,seen,main,text,foot,works,sent,called,count,primary,approve,clean,until})=>{
  async function open(broad=false){
    for(const p of t.server.state.platforms) p.operations={...SUPPORTED};
    await start('#/settings',{lessons:[fixture(broad)]});await seen('.switch');
    works().listings[1]=[{url,title:'크몽 임시등록물',observation:observations}];works().platformFields[url]=[{field_id:KMONG_PRICE_FIELD,state:'present',value:[50000],observed_at:'2026-12-29T01:00:00Z'}];
    await page.run(()=>{sessionStorage.setItem('cju.lookup-auth.1','confirmed');location.hash='#/platforms/1';});
    await main(/방금 조회한 결과/);
  }
  test('일반 수정은 조회 증거를 보내고 금액으로 범위를 자동 축소하지 않는다',async()=>{
    await open(true);
    const desc={field_id:'KMONG-P08.2-F01',label:'서비스 설명',value:'새 설명'};
    const r=response();r.inputs.push(desc);r.changes.push({field_id:desc.field_id,label:desc.label,before:'외부 설명',after:desc.value});
    works().prep.forced={1:r};
    await press('수정','.pick .listing');await seen('.ed-section');await press('플랫폼 선택','.app-foot');await heading(/플랫폼 선택|수정할 플랫폼 고르기/);
    assert.doesNotMatch(await text('.app-main'),/금액만 수정/);await press('1곳 준비 검사','.app-foot');
    await heading(/수정 내용 확인/);
    const target=sent('W01')[0].targets[0];
    assert.equal(target.lesson_id,id);assert.equal(target.platform_id,1);assert.ok(Number.isSafeInteger(target.observation_work_id));
    assert.equal('update_fields' in target,false);
    await press('변경 내용 보기','.review-card');
    assert.match(await text('.review-card'),/이번 조회에서 확인한 외부 값/);
    assert.match(await text('.review-card'),/외부 설명[\s\S]*새 설명/);
    assert.equal(await count('.review-card table.compare tbody tr'),2);
    assert.equal(called('W03'),0);clean();
  });
  test('이전에 저장된 금액 범위가 있어도 승인 전 일반 준비로 되돌린다',async()=>{
    await open();
    await page.run((id)=>{
      sessionStorage.setItem('cju.work',JSON.stringify({from:{lesson_id:id},lessons:[id],
        operation:'APPLY',picks:[{lesson_id:id,platform_id:1,update_fields:['KMONG-P08.3.1-F04']}],prepared:true}));
    },id);
    await page.go(t.server.origin+'/?legacy-scope#/work');await heading(/플랫폼 선택|수정할 플랫폼 고르기/);
    await main(/금액 전용 범위를 해제했습니다/);
    assert.equal(called('W01'),0);
    await press('1곳 준비 검사','.app-foot');await heading(/수정 내용 확인/);
    const target=sent('W01')[0].targets[0];
    assert.equal('update_fields' in target,false);
    assert.ok(Number.isSafeInteger(target.observation_work_id));
    clean();
  });
  test('동일 값은 승인 체크와 외부 실행 없음',async()=>{
    await open();works().prep.forced={1:{...response(true),inputs:[]}};
    await press('수정','.pick .listing');await seen('.ed-section');await press('플랫폼 선택','.app-foot');await heading(/플랫폼 선택|수정할 플랫폼 고르기/);
    await press('1곳 준비 검사','.app-foot');await heading(/수정 내용 확인/);await main(/승인 또는 외부 저장을 실행하지 않습니다/);
    assert.equal(await count('.work-check'),0);assert.equal(called('W03'),0);clean();
  });
  test('일반 수정 요청을 서버가 임의 금액 범위로 축소하면 승인하지 않는다',async()=>{
    await open();works().prep.forced={1:{...response(),update_fields:[KMONG_PRICE_FIELD]}};
    await press('수정','.pick .listing');await seen('.ed-section');await press('플랫폼 선택','.app-foot');await heading(/플랫폼 선택|수정할 플랫폼 고르기/);
    await press('1곳 준비 검사','.app-foot');await main(/요청한 수정 범위와 준비 결과가 다릅니다/);
    assert.equal(called('W03'),0);clean();
  });
});

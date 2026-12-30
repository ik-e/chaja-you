import test from 'node:test';
import assert from 'node:assert/strict';
import { FULL, SUPPORTED, lesson, observed, uuid } from '../support/sample-lessons.mjs';
import { workSuite } from '../support/work-suite.mjs';
import { KMONG_PRICE_FIELD } from '../../src/core/work-targets.js';

const url='https://kmong.com/gig/1003605', id=uuid(1), pick={lesson_id:id,platform_id:1}, scoped={...pick,update_fields:[KMONG_PRICE_FIELD]};
const observations={...observed(),registration_status:{state:'present',value:'승인 전',observed_at:'2026-12-28T00:00:00Z'},review:{state:'unsupported'}};
const fixture=(broad=false)=>{const before=structuredClone(FULL),after=structuredClone(FULL);before.lesson.packages[0].pricing.amount=50000;after.lesson.packages[0].pricing.amount=55000;if(broad)after.lesson.title='다른 이름';return lesson(1,{latest:after,applied:[{platform_id:1,url,content:before}],observations:[{platform_id:1,url,...structuredClone(observations)}]});};
const input={field_id:KMONG_PRICE_FIELD,label:'금액',value:[55000]};
const response=(equal=false)=>({target_url:url,update_status:equal?'no_change':'ready',executable:!equal,inputs:[input],missing:[],errors:[],changes:equal?[]:[{field_id:KMONG_PRICE_FIELD,label:'금액',before:[50000],after:[55000]}],effects:equal?[]:['EXTERNAL_UPDATE']});

workSuite('크몽 금액만 수정: 플랫폼→준비→승인 계약',(t,{page,start,press,heading,seen,main,text,foot,works,sent,called,count,primary,approve,clean,until})=>{
  async function open(broad=false){
    for(const p of t.server.state.platforms) p.operations={...SUPPORTED};
    await start('#/settings',{lessons:[fixture(broad)]});await seen('.switch');
    works().listings[1]=[{url,title:'크몽 임시등록물',observation:observations}];works().platformFields[url]=[{field_id:KMONG_PRICE_FIELD,state:'present',value:[50000],observed_at:'2026-12-29T01:00:00Z'}];
    await page.run(()=>{sessionStorage.setItem('cju.lookup-auth.1','confirmed');location.hash='#/platforms/1';});
    await main(/방금 조회한 결과/);
  }
  test('실제 카드 일반 수정에서 차이 기반 금액 범위 자동 결정, 준비에는 범위 1개, 승인은 기존 W03 ID 계약',async()=>{
    await open(); works().prep.forced={1:response()};
    await press('수정','.pick .listing');await seen('.ed-section');await press('수정할 플랫폼 고르기','.app-foot');await heading(/수정할 플랫폼 고르기/);
    assert.doesNotMatch(await text('.app-main'),/금액만 수정/);await press('1곳 준비 검사','.app-foot');
    await heading(/수정 내용 확인/);
    assert.deepEqual(sent('W01'),[{operation:'UPDATE',targets:[scoped]}]);
    assert.match(await text('.review-card'),/상세 조회로 확인한 외부 금액[\s\S]*50,000원[\s\S]*55,000원/);
    assert.equal(await count('.review-card table tbody tr'),1);
    assert.equal(await count('.platform-preview'),0);
    assert.deepEqual(await primary(),[['크몽 1곳 수정 승인',true]]);
    works().hold='running';await approve('크몽 1곳 수정 승인');await heading(/필요 시 로그인/);
    assert.deepEqual(sent('W03'),[{preparation_id:102,targets:[pick]}]);clean();
  });
  test('실제 승인 화면에서 동일 금액은 승인 체크·외부 실행 없음',async()=>{
    await open();works().prep.forced={1:response(true)};await press('수정','.pick .listing');await seen('.ed-section');await press('수정할 플랫폼 고르기','.app-foot');await heading(/수정할 플랫폼 고르기/);await press('1곳 준비 검사','.app-foot');
    await heading(/수정 내용 확인/);await main(/변경할 내용이 없어 승인 또는 외부 저장을 실행하지 않습니다/);
    assert.equal(await count('.work-check'),0);assert.doesNotMatch(await foot(),/금액만 수정 승인/);assert.equal(called('W03'),0);clean();
  });
  test('일반 수정 경로는 범위를 전송하지 않고, 저장된 금액 범위는 관측 상태가 변할 때 해제',async()=>{
    await open(true);await press('수정','.pick .listing');await seen('.ed-section');await press('수정할 플랫폼 고르기','.app-foot');await heading(/수정할 플랫폼 고르기/);await press('1곳 준비 검사','.app-foot');await heading(/수정 내용 확인/);
    assert.deepEqual(sent('W01')[0],{operation:'UPDATE',targets:[pick]});assert.doesNotMatch(await text('.review-card'),/금액만 수정 ·/);
    await open();await press('수정','.pick .listing');await seen('.ed-section');await press('수정할 플랫폼 고르기','.app-foot');await heading(/수정할 플랫폼 고르기/);
    t.server.state.lessons[0].observations[0].registration_status.value='판매중';
    await page.go(t.server.origin+'/?scope-stale#/work');await heading(/수정할 플랫폼 고르기/);await main(/준비한 수정 범위를 해제했습니다/);
    assert.deepEqual(await primary(),[['준비 검사',true]]);assert.equal(called('W01'),0);clean();
  });
  test('준비 응답에서 요청 수정 범위가 빠지면 승인 화면으로 이동하지 않는다',async()=>{
    await open();works().prep.forced={1:{...response(),omit_update_fields:true}};
    await press('수정','.pick .listing');await seen('.ed-section');await press('수정할 플랫폼 고르기','.app-foot');await heading(/수정할 플랫폼 고르기/);await press('1곳 준비 검사','.app-foot');
    await main(/요청한 수정 범위와 준비 결과가 다릅니다/);assert.equal(called('W03'),0);clean();
  });
});

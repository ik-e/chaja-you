import test from 'node:test';
import assert from 'node:assert/strict';
import { FULL, SUPPORTED, lesson, observed, short, uuid } from '../support/sample-lessons.mjs';
import { workSuite } from '../support/work-suite.mjs';
import { KMONG_PRICE_FIELD } from '../../src/core/work-targets.js';

const url='https://kmong.com/gig/1003605', id=uuid(1), pick={lesson_id:id,platform_id:1}, scoped={...pick,update_fields:[KMONG_PRICE_FIELD]};
const observations={...observed(),registration_status:{state:'present',value:'승인 전',observed_at:'2026-12-28T00:00:00Z'},review:{state:'unsupported'}};
const fixture=()=>lesson(1,{latest:structuredClone(FULL),applied:[{platform_id:1,url,content:short('크몽 임시등록물')}],observations:[{platform_id:1,url,...structuredClone(observations)}]});
const input={field_id:KMONG_PRICE_FIELD,label:'금액',value:[55000]};
const response=(equal=false)=>({target_url:url,update_status:equal?'no_change':'ready',executable:!equal,inputs:[input],missing:[],errors:[],changes:equal?[]:[{field_id:KMONG_PRICE_FIELD,label:'금액',before:[50000],after:[55000]}],effects:equal?[]:['EXTERNAL_UPDATE']});

workSuite('크몽 금액만 수정: 플랫폼→준비→승인 계약',(t,{page,start,press,heading,seen,main,text,foot,works,sent,called,count,primary,approve,clean,until})=>{
  async function open(){
    for(const p of t.server.state.platforms) p.operations={...SUPPORTED};
    await start('#/settings',{lessons:[fixture()]});
    works().listings[1]=[{url,title:'크몽 임시등록물',observation:observations}];
    await page.run(()=>{sessionStorage.setItem('cju.lookup-auth.1','confirmed');location.hash='#/platforms/1';});
    await seen('.listing');
    await until('금액만 수정 버튼', async () => page.run(() => [...document.querySelectorAll('.listing button')].some((button) => button.checkVisibility() && button.textContent.trim() === '금액만 수정')));
  }
  test('실제 카드에서 금액만 수정 선택, 준비에는 범위 1개, 승인은 기존 W03 ID 계약',async()=>{
    await open(); works().prep.forced={1:response()};
    await press('금액만 수정','.listing');await heading(/등록할 플랫폼 고르기/);
    await main(/다른 항목은 변경하지 않음/);await press('1곳 준비 검사','.app-foot');
    await heading(/확인하고 승인/);
    assert.deepEqual(sent('W01'),[{operation:'UPDATE',targets:[scoped]}]);
    assert.match(await text('.review-card'),/상세 조회로 확인한 외부 금액[\s\S]*50,000원[\s\S]*55,000원/);
    assert.equal(await count('.review-card table tbody tr'),1);
    assert.equal(await count('.platform-preview'),0);
    assert.deepEqual(await primary(),[['크몽 1건 금액만 수정 승인',true]]);
    works().hold='running';await approve('크몽 1건 금액만 수정 승인');await heading(/플랫폼 로그인/);
    assert.deepEqual(sent('W03'),[{preparation_id:100,targets:[pick]}]);clean();
  });
  test('실제 승인 화면에서 동일 금액은 승인 체크·외부 실행 없음',async()=>{
    await open();works().prep.forced={1:response(true)};await press('금액만 수정','.listing');await heading(/등록할 플랫폼 고르기/);await press('1곳 준비 검사','.app-foot');
    await heading(/확인하고 승인/);await main(/변경할 내용이 없어 승인 또는 외부 저장을 실행하지 않습니다/);
    assert.equal(await count('.work-check'),0);assert.doesNotMatch(await foot(),/금액만 수정 승인/);assert.equal(called('W03'),0);clean();
  });
  test('일반 수정 경로는 범위를 전송하지 않고, 저장된 금액 범위는 관측 상태가 변할 때 해제',async()=>{
    await open();await press('수정','.listing');await heading(/등록할 플랫폼 고르기/);await press('1곳 준비 검사','.app-foot');await heading(/확인하고 승인/);
    assert.deepEqual(sent('W01')[0],{operation:'UPDATE',targets:[pick]});assert.doesNotMatch(await text('.review-card'),/금액만 수정 ·/);
    await open();await press('금액만 수정','.listing');await heading(/등록할 플랫폼 고르기/);
    t.server.state.lessons[0].observations[0].registration_status.value='판매중';
    await page.go(t.server.origin+'/?scope-stale#/work');await heading(/등록할 플랫폼 고르기/);await main(/금액만 수정 선택을 해제했습니다/);
    assert.deepEqual(await primary(),[['준비 검사',true]]);assert.equal(called('W01'),0);clean();
  });
  test('준비 응답에서 요청 수정 범위가 빠지면 승인 화면으로 이동하지 않는다',async()=>{
    await open();works().prep.forced={1:{...response(),omit_update_fields:true}};
    await press('금액만 수정','.listing');await heading(/등록할 플랫폼 고르기/);await press('1곳 준비 검사','.app-foot');
    await main(/요청한 수정 범위와 준비 결과가 다릅니다/);assert.equal(called('W03'),0);clean();
  });
});

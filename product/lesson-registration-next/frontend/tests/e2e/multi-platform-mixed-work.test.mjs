import assert from 'node:assert/strict';
import test from 'node:test';
import { workSuite,workLessons } from '../support/work-suite.mjs';
import { uuid,short } from '../support/sample-lessons.mjs';

const target=platform_id=>({lesson_id:uuid(1),platform_id});

workSuite('mixed platform apply through actual frontend (offline API)',(t,{page,open,row,works,pick,prepare,approve,main,heading,press,called,sent,primary,text,clean,until})=>{
  test('mixed selection separately approves CREATE/UPDATE and preserves UNKNOWN sibling',async()=>{
    const lessons=workLessons();
    lessons[0].draft=short('independent unsaved draft');
    await open(1,{lessons});
    const latest=structuredClone(row(1).latest),draft=structuredClone(row(1).draft),original=structuredClone(row(1).applied[0]);
    Object.assign(works().outcomes,{2:'done',3:'unknown'});
    await prepare('크몽','탈잉','숨고');
    assert.deepEqual(sent('W02')[0],{targets:[target(1),{platform_id:2},{platform_id:3}],allow_login:true});
    assert.deepEqual(sent('W01')[0],{operation:'CREATE',targets:[target(2),target(3)]});
    assert.equal(called('W03'),0);
    await approve('탈잉·숨고 2곳에 등록 승인');
    await heading(/결과 확인/);
    await main(/반영됐는지 확인하지 못했습니다/);
    assert.equal(called('W03'),1);
    assert.deepEqual(sent('W03')[0].targets,[target(2),target(3)]);
    assert.deepEqual(row(1).latest,latest);assert.deepEqual(row(1).draft,draft);
    assert.deepEqual(row(1).applied.find(a=>a.platform_id===1),original);
    assert.deepEqual(row(1).applied.map(a=>a.platform_id),[1,2]);
    assert.match(await text('.app-main'),/수정 · 크몽/);
    assert.doesNotMatch(await text('.app-main'),/다시 준비/);
    await press('남은 플랫폼 준비','.app-foot');
    await heading(/수정 내용 확인/);
    assert.equal(called('W03'),1,'remaining group requires separate approval');
    assert.deepEqual(sent('W02')[1],{targets:[target(1)],allow_login:true});
    const observed=sent('W01')[1];
    assert.equal(observed.operation,'UPDATE');assert.equal(observed.targets.length,1);
    assert.deepEqual({...observed.targets[0],observation_work_id:undefined},{...target(1),observation_work_id:undefined});
    assert.ok(Number.isSafeInteger(observed.targets[0].observation_work_id));
    assert.deepEqual(await primary(),[['크몽 1곳 수정 승인',true]]);
    await approve('크몽 1곳 수정 승인');await heading(/결과 확인/);
    assert.equal(called('W03'),2);assert.deepEqual(sent('W03')[1].targets,[target(1)]);
    assert.deepEqual(row(1).latest,latest);assert.deepEqual(row(1).draft,draft);
    assert.deepEqual(row(1).applied.find(a=>a.platform_id===1).content,latest);
    assert.deepEqual(row(1).applied.map(a=>a.platform_id),[1,2]);
    assert.match(await text('.app-main'),/등록 결과 보기/);
    await press('등록 결과 보기');await until('previous partial result',async()=>(await text('.app-main')).includes('반영됐는지 확인하지 못했습니다'));
    assert.equal(called('W03'),2);clean();
  });

  test('confirmed, failed and unknown goals allow retry only for proven no-effect',async()=>{
    await open(2);
    Object.assign(works().outcomes,{1:'done',2:'failed',3:'unknown'});
    await prepare('크몽','탈잉','숨고');await approve('3곳에 등록 승인');await heading(/결과 확인/);
    await main(/반영됐는지 확인하지 못했습니다/);
    assert.deepEqual(row(2).applied.map(a=>a.platform_id),[1]);
    await press('이 1건 다시 준비');await heading(/등록 내용 확인/);
    assert.equal(called('W03'),1,'retry is only preparation, not automatic execution');
    assert.deepEqual(sent('W01')[1],{operation:'CREATE',targets:[{lesson_id:uuid(2),platform_id:2}]});
    assert.deepEqual(await primary(),[['탈잉 1곳에 등록 승인',true]]);
    clean();
  });

  test('one authentication failure keeps mixed selection unapproved, explicit retry refreshes W02',async()=>{
    await open(1);
    works().readErrors[1]='EXTERNAL_AUTH_REQUIRED';
    await pick('크몽');await pick('탈잉');
    await press('2곳 준비 검사','.app-foot');
    await main(/등록 또는 수정 대상을 확정하지 못한 곳이 있습니다/);
    assert.equal(called('W01'),0);assert.equal(called('W03'),0);
    assert.deepEqual(sent('W02'),[{targets:[target(1),{platform_id:2}],allow_login:true}]);
    delete works().readErrors[1];
    await press('선택한 곳 다시 확인','.app-main');await heading(/등록 내용 확인/);
    assert.equal(called('W03'),0);
    assert.deepEqual(sent('W02'),[{targets:[target(1),{platform_id:2}],allow_login:true},{targets:[target(1),{platform_id:2}],allow_login:true}]);
    assert.deepEqual(sent('W01'),[{operation:'CREATE',targets:[target(2)]}]);
    assert.match(await text('.app-main'),/수정 · 크몽/);
    clean();
  });

  test('retrying a failed CREATE goal first preserves the pending UPDATE and previous results',async()=>{
    await open(1);
    Object.assign(works().outcomes,{2:'failed',3:'unknown'});
    await prepare('크몽','탈잉','숨고');await approve('탈잉·숨고 2곳에 등록 승인');await heading(/결과 확인/);
    const firstWork=[...works().rows].filter(([,w])=>w.operation==='CREATE').at(-1)[0];
    const firstResult=structuredClone(works().rows.get(firstWork).results);
    await main(/반영됐는지 확인하지 못했습니다/);
    delete works().outcomes[2];
    await press('이 1건 다시 준비');await heading(/등록 내용 확인/);
    assert.equal(called('W03'),1);
    assert.deepEqual(sent('W02')[1],{targets:[{platform_id:2}],allow_login:true});
    assert.deepEqual(sent('W01')[1],{operation:'CREATE',targets:[target(2)]});
    assert.match(await text('.app-main'),/수정 · 크몽/);
    await approve('탈잉 1곳에 등록 승인');await heading(/결과 확인/);
    assert.equal(called('W03'),2);
    const retryWork=[...works().rows].filter(([,w])=>w.operation==='CREATE').at(-1)[0];
    assert.deepEqual(row(1).applied.map(a=>a.platform_id),[1,2]);
    assert.deepEqual(works().rows.get(firstWork).results,firstResult);
    await press('남은 플랫폼 준비','.app-foot');await heading(/수정 내용 확인/);
    assert.equal(called('W03'),2);
    assert.deepEqual(sent('W02')[2],{targets:[target(1)],allow_login:true});
    assert.equal(sent('W01')[2].operation,'UPDATE');assert.equal(sent('W01')[2].targets[0].platform_id,1);
    await approve('크몽 1곳 수정 승인');await heading(/결과 확인/);
    assert.equal(called('W03'),3);
    assert.deepEqual(works().rows.get(firstWork).results,firstResult);
    assert.match(await text('.app-main'),/등록 결과 보기/);
    assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.app-main a')].filter(a=>a.textContent.trim()==='등록 결과 보기').map(a=>a.getAttribute('href'))),[`#/works/${firstWork}`,`#/works/${retryWork}`]);
    assert.deepEqual(row(1).applied.map(a=>a.platform_id),[1,2]);
    clean();
  });
});

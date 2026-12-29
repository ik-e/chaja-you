import assert from 'node:assert/strict';
import test from 'node:test';
import { createDesk } from '../../src/core/work-desk.js';
import { readPrepared } from '../../src/core/preparation.js';
import { KMONG_PRICE_FIELD, canPriceOnly, priceOnlyState, preparationTarget, scopeResponseMatches, retrySelection } from '../../src/core/work-targets.js';
import { lesson, short, uuid, SUPPORTED } from '../support/sample-lessons.mjs';

const id=uuid(1), url='https://kmong.com/gig/1003605', platform={platform_id:1,name:'크몽',operations:SUPPORTED};
const fields=[KMONG_PRICE_FIELD], pick={lesson_id:id,platform_id:1}, scoped={...pick,update_fields:fields};
const observed={platform_id:1,url,registration_status:{state:'present',value:'승인 전'}};
const l=lesson(1,{latest:short('저장 레슨'),applied:[{platform_id:1,url,content:short('외부 레슨')}],observations:[observed]});
const memory=()=>{const m=new Map();return {getItem:k=>m.get(k)??null,remember:(k,v)=>m.set(k,v),forget:k=>m.delete(k)};};
const input={field_id:KMONG_PRICE_FIELD,label:'금액',value:[55000]};
const changed={field_id:KMONG_PRICE_FIELD,label:'금액',before:[50000],after:[55000]};
const target={...scoped,target_url:url,executable:true,update_status:'ready',inputs:[input],changes:[changed],effects:['EXTERNAL_UPDATE'],missing:[],errors:[]};

test('금액만 수정은 정확한 크몽 승인 전 연결과 저장된 레슨만 허용한다',()=>{
  assert.equal(priceOnlyState(platform,l),true);
  assert.equal(canPriceOnly(platform,url,observed),true);
  for(const p of [{...platform,name:'숨고'},{...platform,homepage_url:'https://other.example'},{...platform,operations:{...SUPPORTED,UPDATE:'unsupported'}}]) assert.equal(priceOnlyState(p,l),false);
  assert.equal(priceOnlyState(platform,{...l,latest:null}),false);
  assert.equal(priceOnlyState(platform,{...l,applied:[...l.applied,...l.applied]}),false);
  assert.equal(priceOnlyState(platform,{...l,observations:[]}),false);
  assert.equal(canPriceOnly(platform,url,{registration_status:{state:'present',value:'판매중'}}),false);
  assert.equal(canPriceOnly(platform,'https://evil.example/gig/1003605',observed),false);
});
test('명시 범위는 W01에만 전달하고 보완값·자료 제외는 금액 수정에 섞지 않는다',()=>{
  assert.deepEqual(preparationTarget(scoped,{supplement:{bad:1},omit_materials:true}),scoped);
  assert.deepEqual(preparationTarget(pick,{supplement:{X:1},omit_materials:false}),{...pick,supplement:{X:1},omit_materials:false});
  assert.deepEqual(preparationTarget(pick),pick);
  assert.throws(()=>preparationTarget({...pick,update_fields:['TITLE']}));
});
test('준비 결과에서 범위·대상이 달라지면 승인하지 않는다',()=>{
  assert.equal(scopeResponseMatches('UPDATE',[scoped],[target]),true);
  for(const result of [[{...target,update_fields:[]}],[pick],[{...target,platform_id:4}],[target,{lesson_id:uuid(2),platform_id:4}],[target,target]]) assert.equal(scopeResponseMatches('UPDATE',[scoped],result),false);
  assert.equal(scopeResponseMatches('CREATE',[scoped],[target]),false);
  assert.equal(scopeResponseMatches('UPDATE',[pick],[target]),false);
  assert.equal(scopeResponseMatches('UPDATE',[pick],[pick]),true);
});
test('UI 검토는 관측된 금액→DB 금액 1행만 승인하고 동일값은 실행하지 않는다',()=>{
  const r=readPrepared(target,'UPDATE');assert.equal(r.state,'ready');assert.deepEqual(r.changes,[{label:'패키지 금액',before:'50,000원',after:'55,000원',known:true}]);assert.deepEqual(r.values,[]);
  const noChange=readPrepared({...target,update_status:'no_change',executable:false,changes:[],effects:[]},'UPDATE');
  assert.equal(noChange.state,'no_change');assert.deepEqual(noChange.problems,[]);assert.deepEqual(noChange.values,[['패키지 금액','55,000원']]);assert.deepEqual(noChange.effects,[]);
  for(const tampered of [{...target,changes:[{...changed,before:undefined}]},{...target,changes:[{...changed,after:[50000]}]},{...target,inputs:[input,{field_id:'title',value:'changed'}]},{...target,changes:[{...changed,before:[55000]}]},{...target,update_status:'no_change'},{...target,target_url:'https://wrong.example/gig/1003605'},{...target,update_status:undefined}]) assert.equal(readPrepared(tampered,'UPDATE').state,'blocked');
  const blocked=readPrepared({...target,update_status:'blocked',executable:false,inputs:[],changes:[],effects:[],errors:[{code:'WRITE_PLAN_UNAVAILABLE',message:'기존 금액을 확인하지 못했습니다.'}]},'UPDATE');
  assert.equal(blocked.state,'blocked');assert.match(blocked.problems[0].text,/기존 금액/);assert.match(blocked.guidance[0].text,/상세 정보/);
});
test('세션, 준비 재사용, 승인 ID 및 재시도는 범위를 보존하고 범위를 새로 선택하게 한다',()=>{
  const store=memory(); const desk=createDesk(store);
  desk.fromPlatform({operation:'UPDATE',platform_id:1,lesson_id:id,update_fields:fields});
  assert.deepEqual(createDesk(store).session.picks,[scoped]);
  desk.prepared({operation:'UPDATE',picks:[scoped],lessons:[l],preparation:{preparation_id:7,targets:[target]}});
  assert.equal(desk.reusable({operation:'UPDATE',picks:[scoped],lessons:[l]}),true);
  assert.equal(desk.reusable({operation:'UPDATE',picks:[pick],lessons:[l]}),false);
  desk.submitting([target]);assert.deepEqual(desk.session.submit,{preparation_id:7,targets:[pick]});
  desk.accepted(20);assert.deepEqual(createDesk(store).works[0].targets,[scoped]);
  const name=()=> '크몽';
  assert.deepEqual(retrySelection('UPDATE',[pick],[target],undefined,name),{targets:[scoped],explicit:false});
  assert.deepEqual(retrySelection('UPDATE',[pick],[pick],[scoped],name),{targets:[scoped],explicit:false});
  assert.deepEqual(retrySelection('UPDATE',[pick],[pick],undefined,name),{targets:[pick],explicit:true});
  assert.deepEqual(retrySelection('UPDATE',[pick],[pick],[pick],name),{targets:[pick],explicit:false});
  desk.retry({from:{platform_id:1},operation:'UPDATE',targets:[scoped],explicit:true});assert.deepEqual(desk.session.picks,[]);assert.equal(desk.auto,false);
  assert.throws(()=>desk.fromPlatform({operation:'CREATE',platform_id:1,lesson_id:id,update_fields:fields}));
});

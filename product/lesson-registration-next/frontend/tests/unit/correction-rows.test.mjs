import assert from 'node:assert/strict';
import test from 'node:test';
import {correctionRows,conciseCorrectionReasons,liveCorrectionNotes,kmongPriceOptions} from '../../src/ui/work/corrections.js';
const make=(id,pid,problems)=>({lesson_id:id,platform_id:pid,problems});
const options={nameOf:id=>['','크몽','숨고','프람피'][id],lessonTitle:id=>id,optionsFor:()=>[{label:'보완하기'}]};
const p=(label,path,kind='required')=>({label,path,kind,text:kind==='required'?`${label} 입력이 필요합니다.`:`${label}: 값을 확정하지 못했습니다.`});
test('same exact lesson field merges platforms and category levels without dropping distinct reasons',()=>{
  const rows=correctionRows([make('A',1,[p('1차 카테고리','/latest/lesson/subject'),p('2차 카테고리','/latest/lesson/subject'),p('3차 카테고리','/latest/lesson/subject')]),make('A',2,[p('1차 카테고리','/latest/lesson/subject')]),make('B',1,[p('1차 카테고리','/latest/lesson/subject')])],options);
  assert.equal(rows.length,2);assert.equal(rows[0].title,'레슨 주제·카테고리');assert.equal(rows[0].reasons.length,3);assert.deepEqual(rows[0].reasons[0].platforms,['크몽','숨고']);assert.equal(rows[1].lesson_id,'B');
});
test('mapping and required are separate reasons; ambiguous and different package paths stay separate',()=>{
  const rows=correctionRows([make('A',1,[p('금액','/latest/lesson/packages/0/pricing/amount'),p('금액','/latest/lesson/packages/1/pricing/amount'),p('금액','/latest/lesson/packages/0/pricing/amount','mapping'),p('설정','/latest/lesson','mapping'),p('지역','/latest/lesson','mapping'),p('연결 오류',null,'mapping')])],options);
  assert.equal(rows.length,4);assert.equal(rows[0].reasons.length,2);assert.deepEqual(rows[0].reasons.map(x=>x.kind),['required','mapping']);assert.equal(rows[1].field,'packages.1.amount');assert.equal(rows[2].field,null);assert.equal(rows[2].action,'레슨 확인');assert.equal(rows[3].field,null);
});

test('inline correction groups repeated reasons and preserves unique server conditions',()=>{const reasons=[{kind:'required',text:'1차 카테고리 입력이 필요합니다.',platforms:['크몽']},{kind:'required',text:'2차 카테고리 입력이 필요합니다.',platforms:['크몽']},{kind:'required',text:'3차 카테고리 입력이 필요합니다.',platforms:['크몽','숨고']}];assert.deepEqual(conciseCorrectionReasons(reasons),[{text:'입력 필요',platforms:['크몽','숨고']}]);assert.deepEqual(conciseCorrectionReasons([{kind:'condition',code:'LENGTH_EXCEEDED',text:'최대 글자 수를 초과했습니다.',platforms:['숨고']}],[{platform:'숨고',kind:'condition',text:'숨고(견적) · 20자 이하'}]),[{text:'20자 이하',platforms:['숨고']}]);assert.deepEqual(conciseCorrectionReasons([{kind:'mapping',code:'MAPPING_UNCONFIRMED',text:'총 비용 또는 시간당 비용을 선택해 주세요.',platforms:['숨고']}]),[{text:'총 비용 또는 시간당 비용을 선택해 주세요.',platforms:['숨고']}]);});

test('변환 미확정만 있고 구체적인 입력 조건이 없다면 플랫폼 이름만 남긴다',()=>{
 const reason={kind:'mapping',code:'MAPPING_UNCONFIRMED',text:'저장된 레슨에서 이 값을 확정하지 못했습니다.',platforms:['크몽']};
 assert.deepEqual(conciseCorrectionReasons([reason]),[{text:'',platforms:['크몽']}]);
 assert.deepEqual(conciseCorrectionReasons([reason],[{platform:'크몽',kind:'condition',text:'크몽 · 레슨 주제 선택'}]),[{text:'레슨 주제 선택',platforms:['크몽']}]);
});

test('Soomgo quote package-count correction preserves the entire product section',()=>{
 const problem={...p('견적 상품의 개수','/latest/lesson/packages'),fieldId:'SOOMGO-QUOTE-AMOUNT'};
 const [r]=correctionRows([make('A',2,[problem])],options);
 assert.equal(r.field,'packages');assert.equal(r.title,'상품 구성');assert.equal(r.action,'보완하기');
 assert.deepEqual(conciseCorrectionReasons(r.reasons),[{text:'견적 상품 1개 필요',platforms:['숨고']}]);
});

test('live correction retains only unmet platform warnings, restores them when input becomes invalid',()=>{
 const row={field:'lesson.title',path:'/latest/lesson/title',reasons:[{kind:'condition',code:'LENGTH_EXCEEDED',text:'최대 글자 수를 초과했습니다.',platforms:['크몽','숨고']}]};
 const warning=(platform,message)=>({platform,field:'lesson.title',kind:'condition',message});
 const initial=[warning('크몽','최대 30자'),warning('숨고','최대 20자')];
 assert.deepEqual(liveCorrectionNotes(row,{initial,current:[initial[1]]}),[{text:'최대 20자',platforms:['숨고']}]);
 assert.deepEqual(liveCorrectionNotes(row,{initial,current:[]}),[]);
 assert.deepEqual(liveCorrectionNotes(row,{initial,current:initial}),[{text:'최대 30자',platforms:['크몽']},{text:'최대 20자',platforms:['숨고']}]);
});
test('exact missing input clears only after valid entry; unknown provider condition remains',()=>{
 const row={field:'lesson.notice',path:'/latest/lesson/notice',reasons:[{kind:'required',text:'공지 입력이 필요합니다.',platforms:['숨고']}]};
 const before={lesson:{}},after={lesson:{notice:'안내'}};
 assert.deepEqual(liveCorrectionNotes(row,{before,after}),[]);
 assert.ok(liveCorrectionNotes(row,{before,after,errors:new Map([['lesson.notice','오류']])}).length);
 assert.ok(liveCorrectionNotes(row,{before,after:before}).length);
 const unverified={...row,reasons:[{kind:'mapping',code:'PROVIDER_ONLY',text:'외부 조건 확인',platforms:['숨고']}]};
 assert.ok(liveCorrectionNotes(unverified,{before,after}).length);
});

test('Kmong price maps missing VAT and prerequisites to exact package fields, not every package',()=>{
 const problem={fieldId:'KMONG-P08.3.1-F04',path:'/latest/lesson/packages[]/pricing',kind:'mapping',code:'MAPPING_UNCONFIRMED',text:'값을 확정하지 못했습니다.'};
 const valid={pricing:{amount:10000,price_time_unit:'TOTAL',tax_included:true}};
 assert.deepEqual(kmongPriceOptions({latest:{lesson:{packages:[]}}},problem).map(o=>o.field),['packages.0.amount','packages.0.unit','packages.0.tax']);
 const opts=kmongPriceOptions({latest:{lesson:{packages:[valid,{pricing:{amount:20000,price_time_unit:'TOTAL',tax_included:false}}]}}},problem);
 assert.deepEqual(opts.map(o=>o.field),['packages.1.tax']);
 const [r]=correctionRows([make('A',1,[problem])],{...options,optionsFor:()=>opts});
 assert.equal(r.title,'상품 2 · 세금');assert.equal(r.reasons[0].path,'/latest/lesson/packages/1/pricing/tax_included');
 const after=tax=>({lesson:{packages:[valid,{pricing:{tax_included:tax}}]}});
 assert.ok(liveCorrectionNotes(r,{after:after(false)}).length);
 assert.deepEqual(liveCorrectionNotes(r,{after:after(true)}),[]);
 assert.ok(liveCorrectionNotes(r,{after:after(undefined)}).length);
});

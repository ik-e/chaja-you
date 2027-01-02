import assert from 'node:assert/strict';
import test from 'node:test';
import { blankForm, toForm } from '../../src/core/lesson-schema.js';
import { lessonPlatformPrecheck, precheckWarningText, currentPrecheckPlatforms } from '../../src/core/lesson-platform-precheck.js';
const platform=(name,id,op='supported')=>({name,platform_id:id,operations:{CREATE:op,READ:op,UPDATE:op}});
const ps=[platform('크몽',1),platform('숨고',2),platform('프람피',3),platform('힙합플레이야',4,'unsupported')];
test('local advisory distinguishes supported platforms and does not require explicit subject when keywords exist',()=>{
  const f=toForm({lesson:{title:'음악 레슨을 위한 기초 과정',description:'수업 소개',keywords:['랩'],packages:[{pricing:{amount:10000,price_time_unit:'TOTAL'}}]}});
  const rows=lessonPlatformPrecheck(f,[],ps);
  assert.ok(rows.some(x=>x.platform==='크몽'&&x.field==='material:cover_image'));
  assert.ok(!rows.some(x=>x.platform==='크몽'&&x.field==='lesson.keywords'));
  assert.ok(!rows.some(x=>x.platform==='숨고'));
  assert.ok(!rows.some(x=>x.platform==='힙합플레이야'));
  assert.equal(currentPrecheckPlatforms(ps,null,null).size,3);
});
test('missing fields identify platform and actual local format without imposing a save blocker',()=>{
  const f=blankForm(), rows=lessonPlatformPrecheck(f,[],ps);
  const title=rows.find(x=>x.platform==='크몽'&&x.field==='lesson.title');
  assert.match(precheckWarningText(title),/크몽 · 필수 · 10~30자/);
  assert.ok(rows.some(x=>x.platform==='숨고'&&x.field==='packages'));
});

const valid=()=>toForm({lesson:{title:'실용 음악 기초 레슨',subject:'보컬',description:'수업 소개',packages:[{title:'기초반',pricing:{amount:10000,price_time_unit:'TOTAL',class_count:2,minutes_per_class:60},participants:{min:1,max:1,purposes:['취미'],levels:['초급']},schedule:[{location:{mode:'ONLINE',online_meeting_place:'Zoom'}}],curriculum:{items:[{title:'기초',description:'발성 기초 연습'}]}}]}});
const targets=ps.filter(p=>['숨고','프람피'].includes(p.name));
test('valid four target inputs: profile is optional for quote; service and curriculum can be prepared',()=>{
 const f=valid();assert.deepEqual(lessonPlatformPrecheck(f,[],targets),[]);
 f.profile.activity_name='가'.repeat(30);f.profile.summary='가'.repeat(80);f.profile.description='가'.repeat(30);assert.deepEqual(lessonPlatformPrecheck(f,[],targets),[]);
});
test('Soomgo profile edits and quote separately identify exact formats; unchanged profile is not a quote requirement',()=>{
 const f=valid();f.profile.activity_name='가'.repeat(31);f.profile.summary='가'.repeat(81);f.profile.description='가'.repeat(29);f.lesson.title='가'.repeat(21);f.packages[0].scope='PER_PERSON';f.packages[0].min='2';f.packages[0].max='4';
 const r=lessonPlatformPrecheck(f,[],targets.filter(p=>p.name==='숨고'));
 assert.equal(r.filter(x=>x.target==='숨고(프로필 수정)').length,3);
 assert.ok(r.some(x=>x.target==='숨고(견적)'&&x.field==='packages.0.scope'));
 assert.ok(r.some(x=>x.target==='숨고(견적)'&&x.field==='lesson.title'));
 assert.ok(lessonPlatformPrecheck(f,[],targets,null,null,{activity_name:f.profile.activity_name,summary:f.profile.summary,description:f.profile.description}).every(x=>x.target!=='숨고(프로필 수정)'));
});
test('Prompie service membership needs explicit matching subject, not a keyword; curriculum checks exact price, stage, location',()=>{
 const f=valid();f.lesson.subject='음악';f.lesson.keywords=['보컬'];const p=f.packages[0];p.amount='10001';p.items[0].title='가'.repeat(51);p.items[0].description='가'.repeat(1001);p.places[0].online='https://example.com';
 const only=targets.filter(p=>p.name==='프람피');const r=lessonPlatformPrecheck(f,[],only);
 for(const [field,target] of [['lesson.subject','프람피(서비스)'],['packages.0.amount','프람피(커리큘럼)'],['packages.0.items.0.title','프람피(커리큘럼)'],['packages.0.items.0.description','프람피(커리큘럼)'],['packages.0.places.0.online','프람피(커리큘럼)']])assert.ok(r.some(x=>x.field===field&&x.target===target),JSON.stringify(r));
 assert.ok(!lessonPlatformPrecheck(f,[],only,{applied:[{platform_id:3}]}).some(x=>x.target==='프람피(서비스)'));
});

test('second stage alone is flagged and existing good first stage is not',()=>{
 const f=valid(),p=f.packages[0];p.items.push({title:'심화',description:'가'.repeat(1001)});p.stages=[{title:'기초',items:[0]},{title:'심화',items:[1]}];
 const r=lessonPlatformPrecheck(f,[],targets.filter(x=>x.name==='프람피'));
 assert.ok(r.some(x=>x.field==='packages.0.items.1.description'));
 assert.ok(!r.some(x=>x.field==='packages.0.items.0.description'));
 p.items[1].description='가'.repeat(1000);assert.deepEqual(lessonPlatformPrecheck(f,[],targets.filter(x=>x.name==='프람피')),[]);
});
test('quote-only group scope omission is allowed; explicit scope requires exact single participant',()=>{
 const f=valid(),p=f.packages[0],only=targets.filter(x=>x.name==='숨고');p.min='2';p.max='4';assert.deepEqual(lessonPlatformPrecheck(f,[],only),[]);
 p.scope='PER_GROUP';assert.ok(lessonPlatformPrecheck(f,[],only).some(x=>x.field==='packages.0.scope'));p.min='1';p.max='1';assert.deepEqual(lessonPlatformPrecheck(f,[],only),[]);
});

test('a directly linked Soomgo profile does not inherit quote title, description maximum, package or unit requirements',()=>{
 const base={applied:[{platform_id:2,url:'https://soomgo.com/profile/users/123?from=my_info_preview'}]};
 const f=toForm({profile:{activity_name:'강사',summary:'소개'},lesson:{description:'가'.repeat(1001)}});
 assert.deepEqual(lessonPlatformPrecheck(f,[],targets.filter(x=>x.name==='숨고'),base),[]);
 f.lesson.description='가'.repeat(29);
 const r=lessonPlatformPrecheck(f,[],targets.filter(x=>x.name==='숨고'),base);
 assert.deepEqual(r.map(x=>[x.target,x.field,x.message]),[['숨고(프로필 수정)','lesson.description','30자 이상']]);
});

test('Kmong checks missing procedure and native package, media, price and location formats',()=>{
 const f=valid(),p=f.packages[0];f.lesson.subject='랩';f.lesson.description='가'.repeat(20001);p.title='가'.repeat(21);p.description='가'.repeat(61);p.amount='10001';p.items[0].description='짧음';p.places[0].mode='IN_PERSON';p.places[0].negotiable=false;p.places[0].region='서울';p.places[0].visibility='REGION_ONLY';
 const r=lessonPlatformPrecheck(f,[{url:'https://example.com/materials/1234',purpose:'cover_image',targets:['/lesson'],type:'image/png',size:6*1024**2,width:600,height:400}],ps.filter(x=>x.name==='크몽'));
 for(const field of ['lesson.description','lesson.platformSource.kmong.service_process','packages.0.title','packages.0.description','packages.0.amount','packages.0.items.0.description','packages.0.places.0.address','material:cover_image'])assert.ok(r.some(x=>x.field===field),field);
 const base={applied:[{platform_id:1,url:'https://kmong.com/gig/1'}]};const update=lessonPlatformPrecheck(f,[],ps.filter(x=>x.name==='크몽'),base);
 assert.ok(update.some(x=>x.field==='packages.0.amount'));assert.ok(!update.some(x=>x.field==='material:cover_image'));
});
test('HipHopPlaya requires actual lesson body and a disambiguated ad category',()=>{
 const f=blankForm();f.lesson.title='구인';f.lesson.summary='소개';
 const only=[platform('힙합플레이야',4)];let r=lessonPlatformPrecheck(f,[],only);
 assert.ok(r.some(x=>x.field==='lesson.description'));assert.ok(r.some(x=>x.field==='lesson.keywords'));
 f.lesson.title='보컬 레슨';f.lesson.description='음악 레슨 안내';f.lesson.subject='보컬';r=lessonPlatformPrecheck(f,[],only);assert.deepEqual(r,[]);
 f.lesson.keywords=['홍보','구인'];assert.ok(lessonPlatformPrecheck(f,[],only).some(x=>x.field==='lesson.keywords'));
});
test('Prompie checks long title and actual composed body without requiring one exact field as the only source',()=>{
 const f=valid(),p=f.packages[0];p.title='가'.repeat(21);p.description='가'.repeat(10001);
 const r=lessonPlatformPrecheck(f,[],targets.filter(x=>x.name==='프람피'));assert.ok(r.some(x=>x.field==='packages.0.title'));assert.ok(r.some(x=>x.field==='packages.0.description'));
});

test('curriculum image warning points to the affected item, not every image panel',()=>{
 const f=valid(),target='/lesson/packages/0/curriculum/items/0';
 const r=lessonPlatformPrecheck(f,[{url:'https://example.com/1',purpose:'curriculum_image',targets:[target]},{url:'https://example.com/2',purpose:'curriculum_image',targets:[target]}],ps.filter(x=>x.name==='크몽'));
 assert.ok(r.some(x=>x.field==='material:curriculum_image:'+target&&x.message.includes('1장')));assert.ok(!r.some(x=>x.field==='material:curriculum_image:'+target&&x.message.includes('미검증')));
});

test('Kmong procedure derives from titled learning items, not standalone stage or session names',()=>{
 const f=valid(),p=f.packages[0],only=ps.filter(x=>x.name==='크몽');
 p.items=[{title:'',description:'가'.repeat(120)}];
 p.stages=[{title:'가'.repeat(60),items:[0]}];p.classes=[{title:'나'.repeat(60),items:[0]}];
 const process=r=>r.some(x=>x.field==='lesson.platformSource.kmong.service_process');
 assert.ok(process(lessonPlatformPrecheck(f,[],only)));
 p.items[0].title='발성 연습';
 assert.equal(process(lessonPlatformPrecheck(f,[],only)),false);
});

test('forbidden symbol guidance displays actual characters, not developer terminology',()=>{
 const f=valid();f.lesson.keywords=['보컬'+String.fromCharCode(96)];f.lesson.description='가'.repeat(100)+'<';
 const r=lessonPlatformPrecheck(f,[],ps.filter(x=>x.name==='크몽'));
 for(const field of ['lesson.keywords','lesson.description']) {
  const row=r.find(x=>x.field===field);
  assert.ok(row,field);
  assert.ok(row.message.includes('사용할 수 없는 특수문자: 「<」「'+String.fromCharCode(96)+'」'));
 }
});

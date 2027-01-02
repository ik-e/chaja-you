import assert from 'node:assert/strict';
import test from 'node:test';
import { blankForm, blankPackage, fieldForPointer, hasLatestValue, moveOffRow, readForm, slotError, stripSnapshot, toForm } from '../../src/core/lesson-schema.js';
import { openapi, validate } from '../support/contract.mjs';
import { FULL } from '../support/sample-lessons.mjs';

const valid = (content) => validate(openapi.components.schemas.Content, content);
const make = (edit) => { const form = blankForm(); edit(form, form.packages[0]); return readForm(form); };
const errorsOf = (edit) => Object.fromEntries(make(edit).errors);

test('계약의 모든 항목이 화면 값으로 바뀌었다가 그대로 돌아온다', () => {
  assert.deepEqual(valid(FULL), []); const r = readForm(toForm(FULL)); assert.deepEqual(r.content, FULL); assert.equal(r.errors.size, 0); assert.deepEqual(readForm(toForm({})).content, {}); assert.deepEqual(readForm(blankForm()).content, {});
});
test('비어 있는 칸과 줄은 내용에 넣지 않고, 만든 내용은 늘 계약에 맞는다', () => {
  const r = make((f, p) => { f.lesson.title = '제목'; f.packages.push(blankPackage()); f.packages[1].count = '4'; p.places[0].mode = 'ONLINE'; });
  assert.deepEqual(r.content, { lesson: { title: '제목', packages: [{ schedule: [{ location: { mode: 'ONLINE' } }] }, { pricing: { class_count: 4 } }] } }); assert.deepEqual(valid(r.content), []);
});
test('공백만 있는 값, 숫자 아님, 짝이 빠진 값은 그 칸의 오류로 알린다', () => {
  assert.match(errorsOf((f) => { f.lesson.title = '  '; })['lesson.title'], /공백/);
  assert.match(errorsOf((f, p) => { p.amount = '오만 원'; p.unit = 'TOTAL'; })['packages.0.amount'], /숫자만/);
  assert.deepEqual(Object.keys(errorsOf((f, p) => { p.amount = '50,000'; })), ['packages.0.unit']); assert.deepEqual(Object.keys(errorsOf((f, p) => { p.unit = 'TOTAL'; })), ['packages.0.amount']);
  assert.equal(make((f, p) => { p.amount = '0'; p.unit = 'TOTAL'; }).content.lesson.packages[0].pricing.amount, 0);
  for (const [key, value] of [['minutes', '0'], ['count', '1.5'], ['min', '-1'], ['max', '99999999999999999999']]) assert.ok(errorsOf((f, p) => { p[key] = value; })[`packages.0.${key}`], key);
  assert.match(errorsOf((f, p) => { p.min = '3'; p.max = '2'; })['packages.0.max'], /최소/); assert.ok(errorsOf((f, p) => { p.places[0].venue = 'OTHER_SITE'; })['packages.0.places.0.mode']);
  assert.deepEqual(Object.keys(errorsOf((f) => { f.faq[0].question = '질문'; })), ['faq.0.answer']); assert.deepEqual(Object.keys(errorsOf((f) => { f.credentials[0].description = '공연'; })), ['credentials.0.type']);
  assert.ok(errorsOf((f) => { Object.assign(f.credentials[0], { type: '공연', description: 'x', start: '2020-13' }); })['credentials.0.start']); assert.ok(errorsOf((f) => { Object.assign(f.credentials[0], { type: '공연', description: 'x', start: '2020-05', end: '2020-04' }); })['credentials.0.end']);
  assert.ok(errorsOf((f) => { f.contacts = [{ type: 'PHONE', value: '1', public: false }, { type: 'PHONE', value: '1', public: false }]; })['contacts.1.value']);
  assert.ok(errorsOf((f, p) => { p.places[0].adding = { day: 'MON', start: '10:00', end: '' }; })['packages.0.places.0.times'], '추가를 누르지 않은 시간'); assert.ok(errorsOf((f) => { f.lesson.adding = '랩'; })['lesson.keywords']);
});
test('미정은 빈칸과 다르고, 제한 없음도 값이다', () => {
  assert.deepEqual(make((f, p) => { p.undecided = true; p.noMax = true; p.min = '2'; }).content.lesson.packages, [{ participants: { min: 2, max: null }, pricing: { class_count: null } }]);
});
test('대면과 온라인 값을 섞어 저장하지 않지만, 되돌리면 적어 둔 값이 남아 있다', () => {
  const form = toForm(FULL); const place = form.packages[0].places[0]; place.mode = 'ONLINE'; place.online = 'Zoom';
  assert.deepEqual(readForm(form).content.lesson.packages[0].schedule[0].location, { mode: 'ONLINE', online_meeting_place: 'Zoom' }); place.mode = 'IN_PERSON'; assert.equal(readForm(form).content.lesson.packages[0].schedule[0].location.region, '서울 마포구');
});
test('가능 시간: 형식, 순서, 24:00, 겹침', () => {
  const had = [{ day: 'MON', start: '18:00', end: '21:00' }]; const slot = (day, start, end) => slotError({ day, start, end }, had);
  assert.equal(slot('MON', '21:00', '24:00'), null); assert.equal(slot('TUE', '18:00', '21:00'), null); assert.match(slot('MON', '20:00', '22:00'), /겹/); assert.match(slot('MON', '10:00', '10:00'), /늦어야/); for (const bad of ['24:00', '9:00', '25:00', '']) assert.match(slot('TUE', bad, '24:00'), /18:00/); assert.match(slot('TUE', '10:00', '24:01'), /18:00/);
});
test('최신본으로 저장할 수 있는 내용인지 서버와 같은 기준으로 본다', () => {
  for (const [content, expected] of [[{}, false], [{ lesson: {} }, false], [{ lesson: { packages: [{ pricing: { class_count: null } }] } }, false], [{ lesson: { title: 'a' } }, true], [{ lesson: { packages: [{ participants: { min: 1 } }] } }, true]]) {
    assert.equal(hasLatestValue(content), expected); assert.equal(validate(openapi.components.schemas.LatestSave, { content, materials: [] }).length === 0, expected);
  }
});
test('줄을 지우거나 빈 줄이 빠지면 자료의 연결 위치를 다시 계산한다', () => {
  assert.deepEqual(moveOffRow(['/lesson', '/lesson/packages/0', '/lesson/packages/1/pricing', '/lesson/packages/10'], '/lesson/packages', 0), { targets: ['/lesson', '/lesson/packages/0/pricing', '/lesson/packages/9'], lost: ['/lesson/packages/0'] });
  const form = blankForm(); form.packages.push(blankPackage()); form.packages[1].title = '둘째'; form.packages[1].places = [{ ...form.packages[1].places[0] }, { ...form.packages[1].places[0], region: '서울' }];
  const read = (targets) => readForm(form, [{ url: 'https://a.example/1', targets }]).links[0].targets;
  assert.deepEqual(read(['/lesson/packages/1']), ['/lesson/packages/0'], '앞의 빈 상품이 빠짐'); assert.deepEqual(read(['/lesson/packages/1/schedule/1/location']), ['/lesson/packages/0/schedule/0/location'], '안쪽과 바깥쪽이 함께 빠짐');
  assert.equal(readForm(form, [{ url: 'https://a.example/1', targets: ['/lesson/packages/1/pricing'] }]).errors.size, 1, '빈 객체로 자동 이전하지 않음'); assert.equal(readForm(form, [{ url: 'https://a.example/1', targets: ['/lesson/packages/0'] }]).errors.size, 1, '빈 상품에 붙인 자료도 자동 이전하지 않음');
});
test('사진만 연결해도 연결할 자리가 내용에 있다', () => {
  for (const at of ['lesson', 'profile']) { const r = readForm(blankForm(), [{ url: 'https://a.example/1', targets: [`/${at}`] }]); assert.deepEqual(r.content, { [at]: {} }); assert.deepEqual(r.links[0].targets, [`/${at}`]); }
});
test('서버가 준 경로를 입력칸으로 바꾸고, 모르는 경로는 넘기지 않는다', () => {
  const cases = { '/latest/lesson/title': 'lesson.title', '/lesson/packages/1/pricing/amount': 'packages.1.amount', '/latest/lesson/packages/0/pricing/price_time_unit': 'packages.0.unit', '/latest/lesson/packages/0/participants': 'packages.0.min', '/draft/lesson/packages/0/schedule/0/location/region': 'packages.0.places.0.region',
    '/latest/lesson/packages/0/schedule': 'packages.0.places.0.mode', '/latest/lesson/packages': 'packages.0.title', '/latest/profile/credentials/2/type': 'credentials.2.type', '/latest/lesson/faq': 'faq.0.question', '/latest/profile/headline': 'profile.summary', '/latest/lesson/packages/0/schedule/0/available_times/1/end': 'packages.0.places.0.times', '/latest/lesson/packages/0/curriculum/items/0/title': 'packages.0.items.0.title',
    '/applied/0/content/lesson/title': 'lesson.title', '/latest/none': null, '/latest/lesson/packages/x/title': null, '': null };
  for (const [pointer, field] of Object.entries(cases)) assert.equal(fieldForPointer(pointer), field, pointer);
  assert.equal(stripSnapshot('/latest/lesson', 'draft'), null); assert.equal(stripSnapshot('/applied/1/content/lesson/faq/0', 'applied/1/content'), '/lesson/faq/0');
});

test('복수 장소 및 커리큘럼 항목의 자료 포인터는 각각 정확한 객체에 저장된다', () => {
  const form = toForm(FULL); const p = form.packages[0];
  const targets = ['/lesson/packages/0/schedule/0/location', '/lesson/packages/0/schedule/1/available_times/0', '/lesson/packages/0/curriculum/items/0'];
  const links = targets.map((t, i) => ({ url: `https://outside.example/${i}`, targets: [t] }));
  const read = readForm(form, links); assert.deepEqual(read.links, links); assert.equal(read.errors.size, 0); assert.deepEqual(valid(read.content), []); assert.equal(p.places.length, 2);
});

test('분리 일정 및 기존 복합 일정/장소 유형/팩스/소개는 임의 변경되지 않는다', () => {
  const time = {day:'MON',start:'10:00',end:'11:00'};
  const content = {lesson:{title:'테스트',keywords:['기존 자유 태그','랩'],packages:[{schedule:[
    {location:{mode:'IN_PERSON',venue_type:'OTHER_SITE',region:'서울'},available_times:[time]},
    {location:{mode:'ONLINE',online_meeting_place:'Zoom'}},
    {available_times:[{...time,day:'WED'}]}
  ]}]},profile:{summary:'요약',headline:'별도 원문',contacts:[{type:'FAX',value:'000',public:false},{type:'PHONE',value:'111',public:true}]}};
  const form=toForm(content);
  assert.deepEqual(form.packages[0].places.map(x=>[x.showLocation,x.showTimes]),[[true,true],[true,false],[false,true]]);
  assert.deepEqual(readForm(form).content,content);
  form.profile.summary='새 소개';
  assert.deepEqual(readForm(form).content.profile,{...content.profile,summary:'새 소개'});
  const onlyHeadline=toForm({profile:{headline:'옛 소개'}});
  assert.deepEqual(readForm(onlyHeadline).content,{profile:{headline:'옛 소개'}});
  onlyHeadline.profile.summary='새 소개';assert.deepEqual(readForm(onlyHeadline).content,{profile:{summary:'새 소개'}});
  assert.equal(readForm(form).errors.size,0);
});

test('확장 레슨 계약은 문자열, 배열, boolean, 정수, 원본 관측값을 정확히 보존한다', () => {
  const source = {prompie:{'PROMPIE-P18-F01':'레슨 제목','PROMPIE-P18-F02':'설명','PROMPIE-P18-F03':'음악','PROMPIE-P18-F04':'랩','PROMPIE-P18-F05':'수업 설명','PROMPIE-P18-F06':'private','PROMPIE-P18-F10':'조건','PROMPIE-P18-F07':['취미','공연'],'PROMPIE-P18-F08':'초급','PROMPIE-P18-F11':['월','수'],'PROMPIE-P18-F12':['저녁']}};
  const content = {lesson:{title:'테스트',subject:'랩',keywords:['기존 태그'],platform_source:source,packages:[{
    participants:{purposes:['취미','기존 목적'],levels:['초급','기존 수준']},pricing:{classroom_included:false,materials_included:true,note:'기존 조건'},
    platform_options:{kmong:{work_days:90,revision_count:0}}
  }]},profile:{summary:'강사 소개',public_links:[{kind:'HOMEPAGE',url:'https://example.test/lessons'},{kind:'INSTAGRAM',url:'https://instagram.com/example'}]}};
  const form=toForm(content);assert.equal(form.packages[0].workDays,'90');assert.equal(form.packages[0].revisionCount,'0');
  const r=readForm(form);assert.equal(r.errors.size,0);assert.deepEqual(r.content,content);assert.deepEqual(valid(r.content),[]);
  assert.notEqual(r.content.lesson.platform_source,source);
  form.packages[0].classroomIncluded=undefined;form.packages[0].revisionCount='';form.lesson.subject='';
  const edited=readForm(form).content;
  assert.equal(edited.lesson.subject,undefined);assert.equal(edited.lesson.packages[0].pricing.classroom_included,undefined);
  assert.equal(edited.lesson.packages[0].pricing.materials_included,true);assert.equal(edited.lesson.packages[0].platform_options.kmong.revision_count,undefined);
  assert.deepEqual(edited.lesson.platform_source,source);
  assert.deepEqual(valid(edited),[]);
});
test('확장 필드 오류·빈 선택은 저장 전에 정확히 표시한다',()=>{
  const form=blankForm(); const p=form.packages[0];
  p.workDays='0';p.revisionCount='16';p.purposes=['취미','취미'];p.levels=[' '];
  form.publicLinks=[{kind:'HOMEPAGE',url:'http://example.test'},{kind:'HOMEPAGE',url:'https://u:p@example.test'},{kind:'',url:'https://example.test'},{kind:'BLOG',url:''}];
  const {errors}=readForm(form);
  for(const name of ['packages.0.workDays','packages.0.revisionCount','packages.0.purposes','packages.0.levels','publicLinks.0.url','publicLinks.1.kind','publicLinks.1.url','publicLinks.2.kind','publicLinks.3.url'])assert.ok(errors.has(name),name);
  const empty=readForm(blankForm());assert.deepEqual(empty.content,{});assert.equal(empty.errors.size,0);
  assert.equal(fieldForPointer('/latest/lesson/subject'),'lesson.subject');
  assert.equal(fieldForPointer('/latest/lesson/packages/0/participants/purposes/0'),'packages.0.purposes');
  assert.equal(fieldForPointer('/latest/lesson/packages/0/pricing/materials_included'),'packages.0.materialsIncluded');
  assert.equal(fieldForPointer('/latest/lesson/packages/0/platform_options/kmong/revision_count'),'packages.0.revisionCount');
  assert.equal(fieldForPointer('/latest/profile/public_links/0/kind'),'publicLinks.0.kind');
});

test('공개 주소 안전 검사에서 fragment와 비밀 query를 차단한다',()=>{
 const form=blankForm();
 for (const url of ['https://example.test/#section','https://example.test/#','https://@example.test','https://example.test?q=x&access-token=y','https://example.test?X-Amz-Signature=s','https://example.test?%74oken=s','https://example.test?code=x','https://example.test?session=y']) {
  form.publicLinks=[{kind:'HOMEPAGE',url}]; assert.ok(readForm(form).errors.has('publicLinks.0.url'),url);
 }
 form.publicLinks=[{kind:'HOMEPAGE',url:'https://example.test?a=public&keyword=랩'}];assert.equal(readForm(form).errors.size,0);
});

test('공개 링크 명시 빈 배열은 기존 설명의 대체 추출을 막기 위해 그대로 저장한다',()=>{
 const legacy={profile:{description:'https://example.test/old'}};
 const absent=toForm(legacy);assert.deepEqual(readForm(absent).content,legacy);
 absent.publicLinks=[{kind:'',url:''}];assert.deepEqual(readForm(absent).content,legacy);
 const clear=toForm({profile:{...legacy.profile,public_links:[{kind:'BLOG',url:'https://example.test/old'}]}});
 clear.publicLinks=[];assert.deepEqual(readForm(clear).content,{profile:{...legacy.profile,public_links:[]}});
 const explicit=toForm({profile:{public_links:[]}});assert.deepEqual(readForm(explicit).content,{profile:{public_links:[]}});
});


test('form serializer carries original_filename but never persists display fallback', () => {
  const known = {url:'https://app.example/materials/123',targets:['/lesson'],purpose:'cover_image',original_filename:'poster_updated.png',name:'poster_updated.png'};
  const unknown = {url:'https://app.example/materials/456',targets:['/lesson'],purpose:'detail_image',name:'display fallback'};
  const result = readForm(toForm(FULL),[known,unknown]);
  assert.equal(result.links[0].original_filename,'poster_updated.png');
  assert.ok(!('name' in result.links[0]));
  assert.ok(!('original_filename' in result.links[1]));
});

test('크몽 공통 관측값은 상품에 복제하지 않고 저장하며 입력한 값만 수정한다', () => {
  const shared = {
    service_process: '상담\n\n연습 및 피드백',
    common_curriculum: ['1회차\n리듬 연습', '2회차\n녹음'],
    common_preparation: '연습할 음악\n기존 장비',
    common_location: {offline: true, negotiable: true, region:'관악/동작', detail:'서울대'},
    public_location: ['오프라인', '서울대'],
  };
  const original = { lesson: { title:'테스트 레슨', platform_source:{kmong:shared}, packages:[{title:'첫 상품'},{title:'다음 상품'}] } };
  const form = toForm(original);
  const untouched = readForm(form);
  assert.equal(untouched.errors.size, 0);
  assert.deepEqual(untouched.content,original);
  valid(untouched.content);
  form.lesson.platformSource.kmong.service_process = '변경한 제공 절차';
  form.lesson.platformSource.kmong.common_curriculum[1]='';
  const updated = readForm(form);
  assert.equal(updated.errors.size,0);
  assert.equal(updated.content.lesson.platform_source.kmong.service_process,'변경한 제공 절차');
  assert.deepEqual(updated.content.lesson.platform_source.kmong.common_curriculum,['1회차\n리듬 연습']);
  assert.deepEqual(updated.content.lesson.platform_source.kmong.common_location,shared.common_location);
  assert.deepEqual(updated.content.lesson.packages, original.lesson.packages);
  valid(updated.content);
});


test('nested curriculum round-trip, material reindex and explicit safe legacy migration',async()=>{
 const {toForm,readForm,migrateLegacyCurriculum}=await import('../../src/core/lesson-schema.js');
 const original={lesson:{packages:[{curriculum:{items:[{title:'호흡',description:'호흡 연습'}],stages:[{title:'기초',item_indices:[0]}],classes:[{title:'첫 회',item_indices:[0]}]}}]}};
 const form=toForm(original), links=[{url:'https://example.test/a.png',purpose:'curriculum_image',targets:['/lesson/packages/0/curriculum/items/0']}];
 assert.deepEqual(readForm(form,links).content,original);
 assert.equal(migrateLegacyCurriculum(form.packages[0],links,0),true);
 let got=readForm(form,links);
 assert.equal(got.errors.size,0);
 assert.deepEqual(got.content.lesson.packages[0].curriculum,{classes:[{title:'첫 회',stages:[{title:'기초 · 호흡',description:'호흡 연습'}]}]});
 assert.deepEqual(got.links[0].targets,['/lesson/packages/0/curriculum/classes/0/stages/0']);
 assert.deepEqual(readForm(toForm(got.content),got.links).content,got.content);
 const ambiguous=toForm({lesson:{packages:[{curriculum:{items:[{title:'A'},{title:'B'}],stages:[{title:'S',item_indices:[0,1]}]}}]}});
 const before=structuredClone(ambiguous);
 assert.equal(migrateLegacyCurriculum(ambiguous.packages[0],[],0),false);
 assert.deepEqual(ambiguous,before);
});

test('explicit class count creates exact round slots and never discards filled or attached rounds',async()=>{
 const {blankPackage,syncRounds,readForm,blankForm}=await import('../../src/core/lesson-schema.js');
 const p=blankPackage();p.count='4';
 assert.equal(syncRounds(p),true);assert.equal(p.rounds.length,4);
 assert.equal(p.rounds.every(r=>r.stages.length===0),true);
 p.rounds[3].stages.push({title:'실전',description:'연습'});
 p.count='2';assert.equal(syncRounds(p),false);assert.equal(p.rounds.length,4);
 let f=blankForm();f.packages=[p];assert.match(readForm(f).errors.get('packages.0.count'),/초과 회차/);
 p.rounds[3].stages=[];const links=[{url:'https://example.test/image.png',purpose:'curriculum_image',targets:['/lesson/packages/0/curriculum/classes/3/stages/0']}];
 assert.equal(syncRounds(p,links),false);assert.equal(p.rounds.length,4);
 assert.equal(syncRounds(p,[]),true);assert.equal(p.rounds.length,2);
 assert.equal(readForm(f).content.lesson.packages[0].curriculum,undefined);
 assert.equal(readForm(f).content.lesson.packages[0].pricing.class_count,2);
});

test('correction paths distinguish nested rounds and legacy links, exact public contact control',()=>{
 const content={lesson:{packages:[{curriculum:{classes:[{title:'첫 회',stages:[{title:'호흡',description:'연습'}]}]}}]}};
 assert.equal(fieldForPointer('/latest/lesson/packages/0/curriculum',content),'packages.0.rounds');
 assert.equal(fieldForPointer('/latest/lesson/packages/0/curriculum/classes/0/title',content),'packages.0.rounds.0.title');
 assert.equal(fieldForPointer('/latest/lesson/packages/0/curriculum/classes/0/stages/0/description',content),'packages.0.rounds.0.stages.0.description');
 assert.equal(fieldForPointer('/latest/lesson/packages/0/curriculum/stages/1/item_indices/0'),'packages.0.stages.1.items');
 assert.equal(fieldForPointer('/latest/profile/contacts/0/public'),'contacts.0.public');
});

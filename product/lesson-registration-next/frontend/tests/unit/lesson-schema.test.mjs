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
  assert.deepEqual(read(['/lesson/packages/1/pricing']), ['/lesson/packages/0'], '없어진 위치는 가장 가까운 위로'); assert.deepEqual(read(['/lesson/packages/0']), ['/lesson'], '비어서 빠진 상품');
});
test('사진만 연결해도 연결할 자리가 내용에 있다', () => {
  for (const at of ['lesson', 'profile']) { const r = readForm(blankForm(), [{ url: 'https://a.example/1', targets: [`/${at}`] }]); assert.deepEqual(r.content, { [at]: {} }); assert.deepEqual(r.links[0].targets, [`/${at}`]); }
});
test('서버가 준 경로를 입력칸으로 바꾸고, 모르는 경로는 넘기지 않는다', () => {
  const cases = { '/latest/lesson/title': 'lesson.title', '/lesson/packages/1/pricing/amount': 'packages.1.amount', '/latest/lesson/packages/0/pricing/price_time_unit': 'packages.0.unit', '/latest/lesson/packages/0/participants': 'packages.0.min', '/draft/lesson/packages/0/schedule/0/location/region': 'packages.0.places.0.region',
    '/latest/lesson/packages/0/schedule': 'packages.0.places.0.mode', '/latest/lesson/packages': 'packages.0.title', '/latest/profile/credentials/2/type': 'credentials.2.type', '/latest/lesson/faq': 'faq.0.question', '/latest/profile/headline': 'profile.headline', '/latest/lesson/packages/0/schedule/0/available_times/1/end': 'packages.0.places.0.times', '/latest/lesson/packages/0/curriculum/items/0/title': 'packages.0.items.0.title',
    '/applied/0/content/lesson/title': 'lesson.title', '/latest/none': null, '/latest/lesson/packages/x/title': null, '': null };
  for (const [pointer, field] of Object.entries(cases)) assert.equal(fieldForPointer(pointer), field, pointer);
  assert.equal(stripSnapshot('/latest/lesson', 'draft'), null); assert.equal(stripSnapshot('/applied/1/content/lesson/faq/0', 'applied/1/content'), '/lesson/faq/0');
});

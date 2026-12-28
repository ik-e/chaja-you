import assert from 'node:assert/strict';
import test from 'node:test';
import { compareRows, describe, sameView, saveDecision, viewOf, withSaved } from '../../src/core/draft-recovery.js';
import { FULL, lesson, materialAt } from '../support/sample-lessons.mjs';

const MAT = [{ url: materialAt(1), targets: ['/latest/lesson', '/draft/lesson/packages/0'] }, { url: materialAt(2), targets: ['/draft/lesson'] }];
const base = lesson(1, { latest: { lesson: { title: 'A' } }, draft: { lesson: { title: 'B', packages: [{ title: 'p' }] } }, applied: [{ platform_id: 1, url: 'https://a.example/1', content: { lesson: { title: 'C' } } }], materials: MAT });
const now = (more) => ({ ...structuredClone(base), ...more });
const latest = (title) => ({ content: { lesson: { title } }, links: [{ url: materialAt(1), targets: ['/lesson'] }] });
const decide = (o) => saveDecision({ kind: 'latest', base, now: now(), mine: latest('A2'), draftKnown: false, ...o });

test('저장본마다 자기 내용과 자기 연결만 꺼낸다', () => {
  assert.deepEqual(viewOf(base, 'latest'), latest('A')); assert.deepEqual(viewOf(base, 'draft').links, [{ url: materialAt(1), targets: ['/lesson/packages/0'] }, { url: materialAt(2), targets: ['/lesson'] }]); assert.deepEqual(viewOf(base, 'applied', 0), { content: { lesson: { title: 'C' } }, links: [] }); assert.equal(viewOf(lesson(1), 'latest'), null);
});
test('비교는 키 순서와 자료 순서를 가리지 않는다', () => {
  assert.equal(sameView({ content: { lesson: { title: 'A', notice: 'n' } }, links: [{ url: 'u', targets: ['/a', '/b'] }, { url: 'v', targets: ['/a'] }] }, { content: { lesson: { notice: 'n', title: 'A' } }, links: [{ url: 'v', targets: ['/a'] }, { url: 'u', targets: ['/b', '/a'] }] }), true);
  assert.equal(sameView(latest('A'), latest('B')), false); assert.equal(sameView(latest('A'), { ...latest('A'), links: [] }), false); assert.equal(sameView(null, latest('A')), false); assert.equal(sameView({ content: { lesson: { keywords: ['a', 'b'] } }, links: [] }, { content: { lesson: { keywords: ['b', 'a'] } }, links: [] }), false);
});
test('S26 저장 전 판단: 그대로면 보내고, 서버가 바뀌었으면 고르게 한다', () => {
  assert.equal(decide(), 'write'); assert.equal(decide({ now: now({ latest: { lesson: { title: '남이 바꿈' } } }) }), 'conflict'); assert.equal(decide({ now: now({ materials: [] }) }), 'conflict', '연결만 바뀐 경우');
  assert.equal(decide({ now: now({ draft: null }) }), 'write', '다른 저장본의 변화는 막지 않는다'); assert.equal(decide({ now: now({ latest: null, materials: [] }) }), 'write', '지워졌으면 덮어쓸 것이 없다');
  assert.equal(decide({ now: now({ latest: { lesson: { title: 'A2' } } }) }), 'saved', '이미 같은 내용이면 다시 보내지 않는다');
});
test('S25 불러오지 않은 임시저장본이 있으면 먼저 묻는다', () => {
  assert.equal(decide({ kind: 'draft' }), 'overwrite'); assert.equal(decide({ kind: 'draft', draftKnown: true }), 'write'); const empty = { ...base, draft: null }; assert.equal(decide({ kind: 'draft', base: empty, now: empty }), 'write'); assert.equal(decide({ kind: 'draft', base: empty }), 'conflict', '없던 임시저장본이 생김');
});
test('저장이 끝나면 저장한 저장본과 그 연결만 바뀐 것으로 기억한다', () => {
  const after = withSaved(base, 'latest', { content: { lesson: { title: 'Z' } }, links: [{ url: materialAt(3), targets: ['/lesson'] }] });
  assert.deepEqual(after.latest, { lesson: { title: 'Z' } }); assert.deepEqual(after.draft, base.draft); assert.deepEqual(after.materials, [{ url: materialAt(1), targets: ['/draft/lesson/packages/0'] }, { url: materialAt(2), targets: ['/draft/lesson'] }, { url: materialAt(3), targets: ['/latest/lesson'] }]);
});
test('비교표는 다른 항목만 사람이 읽는 이름과 값으로 보여 준다', () => {
  const other = structuredClone(FULL); other.lesson.packages[0].pricing.amount = 48000; delete other.lesson.notice; const rows = compareRows({ content: FULL, links: [] }, { content: other, links: [] });
  assert.deepEqual(rows.filter((r) => r.differs).map(({ label, mine, theirs }) => [label, mine, theirs]), [['상품 1 · 금액', '50,000원 (1회)', '48,000원 (1회)'], ['공지', '당일 취소는 어렵습니다.', null]]); assert.ok(rows.length > 20); assert.deepEqual(compareRows(latest('A'), null)[0], { label: '레슨 제목', mine: 'A', theirs: null, differs: true });
});
test('계약의 어떤 값이 달라도 비교표에 나타난다', () => {
  const leaves = []; const walk = (v, path) => { if (v !== null && typeof v === 'object') for (const k of Object.keys(v)) walk(v[k], [...path, k]); else leaves.push(path); }; walk(FULL, []);
  for (const path of leaves) { const other = structuredClone(FULL); const at = path.slice(0, -1).reduce((o, k) => o[k], other); const old = at[path.at(-1)]; at[path.at(-1)] = typeof old === 'number' ? old + 1 : typeof old === 'boolean' ? !old : old === null ? 7 : ({ IN_PERSON: 'ONLINE', ONLINE: 'IN_PERSON', PHONE: 'FAX', FAX: 'PHONE', PER_CLASS: 'TOTAL', PER_PERSON: 'PER_GROUP', INSTRUCTOR_SITE: 'OTHER_SITE', REGION_ONLY: 'HIDDEN', MON: 'TUE' }[old] ?? `${old}x`);
    assert.ok(compareRows({ content: FULL, links: [] }, { content: other, links: [] }).some((r) => r.differs), path.join('/')); }
  assert.ok(describe({ content: {}, links: [{ url: materialAt(1), targets: ['/lesson'] }] }).length === 1);
});


test('uploaded original filename survives draft view, save and equality comparison; legacy stays unknown', () => {
  const original = {url: materialAt(1), targets: ['/draft/lesson'], purpose: 'cover_image', original_filename: 'poster_updated.png'};
  const legacy = {url: materialAt(2), targets: ['/draft/lesson'], purpose: 'detail_image'};
  const lesson = {draft: {lesson:{title:'test'}}, latest:null, applied:null, materials:[original, legacy]};
  const draft = viewOf(lesson,'draft');
  assert.equal(draft.links[0].original_filename, 'poster_updated.png');
  assert.ok(!('original_filename' in draft.links[1]));
  const latest = withSaved(lesson,'latest',draft);
  assert.deepEqual(latest.materials[0], {...original, targets:['/draft/lesson','/latest/lesson']});
  assert.equal(sameView(draft,viewOf(latest,'latest')),true);
  assert.equal(sameView(draft,{...draft,links:[{...draft.links[0], original_filename:'different.png'},draft.links[1]]}),false);
});

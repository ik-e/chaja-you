import assert from 'node:assert/strict';
import test from 'node:test';
import { identicalImportedDraft } from '../../src/core/draft-recovery.js';
const content = {lesson:{title:'랩 레슨'}};
const build = () => ({draft:structuredClone(content),latest:null,applied:[{content:structuredClone(content)}],materials:[{url:'https://example.com/image.png',targets:['/draft/lesson','/applied/0/content/lesson'],purpose:'lesson_thumbnail'}]});
test('같은 편집본과 반영본만 있는 경우 편집본을 자동으로 열 수 있다', () => {assert.equal(identicalImportedDraft(build()),true);});
test('최신본, 다른 편집본 또는 다른 자료가 있으면 선택을 유지한다', () => {
  const a=build(); a.latest=content; assert.equal(identicalImportedDraft(a),false);
  const b=build(); b.draft.lesson.title='수정한 레슨'; assert.equal(identicalImportedDraft(b),false);
  const c=build(); c.materials[0].targets=['/applied/0/content/lesson']; assert.equal(identicalImportedDraft(c),false);
  const d=build(); d.applied.push({content}); assert.equal(identicalImportedDraft(d),false);
  const e=build(); e.applied=[]; assert.equal(identicalImportedDraft(e),false);
  assert.equal(identicalImportedDraft(null),false);
});

import assert from 'node:assert/strict';
import test from 'node:test';
import { lesson } from '../support/sample-lessons.mjs';
import { workLessons, workSuite } from '../support/work-suite.mjs';

const uuid = (n) => `00000000-0000-4000-8000-${String(n).padStart(12, '0')}`;
workSuite('로그인이 끝나면 사용자 상태를 비운다', (t, k) => {
  const { page } = k; const TITLE = '[data-field="lesson.title"] input'; const other = () => [lesson(77, { latest: { lesson: { title: '다른 사람 레슨' } } })];
  const edit = async (lessons = workLessons()) => { await k.start('#/settings', { lessons }); await k.go(lessons.length ? `#/lessons/${uuid(2)}` : '#/lessons/new'); await k.seen('.ed-section'); await k.type(TITLE, '앞 사람이 쓰던 제목'); await page.run(() => { sessionStorage.setItem('cju.works', '[{"id":5}]'); sessionStorage.setItem('cju.lookups', '{"1":{"op":"READ","id":3}}'); }); };
  const empty = async () => { assert.equal(await page.run(() => sessionStorage.length), 0); assert.doesNotMatch(await k.text('body'), /앞 사람|진행 중 업무/); };
  const swap = async (lessons) => { t.server.state.lessons = lessons; const { session, csrf } = t.server.state.login(); for (const [name, value] of [['session', session], ['XSRF-TOKEN', csrf]]) await page.send('Network.setCookie', { name, value, url: t.server.origin }); };

  test('만료 뒤 로그인하면 누구든 서버에 저장된 레슨부터 보이고 앞의 입력과 업무는 없다', async () => {
    for (const next of [other(), workLessons()]) {
      await edit(); const asked = page.asked; await page.send('Network.clearBrowserCookies'); await k.press('저장', '.app-foot'); await k.seen('.login__google button'); assert.match(await k.at(), /state=auth/); assert.equal(page.asked, asked, '만료로 옮길 때는 묻지 않는다'); await empty(); page.errors.length = 0;
      t.server.state.lessons = next; await page.click('.login__google button'); await k.seen('.lesson-list'); assert.match(await k.at(), /#\/lessons$/); await empty(); assert.equal(k.called('W04'), 0); k.clean();
    }
  });
  test('다른 탭에서 새로 로그인하면 쓰던 내용을 그 계정에 저장하지 않고 처음부터 연다', async () => {
    await edit([]); await swap(other()); await k.press('저장', '.app-foot'); await k.shows('.lesson-list', /다른 사람 레슨/); assert.equal(k.called('L01'), 0); assert.deepEqual(t.server.state.lessons.map((l) => l.lesson_id), [uuid(77)]); await empty();
    await edit(); await swap(other()); await page.run(() => document.dispatchEvent(new Event('visibilitychange'))); await k.shows('.lesson-list', /다른 사람 레슨/); await empty(); k.clean();
  });
  test('로그인 화면이 열리면 남아 있던 값을 지운다', async () => { await edit(); await page.go(`${t.server.origin}/login/`); await k.seen('.login'); await empty(); });
});

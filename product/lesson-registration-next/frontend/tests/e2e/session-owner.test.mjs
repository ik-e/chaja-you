import assert from 'node:assert/strict';
import test from 'node:test';
import { lesson } from '../support/sample-lessons.mjs';
import { workLessons, workSuite } from '../support/work-suite.mjs';

const uuid = (n) => `00000000-0000-4000-8000-${String(n).padStart(12, '0')}`;
workSuite('R01 검토: 계정마다 화면 상태 격리', (t, k) => {
  const { page } = k; const TITLE = '[data-field="lesson.title"] input'; const other = () => [lesson(77, { latest: { lesson: { title: '다른 사람 레슨' } } })];
  const keys = () => page.run(() => Object.keys(sessionStorage).sort()); const title = () => page.run((s) => document.querySelector(s)?.value, TITLE);
  const edit = async (lessons = workLessons()) => { await k.start('#/settings', { lessons }); await k.go(lessons.length ? `#/lessons/${uuid(2)}` : '#/lessons/new'); await k.seen('.ed-section'); await k.type(TITLE, '앞 사람이 쓰던 제목'); await k.until('탭 보관', async () => (await keys()).includes('cju.edit')); };
  const expire = async () => { await page.send('Network.clearBrowserCookies'); await k.press('저장', '.app-foot'); await k.seen('.login__google button'); assert.match(await k.at(), /state=auth/); page.errors.length = 0; };
  const swap = async (lessons) => { if (lessons) t.server.state.lessons = lessons; const { session, csrf } = t.server.state.login(); for (const [name, value] of [['session', session], ['XSRF-TOKEN', csrf]]) await page.send('Network.setCookie', { name, value, url: t.server.origin }); };
  const login = () => page.click('.login__google button');

  test('만료 뒤 다른 계정으로 로그인하면 쓰던 입력과 업무가 보이지도 남지도 않는다', async () => {
    for (const next of [other(), []]) {
      await edit(); await page.run(() => { sessionStorage.setItem('cju.works', JSON.stringify([{ id: 5, operation: 'CREATE', targets: [{ lesson_id: 'x', platform_id: 1 }], from: { platform_id: 1 } }])); sessionStorage.setItem('cju.lookups', '{"1":{"op":"READ","id":3}}'); });
      await expire(); t.server.state.lessons = next; await login(); await k.shows('#root .app-notice', /저장하지 않은 입력을 지웠습니다/);
      assert.deepEqual(await keys(), ['cju.owner']); assert.doesNotMatch(await k.text('body'), /앞 사람|이어서 쓰기|진행 중 업무/); assert.doesNotMatch(await k.stored(), new RegExp(`${uuid(2)}|앞 사람`)); assert.equal(k.called('W04'), 0); k.clean();
    }
  });
  test('같은 계정으로 다시 로그인하면 쓰던 입력을 이어 쓴다', async () => { await edit(); await expire(); await login(); await k.seen('.ed-section'); assert.equal(await title(), '앞 사람이 쓰던 제목'); assert.equal(await k.count('.app-notice'), 0); k.clean(); });
  test('첫 레슨을 저장한 뒤 이어 쓰다 만료돼도 같은 계정으로 알아본다', async () => { await edit([]); await k.press('저장', '.app-foot'); await k.shows('.toasts', /저장했습니다/); await k.until('번호 기억', async () => (await page.run(() => JSON.parse(sessionStorage.getItem('cju.owner')).lessons.length)) === 1); await k.type(TITLE, '두 번째 제목'); await expire(); await login(); await k.until('복원', async () => (await title()) === '두 번째 제목'); k.clean(); });
  test('같은 계정인지 목록을 못 읽으면 앞의 값을 보이지 않고 다시 시도하게 한다', async () => {
    await edit(); await expire(); t.server.fail('L02', 'before', 'UNAVAILABLE'); await login(); await k.seen('.focus-page .ui-alert--error'); assert.doesNotMatch(await k.text('body'), /앞 사람/); assert.ok((await keys()).includes('cju.edit')); await k.press('다시 시도'); await k.until('복원', async () => (await title()) === '앞 사람이 쓰던 제목');
  });
  test('다른 탭에서 계정을 바꾸면 쓰던 내용을 새 계정에 저장하지 않는다', async () => {
    await edit([]); t.server.calls.length = 0; await swap(other()); await k.press('저장', '.app-foot'); await k.shows('#root .app-notice', /지웠습니다/); assert.equal(k.called('L01'), 0); assert.deepEqual(t.server.state.lessons.map((l) => l.lesson_id), [uuid(77)]); assert.equal(await k.at(), '/#/lessons'); assert.doesNotMatch(await k.text('body'), /앞 사람/);
    await edit(); await swap(other()); await page.run(() => document.dispatchEvent(new Event('visibilitychange'))); await k.shows('#root .app-notice', /지웠습니다/); assert.doesNotMatch(await k.text('body'), /앞 사람|재즈 피아노/); k.clean();
  });
  test('다른 탭에서 같은 계정으로 다시 로그인하면 쓰던 입력을 되살린다', async () => { await edit(); await swap(); await k.press('저장', '.app-foot'); await k.until('복원', async () => /되살렸습니다/.test(await k.text('.app-main'))); assert.equal(await title(), '앞 사람이 쓰던 제목'); assert.equal(k.called('L05'), 0); k.clean(); });
});

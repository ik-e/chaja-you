import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { lesson } from '../support/sample-lessons.mjs';

appSuite('I1 계정', (t, { page, count, focused, lowContrast, text, until, seen, at, start, called }) => {
  const account = async (o) => { await start('#/settings', { lessons: 1, ...o }); await seen('.switch'); t.server.calls.length = 0; };
  const checked = () => page.run(() => document.querySelector('.switch').getAttribute('aria-checked'));
  const confirm = (grade = 'primary') => page.click(`dialog .modal__foot .ui-btn--${grade}`);
  const closed = () => until('창 닫힘', async () => (await count('dialog')) === 0);

  test('동의: 확인한 뒤에만 보내고, 저장된 뒤에만 스위치를 바꾼다', async () => {
    await account(); assert.equal(await checked(), 'false'); assert.equal(await text('.switch-row__state'), '꺼짐'); await page.click('.switch'); assert.equal(await checked(), 'false'); assert.equal(called('A05'), 0);
    assert.match(await text('dialog'), /다음 로그인[\s\S]*하루 한 번[\s\S]*세션[\s\S]*동의하지 않아도 등록과 수정은/); await page.key('Escape'); assert.equal(called('A05'), 0); assert.equal(await page.run(() => document.activeElement.matches('.switch')), true);
    await page.click('.switch'); await confirm(); await closed(); assert.equal(await checked(), 'true'); assert.equal(await text('.switch-row__state'), '켜짐'); assert.equal(called('A05'), 1); assert.equal(t.server.state.settings.background_access, true); assert.match(await text('.toasts'), /보관을 켰습니다/);
  });
  test('철회: 처음 초점은 취소, 지운다는 점과 계속 쓸 수 있다는 점을 알린다', async () => {
    await account({ saved: true }); assert.equal(await checked(), 'true'); await page.click('.switch'); assert.equal(await focused(), '취소'); assert.match(await text('dialog'), /모든 플랫폼의 보관 정보를 지우고[\s\S]*직접 로그인해 계속/);
    await confirm('danger'); await closed(); assert.equal(await checked(), 'false'); assert.equal(t.server.state.settings.background_access, false);
  });
  test('처리되지 않은 실패는 창에 남기고 다시 시도할 수 있다', async () => {
    await account(); t.server.fail('A05', 'before', 'UNAVAILABLE'); await page.click('.switch'); await confirm(); await until('실패 문구', async () => /바꾸지 못했습니다/.test(await text('dialog .modal__status'))); assert.equal(await checked(), 'false');
    await confirm(); await closed(); assert.equal(await checked(), 'true'); assert.equal(called('A05'), 2);
  });
  test('저장 여부를 모르면 완료로 쓰지 않고, 현재 상태를 확인하게 한다', async () => {
    for (const [when, kind, actual] of [['after', 'MUTATION_UNKNOWN', 'true'], ['after', 'html', 'true'], ['before', 'drop', 'false']]) {
      await account(); t.server.fail('A05', when, kind); await page.click('.switch'); await confirm(); await closed(); await seen('.app-main .ui-alert--error');
      assert.match(await text('.app-main .ui-alert--error'), /변경됐는지 확인하지 못했습니다/); assert.equal(await text('.switch-row__state'), '확인 필요'); assert.equal(await page.run(() => document.querySelector('.switch').disabled), true); assert.equal(await count('.toast'), 0); assert.equal(await focused(), '현재 상태 확인');
      t.server.fail('A02', 'before', 'UNAVAILABLE'); await page.click('.app-main .ui-alert--error .ui-btn'); await until('조회 실패', () => page.run(() => document.querySelector('.app-main .ui-alert--error .ui-btn').disabled === false)); assert.equal(await text('.switch-row__state'), '확인 필요');
      await page.click('.app-main .ui-alert--error .ui-btn'); await until('확인됨', async () => (await count('.app-main .ui-alert--error')) === 0); assert.equal(await checked(), actual, `${when} ${kind}`); assert.equal(called('A05'), 1); assert.equal(await page.run(() => document.activeElement.matches('.switch')), true);
    }
  });
  test('S34 로그아웃: 탭 저장소 0건, 로그인 화면으로, 뒤로 가도 계정 화면이 나오지 않는다', async () => {
    await account(); await page.run(() => sessionStorage.setItem('cju.example', '1')); await page.click('.app-foot .ui-btn--secondary'); await seen('.login'); assert.equal(await at(), '/login/?state=signed-out'); assert.equal(await page.run(() => sessionStorage.length), 0); assert.equal(called('A04'), 1); assert.equal(called('A01'), 0);
    await page.run(() => history.back()).catch(() => {}); await page.go(`${t.server.origin}/#/settings`); await seen('.login'); assert.equal(await count('.switch'), 0);
  });
  test('로그아웃을 확인하지 못하면 개인 화면을 지우고 다시 로그아웃을 보인다', async () => {
    for (const [when, kind] of [['before', 'drop'], ['after', 'html'], ['before', 'CSRF_INVALID']]) { await account(); t.server.fail('A04', when, kind); await page.click('.app-foot .ui-btn--secondary'); await seen('.login'); assert.equal(await at(), '/login/?state=logout-unknown'); assert.equal(await text('.ui-alert .ui-btn'), '다시 로그아웃'); assert.equal(await count('.switch'), 0); assert.doesNotMatch(await text('.login'), /로그아웃했습니다/); }
    await page.click('.ui-alert .ui-btn'); await until('확인', async () => /로그아웃했습니다/.test(await text('.ui-alert')));
  });
  test('탈퇴: 처음 초점은 취소, 성공하면 완료를 알린다', async () => {
    await account(); await page.click('.app-foot .ui-btn--danger-entry'); assert.equal(await focused(), '취소'); assert.match(await text('dialog'), /복구할 수 없습니다[\s\S]*등록물은 지워지지 않습니다/); await page.key('Enter'); assert.equal(called('A03'), 0); await closed();
    await page.click('.app-foot .ui-btn--danger-entry'); await confirm('danger'); await seen('.login'); assert.equal(await at(), '/login/?state=retired'); assert.equal(called('A03'), 1); assert.match(await text('.login .ui-alert'), /탈퇴했습니다/);
  });
  test('탈퇴 충돌과 처리되지 않은 실패는 창에 이유를 남긴다', async () => {
    await account(); t.server.fail('A03', 'before', 'CONFLICT'); await page.click('.app-foot .ui-btn--danger-entry'); await confirm('danger'); await until('충돌', async () => /진행 중인 업무가 있어 탈퇴하지 못했습니다/.test(await text('dialog'))); t.server.fail('A03', 'before', 'UNAVAILABLE'); await confirm('danger'); await until('실패', async () => /탈퇴하지 못했습니다. 잠시 후/.test(await text('dialog'))); assert.equal(t.server.state.retired, false);
  });
  test('탈퇴 여부를 모르면 성공으로 쓰지 않고, 다시 로그인한 계정이 같을 때만 결과를 알린다', async () => {
    for (const [when, kind] of [['after', 'MUTATION_UNKNOWN'], ['before', 'drop']]) {
      await account(); t.server.fail('A03', when, kind); await page.click('.app-foot .ui-btn--danger-entry'); await confirm('danger'); await seen('.login__google button'); assert.equal(await at(), '/login/?state=retire-unknown'); assert.match(await text('.login .ui-alert'), /탈퇴됐는지 확인하지 못했습니다/); assert.doesNotMatch(await text('.login'), /탈퇴했습니다/);
      await page.click('.login__google button');
      if (when === 'after') { await until('조건부 안내', async () => /탈퇴를 요청한 계정으로 로그인했다면/.test(await text('.login .ui-alert'))); assert.doesNotMatch(await text('.login'), /확인했습니다|탈퇴했습니다/); } else { await until('활성 안내', async () => /탈퇴되지 않았습니다/.test(await text('#root .ui-alert--warn'))); await page.click('#root .ui-alert--warn .ui-btn'); assert.equal(await count('#root .ui-alert--warn'), 0); }
      assert.deepEqual(await page.run(() => Object.keys(sessionStorage).sort()), when === 'after' ? ['cju.owner', 'cju.retire-check'] : ['cju.owner']); assert.equal(called('A03'), 1);
    }
  });
  test('탈퇴 여부를 모른 채 다른 계정으로 로그인하면 결과를 판정하지 않고, 앞 계정의 값을 지운다', async () => {
    for (const lessons of [[], [lesson(9, { latest: { lesson: { title: '다른 사람 레슨' } } })]]) {
      await account(); t.server.fail('A03', 'before', 'drop'); await page.click('.app-foot .ui-btn--danger-entry'); await confirm('danger'); await seen('.login__google button'); t.server.state.lessons = lessons; await page.click('.login__google button');
      await until('판정하지 않음', async () => /결과는 확인하지 못했습니다/.test(await text('#root .ui-alert--warn'))); assert.doesNotMatch(await text('#root'), /탈퇴되지 않았습니다|탈퇴가 처리/); assert.doesNotMatch(await page.run(() => JSON.stringify({ ...sessionStorage })), /000000000001|retire/);
      await page.go(`${t.server.origin}/?x#/settings`); await seen('.switch'); assert.equal(await count('#root .app-notice'), 0, '한 번만 알린다');
    }
  });
  test('탈퇴를 요청한 로그인이 그대로 남아 있으면 그 계정의 폐기로 확인한다', async () => {
    await account(); t.server.fail('A03', 'after', 'MUTATION_UNKNOWN'); await page.click('.app-foot .ui-btn--danger-entry'); await confirm('danger'); await seen('.login'); await page.click('.login .ui-btn--secondary'); await until('확인', async () => (await at()) === '/login/?state=retired' && /탈퇴했습니다/.test(await text('.login .ui-alert'))); assert.equal(await page.run(() => sessionStorage.length), 0);
  });
  test('사용 중 만료와 폐기는 로그인 화면으로 보낸다', async () => {
    await account(); await page.send('Network.clearBrowserCookies'); await page.click('.switch'); await confirm(); await seen('.login'); assert.equal(await at(), '/login/?state=auth');
    await account(); t.server.state.retired = true; await page.click('.switch'); await confirm(); await seen('.login'); assert.equal(await at(), '/login/?error=ACCOUNT_RETIRED');
  });
  test('조회 실패, 가이드, 이동, 폭별 배치와 대비', async () => {
    await start('#/settings'); t.server.fail('A02', 'before', 'INTERNAL_ERROR'); await page.go(`${t.server.origin}/?x#/settings`); await seen('.focus-page .ui-alert--error'); await page.click('.focus-page .ui-btn--primary'); await seen('.switch');
    for (const w of [360, 860, 1440]) { await account({ size: [w, 740], saved: w === 860 }); assert.ok(await page.run(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), `${w}px`); assert.deepEqual(await lowContrast(), [], `${w}px`); }
    assert.equal(await count('.panel--right .guide-box'), 3); assert.equal(await page.run(() => document.querySelector('.app-nav__account').getAttribute('aria-current')), 'page'); assert.equal(await count('.panel--left'), 0); assert.equal(await count('.app-main details[open]'), 0); await page.click('.app-main summary'); assert.match(await text('.app-main details'), /세션/);
    await page.click('.app-foot .ui-btn--primary'); await until('레슨', async () => (await at()).endsWith('#/lessons')); await until('제목 초점', async () => (await page.run(() => document.activeElement.id)) === 'main'); assert.deepEqual(page.errors, []); assert.deepEqual(t.server.contractErrors, []);
  });
});

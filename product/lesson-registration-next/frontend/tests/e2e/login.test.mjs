import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';

appSuite('I1 로그인', (t, { page, count, focused, lowContrast, text, until, seen, at, start, called }) => {
  const login = async (query = '', { gis = 'mock', size } = {}) => { await start('', { login: false, size }); t.server.state.gis = gis; await page.go(`${t.server.origin}/login${query}`); await seen('.login'); page.errors.length = 0; t.server.calls.length = 0; };
  const GOOGLE = '.login__google button';
  test('Google 양식으로 로그인하면 / 에서 다시 판단하고, 저절로 로그인하지 않는다', async () => {
    await login(); await seen(GOOGLE); assert.equal(called('A01'), 0); assert.equal(await page.run(() => window.mockGisPrompted ?? false), false);
    assert.deepEqual(await page.run(() => { const { client_id, ux_mode, login_uri, auto_select } = window.mockGis; return { client_id, ux_mode, login_uri, auto_select }; }), { client_id: 'mock-client', ux_mode: 'redirect', login_uri: `${t.server.origin}/auth/google`, auto_select: false });
    await page.click(GOOGLE); await seen('.ob'); assert.equal(await at(), '/'); assert.match(await text('.ob-hero .ui-btn--primary'), /첫 레슨/); assert.equal(called('A01'), 1);
  });
  test('로그인에 실패하면 같은 화면에서 이유를 보고 다시 시도한다', async () => {
    await login(); await page.run(() => { document.querySelector('.login__google [name=credential]').value = 'wrong'; }); await page.click(GOOGLE); await seen('.login .ui-alert--error'); assert.equal(await at(), '/login/?error=INVALID_GOOGLE_PROOF'); assert.match(await text('.login .ui-alert--error'), /Google 인증 정보를 확인하지 못했습니다/);
    assert.equal(await count('.login code'), 0); await page.click('.login summary'); assert.equal(await text('.login code'), 'INVALID_GOOGLE_PROOF'); await seen(GOOGLE); await page.click(GOOGLE); await seen('.ob');
  });
  test('주소에 넣은 값은 화면에 나오지 않는다', async () => {
    await login(`?error=${encodeURIComponent('<b id=x>나쁜 값</b>')}`); assert.match(await text('.login'), /로그인하지 못했습니다/); assert.doesNotMatch(await text('body'), /나쁜 값/); assert.equal(await count('#x, .login summary'), 0);
  });
  test('클라이언트 ID가 없거나 Google 버튼을 불러오지 못하면 이유를 적는다', async () => {
    await login('', { gis: 'unset' }); assert.equal(await page.run(() => document.querySelector('.login__google button').disabled), true); assert.match(await text('.login__google'), /Google 로그인이 아직 연결되지 않았습니다/);
    await page.send('Network.enable'); await page.send('Network.setBlockedURLs', { urls: ['*accounts.google.com*'] });
    await login('', { gis: 'real' }); await until('실패 문구', async () => /Google 로그인 버튼을 불러오지 못했습니다/.test(await text('.login__google'))); assert.equal(await text('.login__google .ui-btn'), '다시 불러오기');
    await page.click('.login__google .ui-btn'); await until('다시 실패', async () => /불러오지 못했습니다/.test(await text('.login__google'))); await page.send('Network.setBlockedURLs', { urls: [] });
  });
  test('첫 화면 복귀, 개발용 정책 링크, 플랫폼 로그인과 구분', async () => {
    await login(); assert.match(await text('.login'), /크몽·숨고·프람피 같은 플랫폼 로그인과는 다릅니다/); assert.match(await text('.login .policy-links'), /이용약관[\s\S]*개인정보 처리방침/); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.login .policy-links a')].map((a) => new URL(a.href).pathname)), ['/src/policies/terms.html', '/src/policies/privacy.html']); await page.click('.login .ui-btn--secondary'); await seen('.ob'); assert.equal(await at(), '/');
  });
  test('다시 로그아웃: 실패하면 그대로 두고, 확인되면 로그아웃했다고 알린다', async () => {
    await login('?state=logout-unknown'); assert.match(await text('.ui-alert--error'), /로그아웃을 확인하지 못했습니다/); t.server.fail('A04', 'after', 'html');
    await page.click('.ui-alert .ui-btn'); await until('다시 누를 수 있음', () => page.run(() => document.querySelector('.ui-alert .ui-btn')?.disabled === false)); assert.match(await text('.ui-alert--error'), /로그아웃을 확인하지 못했습니다/); assert.equal(called('A04'), 1);
    await page.click('.ui-alert .ui-btn'); await until('확인', async () => /로그아웃했습니다/.test(await text('.ui-alert'))); assert.equal(await count('.ui-alert--error'), 0); assert.equal(await at(), '/login/?state=signed-out'); assert.equal(called('A02'), 0); assert.match(await focused(), /로그아웃했습니다/);
  });
  test('폭별 넘침 0, 글자 대비, 한 영역에 세컨더리 1개', async () => {
    for (const w of [360, 1440]) for (const q of ['', '?error=UNAVAILABLE', '?state=logout-unknown', '?state=retire-unknown']) { await login(q, { size: [w, 740] }); await seen(GOOGLE); assert.ok(await page.run(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), `${w}${q}`); assert.deepEqual(await lowContrast(), [], `${w}${q}`); assert.equal(await count('.login > .ui-btn--secondary'), 1); }
    assert.deepEqual(page.errors, []);
  });
});

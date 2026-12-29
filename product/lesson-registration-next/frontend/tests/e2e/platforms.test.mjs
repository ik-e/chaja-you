import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { SUPPORTED, applied, lesson, observed, sampleLessons, sampleListings, short, urlAt, uuid, watch } from '../support/sample-lessons.mjs';

const PRESENT = (value, more) => ({ state: 'present', value, observed_at: '2026-12-20T09:00:00Z', ...more });
appSuite('I3 플랫폼: 등록물과 조회', (t, { page, count, text, until, seen, at, start, called, lowContrast }) => {
  const press = (label, inside = '#root') => page.run((l, s) => { const e = [...document.querySelectorAll(`${s} button, ${s} a`)].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); if (e.disabled) throw new Error(`잠긴 버튼: ${l}`); e.focus(); e.click(); }, label, inside);
  const works = () => t.server.state.works; const sent = (id) => t.server.calls.filter((c) => c.id === id).map((c) => JSON.parse(c.body));
  const open = async (hash = '#/platforms/1', { lessons = sampleLessons(), ready = SUPPORTED, authenticated = false, ...more } = {}) => { for (const p of t.server.state.platforms) p.operations = { ...ready }; await start('#/settings', { lessons, ...more }); works().listings = sampleListings(); await page.run((h, auth) => { if(auth) sessionStorage.setItem('cju.lookup-auth.1','confirmed'); location.hash = h; }, hash, authenticated); await until('플랫폼 화면', () => page.run(() => Boolean(document.querySelector('.app-nav__platforms[aria-current]')))); };
  const shows = (selector, pattern) => until(`${selector} ${pattern}`, async () => pattern.test(await text(selector))); const main = (pattern) => shows('.app-main', pattern); const foot = () => text('.app-foot'); const primaries = () => count('.app-foot .ui-btn--primary');
  const clean = () => { assert.deepEqual(page.errors, []); assert.deepEqual(t.server.contractErrors, []); };

  test('연결된 등록물: 플랫폼별로 묶고 심사, 수강 요청과 확인 시각, 연결된 레슨을 함께 보인다', async () => {
    const lessons = [lesson(1, { latest: short('힙합 기초 1:1 레슨'), applied: [applied(1, short('힙합 크몽판'))], observations: [watch(1, { registration_status: PRESENT('등록됨'), exposure_status: PRESENT('비공개'), review: PRESENT('심사중', { changed: true }), student_requests: { state: 'unsupported' } })] }),
      lesson(5, { applied: [applied(1, short('보컬 코칭'), 5)], observations: [{ ...watch(1, { registration_status: PRESENT('등록됨'), student_requests: PRESENT(3) }), url: urlAt(1, 5), error: { code: 'OBSERVATION_UNKNOWN', message: 'x' }, attempted_at: '2026-12-21T05:10:00Z' }] })];
    await open('#/platforms/1', { lessons, authenticated:true }); assert.equal(await count('.listing'), 2); assert.doesNotMatch(await text('.panel--left'), /확인하기|아직 확인 전/); assert.equal(await count('.platform-item'), 3);
    const [first, second] = await page.run(() => [...document.querySelectorAll('.listing')].map((e) => e.innerText));
    assert.match(first, /힙합 크몽판[\s\S]*힙합 기초 1:1 레슨[\s\S]*심사중[\s\S]*직전 확인과 달라짐/); assert.doesNotMatch(first, /실패|등록됨|비공개|확인할 수 없는 항목/);
    assert.match(second, /최근 조회 실패 12\/21 \d\d:\d\d\. 아래는 12\/20 \d\d:\d\d에 확인한 값입니다/); assert.match(second, /3건/); assert.match(second, /레슨을 먼저 저장해 주세요/);
    assert.deepEqual(await page.run(() => [...document.querySelectorAll('.listing')].map((e) => [...e.querySelectorAll('button')].map((b) => b.disabled))), [[false, false, false], [false, true, false]]);
    assert.deepEqual(await page.run(() => { const a = document.querySelector('.listing a[target]'); return [a.href, a.rel]; }), [urlAt(1, 1), 'noopener noreferrer']); assert.match(await foot(), /저장된 정보입니다. 마지막 확인/); assert.equal(await primaries(), 1); assert.equal(called('W02'), 0); assert.deepEqual(await lowContrast(), []); clean();
  });
  test('동일 카드에서 크몽 승인 전과 판매중의 링크 및 심사 상태를 구분한다', async () => {
    const draftUrl = 'https://kmong.com/gig/1003605'; const publicUrl = 'https://kmong.com/gig/775029';
    const observation = (status) => ({ ...observed(), registration_status: PRESENT(status), review: { state:'unsupported' }, exposure_status:{state:'unsupported'} });
    const make = (n, url, status) => lesson(n, { latest:short(`레슨 ${n}`), applied:[{...applied(1,short(`등록물 ${n}`)),url}], observations:[{...observation(status),platform_id:1,url}] });
    await open('#/platforms/1',{lessons:[make(1,draftUrl,'승인 전'),make(2,publicUrl,'판매중')]});
    const cards = () => page.run(() => [...document.querySelectorAll('.listing')].filter((e)=>e.checkVisibility()).map((card)=>({labels:[...card.querySelectorAll('dt')].map((n)=>n.textContent),review:card.querySelectorAll('dd')[1].textContent,href:card.querySelector('a[target]')?.href})));
    const check = (rows) => {assert.ok(rows.every((r)=>JSON.stringify(r.labels)===JSON.stringify(['연결된 레슨','심사 상태']))); assert.ok(rows.some((r)=>r.review.includes('승인 전')&&r.href==='https://kmong.com/my-gigs/edit/1003605')); assert.ok(rows.some((r)=>r.review.includes('승인됨')&&r.href===publicUrl));};
    await seen('.listing'); check(await cards()); works().listings[1]=[{url:draftUrl,title:'등록물 1',observation:observation('승인 전')},{url:publicUrl,title:'등록물 2',observation:observation('판매중')}]; await press('로그인 요청'); await main(/방금 조회한/); check(await cards()); assert.equal(await count('.pick table'),0); assert.equal(await count('.pick .listing'),2); clean();
  });
  test('조회 전에는 등록물이 없다고 말하지 않는다. 주소에 번호가 없으면 첫 플랫폼을 보인다', async () => {
    await open('#/platforms/2', { lessons: [] }); await main(/아직 이 플랫폼을 조회하지 않았습니다/); assert.doesNotMatch(await text('#root'), /등록물이? ?없/); assert.equal(await count('.app-foot:not([hidden])'),0); assert.match(await text('.app-main'),/로그인 요청/);
    await open('#/platforms'); assert.match(await text('.page-head h1'), /크몽/); await open('#/platforms/99'); await main(/플랫폼을 찾을 수 없습니다/); assert.equal(await primaries(), 0); clean();
  });
  test('등록물 조회: 목록만 요청하여 느린 상세 조회를 기다리지 않고 실제 목록에서 가져올 수 있는 것만 고르게 한다 (S32)', async () => {
    await open(); await press('로그인 요청'); await main(/방금 조회한 결과입니다\. (\d+\/\d+ )?\d\d:\d\d/); assert.deepEqual(sent('W02'), [{ targets: [{ platform_id: 1 }] }]);
    const rows = await page.run(() => [...document.querySelectorAll('.pick .listing')].map((r) => [r.innerText, r.querySelector('input')?.disabled ?? true])); assert.deepEqual(rows.map(([, off]) => off), [false, false, true, true]);
    assert.match(rows[2][0], /힙합 기초 1:1 레슨/); assert.doesNotMatch(rows[2][0], /연결됨|이미 연결된 등록물/); assert.match(rows[3][0], /제목을 확인하지 못함[\s\S]*가져올 수 없습니다/); assert.match(await text('.app-main'), /일부를 확인하지 못했습니다/); assert.equal(await count('.platform-item__state'), 3);
    assert.equal(await page.run(() => document.querySelector('.app-foot .ui-btn--primary').disabled), true); await press('가져올 수 있는 항목 모두 선택'); assert.match(await foot(), /선택한 2건 불러오기/); assert.match(await text('.app-main'), /2건 선택/);
    await press('미연결 2'); assert.equal(await count('.pick .listing'), 2); await press('전체 4'); assert.equal(await count('.pick .listing'), 4); assert.equal(await primaries(), 1); assert.deepEqual(await lowContrast(), []); clean();
  });
  test('플랫폼 선택으로 원격 조회를 시작하지 않고 로그인 요청을 누른 경우만 시작한다', async () => {
    await open('#/platforms/1'); const groups = () => page.run(() => [...document.querySelectorAll('.platform-item')].map((e) => `${e.querySelector('a').textContent}:${e.dataset.kind}`)); assert.deepEqual(await groups(), ['크몽:ok', '탈잉:ok', '숨고:before']); assert.equal(await count('.platform-item__state'), 3); assert.equal(await count('.platform-item button'), 0);
    works().readErrors[3] = 'EXTERNAL_AUTH_REQUIRED'; await press('숨고', '.panel--left'); await main(/로그인 상태가 확인되지 않았습니다/); assert.equal(called('W02'),0); assert.equal(await count('.app-foot:not([hidden])'),0); await press('로그인 요청'); await main(/숨고 로그인이 필요합니다/); assert.match(await at(), /#\/platforms\/3$/); assert.equal(called('W02'), 1); assert.deepEqual(await groups(), ['크몽:ok', '탈잉:ok', '숨고:check']); assert.match(await text('.platform-item[data-auth-required=true]'), /숨고\s*로그인 필요/); assert.equal(await count('.platform-item__state'), 3); assert.doesNotMatch(await text('.panel--left'), /등록 안 됨|확인하기/); assert.deepEqual(await lowContrast(), []);
    await page.run(() => { location.hash = '#/platforms/1'; }); await seen('.listing'); assert.equal((await groups())[2], '숨고:check', '다른 플랫폼을 봐도 실패를 잊지 않는다');
    works().readErrors = {}; works().listings[3] = []; await press('숨고', '.panel--left'); await main(/마지막 조회에서 로그인이 필요했습니다/); assert.equal(called('W02'),1); await press('로그인 요청'); await main(/등록물을 찾지 못했습니다/); assert.equal(await count('.app-foot:not([hidden])'),1); assert.deepEqual(await groups(), ['크몽:ok', '탈잉:ok', '숨고:empty']); assert.equal(await count('.platform-item__state'), 3); clean();
  });
  test('조회 실패와 정상 빈 결과는 플랫폼 전환 후에도 다르고, 실패가 현재 로그인 성공을 뜻하지 않는다', async () => {
    await open('#/platforms/3'); works().readErrors[3] = 'OBSERVATION_UNKNOWN';
    const state = () => text('.platform-item:has(a[href="#/platforms/3"])');
    await press('로그인 요청'); await main(/조회를 끝내지 못했습니다/);
    assert.match(await state(), /조회 실패/); assert.doesNotMatch(await state(), /등록물 없음/);
    await press('크몽','.panel--left'); await until('크몽',async()=> (await at()).endsWith('/1'));
    assert.match(await state(), /조회 실패/); const n=called('W02');
    await press('숨고','.panel--left'); await main(/마지막 조회에 실패했습니다/); assert.equal(called('W02'),n);
    works().readErrors={}; works().listings[3]=[]; await press('로그인 요청'); await main(/등록물을 찾지 못했습니다/);
    await press('크몽','.panel--left'); await until('크몽',async()=> (await at()).endsWith('/1'));
    assert.match(await state(), /조회 결과 등록물 없음[\s\S]*마지막 확인/); assert.doesNotMatch(await state(),/로그인 성공/);
    clean();
  });  test('등록물이 없다는 결과가 나오면 레슨을 다시 읽지 못해도 목록이 본문과 같은 상태를 보인다', async () => {
    await open('#/platforms/3'); works().listings[3] = []; t.server.fail('L02', 'before', 'UNAVAILABLE'); await press('로그인 요청', '.platform-login-actions'); await main(/등록물을 찾지 못했습니다/); assert.match(await text('.platform-item[data-kind="empty"]'), /숨고/); await until('다시 읽기', async () => called('L02') >= 2); assert.match(await text('.platform-item[data-kind="empty"]'), /숨고/); page.errors.length = 0; clean();
  });
  test('연결이 둘인 레슨도 목록 조회를 막지 않으며 개별 상세 요청을 허용하지 않는다', async () => {
    await open('#/platforms/1', { lessons: [lesson(1, { applied: [applied(1, short('a')), applied(1, short('b'), 2)] }), lesson(2, { applied: [applied(1, short('c'), 3)] })] }); await press('로그인 요청'); await main(/방금 조회한/); assert.deepEqual(sent('W02')[0].targets, [{ platform_id: 1 }]); clean();
  });
  test('조회 실패: 이전 확인값을 그대로 두고, 다시 조회는 직접 눌러야 한다', async () => {
    await open(); works().readErrors[1] = 'EXTERNAL_AUTH_REQUIRED'; await press('로그인 요청'); await main(/크몽 로그인이 필요합니다[\s\S]*이전에 확인한 내용은 그대로 둡니다/); assert.match(await text('.app-main'), /외부 플랫폼 로그인이 필요합니다/); assert.match(await text('.listing'), /심사중/); assert.equal(called('W02'), 1);
    assert.equal(await count('.app-foot:not([hidden])'),0); assert.match(await text('.app-main'), /이전 확인 내용 보기[\s\S]*로그인 요청/); await press('이전 확인 내용 보기'); await until('저장된 정보', async () => /저장된 정보입니다/.test(await text('.app-main'))); assert.match(await text('.listing'), /심사중/);
    await press('로그인 요청'); await main(/크몽 로그인이 필요합니다/); works().readErrors = {}; await press('로그인 요청'); await main(/방금 조회한 결과/); assert.equal(called('W02'), 3); clean();
  });
  test('목록 누락은 삭제가 아니며 이전 연결과 시각을 유지한다. 상세 조회만 정확한 대상에 대해 실행한다', async () => {
    await open(); works().missing.add(urlAt(1, 1)); await press('로그인 요청'); await main(/방금 조회한/);
    assert.deepEqual(sent('W02'), [{targets:[{platform_id:1}]}]);
    await main(/이번 목록에서 확인하지 못한 연결된 등록물/);
    const omitted = await page.run(() => [...document.querySelectorAll('.platform-stage > .listing')].filter(e => e.checkVisibility()).map(e=>e.innerText));
    assert.match(omitted.join(' '), /힙합 기초 크몽판[\s\S]*이전 확인 내용/);
    assert.doesNotMatch(omitted.join(' '),/외부 등록물 없음/);
    assert.match(omitted.join(' '),/12\/20|12\/22/);
    const current = await page.run(() => [...document.querySelectorAll('.pick .listing')].map(e=>e.innerText)); assert.ok(current.every(x => !x.includes('힙합 기초 크몽판')));
    await page.run(() => [...document.querySelectorAll('.platform-stage > .listing')].find(e=>e.checkVisibility()&&e.innerText.includes('힙합 기초 크몽판')).querySelector('button').click());
    await main(/선택한 등록물을 찾지 못했습니다/);
    assert.deepEqual(sent('W02').at(-1), {targets:[{platform_id:1,lesson_id:uuid(1)}]});
    assert.match(await text('.app-main'),/외부 등록물 없음/); clean();
  });
  test('로그인이 필요하면 남은 시간과 로그인 창을 열며, 닫으면 주소가 화면과 저장소에 남지 않는다', async () => {
    await open(); works().hold = 'login'; await press('로그인 요청'); await main(/크몽 로그인이 필요합니다/); await main(/남은 시간 1분 \d+초/); assert.match(await text('.listing'), /심사중/);
    const left = () => page.run(() => document.documentElement.outerHTML.includes('mock-grant') || JSON.stringify({ ...sessionStorage, ...localStorage }).includes('mock-grant')); assert.equal(await count('.modal--login iframe'),0); assert.equal(await primaries(),0); await press('크몽 로그인 열기','.platform-login-actions'); await seen('.modal--login iframe'); assert.equal(await left(), true); assert.match(await text('dialog'), /크몽 로그인[\s\S]*등록이나 수정이 승인되지는 않습니다/); assert.doesNotMatch(await page.run(() => JSON.stringify({ ...sessionStorage, ...localStorage })), /mock-grant/);
    await press('닫기', '.modal__foot'); await until('주소 지우기', async () => (await left()) === false); assert.equal(await primaries(), 0); await new Promise(r=>setTimeout(r, 2000)); assert.equal(await count('.modal--login iframe'),0,'사용자가 닫으면 같은 로그인 대기에서 다시 띄우지 않음'); await press('크몽 로그인 열기'); await seen('.modal--login iframe'); await press('닫기','.modal__foot'); assert.deepEqual(await lowContrast(), []);
    works().hold = null; await press('지금 상태 확인'); await main(/방금 조회한 결과/); assert.equal(called('W02'), 1); clean();
  });
  test('로그인 중 W04 503은 뷰어를 닫지 않고 원래 조회를 이어간다', async () => {
    await open(); works().hold = 'login'; await press('로그인 요청'); await main(/크몽 로그인이 필요합니다/); assert.equal(await count('.modal--login iframe'),0); await press('크몽 로그인 열기','.platform-login-actions'); await seen('.modal--login iframe');
    const original = await page.run(() => document.querySelector('.modal--login iframe').getAttribute('src'));
    t.server.fail('W04', 'before', 'UNAVAILABLE');
    await press('지금 상태 확인', '.modal--login'); await main(/로그인 상태를 확인하고 있습니다/);
    assert.equal(await count('.modal--login iframe'), 1);
    assert.equal(await page.run(() => document.querySelector('.modal--login iframe').getAttribute('src')), original);
    works().hold = null; await press('지금 상태 확인', '.modal--login');
    await main(/방금 조회한 결과/); await until('로그인 창 닫힘', async () => await count('.modal--login') === 0); assert.equal(called('W02'), 1); assert.equal(page.errors.length, 1); assert.match(page.errors[0], /503 .*works\//); page.errors.length = 0; clean();
  });
  test('다른 플랫폼 로그인 대기 중 조회 요청은 같은 브라우저에서 중복 시작하지 않는다', async () => {
    await open('#/platforms/1',{lessons: []}); works().hold = 'login'; await press('로그인 요청'); await main(/크몽 로그인이 필요합니다/); assert.equal(await count('.modal--login iframe'),0); await press('크몽 로그인 열기','.platform-login-actions'); await seen('.modal--login iframe');
    await press('닫기','.modal__foot'); await page.run(() => location.hash='#/platforms/2'); await main(/아직 이 플랫폼을 조회하지 않았습니다|목록 조회와 개별 등록물 상세/);
    await press('로그인 요청'); await main(/크몽의 로그인 대기 중인 조회가 있습니다/); assert.equal(called('W02'),1);
    await press('크몽 조회 보기'); await until('로그인 열기',async()=> /크몽 로그인 열기/.test(await text('.platform-login-actions'))); await press('크몽 로그인 열기','.platform-login-actions'); await seen('.modal--login iframe'); works().hold=null;
    await press('지금 상태 확인','.modal--login'); await main(/방금 조회한 결과/);
    await page.run(() => location.hash='#/platforms/2'); await main(/아직 이 플랫폼을 조회하지 않았습니다|목록 조회와 개별 등록물 상세/);
    await press('로그인 요청'); await main(/방금 조회한 결과|방금 조회/); assert.equal(called('W02'),2); clean();
  });
  test('사용자가 로그인 취소하면 대기 종료 후 해당 플랫폼 로그인 필요 표시 및 다른 조회 가능', async () => {
    await open('#/platforms/1',{lessons:[]}); works().hold='login'; await press('로그인 요청'); await main(/크몽 로그인이 필요합니다/); assert.equal(await count('.modal--login iframe'),0); await press('크몽 로그인 열기','.platform-login-actions'); await seen('.modal--login iframe');
    await press('로그인 취소','.modal__foot'); await main(/사용자가 로그인을 취소했습니다/); await until('로그인 뷰어 닫힘',async()=>await count('.modal--login')===0);
    assert.equal(called('W02_CANCEL'),1); assert.equal(called('W02'),1); assert.match(await text('.panel--left'),/로그인 필요/);
    await page.go(t.server.origin+'/?cancel#/platforms/1'); await main(/마지막 조회에서 로그인이 필요했습니다/);
    await page.run(()=>location.hash='#/platforms/2'); await main(/아직 이 플랫폼을 조회하지 않았습니다/);
    await press('로그인 요청'); await main(/방금 조회한 결과/); assert.equal(called('W02'),2); clean();
  });
  test('다른 화면에 다녀오거나 새로고침해도 같은 조회를 이어서 본다', async () => {
    await open(); works().hold = 'running'; await press('로그인 요청'); await main(/등록물을 조회하고 있습니다/); await press('계정', '.app-bar'); await seen('.switch'); const before = called('W04'); await new Promise((r) => { setTimeout(r, 1800); }); assert.equal(called('W04'), before);
    await page.run(() => { location.hash = '#/platforms'; }); await main(/등록물을 조회하고 있습니다/); await page.go(`${t.server.origin}/?r#/platforms/1`); await main(/등록물을 조회하고 있습니다/); works().hold = null; await press('지금 상태 확인'); await main(/방금 조회한 결과/); assert.equal(called('W02'), 1);
    await press('연결된 등록물 보기'); await until('저장된 정보', async () => /저장된 정보입니다/.test(await foot())); assert.equal(await page.run(() => sessionStorage.getItem('cju.lookups')), null); clean();
  });
  test('조회 접수 응답이 없으면 스스로 다시 보내지 않는다. 결과 정리 중(503)은 실패로 표시하지 않는다', async () => {
    await open(); t.server.fail('W02', 'after', 'drop'); await press('로그인 요청'); await main(/조회가 시작됐는지 확인하지 못했습니다/); assert.equal(called('W02'), 1); page.errors.length = 0;
    t.server.fail('W04', 'before', 'UNAVAILABLE'); await press('로그인 요청'); await main(/결과를 정리하고 있습니다/); assert.doesNotMatch(await text('.app-main'), /실패했/); await main(/방금 조회한 결과/); page.errors.length = 0; clean();
  });
  test('지원 확인 전인 플랫폼은 조회를 잠그고 이유를 적는다', async () => {
    await open('#/platforms/1', { ready: { ...SUPPORTED, READ: 'unverified' } }); assert.equal(await page.run(() => document.querySelector('.platform-login-actions .ui-btn--primary').disabled), true); assert.match(await text('.app-main'), /조회를 지원하는지 확인 전입니다/);
    for (const p of t.server.state.platforms) p.qa_enabled = true; await open('#/platforms/1', { ready: { ...SUPPORTED, IMPORT: 'unsupported' } }); await press('로그인 요청'); await main(/방금 조회한/); assert.match(await text('.pick'), /가져오기를 지원하지 않습니다/); assert.equal(await page.run(() => [...document.querySelectorAll('.pick input')].every((x) => x.disabled)), true); for (const p of t.server.state.platforms) delete p.qa_enabled; clean();
  });
  test('수정·삭제·등록은 고른 값만 넘기고 플랫폼으로 돌아올 수 있다', async () => {
    const from = () => page.run(() => { const { operation, picks, from: { platform_id } } = JSON.parse(sessionStorage.getItem('cju.work')); return { operation, platform_id, lesson_id: picks[0]?.lesson_id ?? null }; });
    for (const [label, inside, value] of [['수정', '.listing', { operation: 'UPDATE', platform_id: 1, lesson_id: uuid(1) }], ['외부 등록물 삭제', '.listing', { operation: 'DELETE', platform_id: 1, lesson_id: uuid(1) }], ['레슨 등록', '.app-foot', { operation: 'CREATE', platform_id: 1, lesson_id: uuid(2) }]]) { await open('#/platforms/1',{authenticated:true}); await press(label, inside); if(label==='레슨 등록'){ await seen('dialog'); await page.run(() => document.querySelector('dialog input[aria-label="재즈 피아노 입문"]').click()); await press('다음','dialog'); } await until('이동', async () => (await at()).endsWith('#/work')); await seen('.work-facts'); assert.deepEqual(await from(), value); await press('플랫폼으로 돌아가기'); await until('복귀', async () => (await at()).endsWith('#/platforms/1')); }
    assert.equal(['W01', 'W03'].map(called).reduce((a, b) => a + b), 0); clean();
  });
  test('목록·플랫폼·레슨을 읽지 못하면 비었다고 하지 않는다', async () => {
    const fail = async (id, pattern) => { await open('#/platforms/2'); t.server.fail(id, 'before', 'UNAVAILABLE'); await page.run(() => { location.hash = '#/platforms/1'; }); await main(pattern); page.errors.length = 0; };
    await fail('L02', /레슨 목록을 불러오지 못했습니다/); assert.equal(await primaries(), 0); await press('다시 조회'); await seen('.listing');
    await fail('P01', /플랫폼 목록을 불러오지 못했습니다/); await press('다시 조회'); await seen('.listing'); await fail('L03', /레슨 1개의 연결 정보를 읽지 못했습니다/); assert.equal(await count('.listing'), 1); clean();
  });
  test('모바일: 목록과 내용이 한 화면씩 바뀌고 조회 카드가 가로로 넘치지 않는다', async () => {
    const fits = async () => { assert.equal(await page.run(() => document.documentElement.scrollWidth <= innerWidth), true); assert.deepEqual(await page.run(() => [...document.querySelectorAll('#root button, #root a, #root select')].filter((e) => e.checkVisibility() && !e.closest('p, .skip-link, .guide-box') && !e.matches('.skip-link, .logo, .facts a') && e.getBoundingClientRect().height < 43.5).map((e) => e.textContent.trim())), []); assert.deepEqual(await lowContrast(), []); };
    await open('#/platforms', { size: [360, 740] }); assert.equal(await count('.app-main'), 0); assert.equal(await count('.app-foot'), 0); assert.equal(await count('.panel--left .list-item'), 3); await fits(); works().hold = 'login'; await press('크몽', '.panel--left'); await main(/로그인 상태가 확인되지 않았습니다/); assert.equal(called('W02'),0); await press('로그인 요청'); await main(/로그인이 필요/); assert.ok((await at()).endsWith('#/platforms/1')); await fits();
    await fits(); assert.equal(await count('.modal--login iframe'),0); await press('크몽 로그인 열기','.platform-login-actions'); await seen('.modal--login iframe'); works().hold = null; await press('지금 상태 확인', '.modal--login'); await seen('.pick'); await press('가져올 수 있는 항목 모두 선택'); await fits(); await press('플랫폼 목록으로'); await until('목록', async () => (await count('.app-main')) === 0); clean();
  });
  test('외부에서 온 제목은 글자로만 보인다', async () => {
    await open(); works().listings[1] = [{ url: urlAt(1, 11), title: '<img src=x onerror=alert(1)>', observation: observed() }]; await press('로그인 요청'); await main(/<img src=x onerror=alert\(1\)>/); assert.equal(await count('.pick img'), 0); clean();
  });
});

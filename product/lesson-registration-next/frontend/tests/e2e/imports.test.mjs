import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { SUPPORTED, sampleLessons, sampleListings, urlAt, uuid } from '../support/sample-lessons.mjs';

appSuite('I3 플랫폼: 불러오기', (t, { page, count, focused, text, until, seen, at, start, called, lowContrast }) => {
  const press = (label, inside = '#root') => page.run((l, s) => { const e = [...document.querySelectorAll(`${s} button, ${s} a`)].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); if (e.disabled) throw new Error(`잠긴 버튼: ${l}`); e.focus(); e.click(); }, label, inside);
  const works = () => t.server.state.works; const sent = (id) => t.server.calls.filter((c) => c.id === id).map((c) => JSON.parse(c.body)); const row = (n) => t.server.state.lessons.find((l) => l.lesson_id === uuid(n));
  const main = (pattern) => until(`본문 ${pattern}`, async () => pattern.test(await text('.app-main'))); const dialog = (pattern) => until(`창 ${pattern}`, async () => pattern.test(await text('dialog'))); const clean = () => { assert.deepEqual(page.errors, []); assert.deepEqual(t.server.contractErrors, []); };
  /** 조회 결과까지 간다. to: { 줄 번호: 가져올 레슨 번호 또는 null } */
  const open = async (to = {}, more) => {
    for (const p of t.server.state.platforms) p.operations = { ...SUPPORTED }; await start('#/platforms/1', { lessons: sampleLessons(), ...more }); works().listings = sampleListings(); await seen('.listing'); await press('등록물 조회'); await seen('.pick');
    for (const [n, dest] of Object.entries(to)) { await page.click(`.pick tbody tr:nth-child(${n}) input`); if (dest) await choose(n, dest); }
  };
  const choose = (n, dest) => page.run((i, v) => { const s = document.querySelector(`.pick tbody tr:nth-child(${i}) select`); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }, n, dest);
  const target = (n, lesson_id = null) => ({ platform_id: 1, url: urlAt(1, n), lesson_id });
  const locked = () => page.run(() => document.querySelector('.app-foot .ui-btn--primary').disabled);

  test('새 레슨으로만 가져오면 확인 창 없이 보내고, 만들어진 레슨을 바로 연다', async () => {
    await open({ 1: null }); const source = 100; await press('선택한 1건 불러오기'); await main(/새 레슨을 만들었습니다/); assert.equal(await count('dialog'), 0); assert.deepEqual(sent('I01'), [{ work_id: source, targets: [target(11)] }]); assert.match(await text('.app-main'), /재즈 화성학 1:1/); assert.match(await text('.app-foot'), /제목만 가져왔습니다/); assert.deepEqual(await lowContrast(), []);
    const fresh = t.server.state.lessons.at(-1); assert.equal(fresh.latest, null); assert.equal(await page.run(() => sessionStorage.getItem('cju.lookups')), null); await until('목록 갱신', async () => called('L02') >= 2); assert.doesNotMatch(await text('.panel--left'), /확인하기|아직 확인 전|확인 필요/); await press('레슨 열기', '.app-foot'); await until('레슨', async () => (await at()).endsWith(fresh.lesson_id)); await main(/크몽에 올린 레슨/); clean();
  });
  test('SCR-031 기존 레슨에 연결하면 먼저 확인한다. 취소하면 보내지 않고 고른 것을 지킨다', async () => {
    await open({ 1: null, 2: uuid(2) }); const latest = structuredClone(row(2).latest); await press('선택한 2건 불러오기'); await dialog(/2건을 불러올까요\?[\s\S]*재즈 화성학 1:1[\s\S]*새 레슨[\s\S]*힙합 입문 4주[\s\S]*재즈 피아노 입문에 연결[\s\S]*연결만 따로 끊을 수 없습니다[\s\S]*일부 속성이나 원본 파일은 복원되지 않을 수 있으니 불러온 내용을 확인해 주세요[\s\S]*바뀌지 않습니다/); assert.deepEqual(await lowContrast(), []);
    await press('취소', 'dialog'); await until('닫힘', async () => (await count('dialog')) === 0); assert.equal(called('I01'), 0); assert.match(await focused(), /선택한 2건 불러오기/); await press('선택한 2건 불러오기'); await dialog(/불러올까요/); await press('불러오기', 'dialog'); await main(/기존 레슨에 연결했습니다/); assert.deepEqual(sent('I01')[0].targets, [target(11), target(12, uuid(2))]);
    assert.deepEqual(row(2).latest, latest); assert.equal(row(2).applied[0].url, urlAt(1, 12)); clean();
  });
  test('이미 연결된 레슨은 고를 수 없고, 같은 레슨을 두 번 고르면 두 줄을 표시하고 막는다', async () => {
    await open({ 1: uuid(2), 2: uuid(2) }); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.pick tbody tr:first-child option')].map((o) => [o.textContent, o.disabled])), [['새 레슨 작성', false], ['힙합 기초 1:1 레슨 (이미 연결됨)', true], ['재즈 피아노 입문에 연결', false], ['랩 메이킹 클래스에 연결', false], ['(제목 없는 레슨)에 연결', false], ['보컬 코칭 (이미 연결됨)', true]]);
    assert.equal(await count('.pick select[aria-invalid="true"]'), 2); assert.match(await text('.pick'), /같은 레슨을 두 번 골랐습니다/); assert.equal(await locked(), true); assert.deepEqual(await lowContrast(), []); await choose(2, uuid(3)); assert.equal(await count('.pick select[aria-invalid="true"]'), 0); assert.equal(await locked(), false);
    await page.click('.pick tbody tr:nth-child(1) input'); await page.click('.pick tbody tr:nth-child(2) input'); assert.equal(await locked(), true); await choose(1, uuid(4)); assert.equal(await page.run(() => document.querySelector('.pick tbody input').checked), true); clean();
  });
  test('SCR-029 접수 응답을 잃으면 자동으로 다시 보내지 않고, 확인하면 같은 요청으로 기존 업무를 찾는다', async () => {
    await open({ 1: null }); t.server.fail('I01', 'after', 'drop'); await press('선택한 1건 불러오기'); await dialog(/처리됐는지 확인하지 못했습니다/); assert.equal(called('I01'), 1); page.errors.length = 0; await press('닫기', 'dialog'); await main(/접수됐는지 확인하지 못했습니다/); assert.equal(await page.run(() => [...document.querySelectorAll('.app-foot button')].some((b) => /불러오기|다시 조회/.test(b.textContent))), false);
    await page.go(`${t.server.origin}/?r#/platforms/1`); await main(/접수됐는지 확인하지 못했습니다/); assert.equal(called('I01'), 1); await press('현재 상태 확인'); await dialog(/처리됐는지/); await press('현재 상태 확인', 'dialog'); await main(/새 레슨을 만들었습니다/); assert.match(await text('.app-main'), /재즈 화성학 1:1/); const [a, b] = sent('I01'); assert.deepEqual(a, b); assert.equal(called('I01'), 2); assert.equal(t.server.state.lessons.length, 6); clean();
  });
  test('접수되지 않은 것이 확인되면 다시 고를 수 있고, 확인도 못 하면 그대로 둔다', async () => {
    await open({ 1: null }); t.server.fail('I01', 'before', 'drop'); await press('선택한 1건 불러오기'); await dialog(/처리됐는지/); t.server.fail('I01', 'before', 'UNAVAILABLE'); await press('현재 상태 확인', 'dialog'); await dialog(/현재 상태도 확인하지 못했습니다/);
    t.server.fail('I01', 'before', 'CONFLICT'); await press('현재 상태 확인', 'dialog'); await until('닫힘', async () => (await count('dialog')) === 0); await main(/접수되지 않은 것을 확인했습니다/); assert.equal(await count('.pick'), 1); assert.equal(t.server.state.lessons.length, 5); assert.equal(await locked(), false); page.errors.length = 0; clean();
  });
  test('새로고침한 뒤 접수되지 않은 것이 확인되면 이유와 함께 조회 결과로 돌아간다', async () => {
    await open({ 1: null }); t.server.fail('I01', 'before', 'drop'); await press('선택한 1건 불러오기'); await dialog(/처리됐는지/); await page.go(`${t.server.origin}/?r#/platforms/1`); await press('현재 상태 확인'); t.server.fail('I01', 'before', 'CONFLICT'); await press('현재 상태 확인', 'dialog'); await main(/접수되지 않은 것을 확인했습니다/); await seen('.pick'); assert.equal(called('W02'), 1); page.errors.length = 0; clean();
  });
  test('서버가 거절하면 이유를 보이고 고른 것을 지킨다', async () => {
    await open({ 1: null }); t.server.fail('I01', 'before', 'CONFLICT'); await press('선택한 1건 불러오기'); await main(/다른 작업이 진행 중입니다/); assert.equal(await page.run(() => document.querySelector('.pick tbody input').checked), true); t.server.fail('I01', 'before', 'UNAVAILABLE'); await press('선택한 1건 불러오기'); await main(/불러오지 못했습니다. 잠시 후 다시/); page.errors.length = 0; await press('선택한 1건 불러오기'); await main(/새 레슨을 만들었습니다/); clean();
  });
  test('일부만 가져오면 한 건씩 결과를 보이고, 못 가져온 것은 새 조회부터 시작한다', async () => {
    await open({ 1: null, 2: null }); works().importErrors.add(urlAt(1, 12)); await press('선택한 2건 불러오기'); await main(/새 레슨을 만들었습니다/); await main(/가져오지 못했습니다[\s\S]*대상 기준을 확인하지 못했습니다/); assert.equal(await count('.app-foot .ui-btn--primary'), 1); await press('다시 조회'); await main(/방금 조회한 결과/); assert.equal(called('W02'), 2); assert.equal(called('I01'), 1); clean();
  });
  test('불러오는 중에 로그인이 필요하면 같은 자리에서 안내하고, 새로고침해도 제목과 결과를 이어서 보인다', async () => {
    await open({ 1: null }); works().hold = 'login'; await press('선택한 1건 불러오기'); await main(/크몽 로그인이 필요합니다/); await page.go(`${t.server.origin}/?r#/platforms/1`); await main(/크몽 로그인이 필요합니다/); works().hold = null; await press('지금 상태 확인'); await main(/재즈 화성학 1:1[\s\S]*새 레슨을 만들었습니다/); assert.equal(called('I01'), 1); clean();
  });
  test('키보드만으로 고르고 불러온다. 화면이 바뀌어도 초점을 잃지 않는다', async () => {
    await open(); assert.notEqual(await page.run(() => document.activeElement.tagName), 'BODY'); await page.run(() => document.querySelector('.pick tbody input').focus()); await page.key('Space'); assert.equal(await locked(), false); await page.run(() => document.querySelector('.app-foot .ui-btn--primary').focus()); await page.key('Enter'); await main(/새 레슨을 만들었습니다/); assert.notEqual(await page.run(() => document.activeElement.tagName), 'BODY'); clean();
  });
});

import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { SUPPORTED, sampleLessons, sampleListings, urlAt, uuid } from '../support/sample-lessons.mjs';

appSuite('I3 플랫폼: 불러오기', (t, { page, count, focused, text, until, seen, at, start, called, lowContrast }) => {
  const press = (label, inside = '#root') => page.run((l, s) => { const e = [...document.querySelectorAll(`${s} button, ${s} a`)].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); if (e.disabled) throw new Error(`잠긴 버튼: ${l}`); e.focus(); e.click(); }, label, inside);
  const works = () => t.server.state.works; const sent = (id) => t.server.calls.filter((c) => c.id === id).map((c) => JSON.parse(c.body));
  const main = (pattern) => until(`본문 ${pattern}`, async () => pattern.test(await text('.app-main'))); const dialog = (pattern) => until(`창 ${pattern}`, async () => pattern.test(await text('dialog'))); const clean = () => { assert.deepEqual(page.errors, []); assert.deepEqual(t.server.contractErrors, []); };
  /** 조회 결과까지 간다. to: 선택할 줄 번호 */
  const open = async (to = {}, more) => {
    for (const p of t.server.state.platforms) p.operations = { ...SUPPORTED }; await start('#/platforms/1', { lessons: sampleLessons(), ...more }); works().listings = sampleListings(); await seen('.listing'); await press('등록물 조회'); await seen('.pick');
    for (const n of Object.keys(to)) await page.click(`.pick .listing:nth-child(${n}) input`);
  };
  const target = (n, lesson_id = null) => ({ platform_id: 1, url: urlAt(1, n), lesson_id });
  const locked = () => page.run(() => document.querySelector('.app-foot .ui-btn--primary').disabled);

  test('새 레슨으로만 가져오면 확인 창 없이 보내고, 만들어진 레슨을 바로 연다', async () => {
    await open({ 1: null }); const source = 100; await press('선택한 1건 불러오기'); await main(/새 레슨 편집본을 만들었습니다/); assert.equal(await count('dialog'), 0); assert.deepEqual(sent('I01'), [{ work_id: source, targets: [target(11)] }]); assert.match(await text('.app-main'), /재즈 화성학 1:1/); assert.match(await text('.app-foot'), /편집본을 열어 내용을 확인/); assert.deepEqual(await lowContrast(), []);
    const fresh = t.server.state.lessons.at(-1); assert.equal(fresh.latest, null); assert.ok(fresh.draft); assert.equal(await page.run(() => sessionStorage.getItem('cju.lookups')), null); await until('목록 갱신', async () => called('L02') >= 2); assert.doesNotMatch(await text('.panel--left'), /확인하기|아직 확인 전|확인 필요/); await press('레슨 열기', '.app-foot'); await until('레슨', async () => (await at()).endsWith(fresh.lesson_id)); await seen('.ed-section'); assert.equal(await count('.choice-actions'), 0); assert.equal(await page.run(() => document.querySelector('[data-field="lesson.title"] input').value), '재즈 화성학 1:1'); assert.equal(called('L04') + called('L05'), 0); clean();
  });
  test('여러 미연결 등록물은 각각 새 편집본으로 가져오고 기존 레슨을 변경하지 않는다', async () => {
    await open({ 1: null, 2: null }); const before = structuredClone(t.server.state.lessons); await press('선택한 2건 불러오기'); await main(/2건 가운데 2건을 가져왔습니다/); assert.equal(await count('dialog'), 0);
    assert.deepEqual(sent('I01')[0].targets, [target(11), target(12)]); assert.deepEqual(t.server.state.lessons.slice(0, before.length), before);
    const fresh = t.server.state.lessons.slice(before.length); assert.equal(fresh.length, 2); assert.ok(fresh.every((l) => l.latest === null && l.draft)); clean();
  });
  test('연결된 레슨은 제목 링크로 열고 미연결 항목만 선택한다', async () => {
    await open(); assert.equal(await count('.pick select'), 0); assert.doesNotMatch(await text('.pick'), /연결 상태|연결할 곳|이미 연결된 등록물/);
    assert.deepEqual(await page.run(() => [...document.querySelectorAll('.pick .listing')].map((r) => r.querySelector('input')?.disabled ?? true)), [false, false, true, true]);
    const linked = await page.run(() => { const a = document.querySelector('.pick .listing:nth-child(3) .pick__lesson-link'); return [a.textContent, a.getAttribute('href')]; }); assert.deepEqual(linked, ['힙합 기초 1:1 레슨', `#/lessons/${uuid(1)}`]);
    await press('가져올 수 있는 항목 모두 선택'); assert.equal(await locked(), false); assert.equal(await page.run(() => [...document.querySelectorAll('.pick input')].filter((b) => b.checked).length), 2); assert.deepEqual(await lowContrast(), []);
    await press(linked[0], '.pick'); await until('연결 레슨 열기', async () => (await at()).endsWith(linked[1])); assert.equal(called('I01'), 0); clean();
  });
  test('SCR-029 접수 응답을 잃으면 자동으로 다시 보내지 않고, 확인하면 같은 요청으로 기존 업무를 찾는다', async () => {
    await open({ 1: null }); t.server.fail('I01', 'after', 'drop'); await press('선택한 1건 불러오기'); await dialog(/처리됐는지 확인하지 못했습니다/); assert.equal(called('I01'), 1); page.errors.length = 0; await press('닫기', 'dialog'); await main(/접수됐는지 확인하지 못했습니다/); assert.equal(await page.run(() => [...document.querySelectorAll('.app-foot button')].some((b) => /불러오기|다시 조회/.test(b.textContent))), false);
    await page.go(`${t.server.origin}/?r#/platforms/1`); await main(/접수됐는지 확인하지 못했습니다/); assert.equal(called('I01'), 1); await press('현재 상태 확인'); await dialog(/처리됐는지/); await press('현재 상태 확인', 'dialog'); await main(/새 레슨 편집본을 만들었습니다/); assert.match(await text('.app-main'), /재즈 화성학 1:1/); const [a, b] = sent('I01'); assert.deepEqual(a, b); assert.equal(called('I01'), 2); assert.equal(t.server.state.lessons.length, 6); clean();
  });
  test('접수되지 않은 것이 확인되면 다시 고를 수 있고, 확인도 못 하면 그대로 둔다', async () => {
    await open({ 1: null }); t.server.fail('I01', 'before', 'drop'); await press('선택한 1건 불러오기'); await dialog(/처리됐는지/); t.server.fail('I01', 'before', 'UNAVAILABLE'); await press('현재 상태 확인', 'dialog'); await dialog(/현재 상태도 확인하지 못했습니다/);
    t.server.fail('I01', 'before', 'CONFLICT'); await press('현재 상태 확인', 'dialog'); await until('닫힘', async () => (await count('dialog')) === 0); await main(/접수되지 않은 것을 확인했습니다/); assert.equal(await count('.pick'), 1); assert.equal(t.server.state.lessons.length, 5); assert.equal(await locked(), false); page.errors.length = 0; clean();
  });
  test('새로고침한 뒤 접수되지 않은 것이 확인되면 이유와 함께 조회 결과로 돌아간다', async () => {
    await open({ 1: null }); t.server.fail('I01', 'before', 'drop'); await press('선택한 1건 불러오기'); await dialog(/처리됐는지/); await page.go(`${t.server.origin}/?r#/platforms/1`); await press('현재 상태 확인'); t.server.fail('I01', 'before', 'CONFLICT'); await press('현재 상태 확인', 'dialog'); await main(/접수되지 않은 것을 확인했습니다/); await seen('.pick'); assert.equal(called('W02'), 1); page.errors.length = 0; clean();
  });
  test('서버가 거절하면 이유를 보이고 고른 것을 지킨다', async () => {
    await open({ 1: null }); t.server.fail('I01', 'before', 'CONFLICT'); await press('선택한 1건 불러오기'); await main(/다른 작업이 진행 중입니다/); assert.equal(await page.run(() => document.querySelector('.pick input').checked), true); t.server.fail('I01', 'before', 'UNAVAILABLE'); await press('선택한 1건 불러오기'); await main(/불러오지 못했습니다. 잠시 후 다시/); page.errors.length = 0; await press('선택한 1건 불러오기'); await main(/새 레슨 편집본을 만들었습니다/); clean();
  });
  test('일부만 가져오면 한 건씩 결과를 보이고, 못 가져온 것은 새 조회부터 시작한다', async () => {
    await open({ 1: null, 2: null }); works().importErrors.add(urlAt(1, 12)); await press('선택한 2건 불러오기'); await main(/새 레슨 편집본을 만들었습니다/); await main(/가져오지 못했습니다[\s\S]*대상 기준을 확인하지 못했습니다/); assert.equal(await count('.app-foot .ui-btn--primary'), 1); await press('다시 조회'); await main(/방금 조회한 결과/); assert.equal(called('W02'), 2); assert.equal(called('I01'), 1); clean();
  });
  test('불러오는 중에 로그인이 필요하면 같은 자리에서 안내하고, 새로고침해도 제목과 결과를 이어서 보인다', async () => {
    await open({ 1: null }); works().hold = 'login'; await press('선택한 1건 불러오기'); await main(/크몽 로그인이 필요합니다/); await page.go(`${t.server.origin}/?r#/platforms/1`); await main(/크몽 로그인이 필요합니다/); works().hold = null; await press('지금 상태 확인'); await main(/재즈 화성학 1:1[\s\S]*새 레슨 편집본을 만들었습니다/); assert.equal(called('I01'), 1); clean();
  });
  test('키보드만으로 고르고 불러온다. 화면이 바뀌어도 초점을 잃지 않는다', async () => {
    await open(); assert.notEqual(await page.run(() => document.activeElement.tagName), 'BODY'); await page.run(() => document.querySelector('.pick input').focus()); await page.key('Space'); assert.equal(await locked(), false); await page.run(() => document.querySelector('.app-foot .ui-btn--primary').focus()); await page.key('Enter'); await main(/새 레슨 편집본을 만들었습니다/); assert.notEqual(await page.run(() => document.activeElement.tagName), 'BODY'); clean();
  });
});

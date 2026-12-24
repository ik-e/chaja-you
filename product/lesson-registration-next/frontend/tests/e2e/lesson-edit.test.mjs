import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { FULL, lesson, sampleLessons, uuid } from '../support/sample-lessons.mjs';

const field = (path) => `[data-field="${path}"] input, [data-field="${path}"] textarea`;
appSuite('I2 레슨: 목록과 편집', (t, { page, count, focused, lowContrast, text, until, seen, at, start, called, type }) => {
  const press = (label, inside = '#root') => page.run((l, s) => { const e = [...document.querySelectorAll(`${s} button, ${s} a`)].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); e.focus(); e.click(); }, label, inside);
  const edit = async (n = 1, more = {}) => { await start(`#/lessons/${uuid(n)}`, { lessons: sampleLessons(), ...more }); await seen('.page-head'); };
  const clean = () => { assert.deepEqual(page.errors, []); assert.deepEqual(t.server.contractErrors, []); };

  test('빈 상태: 주 버튼은 새 레슨 하나이고 가져오기는 보조 버튼이다', async () => {
    await start('#/lessons'); await seen('.empty'); assert.match(await text('.empty'), /아직 레슨이 없습니다/); assert.equal(await text('.ui-btn--primary'), '＋ 새 레슨 작성'); assert.equal(await text('.ui-btn--secondary'), '플랫폼에서 가져오기');
    await press('＋ 새 레슨 작성'); await seen('.ed-section'); assert.match(await at(), /#\/lessons\/new$/); clean();
  });
  test('목록: 거르기·검색·초기화, 다른 레슨에 다녀와도 필터가 남는다', async () => {
    await start('#/lessons', { lessons: sampleLessons() }); await seen('.lesson-list'); assert.equal(await count('.list-item'), 5); assert.match(await text('.lesson-list'), /크몽 심사중 · 탈잉 요청 2건[\s\S]*숨고 최근 조회 실패/);
    await press('확인 필요 2'); assert.equal(await count('.list-item'), 2); await type('[type=search]', '재즈'); assert.equal(await count('.list-item'), 1);
    await page.click('.list-item'); await seen('.ed-section'); assert.equal(await count('.list-item'), 1); assert.equal(await text('.app-main h1'), '재즈 피아노 입문'); assert.equal(await count('.list-item[aria-current=page]'), 1);
    await type('[type=search]', '없는 제목'); assert.match(await text('.lesson-list'), /조건에 맞는 레슨이 없습니다/); await press('필터 초기화'); assert.equal(await count('.list-item'), 5); clean();
  });
  test('제목 칸 아래에 플랫폼별 제목 규칙을 적고, 화면 낭독기도 읽게 잇는다', async () => {
    await edit(); assert.match(await text('[data-field="lesson.title"]'), /크몽 제목은 10~30자이고, 특수문자는 : \+ - # \/ \. \( \)만[\s\S]*프람피 제목은 30자까지/);
    assert.match(await page.run((s) => document.querySelector(s).getAttribute('aria-describedby').split(' ').map((id) => document.getElementById(id).textContent).join(''), field('lesson.title')), /크몽 제목은/); clean();
  });
  test('최신본이 없으면 다른 저장본을 자동으로 열지 않는다', async () => {
    await edit(3); await seen('.option-list'); assert.equal(await count('.ed-section'), 0); assert.match(await text('.app-main'), /아직 저장한 레슨이 없습니다/); assert.equal(await text('.app-main .ui-btn--primary'), '작성 중이던 레슨 가져오기');
    await press('작성 중이던 레슨 가져오기'); await seen('.ed-section'); assert.equal(await page.run((s) => document.querySelector(s).value, field('lesson.title')), '랩 메이킹 클래스'); assert.match(await text('.ui-badge--accent'), /편집 중: 작성 중이던 레슨/);
    await edit(5); await seen('.option-list'); assert.equal(await text('.app-main .ui-btn--primary'), '크몽에 올린 레슨 가져오기'); await press('빈 칸에 새로 작성'); await seen('.ed-section'); assert.equal(await page.run((s) => document.querySelector(s).value, field('lesson.title')), ''); clean();
  });
  test('저장된 내용 가져오기: 내용을 골라 바꾸고, 쓰던 내용이 있으면 먼저 묻는다', async () => {
    await edit(); await press('저장된 내용 가져오기'); assert.equal(await count('dialog .option'), 4); await press('이 내용 가져오기', 'dialog'); await until('임시저장본', async () => /편집 중: 작성 중이던 레슨/.test(await text('.ui-badge--accent')));
    await type(field('lesson.title'), '더 고친 제목'); await press('저장된 내용 가져오기'); await page.click('dialog .option-group:nth-child(2) .option'); await press('이 내용 가져오기', 'dialog'); await until('확인 창', async () => /저장하지 않은 내용이 있습니다/.test(await text('dialog'))); assert.equal(await focused(), '계속 편집');
    await press('버리고 가져오기', 'dialog'); await until('반영본', async () => /편집 중: 크몽에 올린 레슨/.test(await text('.ui-badge--accent'))); assert.equal(await page.run((s) => document.querySelector(s).value, field('lesson.title')), '힙합 기초 크몽판'); assert.equal(called('L04') + called('L05'), 0); clean();
  });
  test('S50 상품 추가는 분모 +11, 온라인은 −2, 비우면 줄고 단계 카드도 함께 바뀐다. S51 100%가 아니어도 저장된다', async () => {
    await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section'); const sum = () => text('.write-card .ui-row .ui-sub'); const [, total, done] = /(\d+)개 중 (\d+)개/.exec(await sum()).map(Number); assert.equal(done, 0);
    await page.click('[data-field="packages.0.count"] input[type=checkbox]'); assert.match(await sum(), new RegExp(`${total}개 중 1개`)); await press('＋ 상품 추가'); const next = Number(/(\d+)개 중/.exec(await sum())[1]); assert.equal(next, total + 11); assert.equal(await page.run(() => document.activeElement.closest('[data-field]').dataset.field), 'packages.1.title');
    await type(field('packages.1.title'), '둘째 상품'); await press('상품 2 삭제'); await seen('dialog'); assert.equal(await focused(), '취소'); await press('상품 삭제', 'dialog'); await until('삭제', async () => (await count('.ed-pack')) === 1); assert.match(await sum(), new RegExp(`${total}개 중 1개`));
    const same = async (n, all) => { assert.match(await sum(), new RegExp(`${all}개 중 ${n}개`)); assert.match(await text('.step-card'), new RegExp(`입력 ${n}/${all}`)); assert.deepEqual(await page.run(() => { const b = document.querySelector('.write-card > .progress'); return [b.getAttribute('aria-valuenow'), b.getAttribute('aria-valuemax')]; }), [String(n), String(all)]); };
    await type(field('lesson.title'), '제목'); await same(2, total); await type(field('lesson.title'), ''); await same(1, total); await page.click('[data-field="packages.0.places.0.mode"] .ui-choice:nth-child(2)'); await same(2, total - 2); await press('저장'); await until('저장', async () => t.server.state.lessons.length === 2); clean();
  });
  test('입력 다듬기와 오류: 칸을 벗어나야 알리고, 저장하면 첫 오류 칸을 펴서 옮긴다', async () => {
    await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section'); await type(field('packages.0.amount'), '50000'); assert.equal(await page.run((s) => document.querySelector(s).value, field('packages.0.amount')), '50,000');
    await type(field('packages.0.amount'), '많이'); assert.notEqual(await text('[data-field="packages.0.amount"] .ui-field__error'), ''); assert.equal(await page.run((s) => document.querySelector(s).getAttribute('aria-invalid'), field('packages.0.amount')), 'true');
    await type(field('packages.0.amount'), ''); await page.run(() => { document.querySelectorAll('.ed-section')[2].open = true; }); await type(field('credentials.0.start'), '2020년 3월'); assert.equal(await page.run((s) => document.querySelector(s).value, field('credentials.0.start')), '2020-03');
    await type(field('credentials.0.start'), '언젠가'); await page.run(() => { document.querySelectorAll('.ed-section')[2].open = false; }); await press('저장'); await until('오류 칸', async () => (await page.run(() => document.activeElement.closest('[data-field]')?.dataset.field ?? '')).startsWith('credentials.0')); assert.equal(called('L01'), 0); assert.match(await text('.ui-alert--error'), /고칠 칸이 \d개/); clean();
  });
  test('상품이 여럿이면 첫 상품만 펴고, 접힌 상품의 고칠 칸은 펴서 옮긴다', async () => {
    await edit(1); await seen('.ed-pack'); const folds = () => page.run(() => [...document.querySelectorAll('.ed-pack > details:first-of-type')].map((d) => d.open)); assert.deepEqual(await folds(), [true, false]); assert.match(await text('.ed-pack:nth-of-type(2) > details > summary'), /상품 2 입력 내용 온라인반/); assert.equal(await count('[data-field="packages.0.places.0.mode"] .ui-choice'), 2);
    await page.run(() => { document.querySelectorAll('.ed-pack > details:first-of-type')[1].open = true; }); await type(field('packages.1.amount'), '많이'); await page.run(() => { document.querySelectorAll('.ed-pack > details:first-of-type')[1].open = false; }); await press('저장'); await until('고칠 칸', () => page.run(() => document.activeElement.closest('[data-field]')?.dataset.field === 'packages.1.amount' && document.activeElement.checkVisibility())); assert.equal((await folds())[1], true); assert.equal(called('L05'), 0); clean();
  });
  test('키워드·가능 시간: 추가, 겹침 거부, 삭제 뒤 초점', async () => {
    await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section'); await press('키워드 추가'); await page.send('Input.insertText', { text: '힙합' }); await page.key('Enter'); await page.send('Input.insertText', { text: '힙합' }); await page.key('Enter'); assert.match(await text('[data-field="lesson.keywords"] .ui-field__error'), /이미 넣은/); await page.key('Escape'); await press('힙합 삭제'); assert.equal(await count('.ui-chip'), 0); assert.equal(await focused(), '키워드 추가');
    await press('＋ 시간 추가'); await type('[aria-label="시작 시간"]', '18'); await type('[aria-label="끝나는 시간"]', '2100'); await press('추가', '.ed-time'); assert.match(await text('.ui-chip'), /월 18:00~21:00/);
    await press('＋ 시간 추가'); await type('[aria-label="시작 시간"]', '20:00'); await type('[aria-label="끝나는 시간"]', '22:00'); await press('추가', '.ed-time'); assert.equal(await count('.ui-chip'), 1); assert.notEqual(await text('[data-field="packages.0.places.0.times"] .ui-field__error'), ''); clean();
  });
  test('전체 항목이 있는 레슨을 열기만 하면 바뀐 것으로 보지 않고 값을 잃지 않는다', async () => {
    await start(`#/lessons/${uuid(1)}`, { lessons: [lesson(1, { latest: FULL })] }); await seen('.ed-section'); assert.equal(await text('.app-foot .ui-btn--primary'), '등록할 플랫폼 고르기'); await type(field('lesson.summary'), '새 요약'); assert.equal(await text('.app-foot .ui-btn--primary'), '저장하고 등록할 플랫폼 고르기');
    await press('저장'); await until('저장', async () => (await count('.toast')) > 0); assert.deepEqual(t.server.state.lessons[0].latest, { ...FULL, lesson: { ...FULL.lesson, summary: '새 요약' } }); clean();
  });
  test('나갈 때: 주소를 되돌리고 묻는다. 계속·버리기·임시저장', async () => {
    const opened = async () => { await edit(2); await seen('.ed-section'); await type(field('lesson.title'), '고친 제목'); await press('플랫폼', '.app-bar'); await seen('dialog'); assert.match(await at(), new RegExp(uuid(2))); assert.equal(await focused(), '계속 편집'); };
    await opened(); await page.key('Enter'); assert.equal(await count('dialog'), 0); assert.equal(await page.run((s) => document.querySelector(s).value, field('lesson.title')), '고친 제목');
    await press('플랫폼', '.app-bar'); await seen('dialog'); await press('버리고 나가기', 'dialog'); await until('이동', async () => (await at()).endsWith('#/platforms')); assert.equal(await page.run(() => sessionStorage.length), 0);
    await opened(); await press('임시저장하고 나가기', 'dialog'); await until('이동', async () => (await at()).endsWith('#/platforms')); assert.equal(t.server.state.lessons[1].draft.lesson.title, '고친 제목'); assert.equal(t.server.state.lessons[1].latest.lesson.title, '재즈 피아노 입문'); clean();
  });
  test('가져오기 창: 두 묶음으로 나누고, 등록을 확인하지 못한 곳은 이유와 함께 잠근다', async () => {
    await start('#/settings', { lessons: sampleLessons() }); t.server.state.works.hold = 'running'; t.server.state.works.rows.set(5, { operation: 'CREATE', targets: [{ lesson_id: uuid(1), platform_id: 3 }] }); await page.run((id) => sessionStorage.setItem('cju.works', JSON.stringify([{ id: 5, operation: 'CREATE', targets: [{ lesson_id: id, platform_id: 3 }, { lesson_id: id, platform_id: 1 }], from: { lesson_id: id } }])), uuid(1)); await page.go(`${t.server.origin}/?r#/lessons/${uuid(1)}`); await seen('.ed-section'); await press('저장된 내용 가져오기');
    assert.match(await text('dialog'), /가져오기만으로 저장되지는 않습니다[\s\S]*내가 작성한 내용[\s\S]*마지막으로 저장한 레슨[\s\S]*작성 중이던 레슨[\s\S]*플랫폼에 올린 내용[\s\S]*크몽에 올린 레슨[\s\S]*탈잉에 올린 레슨[\s\S]*숨고 등록 확인 중[\s\S]*확인되면 가져올 수 있어요/);
    assert.deepEqual(await page.run(() => [...document.querySelectorAll('dialog input')].map((x) => [x.disabled, x.checked])), [[false, false], [false, true], [false, false], [false, false], [true, false]]); assert.deepEqual(await lowContrast(), []); clean();
  });
  test('새로고침: 저장하지 않은 입력이 있으면 브라우저가 묻고, 새로 열면 서버의 내용을 보인다', async () => {
    await edit(2); await seen('.ed-section'); const asked = page.asked; await page.go(`${t.server.origin}/?a#/lessons/${uuid(2)}`); await seen('.ed-section'); assert.equal(page.asked, asked, '쓴 것이 없으면 묻지 않는다');
    await type(field('lesson.title'), '쓰던 제목'); await page.go(`${t.server.origin}/?r#/lessons/${uuid(2)}`); await seen('.ed-section'); assert.equal(page.asked, asked + 1); assert.equal(await page.run((s) => document.querySelector(s).value, field('lesson.title')), '재즈 피아노 입문'); assert.equal(await page.run(() => sessionStorage.length), 0); clean();
  });
  test('조회 실패와 없는 레슨', async () => {
    await start('#/settings', { lessons: sampleLessons() }); t.server.fail('L02', 'before', 'UNAVAILABLE'); await page.run(() => { location.hash = '#/lessons'; }); await until('목록 실패', async () => /목록을 불러오지 못했습니다/.test(await text('.app-main'))); assert.equal(await count('.empty'), 0); await press('다시 조회'); await seen('.lesson-list');
    t.server.fail('L03', 'before', 'UNAVAILABLE'); await page.click('.list-item'); await until('내용 실패', async () => /레슨 내용을 불러오지 못했습니다/.test(await text('.app-main'))); await press('다시 조회'); await seen('.ed-section');
    await page.run((id) => { location.hash = `#/lessons/${id}`; }, uuid(77)); await until('없음', async () => /찾을 수 없습니다/.test(await text('.app-main'))); assert.equal(await count('.ed-section'), 0);
  });
  test('폭별: 넘침 0, 대비 4.5:1, 모바일 누르는 곳 44px, 뒤로 가기', async () => {
    for (const w of [1440, 1100, 1099, 860, 859, 360]) {
      await edit(1, { size: [w, 800] }); await seen('.ed-section'); await page.run(() => document.querySelectorAll('.ed-section, .ed-more').forEach((d) => { d.open = true; })); assert.ok(await page.run(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), `${w}px 넘침`);
      const spill = await page.run(() => [...document.querySelectorAll('.app-main .ed-section *')].filter((e) => e.checkVisibility() && e.getBoundingClientRect().right > e.closest('.ed-section').getBoundingClientRect().right + 1).map((e) => e.className || e.tagName)); assert.deepEqual(spill, [], `${w}px`); assert.deepEqual(await lowContrast(), [], `${w}px 대비`);
    }
    const small = await page.run(() => [...document.querySelectorAll('button, input:not([type=checkbox]):not([hidden]), select, summary, .ui-check, .app-back')].filter((e) => e.checkVisibility()).map((e) => [e.getAttribute('aria-label') ?? e.textContent.slice(0, 20), Math.round(e.getBoundingClientRect().height), Math.round(e.getBoundingClientRect().width)]).filter(([, h, w]) => h < 44 || w < 44)); assert.deepEqual(small, []);
    assert.equal(await count('.panel--left .panel__body'), 0); await page.click('.app-back'); await seen('.lesson-list'); assert.match(await at(), /#\/lessons$/); assert.equal(await count('.app-main h1'), 0); assert.deepEqual(await lowContrast(), []);
    await page.click('.list-item'); await seen('.ed-section'); await page.click('.app-guide'); await seen('dialog.sheet .guide-box'); assert.match(await text('dialog.sheet'), /막혔을 때/); clean();
  });
  test('S52 레슨 화면에서도 패널과 단계 카드를 접고 새로고침해도 접힌 채로 연다', async () => {
    await edit(2); await seen('.ed-section'); await type(field('lesson.title'), '쓰던 제목'); for (const s of ['.panel--left .panel__toggle', '.panel--right .panel__toggle', '[aria-label="단계 카드 접기"]']) { await page.run((q) => document.querySelector(q).focus(), s); await page.key('Enter'); } assert.equal(await page.run((s) => document.querySelector(s).value, field('lesson.title')), '쓰던 제목');
    await page.go(`${t.server.origin}/?r#/lessons/${uuid(2)}`); await seen('.ed-section'); assert.deepEqual([await count('.panel__body'), await count('.step-card')], [0, 0]); clean();
  });
  test('버튼 위계: 화면마다 주 버튼은 하나이고 이름 없는 입력칸이 없다', async () => {
    for (const n of [1, 3]) { await edit(n); await seen(n === 1 ? '.ed-section' : '.option-list'); assert.equal(await count('.ui-btn--primary'), 1); }
    await edit(); await seen('.ed-section'); await page.run(() => document.querySelectorAll('details').forEach((d) => { d.open = true; })); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.app-main input, .app-main select, .app-main textarea')].filter((e) => e.checkVisibility() && !e.getAttribute('aria-label') && !e.labels?.length).map((e) => e.outerHTML)), []);
    assert.deepEqual(await page.run(() => { const ids = [...document.querySelectorAll('[id]')].map((e) => e.id); return ids.filter((x, i) => ids.indexOf(x) !== i); }), []);
  });
});

import assert from 'node:assert/strict';
import test from 'node:test';
import { FULL, SUPPORTED, applied, lesson, materialAt, short, urlAt, uuid } from '../support/sample-lessons.mjs';
import { workLessons, workSuite } from '../support/work-suite.mjs';

const at = (n, platform_id) => ({ lesson_id: uuid(n), platform_id });
workSuite('I4 대행 업무: 등록할 플랫폼 고르기와 승인', (t, { page, count, text, until, seen, at: here, called, lowContrast, focused, type, press, shows, main, foot, works, row, sent, heading, go, open, pick, tick, prepare, approve, primary, stored, steps, step, clean, CHECK, start }) => {
  test('① 고를 수 없는 곳도 이유와 다음 행동을 보이고, 고르기 전에는 준비할 수 없다', async () => {
    await open(); assert.doesNotMatch(await text('.app-main'), /레슨 추가/); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.targets tbody tr')].map((r) => [r.innerText.split('\n')[0].trim().split(/\s/)[0], r.querySelector('input').disabled])), [['크몽', true], ['탈잉', false], ['숨고', false]]);
    assert.match(await text('.targets'), /크몽[\s\S]*이미 연결된 등록물이 있음[\s\S]*수정으로 바꾸기[\s\S]*탈잉[\s\S]*등록할 수 있음/); assert.deepEqual(await primary(), [['준비 검사', true]]); assert.equal(await steps(), 'now locked locked locked');
    await press('가능한 곳 모두 선택'); assert.deepEqual(await primary(), [['2곳 준비 검사', false]]); assert.match(await text('.step-card.is-now'), /입력 21\/\d+ · 2곳 선택|2곳 선택/); await press('모두 해제'); assert.deepEqual(await primary(), [['준비 검사', true]]); assert.equal(called('W01') + called('W03'), 0);
    await press('수정으로 바꾸기'); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.targets input')].map((x) => [x.checked, x.disabled])), [[true, false], [false, true], [false, true]]); assert.match(await text('.targets'), /연결된 등록물이 없음[\s\S]*등록으로 바꾸기/); assert.equal(await page.run(() => document.querySelector('.ui-choice[aria-pressed="true"]').textContent), '수정'); assert.deepEqual(await lowContrast(), []); clean();
  });
  test('개발 QA 대상은 미검증 플랫폼도 선택하고 준비 결과에서 차단된다', async () => {
    for (const p of t.server.state.platforms) p.qa_enabled = true;
    try {
      await open(2, {ready: {...SUPPORTED, CREATE:'unverified'}});
      assert.match(await text('.targets'), /개발 QA 대상/);
      await pick('숨고'); await press('1곳 준비 검사', '.app-foot'); await heading(/확인하고 승인/);
      await main(/지원이 아직 확인되지 않았습니다/);
      assert.equal(called('W03'), 0);
      assert.deepEqual(await primary(), [['다시 준비', false]]);
      clean();
    } finally { for (const p of t.server.state.platforms) delete p.qa_enabled; }
  });
  test('크몽 가격 조건 안내에서 편집 후 선택 화면으로 돌아와도 자동 준비 요청하지 않는다', async () => {
    await open(); await press('수정으로 바꾸기');
    assert.match(await text('.targets'), /가격 > 크몽 추가 조건/);
    await press('크몽 가격 조건 보기'); await seen('.ed-section');
    assert.match(await text('.app-main'), /작업 기간[\s\S]*수정 횟수/);
    await press('등록할 플랫폼 고르기'); await heading(/등록할 플랫폼 고르기/);
    assert.equal(called('W01'),0); assert.equal(called('W03'),0); clean();
  });
  test('① 플랫폼에서 레슨을 먼저 선택하고 준비 화면에서는 레슨 추가가 없다', async () => {
    for (const p of t.server.state.platforms) p.operations = { ...SUPPORTED };
    await start('#/settings', { lessons: workLessons() }); await seen('.switch'); await page.run(() => { sessionStorage.setItem('cju.lookup-auth.2','confirmed'); location.hash='#/platforms/2'; }); await until('레슨 등록 버튼', async () => page.run(() => [...document.querySelectorAll('.app-foot button')].some((button) => button.checkVisibility() && button.textContent.trim() === '레슨 등록')));
    await press('레슨 등록', '.app-foot'); await seen('dialog');
    assert.match(await text('dialog'), /등록할 레슨 선택/); assert.equal(await page.run(() => document.querySelector('dialog .ui-btn--primary').disabled), true);
    await page.run(() => { const controls = [...document.querySelectorAll('dialog input[type=checkbox]:not(:disabled)')]; controls.slice(0, 2).forEach((x) => x.click()); });
    await press('다음', 'dialog'); await heading(/등록할 플랫폼 고르기/); await until('레슨 두 건', async () => (await count('.targets')) === 2);
    assert.match(await foot(), /플랫폼으로 돌아가기/); assert.deepEqual(await primary(), [['2건 준비 검사', false]]);
    assert.doesNotMatch(await text('.app-main'), /레슨 추가|빼기/); assert.equal(called('W01'), 0); clean();
  });
  test('모든 플랫폼이 확인 전이면 준비할 수 없고 직접 등록용 작성안을 쓸 수 있다 (S35)', async () => {
    await open(2, { ready: { ...SUPPORTED, CREATE: 'unverified' } }); assert.equal((await primary())[0][1], true); await press('가능한 곳 모두 선택').catch(() => {}); assert.equal((await primary())[0][1], true); assert.match(await text('.targets'), /지원 여부 확인 전/);
    await press('직접 등록용 작성안', '.targets'); await shows('dialog', /크몽 직접 등록용 작성안[\s\S]*규격에 맞춘 값은 아닙니다[\s\S]*재즈 피아노 입문/); assert.match(await text('dialog'), /추측해서 완료로 표시하지 않습니다/); assert.deepEqual(await lowContrast(), []);
    await page.run(() => { window.copied = []; Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async (x) => { if (window.deny) throw new Error('거부'); window.copied.push(x); } } }); }); await press('레슨 제목 복사', 'dialog'); await press('전체 복사', 'dialog'); assert.deepEqual(await page.run(() => window.copied), ['재즈 피아노 입문', '레슨 제목: 재즈 피아노 입문']);
    await page.run(() => { window.deny = true; }); await press('레슨 제목 복사', 'dialog'); await shows('dialog', /직접 복사해 주세요/); assert.equal(await page.run(() => getSelection().toString()), '재즈 피아노 입문'); assert.equal(called('W01'), 0); await press('플랫폼 화면으로 이동', 'dialog'); await until('이동', async () => (await here()).endsWith('#/platforms/1')); clean();
  });
  test('② 효과와 입력값을 모두 펼쳐 보이고, 확인하기 전에는 승인할 수 없다. 동의하지 않아도 승인된다 (S27)', async () => {
    await open(); works().hold = 'running'; await prepare('탈잉', '숨고'); assert.ok((await here()).endsWith('#/work/review')); assert.deepEqual(sent('W01'), [{ operation: 'CREATE', targets: [at(1, 2), at(1, 3)] }]); assert.equal(await count('.review-card'), 2);
    for (const pattern of [/탈잉에 새 등록물을 만듭니다/, /레슨 제목\s*힙합 기초 1:1 레슨/, /공지\s*당일 취소는 어렵습니다/, /승인하면 중간에 멈출 수 없습니다/, /심사 통과나 즉시 공개를 뜻하지 않습니다/, /동의하지 않아도/]) assert.match(await text('.app-main'), pattern); assert.match(await foot(), /중간에 멈출 수 없습니다/); assert.equal(await page.run(() => document.querySelectorAll('.review-card details').length), 0);
    assert.deepEqual(await primary(), [['탈잉·숨고 2곳에 등록 승인', true]]); assert.equal(await page.run(() => [...document.querySelectorAll('.app-main input')].filter((x) => x.closest('.consent')).every((x) => !x.checked)), true); assert.deepEqual(await lowContrast(), []);
    await tick(CHECK); assert.equal((await primary())[0][1], false); await page.run(() => document.querySelectorAll('.review-card input')[1].click()); assert.deepEqual(await primary(), [['탈잉 1곳에 등록 승인', true]], '대상을 바꾸면 다시 확인한다'); await approve('탈잉 1곳에 등록 승인'); await heading(/플랫폼 로그인/);
    assert.ok((await here()).endsWith('#/works/101')); assert.deepEqual(sent('W03'), [{ preparation_id: 100, targets: [at(1, 2)] }]); assert.equal(called('A05'), 0); clean();
  });
  test('이미 보관에 동의했으면 동의를 다시 묻지 않는다', async () => { await open(1, { saved: true }); await prepare('탈잉'); assert.equal(await count('.consent'), 0); clean(); });
  test('보관 동의: 저장이 확인된 뒤에 승인을 보내고, 실패하면 다시 시도와 보관 없이 진행 중에서 고른다 (S28)', async () => {
    const consent = async (...fault) => { await open(); works().hold = 'running'; await prepare('탈잉'); await tick('보관에 동의합니다'); if (fault.length) t.server.fail('A05', ...fault); await approve('탈잉 1곳에 등록 승인'); };
    await consent(); await heading(/플랫폼 로그인/); assert.equal(t.server.state.settings.background_access, true); assert.deepEqual(t.server.calls.map((c) => c.id).filter((x) => ['A05', 'W03'].includes(x)), ['A05', 'W03']);
    await consent('after', 'drop'); await heading(/플랫폼 로그인/); assert.equal(called('A05'), 1, '불명이면 다시 보내지 않고 A02로 확인한다'); assert.equal(called('W03'), 1); page.errors.length = 0;
    await consent('before', 'UNAVAILABLE'); await main(/보관 설정을 바꾸지 못했습니다/); assert.equal(called('W03'), 0); await press('다시 시도'); await heading(/플랫폼 로그인/); assert.equal(called('A05'), 2); page.errors.length = 0;
    await consent('before', 'UNAVAILABLE'); await main(/보관 설정을 바꾸지 못했습니다/); await press('보관 없이 진행'); await heading(/플랫폼 로그인/); assert.equal(t.server.state.settings.background_access, false); assert.equal(called('A05'), 1); page.errors.length = 0; clean();
  });
  test('승인 전에는 ①로 돌아가도 바꾼 것이 없으면 같은 준비를 쓰고, 바꾸면 버린다 (S38)', async () => {
    await open(); await prepare('탈잉'); assert.equal(await steps(), 'done now locked locked'); await press('‹ 이전 단계'); await heading(/등록할 플랫폼/); assert.equal(await steps(), 'now open locked locked'); await step('확인하고 승인'); await heading(/확인하고 승인/); assert.equal(called('W01'), 1);
    await step('레슨 작성'); await heading(/등록할 플랫폼/); await press('준비 결과 보기', '.app-foot'); await heading(/확인하고 승인/); assert.equal(called('W01'), 1); await page.run(() => history.back()); await heading(/등록할 플랫폼/);
    await pick('숨고'); assert.equal(await steps(), 'now locked locked locked'); await press('2곳 준비 검사', '.app-foot'); await heading(/확인하고 승인/); assert.equal(called('W01'), 2);
    await press('‹ 이전 단계'); await heading(/등록할 플랫폼/); await press('레슨 내용 고치기'); await seen('.ed-section'); assert.equal(await steps(), 'now open locked locked'); await type('[data-field="lesson.title"] input', '고친 제목'); await press('저장하고 등록할 플랫폼 고르기', '.app-foot'); await heading(/등록할 플랫폼/); await seen('.targets'); assert.deepEqual(await primary(), [['2곳 준비 검사', false]]); assert.equal(await steps(), 'now locked locked locked'); clean();
  });
  test('보완하기: 모자란 칸을 바로 열고, 저장하면 선택을 유지한 채 다시 준비한다', async () => {
    await open(2); works().prep.missing[2] = [{ field_id: 'n', label: '공지', required: true, lesson_path: '/latest/lesson/notice' }]; await prepare('탈잉', '숨고'); assert.match(await text('.review-card'), /탈잉[\s\S]*보완 필요[\s\S]*공지 입력이 필요합니다/); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.review-card input')].map((x) => [x.checked, x.disabled])), [[false, true], [true, false]]); assert.deepEqual(await primary(), [['숨고 1곳에 등록 승인', true]]); assert.match(await text('.step-card.is-now'), /2곳 중 1곳 승인 가능/);
    await press('공지 입력이 필요합니다. 보완하기'); await seen('.ed-section'); await until('칸 열기', () => page.run(() => document.activeElement.closest('[data-field]')?.dataset.field === 'lesson.notice')); assert.match(await foot(), /다시 준비/); await page.send('Input.insertText', { text: '당일 취소 불가' }); works().prep.missing = {}; await press('저장하고 다시 준비', '.app-foot'); await heading(/확인하고 승인/); assert.equal(called('W01'), 2); assert.deepEqual(sent('W01')[1].targets, [at(2, 2), at(2, 3)]); assert.equal(row(2).latest.lesson.notice, '당일 취소 불가'); assert.deepEqual(await primary(), [['탈잉·숨고 2곳에 등록 승인', true]]); clean();
  });
  test('경로가 없는 오류는 막힌 이유만 보이고, 아무 곳도 승인할 수 없으면 승인 버튼이 잠긴다', async () => {
    await open(1); works().prep.errors[1] = [{ code: 'PLATFORM_RULE', message: '플랫폼 규칙에 맞지 않습니다.' }]; await press('수정으로 바꾸기'); await press('1곳 준비 검사', '.app-foot'); await heading(/확인하고 승인/); await main(/플랫폼 규칙에 맞지 않습니다/); assert.doesNotMatch(await text('.app-main'), /보완하기/); assert.deepEqual(await primary(), [['다시 준비', false]]); assert.equal(await count('.app-main .ui-btn--primary'), 0); clean();
  });
  test('② 수정: 이전 값과 바꿀 값을 나란히 보이고 모르는 값과 없는 값을 나눈다', async () => {
    await open(); row(1).applied[0].content = short('힙합 기초 크몽판', { notice: '예전 공지' }); works().prep.values = (x) => x; await go('#/lessons'); await go(`#/lessons/${uuid(1)}`); await seen('.ed-section'); await press('등록할 플랫폼 고르기', '.app-foot'); await seen('.targets'); await press('수정으로 바꾸기'); await press('1곳 준비 검사', '.app-foot'); await heading(/확인하고 승인/);
    assert.match(await text('.review-card'), /크몽 등록물의 내용을 바꿉니다[\s\S]*마지막으로 확인한 값[\s\S]*바꿀 값[\s\S]*레슨 제목\s*힙합 기초 크몽판\s*힙합 기초 1:1 레슨[\s\S]*이전 값 확인 못함[\s\S]*실시간 값이 아닐 수 있습니다/); assert.equal(await page.run(() => document.querySelector('.review-card a[target]').href), urlAt(1, 1)); assert.deepEqual(await primary(), [['크몽 1곳 수정 승인', true]]); assert.deepEqual(await lowContrast(), []); clean();
  });
  test('자료 제외는 이번 대상으로만 선택하고 W01에 다시 보낸다 (S56 runtime)', async () => {
    await open(2, { lessons: [lesson(2, { latest: FULL, materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); await prepare('탈잉'); await main(/자료 제외/); assert.equal(await count('.consent'), 0); assert.doesNotMatch(await text('.app-main'), /직접 등록용 작성안 열기/);
    await page.run(() => [...document.querySelectorAll('input[aria-label]')].find((x) => x.getAttribute('aria-label').includes('이번 등록에서만 자료 제외')).click()); await press('보완하고 다시 준비 검사', '.app-foot'); await until('second W01 review', async () => called('W01') === 2 && (await text('.app-foot')).includes('등록 승인')); await heading(/확인하고 승인/); assert.deepEqual(sent('W01')[1].targets, [{ lesson_id: uuid(2), platform_id: 2, supplement: {}, omit_materials: true }]); assert.doesNotMatch(await text('.app-main'), /자료 1개를 보내지 않습니다/); assert.deepEqual(await primary(), [['탈잉 1곳에 등록 승인', true]]); clean();
  });
  test('자료 지원 플랫폼에는 material route를 보이고 비지원 sibling은 승인하지 않는다 (S56 runtime)', async () => {
    await open(2, { lessons: [lesson(2, { latest: FULL, materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); works().prep.materialsSupported = { 2: true }; works().prep.files = { 2: '커버 이미지에 사진 1장' }; await prepare('탈잉', '숨고'); assert.match(await text('.app-main'), /탈잉[\s\S]*등록 미리보기[\s\S]*커버 이미지에 사진 1장/); assert.match(await text('.app-main'), /숨고[\s\S]*자료 제외/); assert.deepEqual(await primary(), [['탈잉 1곳에 등록 승인', true]]); assert.equal(await page.run(()=>[...document.querySelectorAll('.app-foot .ui-btn--tertiary')].some(e=>e.checkVisibility()&&!e.disabled&&e.textContent==='보완하고 다시 준비 검사')),true);
    await approve('탈잉 1곳에 등록 승인'); await heading(/제출 결과/); assert.deepEqual(sent('W03').map((b) => b.targets.map((x) => x.platform_id)), [[2]]); clean();
  });
  test('사진이 연결된 레슨의 수정은 작성안으로 안내한다 (IF-UI-07)', async () => {
    await open(1, { lessons: [lesson(1, { latest: FULL, applied: [applied(1, short('크몽판'))], materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); await press('수정으로 바꾸기'); await press('1곳 준비 검사', '.app-foot'); await heading(/확인하고 승인/); await main(/자동 수정 불가[\s\S]*직접 등록용 작성안을 이용해 주세요/); assert.deepEqual(await primary(), [['직접 등록용 작성안 열기', false]]);
    await press('직접 등록용 작성안 열기', '.app-foot'); await shows('dialog', /새로 등록하면 같은 레슨이 두 번 올라갑니다/); clean();
  });
  test('승인이 거절되면 이전 승인을 버리고 다시 준비만 할 수 있다', async () => {
    await open(); await prepare('탈잉'); row(1).latest = short('다른 창에서 바꿈'); await approve('탈잉 1곳에 등록 승인'); await main(/준비 이후 레슨 또는 플랫폼 기준이 변경되었습니다/); assert.deepEqual(await primary(), [['다시 준비', false]]); assert.equal(await page.run(() => [...document.querySelectorAll('.app-main input')].every((x) => x.disabled)), true); page.errors.length = 0;
    await press('다시 준비', '.app-foot'); await until('새 준비', async () => (await primary())[0]?.[0] === '탈잉 1곳에 등록 승인'); await main(/다른 창에서 바꿈/); assert.equal(called('W01'), 2); assert.equal(called('W03'), 1); assert.deepEqual(await primary(), [['탈잉 1곳에 등록 승인', true]]); clean();
  });
  test('승인을 보내지 못한 것이 확인되면 같은 준비로 다시 승인할 수 있다', async () => { await open(); works().hold = 'running'; await prepare('탈잉'); t.server.fail('W03', 'before', 'UNAVAILABLE'); await approve('탈잉 1곳에 등록 승인'); await main(/승인을 보내지 못했습니다/); page.errors.length = 0; await press('탈잉 1곳에 등록 승인', '.app-foot'); await heading(/플랫폼 로그인/); assert.equal(works().rows.size, 1); clean(); });
  test('승인 응답이 없으면 스스로 다시 보내지 않고, 확인을 누르면 같은 요청으로 업무를 찾는다 (S31)', async () => {
    await open(); works().hold = 'running'; await prepare('탈잉'); t.server.fail('W03', 'after', 'drop'); await approve('탈잉 1곳에 등록 승인'); await shows('dialog', /처리됐는지 확인하지 못했습니다/); assert.equal(called('W03'), 1); page.errors.length = 0; await press('닫기', 'dialog'); await main(/승인이 접수됐는지 확인하지 못했습니다/); assert.deepEqual(await primary(), [['현재 상태 확인', false]]);
    await page.go(`${t.server.origin}/?r#/work`); await main(/승인이 접수됐는지 확인하지 못했습니다/); assert.equal(called('W03'), 1); await press('현재 상태 확인', '.app-foot'); await shows('dialog', /확인하지 못했습니다/); await press('현재 상태 확인', 'dialog'); await heading(/플랫폼 로그인/); assert.equal(works().rows.size, 1); assert.deepEqual(sent('W03')[0], sent('W03')[1]); assert.ok((await here()).endsWith('#/works/101')); clean();
  });
  test('접수되지 않은 것이 확인되면 실행됐다고 하지 않고 다시 준비하게 한다', async () => {
    await open(); await prepare('탈잉'); t.server.fail('W03', 'before', 'drop'); await approve('탈잉 1곳에 등록 승인'); await seen('dialog'); row(1).latest = short('바뀜'); page.errors.length = 0; await press('현재 상태 확인', 'dialog'); await main(/접수되지 않은 것을 확인했습니다/); assert.deepEqual(await primary(), [['다시 준비', false]]); page.errors.length = 0; assert.equal(works().rows.size, 0); clean();
  });
  test('외부 삭제: 레슨도 사라지면 가장 먼저 알리고, 확인해야 승인된다. 처음 초점은 취소다', async () => {
    for (const p of t.server.state.platforms) p.operations = { ...SUPPORTED }; await start('#/settings', { lessons: workLessons() }); await seen('.switch'); await page.run(() => { sessionStorage.setItem('cju.lookup-auth.1','confirmed'); location.hash='#/platforms/1'; }); await seen('.listing'); await page.run(() => [...document.querySelectorAll('.listing')].at(-1).querySelector('.ui-btn--danger-entry').click()); await heading(/등록할 플랫폼|등록물/); await seen('.targets'); assert.deepEqual(await primary(), [['1곳 준비 검사', false]]); await press('1곳 준비 검사', '.app-foot'); await heading(/확인하고 승인/); assert.equal(await count('.consent'), 0); assert.match(await text('.app-main'), /크몽 등록물을 삭제합니다[\s\S]*이 레슨도 차자유에서 함께 삭제됩니다/); assert.deepEqual(await primary(), [['외부 등록물 삭제', false]]);
    await press('외부 등록물 삭제', '.app-foot'); await seen('dialog'); const body = await text('dialog'); assert.match(body, /크몽 등록물을 삭제할까요\?[\s\S]*이 레슨도 차자유에서 함께 삭제됩니다[\s\S]*보컬 코칭[\s\S]*되돌릴 수 없습니다[\s\S]*중간에 멈출 수 없습니다/); assert.equal(await focused(), '취소'); assert.equal(await page.run(() => document.querySelector('dialog .ui-btn--danger').disabled), true); assert.deepEqual(await lowContrast(), []);
    await tick('삭제할 등록물과 효과를 확인했습니다'); await press('크몽 등록물 삭제 승인', 'dialog'); await heading(/제출 결과/); await main(/삭제했습니다/); assert.equal(row(5), undefined); await press('플랫폼으로 돌아가기'); await until('플랫폼', async () => (await here()).endsWith('#/platforms/1')); clean();
  });
  test('잠긴 단계는 옮기지 않고 이유를 알린다. 준비 화면에서 새로고침하면 다시 준비하게 한다 (S40, S42)', async () => {
    await open(); await step('제출 결과'); await shows('.toasts', /처리가 끝나면 열림/); assert.ok((await here()).endsWith('#/work')); await page.run(() => document.querySelectorAll('.step-card')[2].focus()); await page.key('Enter'); await shows('.toasts', /승인하면 열림/); await prepare('탈잉');
    await page.go(`${t.server.origin}/?r#/work/review`); await heading(/등록할 플랫폼/); await seen('.targets'); await main(/새로고침해서 준비 결과를 다시 볼 수 없습니다/); assert.match(await text('.step-card.is-locked'), /새로고침/); assert.deepEqual(await primary(), [['1곳 준비 검사', false]]); assert.doesNotMatch(await stored(), /힙합|당일 취소/); await press('1곳 준비 검사', '.app-foot'); await heading(/확인하고 승인/); clean();
  });
  test('준비 검사가 실패하면 고른 곳을 그대로 두고 플랫폼에 보낸 것이 없다고 알린다', async () => { await open(); await pick('탈잉'); t.server.fail('W01', 'after', 'drop'); await press('1곳 준비 검사', '.app-foot'); await main(/준비 결과를 받지 못했습니다[\s\S]*아무것도 보내지 않았습니다/); assert.deepEqual(await primary(), [['1곳 준비 검사', false]]); page.errors.length = 0; await press('1곳 준비 검사', '.app-foot'); await heading(/확인하고 승인/); clean(); });
  test('레슨이나 플랫폼을 읽지 못하면 고를 곳이 없다고 하지 않는다', async () => { await open(); for (const id of ['P01', 'L03', 'L02']) { await go('#/settings'); await seen('.switch'); t.server.fail(id, 'before', 'UNAVAILABLE'); await go('#/work'); await main(/불러오지 못했습니다/); page.errors.length = 0; await press('다시 조회'); await seen('.targets'); } clean(); });
  test('서버가 준 글자는 글자로만 보인다', async () => { await open(); works().prep.values = () => [{ field_id: 'x', label: '<b>이름</b>', value: '<img src=x onerror=alert(1)>' }]; await prepare('탈잉'); await main(/<img src=x onerror=alert\(1\)>/); assert.equal(await count('.app-main img'), 0); clean(); });
});

import assert from 'node:assert/strict';
import test from 'node:test';
const STEPS = ['레슨 작성','플랫폼 선택 및 로그인','업무 확정 승인','결과 확인'];
import { lesson, short, uuid } from '../support/sample-lessons.mjs';
import { workLessons, workSuite } from '../support/work-suite.mjs';

const at = (n, platform_id) => ({ lesson_id: uuid(n), platform_id });
workSuite('I4 대행 업무: 로그인과 결과', (t, { page, count, text, until, seen, at: here, called, lowContrast, focused, press, shows, main, foot, works, row, sent, heading, go, open, prepare, approve, primary, stored, steps, step, clean, fits, tick, type, CHECK }) => {
  const latestWriteId=()=>[...works().rows].filter(([,w])=>['CREATE','UPDATE','DELETE'].includes(w.operation)).at(-1)?.[0];
  const run = async ({ hold = null, names = ['탈잉'], n = 1, ...more } = {}) => { await open(n, more); works().hold = hold; await prepare(...names); await approve(`${names.join('·')} ${names.length}곳에 등록 승인`); };
  const retries = () => page.run(() => [...document.querySelectorAll('button, a')].filter((e) => /다시 준비/.test(e.textContent)).length);
  test('supported platforms display distinct approximate processing times while running', async () => {
    await run({hold:'running',names:['숨고']});
    await main(/숨고[\s\S]*예상 약 20초/);
    assert.match(await text('.app-main'),/대기·로그인 시간은 제외/);assert.match(await text('.page-head__meta'),/총 예상 시간[\s\S]*약 20초/);assert.equal(await count('.work-indicator .prep-indicator__symbol'),1);
    works().hold=null;await press('지금 상태 확인','.app-foot');await heading(/결과 확인/);
    assert.equal(await count('.work-estimate'),0);assert.equal(called('W03'),1);clean();
  });
  test('③ 로그인: 창 안에서 열고, 닫아도 업무는 계속되며, 확인되면 스스로 닫힌다', async () => {
    await run({ hold: 'login' }); await main(/탈잉 로그인이 필요합니다/); assert.match(await text('.app-main'), /1분 \d+초 남음[\s\S]*승인한 곳 1곳[\s\S]*로그인을 기다리고 있습니다/); assert.deepEqual(await primary(), [['탈잉 로그인 열기', false]]); assert.equal(await steps(), 'done done done now'); assert.match(await page.run(() => document.querySelector('.mini-step.is-now').title), /탈잉 로그인 대기/); assert.deepEqual(await lowContrast(), []);
    await press('탈잉 로그인 열기', '.app-foot'); await seen('.modal--login iframe'); await until('로그인 화면', () => page.run(() => /모의 플랫폼 로그인/.test(document.querySelector('iframe').contentDocument?.body.innerText))); assert.match(await text('dialog'), /비밀번호와 인증번호를 저장하지 않습니다[\s\S]*남음[\s\S]*이미 승인한 내용만/); assert.doesNotMatch(await stored(), /mock-grant|viewer/); assert.deepEqual(await lowContrast(), []);
    await page.run(() => { window.opened = []; window.open = (...a) => { window.opened.push(a); return null; }; }); await press('새 창으로 열기 ↗', 'dialog'); assert.match(await page.run(() => window.opened[0].join(' ')), /\/viewer\/mock-grant _blank noopener/); const before = called('W04'); await press('다시 연결', 'dialog'); await until('W04 확인', async () => called('W04') > before); await until('버튼 풀림', () => page.run(() => document.querySelector('.modal__foot .ui-btn--secondary')?.disabled === false));
    await press('닫기', '.modal__foot'); await until('창 치우기', () => page.run(() => document.querySelectorAll('dialog, iframe').length === 0)); await main(/로그인이 필요합니다/); assert.equal(await focused(), '탈잉 로그인 열기'); await press('탈잉 로그인 열기', '.app-foot'); await seen('iframe'); works().hold = null; await press('지금 상태 확인', 'dialog'); await heading(/결과 확인/); await until('창 치우기', () => page.run(() => document.querySelectorAll('dialog, iframe').length === 0)); assert.equal(called('W03'), 1); clean();
  });
  test('발급된 interaction이 이미 만료됐으면 뷰어를 열지 않고 다시 확인하도록 한다', async () => {
    await open(); works().hold = 'running'; await prepare('탈잉'); await approve('탈잉 1곳에 등록 승인'); await main(/차례대로 처리/);
    works().loginAt = 2; works().rows.get(latestWriteId()).expires = { 2: new Date(Date.now() - 1000).toISOString() }; works().hold = 'login'; await press('지금 상태 확인', '.app-foot'); await main(/탈잉 로그인이 필요합니다/);
    assert.deepEqual(await primary(), [['탈잉 로그인 시간 만료', true]]); assert.equal(await count('.modal--login iframe'), 0);
    works().hold = null; await press('지금 상태 확인', '.app-foot'); await heading(/결과 확인/); assert.equal(called('W03'), 1); clean();
  });
  test('사용자가 W03 로그인 취소를 요청하면 목표 0만 취소 접수되고 최종 결과는 별도 조회한다', async () => {
    await run({ hold: 'login' }); await main(/탈잉 로그인이 필요합니다/); await press('탈잉 로그인 열기', '.app-foot'); await seen('.modal--login iframe');
    await press('로그인 취소', '.modal__head'); await main(/로그인이 필요합니다/);
    assert.equal(called('W03_CANCEL_TARGET_LOGIN'), 1); assert.deepEqual(works().rows.get(latestWriteId()).cancelRequests, [0]);
    await shows('.login-connection', /취소 요청을 접수했습니다[\s\S]*최종 결과를 확인/);
    assert.equal(await count('.modal--login iframe'), 1, 'accepted cancellation is not the final work result');
    assert.equal(await page.run(() => document.querySelector('.login-cancel').disabled), true, 'accepted cancellation cannot be sent repeatedly');
    works().hold = null; await press('지금 상태 확인', 'dialog'); await heading(/결과 확인/); assert.equal(called('W03'), 1); clean();
  });
  test('여러 곳: 로그인할 곳 하나만 알리고 나머지를 추정하지 않는다. 단계는 뒤로 가지 않는다 (S41)', async () => {
    await run({ hold: 'login', names: ['탈잉', '숨고'] }); works().loginAt = 2; await main(/탈잉 로그인이 필요합니다[\s\S]*숨고[\s\S]*대기 중/); assert.doesNotMatch(await text('.app-main'), /%/); await press('탈잉 로그인 열기', '.app-foot'); await seen('iframe'); works().loginAt = 3; await press('지금 상태 확인', 'dialog'); await main(/숨고 로그인이 필요합니다/); await until('다른 플랫폼의 로그인으로 바뀌면 앞의 창을 닫는다', async () => (await count('dialog')) === 0); assert.equal(await steps(), 'done done done now');
    works().hold = 'running'; await press('지금 상태 확인', '.app-foot'); await main(/승인한 작업을 차례대로 처리하고 있습니다/); assert.equal(await steps(), 'done done done now'); assert.equal(await page.run(() => document.querySelectorAll('.steps-mini [aria-current=step]').length), 1); assert.doesNotMatch(await text('#root'), /중단|업무 취소/); clean();
  });
  test('실행 중 ①·②와 뒤로 가기는 읽기 전용이고 로그인 안내가 남는다. 승인은 다시 보내지 않는다 (S39)', async () => {
    await run({ hold: 'login' }); await main(/로그인이 필요/); await step('업무 확정 승인'); await heading(/승인한 내용/); assert.match(await text('.app-main'), /이미 승인했습니다[\s\S]*탈잉 로그인이 필요합니다[\s\S]*승인함[\s\S]*힙합 기초 1:1 레슨/); assert.equal(await steps(), 'done done now running'); assert.equal(await count('.app-main input'), 0); assert.deepEqual(await primary(), [['탈잉 로그인 열기', false]]); assert.deepEqual(await lowContrast(), []);
    await press('레슨 작성 내용 보기'); await heading(/등록 대상/); assert.equal(await count('.app-main input'), 0); assert.match(await text('.app-main'), /로그인이 필요합니다[\s\S]*탈잉/); await page.run(() => { document.querySelector('.app-main').dataset.before = ''; history.back(); }); await until('뒤로', async () => (await here()).endsWith('#/work') && (await count('.app-main:not([data-before])')) === 1); await main(/이미 승인했습니다/); assert.equal(await count('.app-main input'), 0); await press('플랫폼 로그인으로 돌아가기'); await heading(/필요 시 로그인/); await step('결과 확인'); await heading(/필요 시 로그인/); assert.equal(called('W03'), 1); assert.equal(called('W01'), 1); clean();
  });
  test('실행 중 새로고침하면 같은 업무로 돌아오고, 승인한 내용은 왜 못 보는지 알린다 (S33, S42)', async () => {
    await run({ hold: 'running' }); await main(/차례대로 처리/); await page.go(`${t.server.origin}/?r#/works/${latestWriteId()}`); await main(/차례대로 처리[\s\S]*탈잉/); assert.equal(await steps(), 'done done locked now'); await step('플랫폼 선택 및 로그인'); await heading(/등록 대상 확인/); assert.equal(await count('.app-main input'),0); assert.equal(called('W03'), 1);
    await page.go(`${t.server.origin}/?s`); await until('진행 중 업무', async () => /진행 중 업무 1/.test(await text('.app-bar'))); await press('진행 중 업무 1', '.app-bar'); await main(/차례대로 처리/); works().hold = null; await press('지금 상태 확인', '.app-foot'); await heading(/결과 확인/); assert.doesNotMatch(await text('.app-bar'), /진행 중 업무/); assert.doesNotMatch(await stored(), /cju\.work/); clean();
  });
  test('다른 단계를 보는 동안 끝나면 화면을 옮기지 않고 결과 보기를 준다 (S42)', async () => {
    await run({ hold: 'running' }); await main(/차례대로 처리/); await step('업무 확정 승인'); await heading(/승인한 내용/); works().hold = null; await main(/결과가 나왔습니다/); await heading(/승인한 내용/); assert.equal(await steps(), 'done done now done'); await press('결과 보기', '.app-foot'); await heading(/결과 확인/); await press('‹ 이전 단계','.app-foot'); await main(/탈잉[\s\S]*플랫폼 반영 확인/); assert.equal(await count('.app-main input'), 0); clean();
  });
  test('④ 한 곳의 결과: 플랫폼 반영과 올리오 기록을 두 줄로 나누고 등록물을 연다', async () => {
    await run(); await heading(/결과 확인/); assert.match(await text('.app-main'), /1건 중 1건 등록 완료[\s\S]*등록했습니다[\s\S]*탈잉[\s\S]*등록물 열기 ↗[\s\S]*플랫폼 반영\s*확인됨[\s\S]*올리오 기록\s*저장됨/); assert.equal(await count('.verdict--ok'), 1); assert.deepEqual(await primary(), [['레슨으로 돌아가기', false]]); assert.equal(await steps(), 'done done done now'); assert.equal(await retries(), 0); assert.deepEqual(await lowContrast(), []);
    assert.doesNotMatch(await foot(),/오류 상세와 요청 번호/); await press('레슨으로 돌아가기'); await seen('.ed-section'); assert.ok((await here()).endsWith(uuid(1))); assert.equal(row(1).applied.length, 2); clean();
  });
  test('반영됐거나 반영 여부를 모르면 다시 준비 버튼이 없고 조회만 있다', async () => {
    for (const [name, pattern] of [['unknown', /반영됐는지 확인하지 못했습니다[\s\S]*확인 못함[\s\S]*바꾸지 않음[\s\S]*다시 등록하지 않습니다/], ['unrecorded', /올리오 기록에 남기지 못했습니다[\s\S]*확인됨[\s\S]*저장하지 못함/], ['unsure', /올리오 기록에 남기지 못했습니다/], ['mismatch', /승인한 값과 다릅니다/]]) { await open(); works().outcomes[2] = name; await prepare('탈잉'); await approve('탈잉 1곳에 등록 승인'); await heading(/결과 확인/); await main(pattern); assert.equal(await retries(), 0, name); assert.match(await text('.app-main'), /플랫폼 목록 조회/); assert.equal(await count('.verdict--unknown'), 1); assert.deepEqual(await lowContrast(), []); } clean();
  });
  test('못 한 곳만 골라 다시 준비한다. 끝난 곳과 불명인 곳은 넣지 않는다 (S29)', async () => {
    await open(2); Object.assign(works().outcomes, { 2: 'late', 3: 'failed' }); await prepare('크몽', '탈잉', '숨고'); await approve('3곳에 등록 승인'); await heading(/결과 확인/); assert.match(await text('.app-main'), /3건 중 1건 등록 완료, 2건 반영 안 됨[\s\S]*외부 플랫폼 로그인이 완료되지 않았습니다/); assert.equal(await retries(), 1); works().outcomes = {}; await press('이 2건 다시 준비'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); assert.deepEqual(sent('W01')[1], { operation: 'CREATE', targets: [at(2, 2), at(2, 3)] }); assert.deepEqual(await primary(), [['탈잉·숨고 2곳에 등록 승인', true]]); assert.equal(called('W03'), 1); clean();
  });
  test('끝난 W03은 로그인 성공으로 표시하지 않고, W04의 대상별 실제 결과만 표시한다', async () => {
    await open(2); Object.assign(works().outcomes, { 1: 'done', 2: 'failed', 3: 'unknown' }); works().hold = 'running';
    await prepare('크몽', '탈잉', '숨고'); await approve('3곳에 등록 승인'); await main(/차례대로 처리/);
    works().hold = null; await press('지금 상태 확인', '.app-foot'); await heading(/결과 확인/); await press('‹ 이전 단계','.app-foot');
    const rows = await page.run(() => [...document.querySelectorAll('.work-list tbody tr')].map((row) => row.innerText));
    assert.match(rows[0], /크몽[\s\S]*플랫폼 반영 확인/); assert.match(rows[1], /탈잉[\s\S]*플랫폼 반영 실패/); assert.match(rows[2], /숨고[\s\S]*플랫폼 반영 여부 미확인/);
    assert.match(await page.run(() => [...document.querySelectorAll('.steps-mini .mini-step')][3].title), /인증 상태는 플랫폼별 결과에서 확인/); clean();
  });
  test('등록 결과가 불명이면 폼 지원 플랫폼 목록에서 외부 등록물을 새 편집본으로 가져온다. 등록은 다시 보내지 않는다 (S30)', async () => {
    await open(2); works().outcomes[3] = 'unknown'; await prepare('숨고'); await approve('숨고 1곳에 등록 승인'); await heading(/결과 확인/); await press('플랫폼 목록 조회'); await until('플랫폼', async () => (await here()).endsWith('#/platforms/3')); await main(/방금 조회한 결과입니다/); assert.equal(called('W02'), 2);
    const previous = structuredClone(row(2)); await press('불러오기', '.pick .listing'); await main(/새 레슨 편집본을 만들었습니다/); assert.deepEqual(row(2), previous); const fresh = t.server.state.lessons.at(-1); assert.ok(fresh.draft); assert.equal(fresh.latest, null); assert.equal(fresh.applied.length, 1); assert.equal(called('W03'), 1); clean();
  });
  test('결과 정리 중(503)과 응답 없음은 실패로 보이지 않는다. 없는 업무는 기록을 지운다', async () => {
    await open(); works().hold = 'running'; await prepare('탈잉'); t.server.fail('W04', 'before', 'UNAVAILABLE'); await approve('탈잉 1곳에 등록 승인'); await main(/결과를 정리하고 있습니다/); t.server.fail('W04', 'before', 'drop'); await press('지금 상태 확인', '.app-foot'); await main(/지금 상태를 확인하지 못했습니다[\s\S]*계속되고 있을 수 있습니다/); assert.doesNotMatch(await text('.app-main'), /실패/); await main(/차례대로 처리하고 있습니다/); page.errors.length = 0; works().rows.clear(); await press('지금 상태 확인', '.app-foot'); await main(/업무를 찾을 수 없습니다/); assert.doesNotMatch(await stored(), /cju\.work/); page.errors.length = 0; clean();
  });
  test('업무 중인 레슨의 삭제가 거절되면 그 업무로 가는 링크를 보인다. 모르는 업무면 이유만 보인다 (FN-LES-07)', async () => {
    const links = () => page.run(() => [...document.querySelectorAll('dialog .modal__status a')].map((a) => [a.textContent, a.getAttribute('href')])); const why = () => shows('dialog .modal__status', /처리하는 업무가 있어/);
    await run({ hold: 'running', lessons: [...workLessons(), lesson(6, { latest: short('드럼 기초'), draft: short('드럼 기초 고치는 중') })], n: 6 }); await main(/차례대로 처리/); const edit = async () => { await go(`#/lessons/${uuid(6)}`); await seen('.ed-section'); };
    for (const [label, confirm] of [['내부 레슨 삭제', '레슨 삭제']]) { await edit(); await press(label); await press(confirm, 'dialog'); await why(); assert.deepEqual(await links(), [['업무 진행 상태 보기', `#/works/${latestWriteId()}`]]); assert.deepEqual(await lowContrast(), []); await press('업무 진행 상태 보기', 'dialog'); await main(/차례대로 처리/); assert.equal(await count('dialog'), 0); }
    // 저장하지 않은 입력이 있으면 링크로 옮길 때도 먼저 묻는다.
    await edit(); await type('[data-field="lesson.title"] input', '고친 제목'); await press('내부 레슨 삭제'); await press('레슨 삭제', 'dialog'); await why(); await press('업무 진행 상태 보기', 'dialog'); await shows('dialog', /저장하지 않은 내용이 있습니다/); await press('계속 편집', 'dialog'); assert.equal(await page.run(() => document.querySelector('[data-field="lesson.title"] input').value), '고친 제목');
    await page.run(() => sessionStorage.clear()); await page.go(`${t.server.origin}/?d#/lessons/${uuid(6)}`); await seen('.ed-section'); await press('내부 레슨 삭제'); await press('레슨 삭제', 'dialog'); await why(); assert.deepEqual(await links(), []); assert.ok(row(6)); assert.deepEqual(page.errors.filter((e) => !/409/.test(e)), []); works().hold = null; t.server.state.working.clear(); await press('레슨 삭제', 'dialog'); await until('끝난 뒤에는 삭제', async () => row(6) === undefined); page.errors.length = 0; clean();
  });
  test('로그아웃하면 업무 기록이 탭에 남지 않는다 (S34)', async () => { await run({ hold: 'running' }); await main(/차례대로 처리/); assert.match(await stored(), /cju\.works/); await go('#/settings'); await seen('.switch'); await press('로그아웃'); await until('로그인', async () => (await here()).startsWith('/login/')); assert.equal(await page.run(() => sessionStorage.length), 0); });
  test('업무 둘을 함께 진행해도 따로 다시 볼 수 있다', async () => {
    await run({ hold: 'running' }); await main(/차례대로 처리/); await go(`#/lessons/${uuid(2)}`); await seen('.ed-section'); await press('플랫폼 선택', '.app-foot'); await seen('.targets'); assert.equal(await count('.targets input:checked'), 0); await prepare('탈잉'); await approve('탈잉 1곳에 등록 승인'); await main(/차례대로 처리/); assert.match(await text('.app-bar'), /진행 중 업무 2/); works().hold = null; await press('지금 상태 확인', '.app-foot'); await heading(/결과 확인/); await press('진행 중 업무 1', '.app-bar'); await main(/힙합 기초 1:1 레슨/); await heading(/결과 확인/); clean();
  });
  test('가이드를 닫아도 효과, 중단 불가, 오류, 남은 시간이 본문에 있다. 단계 이름은 모두 같다 (S54, S49, S57)', async () => {
    await open(); await press('이 화면 가이드 접기'); works().hold = 'login'; await prepare('탈잉'); assert.match(await text('.app-main'), /새 등록물을 만듭니다[\s\S]*중간에 멈출 수 없습니다/); await approve('탈잉 1곳에 등록 승인'); await main(/초 남음/); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.mini-step__name')].map((e) => e.textContent)), STEPS); assert.equal(await count('.step-card,.app-panel-toggle--top'),0); assert.equal(await page.run(() => document.getAnimations().length), 0); works().outcomes[2] = 'failed'; works().hold = null; await press('지금 상태 확인', '.app-foot'); await main(/반영되지 않았습니다[\s\S]*이유/); clean();
  });
  test('S63 휴대폰 폭의 로그인 창: 안내는 360px 한 줄·320px 최대 두 줄, 버튼은 한 줄이고 로그인 화면이 나머지를 쓴다', async () => {
    for (const [w, h, least, maxLines] of [[360, 640, 470, 1], [360, 800, 630, 1], [320, 568, 380, 2]]) {
      await open(1, { size: [w, h] }); works().hold = 'login'; await prepare('탈잉'); await approve('탈잉 1곳에 등록 승인'); await main(/로그인이 필요/); await press('탈잉 로그인 열기', '.app-foot'); await seen('.modal--login iframe');
      const r = await page.run(() => { const top = document.querySelector('.modal--login'); const box = (e) => e.getBoundingClientRect(); const foot = [...top.querySelectorAll('.modal__foot .ui-btn')].filter((e) => e.checkVisibility()); const head = [...top.querySelectorAll('.modal__body p')].filter((e) => e.checkVisibility()); const notice = head[0]; const range = document.createRange(); range.selectNodeContents(notice); const ink = range.getBoundingClientRect(); const noticeBox = box(notice); const timer = top.querySelector('.login-head .countdown'); return { noticeFits: ink.left >= noticeBox.left - 1 && ink.right <= noticeBox.right + 1 && notice.scrollHeight <= notice.clientHeight + 1 && notice.scrollWidth <= notice.clientWidth + 1 && (!timer || ink.right <= box(timer).left + 1), frame: box(top.querySelector('iframe')).height, foot: foot.map((e) => e.textContent.trim()), rows: new Set(foot.map((e) => Math.round(box(e).top))).size, low: foot.filter((e) => box(e).height < 43.5 || e.scrollWidth > e.clientWidth).length, text: head.map((e) => e.textContent), lines: Math.round(box(head[0]).height / parseFloat(getComputedStyle(head[0]).lineHeight)), scroll: top.scrollHeight > top.clientHeight || top.scrollWidth > top.clientWidth, covered: innerWidth - document.documentElement.clientWidth }; });
      assert.deepEqual({ ...r, frame: r.frame >= least, lines: r.lines >= 1 && r.lines <= maxLines }, { noticeFits: true, frame: true, foot: ['다시 연결', '새 창으로 열기 ↗', '지금 상태 확인'], rows: 1, low: 0, text: ['비밀번호와 인증번호는 저장하지 않습니다.'], lines: true, scroll: false, covered: 0 }, `${w}x${h} ${r.frame}px`);
      await fits(); await page.click('.modal__close'); assert.equal(await count('dialog'), 0, '닫기 단추는 위의 ✕가 대신한다'); clean();
    }
    await page.size(1440, 900); await press('탈잉 로그인 열기', '.app-foot'); await seen('.modal--login iframe'); assert.equal(await count('.modal--login .modal__foot .ui-btn'), 4, '넓은 화면은 그대로다'); assert.match(await text('.login-head'), /직접 로그인해 주세요/); assert.equal(await count('.login-short'), 0);
  });
  test('모바일: 네 단계가 가로로 넘치지 않고 로그인 창은 화면을 모두 쓴다', async () => {
    await open(1, { size: [360, 740] }); await fits(); assert.match(await text('.steps-mini'), /2\/4 플랫폼 선택 및 로그인/); await page.click('.targets input[aria-label="탈잉 고르기"]'); works().hold = 'login'; await until('고름', async () => /1곳 준비 검사/.test(await foot())); await press('1곳 준비 검사', '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); await fits(); await tick(CHECK); await press('탈잉 1곳에 등록 승인', '.app-foot'); await main(/로그인이 필요/); await fits();
    await press('탈잉 로그인 열기', '.app-foot'); await seen('iframe'); await fits(); assert.deepEqual(await page.run(() => { const r = document.querySelector('.modal--login').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }), [0, 0, 360, 740]); assert.ok(await page.run(() => document.querySelector('iframe').getBoundingClientRect().height) > 380); assert.equal(await count('.fab'), 0); works().hold = null; await press('지금 상태 확인', 'dialog'); await heading(/결과 확인/); await fits(); assert.match(await foot(), /레슨으로 돌아가기/); clean();
  });
});

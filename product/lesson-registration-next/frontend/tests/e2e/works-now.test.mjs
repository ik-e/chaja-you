import assert from 'node:assert/strict';
import test from 'node:test';
import { applied, lesson, short, uuid } from '../support/sample-lessons.mjs';
import { workLessons, workSuite } from '../support/work-suite.mjs';

const BOX = '.works-now';
workSuite('I7-C 레슨 화면의 진행 중인 업무 안내', (t, { page, count, text, until, seen, at: here, called, lowContrast, press, shows, main, works, go, open, prepare, approve, fits, type, clean }) => {
  const send = async (hold, names = ['탈잉'], more = {}) => { await open(1, more); works().hold = hold; await prepare(...names); await approve(`${names.join('·')} ${names.length}곳에 등록 승인`); await main(hold === 'login' ? /로그인이 필요합니다/ : /차례대로 처리/); const writes=[...works().rows].filter(([,w])=>['CREATE','UPDATE','DELETE'].includes(w.operation)); assert.equal(writes.length,1); return writes[0][0]; };
  const list = async () => { await go('#/lessons'); await seen('.lesson-list'); };
  const links = () => page.run((s) => [...document.querySelectorAll(`${s} a`)].map((a) => [a.textContent, a.getAttribute('href'), /ui-btn--(\w+)/.exec(a.className)[1]]), BOX);
  const askedAfter = async (ms) => { const before = called('W04'); await new Promise((r) => { setTimeout(r, ms); }); return called('W04') - before; };

  test('업무가 없으면 영역이 없고 상태도 묻지 않는다 (S60)', async () => {
    await open(); await list(); assert.equal(await count(BOX), 0); await go(`#/lessons/${uuid(1)}`); await seen('.ed-section'); assert.equal(await count(BOX), 0); assert.equal(called('W04'), 0); clean();
  });
  test('로그인이 필요한 업무는 목록 맨 위에서 이어서 하기로 그 업무에 간다 (S60)', async () => {
    const id=await send('login', ['탈잉', '숨고']); works().loginAt = 3; await list(); await shows(BOX, /진행 중인 업무 1건[\s\S]*힙합 기초 1:1 레슨[\s\S]*탈잉·숨고에 등록[\s\S]*숨고 로그인 필요/); assert.deepEqual(await links(), [['이어서 하기', `#/works/${id}`, 'primary']]);
    assert.equal(await page.run((s) => document.querySelector(s).getBoundingClientRect().bottom < document.querySelector('.lesson-list').getBoundingClientRect().top, BOX), true); assert.deepEqual(await lowContrast(), []); await press('이어서 하기', BOX); await main(/숨고 로그인이 필요합니다/); assert.ok((await here()).endsWith(`#/works/${id}`)); clean();
  });
  test('상태는 서버가 준 값으로만 바뀌고 진행률을 추정하지 않는다. 바뀌어도 초점을 잃지 않는다 (S60)', async () => {
    const id=await send('accepted'); await list(); await shows(BOX, /접수됨/); assert.deepEqual(await links(), [['진행 상태 보기', `#/works/${id}`, 'tertiary']]); await page.run((s) => document.querySelector(`${s} a`).focus(), BOX);
    works().hold = 'running'; await shows(BOX, /실행 중/); works().hold = 'login'; await shows(BOX, /탈잉 로그인 필요/); assert.equal(await page.run(() => document.activeElement.textContent), '이어서 하기');
    assert.doesNotMatch(await text(BOX), /%|\d+\/\d+|남음/); assert.equal(await count(`${BOX} :is(progress, [role="progressbar"])`), 0); clean();
  });
  test('확인하지 못한 것을 실패로 보이지 않는다. 없는 업무는 지운다', async () => {
    await send('running'); t.server.fail('W04', 'before', 'UNAVAILABLE'); await list(); await shows(BOX, /결과 정리 중/); await shows(BOX, /실행 중/); t.server.fail('W04', 'before', 'drop'); await shows(BOX, /지금 상태 확인 못함/); assert.doesNotMatch(await text(BOX), /실패/); await shows(BOX, /실행 중/);
    works().rows.clear(); await until('영역 없음', async () => (await count(BOX)) === 0); assert.doesNotMatch(await text('.app-bar'), /진행 중 업무/); page.errors.length = 0; clean();
  });
  test('보는 동안 끝나면 줄을 치우고 결과를 볼 곳을 알린다. 결과 기록은 본 것으로 치지 않는다', async () => {
    await send('running'); await list(); await shows(BOX, /실행 중/); works().hold = null; await until('영역 없음', async () => (await count(BOX)) === 0); await shows('.toasts', /업무가 끝났습니다/); await press('진행 중 업무 1', '.app-bar'); await main(/1건 중 1건 등록 완료/); clean();
  });
  test('여러 업무를 한 줄씩 보이고, 한 업무에 레슨이 여럿이면 수를 적는다', async () => {
    const id=await send('running'); const deleteId=id+1, updateId=id+2; await page.run((rows) => sessionStorage.setItem('cju.works', JSON.stringify(rows)), [{ id, operation: 'CREATE', targets: [{ lesson_id: uuid(1), platform_id: 2 }], from: { lesson_id: uuid(1) } }, { id: deleteId, operation: 'DELETE', targets: [{ lesson_id: uuid(5), platform_id: 1 }, { lesson_id: uuid(9), platform_id: 1 }], from: { platform_id: 1 } }, { id: updateId, operation: 'UPDATE', targets: [{ lesson_id: uuid(9), platform_id: 1 }], from: { platform_id: 1 } }]);
    const row = works().rows.get(id); works().rows.set(deleteId, { ...row, operation: 'DELETE' }); works().rows.set(updateId, { ...row, operation: 'UPDATE' }); await page.go(`${t.server.origin}/?w#/lessons`); await shows(BOX, /진행 중인 업무 3건[\s\S]*탈잉에 등록[\s\S]*외 1개[\s\S]*크몽 등록물 삭제[\s\S]*\(삭제된 레슨\)[\s\S]*크몽 등록물 수정/); assert.equal((await links()).length, 3); clean();
  });
  test('편집 화면에서도 보이고, 저장하지 않은 입력이 있으면 옮기기 전에 묻는다. 떠나면 상태를 더 묻지 않는다', async () => {
    await send('running', ['탈잉'], { lessons: [...workLessons(), lesson(6, { latest: short('드럼 기초'), applied: [applied(1, short('드럼 기초'), 6)] })] }); await go(`#/lessons/${uuid(6)}`); await seen('.ed-section'); await shows(BOX, /실행 중/); await type('[data-field="lesson.title"] input', '고친 제목'); await press('진행 상태 보기', BOX); await shows('dialog', /저장하지 않은 내용이 있습니다/); await press('계속 편집', 'dialog'); assert.equal(await page.run(() => document.querySelector('[data-field="lesson.title"] input').value), '고친 제목');
    await press('진행 상태 보기', BOX); await press('버리고 나가기', 'dialog'); await main(/차례대로 처리/); await list(); await shows(BOX, /실행 중/); await go('#/settings'); await seen('.switch'); assert.equal(await askedAfter(4000), 0); clean();
  });
  test('360px: 목록 화면 위에 있고 가로로 넘치지 않는다 (S63)', async () => {
    await send('login', ['탈잉', '숨고'], { size: [1440, 900] }); await list(); await page.size(360, 740); await shows(BOX, /로그인 필요/); await fits(); assert.equal(await page.run((s) => document.querySelector(s).checkVisibility(), BOX), true); assert.ok(await page.run((s) => document.querySelector(`${s} a`).getBoundingClientRect().height >= 44, BOX)); await press('이어서 하기', BOX); await main(/로그인이 필요합니다/); clean();
  });
});

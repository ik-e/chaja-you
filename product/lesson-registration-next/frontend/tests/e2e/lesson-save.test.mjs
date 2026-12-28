import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { lesson, sampleLessons, uuid } from '../support/sample-lessons.mjs';

const TITLE = '[data-field="lesson.title"] input';
appSuite('I2 레슨: 저장과 삭제', (t, { page, count, focused, text, until, seen, at, start, called, type }) => {
  const press = (label, inside = '#root') => page.run((l, s) => { const e = [...document.querySelectorAll(`${s} button, ${s} a`)].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); e.focus(); e.click(); }, label, inside);
  const edit = async (n = 2, title = '내가 고친 제목') => { await start(`#/lessons/${uuid(n)}`, { lessons: sampleLessons() }); await seen('.ed-section'); if (title) await type(TITLE, title); };
  const row = (n) => t.server.state.lessons.find((l) => l.lesson_id === uuid(n)); const value = () => page.run((s) => document.querySelector(s).value, TITLE);
  const dialog = (pattern) => until(`창 ${pattern}`, async () => pattern.test(await text('dialog'))); const alert = (pattern) => until(`알림 ${pattern}`, async () => pattern.test(await text('.app-main .ui-alert--error'))); const saved = () => until('저장 알림', async () => /저장했습니다/.test(await text('.toast'))); const writes = () => ['L01', 'L04', 'L05', 'L06', 'L07'].map(called).reduce((a, b) => a + b, 0);
  const clean = () => { assert.deepEqual(t.server.contractErrors, []); };

  test('저장은 최신본만, 임시저장은 임시저장본만 바꾸고 목록을 갱신한다', async () => {
    await edit(); await press('저장'); await saved(); assert.equal(row(2).latest.lesson.title, '내가 고친 제목'); assert.equal(row(2).draft, null); await until('목록', async () => /내가 고친 제목/.test(await text('.lesson-list')));
    await type(TITLE, '임시 제목'); await press('임시저장'); await until('임시저장', async () => row(2).draft?.lesson.title === '임시 제목'); assert.equal(row(2).latest.lesson.title, '내가 고친 제목'); assert.deepEqual(page.errors, []); clean();
  });
  test('새 레슨: 한 번만 만들고 주소가 그 레슨으로 바뀐다. 이어서 저장하면 같은 레슨이다', async () => {
    await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section'); await type(TITLE, '새 레슨'); await press('임시저장'); await saved(); assert.equal(t.server.state.lessons.length, 2); const id = t.server.state.lessons[1].lesson_id; assert.ok((await at()).endsWith(id));
    await type(TITLE, '새 레슨 2'); await press('저장'); await until('최신본', async () => t.server.state.lessons[1].latest?.lesson.title === '새 레슨 2'); assert.equal(called('L01'), 1); assert.equal(t.server.state.lessons.length, 2); clean();
  });
  test('빈 내용으로는 최신본도 임시저장본도 만들지 않는다', async () => {
    await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section'); for (const b of ['저장', '임시저장', '저장하고 등록할 플랫폼 고르기']) { await press(b); await alert(/적은 내용이 없습니다/); } assert.equal(writes(), 0);
  });
  test('등록할 플랫폼 고르기: 저장이 확인된 뒤에만 옮기고, 바꾼 것이 없으면 저장하지 않는다', async () => {
    await edit(); t.server.fail('L05', 'before', 'UNAVAILABLE'); await press('저장하고 등록할 플랫폼 고르기'); await alert(/저장하지 못했습니다/); assert.ok((await at()).endsWith(uuid(2))); assert.equal(await value(), '내가 고친 제목');
    await press('저장하고 등록할 플랫폼 고르기'); await until('이동', async () => (await at()).endsWith('#/work')); assert.equal(row(2).latest.lesson.title, '내가 고친 제목'); await until('2단계 화면', () => page.run(() => [...document.querySelectorAll('#root button, #root a')].some((e) => e.checkVisibility() && e.textContent.trim() === '레슨 내용 고치기'))); await press('레슨 내용 고치기'); await seen('.ed-section'); assert.ok((await at()).endsWith(uuid(2)));
    const before = writes(); await press('등록할 플랫폼 고르기'); await until('이동', async () => (await at()).endsWith('#/work')); assert.equal(writes(), before); clean();
  });
  test('등록 전 점검: 저장과 분리하고 여러 플랫폼의 실제 W01 누락을 안내한 뒤 선택은 허용한다', async () => {
    await edit(); await press('저장'); await saved(); assert.equal(called('W01'), 0);
    for (const p of t.server.state.platforms) p.operations.CREATE = 'supported';
    const need = { field_id: 'test-title', label: '레슨 제목', lesson_path: '/latest/lesson/title', required: true };
    t.server.state.works.prep.missing = { 1: [need], 2: [need], 3: [{ field_id: 'test-desc', label: '상세 소개', lesson_path: '/latest/lesson/description', required: true }] };
    await press('등록할 플랫폼 고르기'); await dialog(/등록 전 입력 확인/);
    assert.match(await text('dialog'), /지금 레슨에서 보완하기[\s\S]*레슨 제목[\s\S]*크몽[\s\S]*탈잉[\s\S]*상세 소개/);
    assert.equal(called('W03'), 0); assert.ok(called('W01') > 0); assert.ok((await at()).endsWith(uuid(2)));
    await press('레슨 보완하기', 'dialog'); await until('점검 창 닫힘', async () => await count('dialog') === 0);
    await press('등록할 플랫폼 고르기'); await dialog(/등록 전 입력 확인/); await press('플랫폼 고르기', 'dialog');
    await until('이동', async () => (await at()).endsWith('#/work')); assert.equal(called('W03'), 0); clean();
  });
  test('커리큘럼 이동은 상품명 대신 해당 상품의 항목 추가 버튼에 초점을 둔다', async () => {
    await edit(); await press('저장'); await saved();
    for (const p of t.server.state.platforms) p.operations.CREATE = 'supported';
    t.server.state.works.prep.missing = { 1: [
      {field_id:'KMONG-P08.5-F04',label:'커리큘럼',lesson_path:'/latest/lesson/packages',required:true},
      {field_id:'KMONG-P08.3.1-F05',label:'패키지 작업 기간',required:true}
    ]};
    await press('등록할 플랫폼 고르기'); await dialog(/등록 전 입력 확인/);
    assert.match(await text('dialog'), /지금 레슨에서 보완하기[\s\S]*커리큘럼/);
    assert.equal(await page.run(() => document.querySelector('dialog details').open), false);
    await press('커리큘럼 추가','dialog');
    await until('커리큘럼 초점', async () => await page.run(() => document.activeElement.closest('[data-field]')?.dataset.field === 'packages.0.items' && document.activeElement.tagName==='BUTTON'));
    assert.match(await focused(), /항목 추가/); assert.equal(called('W03'),0); clean();
  });  test('상품이 여러 개면 일반 커리큘럼 누락과 명시된 상품 경로를 각각 정확히 이동한다', async () => {
    await edit(1,''); t.server.state.works.prep.materialsSupported={1:true,2:true,3:true};
    for (const p of t.server.state.platforms) {p.operations.CREATE='supported'; p.operations.UPDATE='supported';}
    t.server.state.works.prep.missing = { 1: [
      {field_id:'KMONG-P08.5-F04',label:'커리큘럼',lesson_path:'/latest/lesson/packages',required:true},
    ]};
    await press('등록할 플랫폼 고르기'); await dialog(/등록 전 입력 확인/);
    await press('커리큘럼 추가 (온라인반)','dialog');
    await until('두 번째 상품', async()=> page.run(()=>document.activeElement.closest('[data-field]')?.dataset.field==='packages.1.items'));
    t.server.state.works.prep.missing[1][0].lesson_path='/latest/lesson/packages/1/curriculum';
    await press('등록할 플랫폼 고르기'); await dialog(/등록 전 입력 확인/);
    await press('커리큘럼 추가','dialog');
    assert.equal(await page.run(()=>document.activeElement.closest('[data-field]')?.dataset.field),'packages.1.items'); clean();
  });  test('등록 전 점검 응답 실패도 저장 완료와 구분하고 플랫폼 선택을 허용한다', async () => {
    await edit(); await press('저장'); await saved();
    t.server.fail('W01', 'before', 'UNAVAILABLE');
    await press('등록할 플랫폼 고르기'); await dialog(/등록 전 입력 확인/);
    assert.match(await text('dialog'), /점검 결과를 받지 못했습니다/);
    await press('플랫폼 고르기', 'dialog'); await until('이동', async () => (await at()).endsWith('#/work'));
    assert.equal(row(2).latest.lesson.title, '내가 고친 제목'); assert.equal(called('W03'), 0); clean();
  });
  test('S26 두 창에서 같은 레슨 저장: 비교 화면에서 고르기 전에는 쓰지 않는다. 계속·서버 내용·내 내용', async () => {
    const conflict = async () => { await edit(); row(2).latest = { lesson: { title: '다른 곳에서 고친 제목', summary: '재즈가 처음인 분' } }; await press('저장'); await dialog(/어떤 내용으로 저장할까요/); assert.equal(writes(), 0); };
    await conflict(); assert.equal(await count('dialog .compare tbody tr'), 1); assert.match(await text('dialog .compare tbody'), /내가 고친 제목[\s\S]*다른 곳에서 고친 제목/); await press('전체 항목 보기', 'dialog'); assert.ok(await count('dialog .compare tbody tr') > 1);
    await press('계속 편집', 'dialog'); await until('닫힘', async () => (await count('dialog')) === 0); assert.equal(await value(), '내가 고친 제목'); await until('저장 가능', () => page.run(() => !document.querySelector('.app-foot .ui-btn--primary').disabled)); assert.equal(writes(), 0);
    await press('저장'); await dialog(/어떤 내용으로/); await press('서버 내용 불러오기', 'dialog'); await until('서버 내용', async () => (await value()) === '다른 곳에서 고친 제목'); assert.equal(writes(), 0);
    await conflict(); await press('내 내용으로 저장', 'dialog'); await saved(); assert.equal(row(2).latest.lesson.title, '내가 고친 제목'); assert.equal(called('L05'), 1); clean();
  });
  test('S55 저장하고 등록할 플랫폼 고르기: 실패·충돌·응답 없음이면 옮기지 않고 입력을 지킨다', async () => {
    const stays = async () => { assert.ok((await at()).endsWith(uuid(2))); assert.equal(await value(), '내가 고친 제목'); };
    await edit(); t.server.fail('L05', 'before', 'UNPROCESSABLE'); await press('저장하고 등록할 플랫폼 고르기'); await alert(/입력한 내용은 그대로 있습니다/); await stays();
    await edit(); row(2).latest = { lesson: { title: '다른 제목' } }; await press('저장하고 등록할 플랫폼 고르기'); await dialog(/어떤 내용으로/); await press('계속 편집', 'dialog'); await until('풀림', () => page.run(() => !document.querySelector('.app-foot .ui-btn--primary').disabled)); await stays();
    await edit(); t.server.fail('L05', 'after', 'drop'); await press('저장하고 등록할 플랫폼 고르기'); await dialog(/처리됐는지/); await stays();
    await edit(); row(2).latest = { lesson: { title: '다른 제목' } }; await press('저장하고 등록할 플랫폼 고르기'); await dialog(/어떤 내용으로/); await press('내 내용으로 저장', 'dialog'); await until('저장 뒤 이동', async () => (await at()).endsWith('#/work')); assert.equal(row(2).latest.lesson.title, '내가 고친 제목');
  });
  test('저장을 연달아 눌러도 한 번만 보낸다', async () => {
    await edit(); await page.run(() => { const b = document.querySelector('.app-foot .ui-btn--secondary'); b.click(); b.click(); b.click(); }); await saved(); assert.equal(writes(), 1);
  });
  test('비교하는 사이 또 바뀌면 다시 비교한다', async () => {
    await edit(); row(2).latest = { lesson: { title: '둘째' } }; await press('저장'); await dialog(/둘째/); row(2).latest = { lesson: { title: '셋째' } }; await press('내 내용으로 저장', 'dialog'); await dialog(/셋째/); assert.equal(writes(), 0); await press('내 내용으로 저장', 'dialog'); await saved(); assert.equal(row(2).latest.lesson.title, '내가 고친 제목');
  });
  test('저장 직전에 다시 읽지 못하면 쓰지 않는다. 다른 곳에서 지운 레슨도 알린다', async () => {
    await edit(); t.server.fail('L03', 'before', 'UNAVAILABLE'); await press('저장'); await alert(/확인하지 못해 저장하지 않았습니다/); assert.equal(writes(), 0); await press('다시 시도'); await saved(); assert.equal(writes(), 1);
    await edit(); t.server.state.lessons = t.server.state.lessons.filter((l) => l.lesson_id !== uuid(2)); await press('저장'); await alert(/삭제되어/); assert.equal(await value(), '내가 고친 제목'); assert.equal(writes(), 0);
  });
  test('S25 불러오지 않은 임시저장본은 묻고 바꾼다', async () => {
    await edit(1); await press('임시저장'); await dialog(/작성 중이던 레슨을 바꿀까요/); assert.equal(await focused(), '취소'); await press('취소', 'dialog'); await until('닫힘', async () => (await count('dialog')) === 0); assert.equal(writes(), 0); assert.equal(row(1).draft.lesson.title, '힙합 기초 (고치는 중)');
    await until('풀림', () => page.run(() => !document.querySelector('.app-foot .ui-btn--primary').disabled)); await press('임시저장'); await dialog(/바꿀까요/); await press('바꾸기', 'dialog'); await saved(); assert.equal(row(1).draft.lesson.title, '내가 고친 제목'); assert.deepEqual(row(1).materials[0].targets.sort(), ['/draft/lesson', '/latest/lesson']); clean();
  });
  test('응답을 모르면 다시 보내지 않고 확인한다: 최신본과 임시저장본', async () => {
    for (const [button, op] of [['저장', 'L05'], ['임시저장', 'L04']]) for (const [when, kind] of [['after', 'MUTATION_UNKNOWN'], ['after', 'drop'], ['before', 'drop']]) {
      await edit(); t.server.fail(op, when, kind); await press(button); await dialog(/처리됐는지 확인하지 못했습니다/); assert.equal(called(op), 1, `${op} ${when} ${kind}`); assert.equal(await count('.toast'), 0); await press('현재 상태 확인', 'dialog');
      if (when === 'after') await saved(); else { await alert(/저장되지 않은 것을 확인했습니다/); assert.equal(await value(), '내가 고친 제목'); } assert.equal(called(op), 1);
    }
    await edit(); t.server.fail('L05', 'after', 'drop'); await press('저장하고 등록할 플랫폼 고르기'); await dialog(/처리됐는지/); await press('닫기', 'dialog'); await alert(/저장됐는지 확인하지 못했습니다/); assert.ok((await at()).endsWith(uuid(2))); await press('현재 상태 확인'); await dialog(/처리됐는지/); await press('현재 상태 확인', 'dialog'); await saved();
  });
  test('새 레슨의 응답을 모르면 새로 생긴 레슨을 찾고, 확인 전에는 다시 만들지 않는다', async () => {
    const make = async (when) => { await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section'); await type(TITLE, '새 레슨'); t.server.fail('L01', when, 'drop'); await press('저장'); await dialog(/처리됐는지/); };
    await make('after'); await press('닫기', 'dialog'); await press('저장'); await dialog(/처리됐는지/); assert.equal(called('L01'), 1); await press('현재 상태 확인', 'dialog'); await saved(); assert.ok((await at()).endsWith(t.server.state.lessons[1].lesson_id)); assert.equal(t.server.state.lessons.length, 2);
    await make('before'); await press('현재 상태 확인', 'dialog'); await alert(/새로 생긴 레슨이 없습니다/); await press('저장'); await saved(); assert.equal(called('L01'), 2); assert.equal(t.server.state.lessons.length, 2);
    await make('after'); t.server.state.lessons.push(lesson(50, { latest: { lesson: { title: '동시에 만든 레슨' } } })); await press('현재 상태 확인', 'dialog'); await dialog(/방금 저장한 레슨을 골라/); assert.equal(await count('dialog .option'), 2); await press('이 레슨으로 이어서', 'dialog'); await saved(); assert.equal(called('L01'), 1); clean();
  });
  test('레슨 삭제: 취소가 처음 초점, 성공하면 목록으로', async () => {
    await edit(1, null); await press('레슨 삭제'); await dialog(/이 레슨을 차자유에서 삭제할까요[\s\S]*크몽 · 탈잉[\s\S]*지워지지 않습니다/); assert.equal(await focused(), '취소'); await page.key('Enter'); assert.equal(called('L06'), 0);
    t.server.fail('L06', 'before', 'CONFLICT'); await press('레슨 삭제'); await press('레슨 삭제', 'dialog'); await until('이유', async () => !/^$|삭제하고 있습니다/.test(await text('dialog .modal__status'))); assert.ok(row(1)); await press('레슨 삭제', 'dialog'); await until('목록', async () => (await at()).endsWith('#/lessons')); await until('목록에서 빠짐', async () => (await count('.list-item')) === 4); assert.equal(row(1), undefined); clean();
  });
  test('삭제 여부를 모르면 확인한 뒤에만 완료로 쓴다', async () => {
    for (const when of ['after', 'before']) { await edit(1, null); t.server.fail('L06', when, 'drop'); await press('레슨 삭제'); await press('레슨 삭제', 'dialog'); await dialog(/처리됐는지/); assert.equal(await count('.toast'), 0); await press('현재 상태 확인', 'dialog'); if (when === 'after') await until('목록', async () => (await at()).endsWith('#/lessons')); else await alert(/삭제되지 않은 것을 확인했습니다/); assert.equal(called('L06'), 1); }
  });
  test('임시저장본 삭제: 최신본은 남고, 모르면 확인한다', async () => {
    for (const when of [null, 'after', 'before']) {
      await edit(1, null); if (when) t.server.fail('L07', when, 'drop'); await press('작성 중이던 레슨 삭제'); await dialog(/작성 중이던 레슨을 삭제할까요/); await press('삭제', 'dialog'); if (when) { await dialog(/처리됐는지/); await press('현재 상태 확인', 'dialog'); }
      if (when === 'before') { await alert(/삭제되지 않은 것을/); assert.ok(row(1).draft); } else { await until('배너', async () => !/작성 중이던 레슨이 따로/.test(await text('.app-main'))); assert.equal(row(1).draft, null); } assert.ok(row(1).latest); assert.equal(called('L07'), 1);
    }
  });
});

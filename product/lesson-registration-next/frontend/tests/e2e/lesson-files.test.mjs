import assert from 'node:assert/strict';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test, { after, before } from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { lesson, sampleLessons, uuid } from '../support/sample-lessons.mjs';

const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64');
appSuite('I2 레슨: 사진과 자료', (t, { page, count, lowContrast, text, until, seen, start, called, type }) => {
  let dir; const file = (name) => join(dir, name);
  before(async () => { dir = await mkdtemp(join(tmpdir(), 'cju-files-')); await writeFile(file('사진.png'), PNG); await writeFile(file('메모.txt'), '글'); await writeFile(file('큰.png'), Buffer.alloc(10 * 1024 * 1024 + 1)); });
  after(() => rm(dir, { recursive: true, force: true }));
  const press = (label, inside = '#root') => page.run((l, s) => { const e = [...document.querySelectorAll(`${s} button, ${s} a`)].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); e.focus(); e.click(); }, label, inside);
  const choose = async (...names) => { const { root } = await page.send('DOM.getDocument'); const { nodeId } = await page.send('DOM.querySelector', { nodeId: root.nodeId, selector: 'input[type=file]' }); await page.send('DOM.setFileInputFiles', { nodeId, files: names.map(file) }); };
  const open = async (more) => { await start(`#/lessons/${uuid(2)}`, { lessons: sampleLessons(), ...more }); await seen('.ed-section'); await page.run(() => { document.querySelectorAll('.ed-section')[3].open = true; }); };
  const blocked = () => page.run(() => [...document.querySelectorAll('.app-foot .ui-btn')].slice(1).every((b) => b.disabled)); const row = () => t.server.state.lessons.find((l) => l.lesson_id === uuid(2)); const done = () => until('업로드 완료', async () => /업로드 완료/.test(await text('.file-list')));
  const pick = () => page.run(() => { const s = document.querySelector('.file-row select'); s.value = '/lesson/packages/0'; s.dispatchEvent(new Event('change', { bubbles: true })); });
  const clean = () => assert.deepEqual(t.server.contractErrors, []);

  test('올리는 동안 저장을 막고, 끝나면 연결해서 저장한다', async () => {
    await open(); t.server.state.storage = 'hold'; await choose('사진.png'); await until('막힘', blocked); assert.match(await text('#save-why'), /업로드가 끝나야/); await until('전송', async () => Boolean(t.server.state.release)); t.server.state.release(); await done(); assert.equal(await blocked(), false); assert.equal(called('L05'), 0, '올리기만으로 저장하지 않는다');
    await type('[data-field="packages.0.title"] input', '기초반'); await pick(); await press('저장'); await until('저장', async () => row().materials.length === 1); assert.deepEqual(row().materials[0].targets, ['/latest/lesson/packages/0']);
    await until('저장됨', async () => /저장됨/.test(await text('.file-list'))); assert.deepEqual(page.errors, []); clean();
  });
  test('빈 상품에 연결한 자료는 레슨 전체로 저장하고 화면도 그렇게 보인다', async () => {
    await open(); await choose('사진.png'); await done(); await pick(); await press('저장'); await until('저장', async () => row().materials.length === 1); assert.deepEqual(row().materials[0].targets, ['/latest/lesson']); await until('화면', () => page.run(() => document.querySelector('.file-row select').value === '/lesson')); assert.match(await text('.toast'), /레슨 전체에 연결했습니다/); clean();
  });
  test('실패한 파일은 다시 시도하거나 지워야 저장할 수 있다', async () => {
    await open(); t.server.state.storage = 'fail'; await choose('사진.png'); await until('실패', async () => /올리지 못함/.test(await text('.file-list'))); assert.equal(await blocked(), true); assert.match(await text('#save-why'), /다시 시도하거나 삭제/); t.server.state.storage = 'ok'; await press('다시 시도'); await done(); assert.equal(await blocked(), false);
    for (const [code, op] of [['UPLOAD_QUOTA_EXCEEDED', 'F01'], ['UNAVAILABLE', 'F01']]) { t.server.fail(op, 'before', code); await choose('사진.png'); await until(code, async () => /올리지 못함/.test(await text('.file-list'))); await press('사진.png 삭제'); assert.equal(await blocked(), false); } clean();
  });
  test('형식과 크기가 맞지 않으면 보내지 않는다', async () => {
    await open(); await choose('메모.txt', '큰.png'); await until('거부', async () => (await count('.file-row .ui-field__error')) === 2); assert.equal(called('F01'), 0); assert.equal(await count('.file-row .ui-btn--tertiary'), 0, '다시 해도 같은 파일에는 다시 시도를 보이지 않는다'); await press('메모.txt 삭제'); await press('큰.png 삭제'); assert.equal(await blocked(), false);
  });
  test('올리는 중에 취소하면 연결하지 않는다', async () => {
    await open(); t.server.state.release = null; t.server.state.storage = 'hold'; await choose('사진.png'); await until('전송', async () => Boolean(t.server.state.release)); await press('사진.png 올리기 취소'); t.server.state.release(); assert.equal(await count('.file-row'), 0); assert.equal(await blocked(), false);
  });
  test('SCR-015 미리보기: 같은 서랍의 탭, 위치로 이동, 연결 해제', async () => {
    for (const size of [[1440, 900], [360, 740]]) {
      await open({ size }); await choose('사진.png'); await done(); await press('사진.png 미리보기'); const side = size[0] > 1000 ? '.panel--right' : 'dialog.sheet'; await seen(`${side} .side-view img`); await until('그림', () => page.run(() => document.querySelector('.side-view img').naturalWidth === 1)); assert.match(await text(side), /자료 미리보기[\s\S]*사진\.png[\s\S]*저장 전[\s\S]*레슨 전체/); assert.deepEqual(await lowContrast(), []);
      assert.equal(await page.run((s) => [...document.querySelectorAll(`${s} .ui-btn--primary`)].filter((e) => e.checkVisibility()).length, side), 1);
      await press('위치로 이동', side); await until('초점', async () => (await page.run(() => document.activeElement.closest('[data-field]')?.dataset.field)) === 'lesson.title'); await press('사진.png 미리보기'); await seen(`${side} .side-view`); await press('연결 해제', side); await until('빠짐', async () => (await count('.file-row')) === 0); assert.equal(await count('.side-tabs'), 0);
    }
    assert.deepEqual(page.errors, []);
  });
  test('저장된 자료는 차자유 주소로 보이고, 바깥 주소는 스스로 불러오지 않는다', async () => {
    await open(); await choose('사진.png'); await done(); await press('저장'); await until('저장', async () => row().materials.length === 1); const [saved] = row().materials; await page.go(`${t.server.origin}/?r#/lessons/${uuid(2)}`); await seen('.ed-section'); await page.run(() => { document.querySelectorAll('.ed-section')[3].open = true; }); await until('그림', () => page.run(() => document.querySelector('.file-row__thumb img')?.naturalWidth === 1)); assert.ok(called('F02') > 0);
    await start(`#/lessons/${uuid(9)}`, { lessons: [lesson(9, { latest: { lesson: { title: '바깥 자료' } }, materials: [{ url: 'https://outside.mock.example/a.png', targets: ['/latest/lesson'] }] })] }); await seen('.ed-section'); await page.run(() => { document.querySelectorAll('.ed-section')[3].open = true; }); assert.equal(await count('.file-row img'), 0); await press('사진·자료 1 미리보기'); assert.match(await text('.side-view'), /바깥 주소/); assert.equal(await page.run(() => document.querySelector('.side-foot a').rel), 'noopener noreferrer'); assert.ok(saved.url); clean();
  });
  test('상품을 지우면 연결한 자료는 레슨 전체로 옮긴다', async () => {
    await start(`#/lessons/${uuid(9)}`, { lessons: [lesson(9, { latest: { lesson: { title: '두 상품', packages: [{ title: 'A' }, { title: 'B' }] } }, materials: [{ url: 'https://outside.mock.example/a.png', targets: ['/latest/lesson/packages/0'] }, { url: 'https://outside.mock.example/b.png', targets: ['/latest/lesson/packages/1'] }] })] }); await seen('.ed-section');
    await press('상품 1 삭제'); await press('상품 삭제', 'dialog'); await until('알림', async () => /레슨 전체로 옮겼습니다/.test(await text('.toast'))); await press('저장'); await until('저장', async () => t.server.state.lessons[0].latest.lesson.packages.length === 1); assert.deepEqual(t.server.state.lessons[0].materials.map((m) => m.targets), [['/latest/lesson'], ['/latest/lesson/packages/0']]); clean();
  });
  test('파일을 올리는 중에 나가면 임시저장을 권하지 않고 묻는다', async () => {
    await open(); t.server.state.storage = 'hold'; await choose('사진.png'); await until('막힘', blocked); await press('플랫폼', '.app-bar'); await seen('dialog'); assert.doesNotMatch(await text('dialog'), /임시저장하고/); await press('버리고 나가기', 'dialog'); await until('이동', async () => /아직 이 플랫폼을 조회하지|저장된 정보|직접 고치거나/.test(await text('.app-main'))); await until('전송', async () => Boolean(t.server.state.release)); t.server.state.release(); await type('body', '').catch(() => {}); assert.deepEqual(page.errors.filter((e) => !/Failed to load/.test(e)), []);
  });
  const video = (value) => type('#video-url', value); const names = () => page.run(() => [...document.querySelectorAll('.file-row strong')].map((e) => e.textContent));
  test('유튜브 주소는 바깥 자료로 저장하고, 자동 등록이 막힌다고 넣기 전부터 알린다', async () => {
    await open(); assert.match(await text('#video-url-note'), /자동으로 올릴 수 없어/); await video('https://youtu.be/abcdefghijk?si=x'); assert.equal(await blocked(), true); assert.match(await text('#save-why'), /유튜브 주소를 추가하거나 지우면/);
    await press('영상 추가'); assert.equal(await blocked(), false); assert.deepEqual(await names(), ['유튜브 영상 abcdefghijk']); assert.match(await text('.file-row'), /저장 전/); assert.doesNotMatch(await text('.file-row'), /업로드/); assert.match(await text('.ed-block:has(.file-drop) > p'), /아직 자동으로 올릴 수 없습니다/); assert.equal(await page.run(() => document.activeElement.id), 'video-url');
    await press('저장'); await until('저장', async () => row().materials.length === 1); assert.deepEqual(row().materials, [{ url: 'https://www.youtube.com/watch?v=abcdefghijk', targets: ['/latest/lesson'] }]); await until('저장됨', async () => /저장됨/.test(await text('.file-row'))); assert.equal(called('F01'), 0);
    await page.go(`${t.server.origin}/?r#/lessons/${uuid(2)}`); await seen('.ed-section'); await page.run(() => { document.querySelectorAll('.ed-section')[3].open = true; }); assert.deepEqual(await names(), ['유튜브 영상 abcdefghijk']); assert.equal(await count('.file-row img'), 0);
    await press('유튜브 영상 abcdefghijk 미리보기'); assert.match(await text('.panel--right'), /연결 없이 차자유에 남습니다/); assert.equal(await page.run(() => document.querySelector('.side-foot a').href), 'https://www.youtube.com/watch?v=abcdefghijk'); assert.deepEqual(await lowContrast(), []);
    await press('연결 해제', '.panel--right'); await press('저장'); await until('해제', async () => row().materials.every((m) => m.targets.length === 0)); assert.deepEqual(page.errors, []); clean();
  });
  test('유튜브 영상이 아니거나 이미 넣은 주소는 이유를 알리고, 지우면 다시 저장할 수 있다', async () => {
    await open({ size: [360, 740] }); for (const bad of ['https://example.com/x', 'javascript:alert(1)']) { await video(bad); await press('영상 추가'); assert.match(await text('#video-url-error'), /유튜브 영상 주소를/); assert.equal(await page.run(() => document.activeElement.id), 'video-url'); }
    await video('youtube.com/shorts/abcdefghijk'); assert.equal(await text('#video-url-error'), ''); await press('영상 추가'); await video('https://youtu.be/abcdefghijk'); await press('영상 추가'); assert.match(await text('#video-url-error'), /이미 추가한/); assert.equal((await names()).length, 1); await video(''); assert.equal(await blocked(), false);
    assert.equal(await page.run(() => document.documentElement.scrollWidth <= innerWidth), true); assert.equal(called('L05'), 0); clean();
  });
});

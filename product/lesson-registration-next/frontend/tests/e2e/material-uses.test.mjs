import assert from 'node:assert/strict';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test, { after, before } from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { sampleLessons, uuid } from '../support/sample-lessons.mjs';

const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64');
const WEBP = Buffer.from('UklGRiQAAABXRUJQVlA4IBgAAAAwAQCdASoBAAEAAgA0JaQAA3AA/vuUAAA=', 'base64');
appSuite('I7 레슨: 사진·자료 사용처', (t, { page, count, lowContrast, text, until, seen, start, type }) => {
  let dir; before(async () => { dir = await mkdtemp(join(tmpdir(), 'cju-uses-')); await writeFile(join(dir, '사진.png'), PNG); await writeFile(join(dir, '연습실.webp'), WEBP); }); after(() => rm(dir, { recursive: true, force: true }));
  const press = (label, inside = '#root') => page.run((l, s) => { const e = [...document.querySelectorAll(`${s} button`)].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); e.focus(); e.click(); }, label, inside);
  const choose = async (name) => { const { root } = await page.send('DOM.getDocument'); const { nodeId } = await page.send('DOM.querySelector', { nodeId: root.nodeId, selector: 'input[type=file]' }); await page.send('DOM.setFileInputFiles', { nodeId, files: [join(dir, name)] }); await until('올림', async () => /업로드 완료/.test(await text('.file-list')) && /1×1px/.test(await text('.file-list'))); };
  const section = async () => { await seen('.ed-section'); await page.run(() => { document.querySelectorAll('.ed-section')[3].open = true; }); };
  const open = async (more) => { await start(`#/lessons/${uuid(2)}`, { lessons: sampleLessons(), ...more }); await section(); };
  const options = () => page.run(() => [...document.querySelectorAll('dialog .option')].map((o) => ({ name: o.querySelector('strong').textContent, badge: o.querySelector('.ui-badge').textContent, why: o.querySelector('.use-option__why').textContent, locked: o.querySelector('input').disabled, checked: o.querySelector('input').checked })));
  const tick = (name) => page.run((n) => { [...document.querySelectorAll('dialog .option')].find((o) => o.querySelector('strong').textContent === n).querySelector('input').click(); }, name);
  const chips = () => page.run(() => [...document.querySelectorAll('.file-row__use .ui-chip')].map((e) => e.textContent)); const row = () => t.server.state.lessons.find((l) => l.lesson_id === uuid(2)); const gone = () => until('닫힘', async () => (await count('dialog')) === 0);
  const focused = () => page.run(() => document.activeElement.getAttribute('aria-label')); const fits = () => page.run(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('dialog, dialog .modal__body')].every((e) => e.scrollWidth <= e.clientWidth));

  test('S58 WebP 사진: 맞지 않는 곳은 잠기고 이유를 알리며, 조건을 모르는 곳은 고를 수 있다', async () => {
    for (const size of [[1440, 900], [360, 740]]) {
      await open({ size }); assert.match(await text('.file-drop'), /공통 조건만 확인합니다/); await choose('연습실.webp'); assert.match(await text('.file-row__use'), /아직 고르지 않았습니다/); await press('연습실.webp 사용처 고르기'); await seen('dialog');
      assert.match(await text('dialog'), /연습실\.webp 사용처[\s\S]*WebP/); const list = await options(); const by = (n) => list.find((o) => o.name === n);
      for (const n of ['크몽 메인 이미지', '크몽 상세 이미지', '숨고 프로필 사진 및 동영상']) { assert.equal(by(n).locked, true, n); assert.equal(by(n).badge, '쓸 수 없음'); assert.match(by(n).why, /WebP라[\s\S]*사진을 선택해 주세요/); }
      for (const n of ['숨고 포트폴리오', '뮬 메인사진']) { assert.equal(by(n).locked, false, n); assert.equal(by(n).badge, '조건 미확인'); assert.match(by(n).why, /막지 않습니다/); } assert.equal(by('크몽 동영상'), undefined, '사진에는 영상만 쓰는 곳을 보이지 않는다');
      assert.match(await text('dialog'), /조건은 플랫폼 화면의 안내를 기준으로 했습니다/); assert.match(await text('dialog'), /사용처는 아직 저장되지 않습니다/); assert.equal(await fits(), true); assert.deepEqual(await lowContrast(), []);
      assert.match(await text('dialog .modal__status'), /^0곳/); await tick('뮬 메인사진'); assert.match(await text('dialog .modal__status'), /^1곳/); await press('사용처 정하기', 'dialog'); await gone(); assert.deepEqual(await chips(), ['뮬 메인사진']); await until('초점', async () => (await focused()) === '연습실.webp 사용처 고르기'); assert.equal(await fits(), true); assert.deepEqual(await lowContrast(), []);
    }
    assert.deepEqual(page.errors, []);
  });
  test('S59 유튜브 주소: 영상을 쓰는 곳만 나오고 크몽 동영상은 잠기며, 고른 곳이 자료 줄에 보인다', async () => {
    await open(); assert.match(await text('#video-url-note'), /숨고·프람피·뮬[\s\S]*크몽 동영상은 MP4/); await type('#video-url', 'https://youtu.be/abcdefghijk'); await press('영상 추가'); await press('유튜브 영상 abcdefghijk 사용처 고르기'); await seen('dialog'); assert.match(await text('dialog'), /유튜브 영상 주소/);
    const list = await options(); assert.deepEqual(list.filter((o) => o.locked).map((o) => o.name), ['크몽 동영상']); assert.match(list[0].why, /MP4 파일만/); assert.equal(list.some((o) => /메인/.test(o.name)), false);
    await tick('프람피 포트폴리오'); await tick('뮬 본문'); await press('사용처 정하기', 'dialog'); await gone(); assert.deepEqual(await chips(), ['프람피 포트폴리오', '뮬 본문']); assert.match(await text('.ed-block:has(.file-drop) > p'), /사용처는 아직 저장되지 않습니다/);
    await press('저장'); await until('저장', async () => row().materials.length === 1); assert.deepEqual(row().materials, [{ url: 'https://www.youtube.com/watch?v=abcdefghijk', targets: ['/latest/lesson'] }]); assert.deepEqual(t.server.contractErrors, []); await until('저장됨', async () => /저장됨/.test(await text('.file-row'))); assert.equal((await chips()).length, 2, '저장해도 이 화면에서는 남는다');
    await press('유튜브 영상 abcdefghijk 사용처 고르기'); await seen('dialog'); assert.deepEqual((await options()).filter((o) => o.checked).map((o) => o.name), ['프람피 포트폴리오', '뮬 본문']); await tick('뮬 본문'); await press('닫기', 'dialog .modal__foot'); await gone(); assert.equal((await chips()).length, 2, '닫기는 바꾸지 않는다'); await until('초점', async () => (await focused()) === '유튜브 영상 abcdefghijk 사용처 고르기'); assert.deepEqual(page.errors, []);
  });
  test('다시 연 레슨의 사진은 형식을 몰라도 잠그지 않고, 아는 크기로만 판정한다', async () => {
    await open(); await choose('사진.png'); await press('저장'); await until('저장', async () => row().materials.length === 1); await page.go(`${t.server.origin}/?r#/lessons/${uuid(2)}`); await section(); await until('크기', async () => /1×1px/.test(await text('.file-row')));
    assert.deepEqual(await chips(), []); await press('사진·자료 1 사용처 고르기'); await seen('dialog'); const list = await options(); const by = (n) => list.find((o) => o.name === n); assert.equal(by('크몽 메인 이미지').badge, '확인 필요'); assert.equal(by('숨고 프로필 사진 및 동영상').locked, false); assert.match(by('숨고 프로필 사진 및 동영상').why, /형식과 용량을 확인하지 못했습니다/); assert.equal(by('크몽 상세 이미지').locked, true); assert.deepEqual(page.errors, []);
  });
});

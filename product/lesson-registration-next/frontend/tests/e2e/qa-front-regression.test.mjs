import assert from 'node:assert/strict';
import test, { after, before } from 'node:test';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { appSuite } from '../support/gallery-suite.mjs';
import { FULL, lesson, uuid } from '../support/sample-lessons.mjs';

const AMOUNT = '[data-field="packages.0.amount"] input';
const SAVE = '.app-foot button';
const TRACE = `(() => {
  window.__qaEvents = [];
  const isSave = e => e.target.closest('.app-foot button')?.textContent.trim() === '저장';
  document.addEventListener('pointerdown', e => { if (isSave(e)) window.__qaEvents.push({type:'pointerdown', connected:e.target.closest('.app-foot button').isConnected}); }, true);
  document.addEventListener('pointerup', e => { if (isSave(e)) window.__qaEvents.push({type:'pointerup', connected:e.target.closest('.app-foot button').isConnected}); }, true);
  document.addEventListener('click', e => { if (isSave(e)) window.__qaEvents.push({type:'click', connected:e.target.closest('.app-foot button').isConnected, disabled:e.target.closest('.app-foot button').disabled}); }, true);
  document.addEventListener('input', e => { if (e.target.matches('[data-field="packages.0.amount"] input')) window.__qaEvents.push({type:'input'}); }, true);
  document.addEventListener('change', e => { if (e.target.matches('[data-field="packages.0.amount"] input')) window.__qaEvents.push({type:'change'}); }, true);
  document.addEventListener('focusout', e => { if (e.target.matches('[data-field="packages.0.amount"] input')) window.__qaEvents.push({type:'blur'}); }, true);
})();`;

appSuite('QA-06 direct save browser regression', (t, { page, start, called, until, text }) => {
  let tempDir;
  before(async () => { tempDir = await mkdtemp(join(tmpdir(), 'cju-qa-save-')); await writeFile(join(tempDir, 'lesson-image.png'), Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64')); });
  after(() => rm(tempDir, { recursive: true, force: true }));
  const enterAmount = async (value, { repeat = false } = {}) => {
    await page.run((selector) => { const input = document.querySelector(selector); for (let node = input; node; node = node.parentElement) if (node.tagName === 'DETAILS') node.open = true; input.focus(); input.select(); }, AMOUNT);
    await page.send('Input.insertText', { text: String(value) });
    if (repeat) {
      await page.run((selector) => document.querySelector(selector).select(), AMOUNT);
      await page.send('Input.insertText', { text: String(value + 1000) });
    }
  };

  test('a physical pointer click after number input reaches save once, keeps the button mounted, and persists L05', async () => {
    const stopTrace = await page.before(TRACE);
    try {
      await start(`#/lessons/${uuid(2)}`, { lessons: [lesson(2, { latest: FULL })] });
      await until('editor', async () => await page.run((s) => Boolean(document.querySelector(s)), AMOUNT));
      await page.run((selector) => {
        const save = [...document.querySelectorAll(selector)].find((button) => button.textContent.trim() === '저장');
        window.__qaSave = save;
        window.__qaFooterMutations = 0;
        new MutationObserver((records) => { window.__qaFooterMutations += records.filter((r) => r.type === 'childList').length; })
          .observe(save.parentElement, { childList: true });
      }, SAVE);
      const reads = called('L03'); const writes = called('L05');
      await enterAmount(51000);
      assert.equal(await page.run((s) => document.querySelector(s).value, AMOUNT), '51000');
      const box = await page.run((selector) => { const r = [...document.querySelectorAll(selector)].find((button) => button.textContent.trim() === '저장').getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2}; }, SAVE);
      await page.clickAt(box.x, box.y);
      await new Promise((resolve) => setTimeout(resolve, 800));
      assert.equal(called('L05'), writes + 1);
      assert.equal(called('L03') - reads, 1);
      assert.equal(called('L05') - writes, 1);
      assert.deepEqual(t.server.calls.filter((call) => call.id === 'L03' || call.id === 'L05').slice(-2).map(({ id, status, done }) => [id, status, done]), [['L03', 200, true], ['L05', 200, true]]);
      assert.equal(t.server.state.lessons.find((l) => l.lesson_id === uuid(2)).latest.lesson.packages[0].pricing.amount, 51000);
      const trace = await page.run(() => ({
        events: window.__qaEvents,
        sameNode: window.__qaSave === [...document.querySelectorAll('.app-foot button')].find((button) => button.textContent.trim() === '저장'),
        mutations: window.__qaFooterMutations,
      }));
      assert.equal(trace.sameNode, true);
      assert.equal(trace.mutations, 0);
      assert.ok(trace.events.some((e) => e.type === 'pointerdown'));
      assert.ok(trace.events.some((e) => e.type === 'pointerup'));
      assert.ok(trace.events.some((e) => e.type === 'click'));
      assert.ok(trace.events.some((e) => e.type === 'change'));
      assert.ok(trace.events.some((e) => e.type === 'blur'));
      assert.deepEqual(trace.events.map((e) => e.type), ['input', 'pointerdown', 'change', 'blur', 'pointerup', 'click']);
      assert.deepEqual(t.server.contractErrors, []);
    } finally { await stopTrace(); }
    // The same browser context is reused, so keep the repeated entry in this serial case.
    await start(`#/lessons/${uuid(2)}`, { lessons: [lesson(2, { latest: FULL })] });
    await until('editor', async () => await page.run((s) => Boolean(document.querySelector(s)), AMOUNT));
    const reads = called('L03'); const writes = called('L05');
    await enterAmount(52000, { repeat: true });
    const box = await page.run((selector) => { const r = [...document.querySelectorAll(selector)].find((button) => button.textContent.trim() === '저장').getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2}; }, SAVE);
    await page.clickAt(box.x, box.y);
    await new Promise((resolve) => setTimeout(resolve, 800));
    assert.equal(called('L05'), writes + 1);
    assert.equal(called('L03') - reads, 1);
    assert.equal(called('L05') - writes, 1);
    assert.deepEqual(t.server.calls.filter((call) => call.id === 'L03' || call.id === 'L05').slice(-2).map(({ id, status, done }) => [id, status, done]), [['L03', 200, true], ['L05', 200, true]]);
    assert.equal(t.server.state.lessons.find((l) => l.lesson_id === uuid(2)).latest.lesson.packages[0].pricing.amount, 53000);
    assert.deepEqual(t.server.contractErrors, []);
  });

  test('time, participants, text, checkbox and choice edits each persist after one pointer save and a fresh L03 read', async () => {
    const fill = async (selector, value) => { await page.click(selector); await page.run((s) => document.querySelector(s).select(), selector); await page.send('Input.insertText', { text: String(value) }); await page.run(() => document.activeElement.blur()); };
    const saveAndReload = async (name, assertReload) => {
      const reads = called('L03'); const writes = called('L05');
      const box = await page.run(() => { const e = [...document.querySelectorAll('.app-foot button')].find((x) => x.textContent.trim() === '저장'); const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
      await page.clickAt(box.x, box.y);
      await until(`${name} L05`, async () => called('L05') === writes + 1);
      const saveCall = t.server.calls.filter((call) => call.id === 'L05').at(-1);
      assert.equal(saveCall.status, 200, `${name} save response`); assert.equal(saveCall.done, true);
      await page.go(`${t.server.origin}/?qa-reload=${encodeURIComponent(name)}#/lessons/${uuid(2)}`);
      await until(`${name} L03 reload`, async () => called('L03') > reads + 1 && await page.run((s) => Boolean(document.querySelector(s)), AMOUNT));
      assertReload();
      assert.deepEqual(t.server.contractErrors, []);
    };
    const openAll = () => page.run(() => document.querySelectorAll('.ed-section,.ed-pack details,.ed-subsection').forEach((e) => { e.open = true; }));
    const inputValue = (selector) => page.run((s) => document.querySelector(s).value, selector);
    const row = () => t.server.state.lessons.find((x) => x.lesson_id === uuid(2)).latest.lesson;

    await start(`#/lessons/${uuid(2)}`, { lessons: [lesson(2, { latest: FULL })] }); await openAll();
    await fill('[data-field="packages.0.minutes"] input', '75'); await saveAndReload('시간', () => { assert.equal(row().packages[0].pricing.minutes_per_class, 75); });
    await openAll(); await fill('[data-field="packages.0.max"] input', '3'); await saveAndReload('인원', () => { assert.equal(row().packages[0].participants.max, 3); });
    await openAll(); await fill('[data-field="lesson.title"] input', '직접 저장한 레슨 제목'); await saveAndReload('텍스트', () => { assert.equal(row().title, '직접 저장한 레슨 제목'); });
    await openAll();
    const publicBox = await page.run(() => { const label = [...document.querySelectorAll('label.ui-check')].find((e) => e.textContent.trim() === '플랫폼에 공개'); label.scrollIntoView({ block: 'center' }); const r = label.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
    await page.clickAt(publicBox.x, publicBox.y);
    assert.equal(await page.run(() => [...document.querySelectorAll('label.ui-check')].find((e) => e.textContent.trim() === '플랫폼에 공개').querySelector('input').checked), true, 'checkbox receives the user click');
    assert.equal(await page.run(() => [...document.querySelectorAll('.app-foot button')].find((x) => x.textContent.trim() === '저장').disabled), false, 'checkbox makes the edit saveable');
    await saveAndReload('체크박스', () => { assert.equal(t.server.state.lessons.find((x) => x.lesson_id === uuid(2)).latest.profile.contacts[0].public, true); });
    await openAll(); await page.click('[data-field="packages.0.unit"] .ui-choice:nth-of-type(3)'); await saveAndReload('선택', () => { assert.equal(row().packages[0].pricing.price_time_unit, 'PER_HOUR'); });

    await start(`#/lessons/${uuid(2)}`, { lessons: [lesson(2, { latest: FULL })] }); await openAll();
    const cover = '[data-material-purpose="cover_image"][data-material-target="/lesson"]';
    const fileNode = await page.send('DOM.getDocument').then(({ root }) => page.send('DOM.querySelector', { nodeId: root.nodeId, selector: `${cover} input[type=file]` }));
    await page.send('DOM.setFileInputFiles', { nodeId: fileNode.nodeId, files: [join(tempDir, 'lesson-image.png')] });
    await until('자료 추가 업로드', async () => /업로드 완료/.test(await text(`${cover} .file-list`)));
    await saveAndReload('자료 추가', () => { assert.equal(t.server.state.lessons.find((x) => x.lesson_id === uuid(2)).materials.length, 1); });
    await openAll();
    const removeBox = await page.run((s) => { const button = document.querySelector(`${s} .file-row button`); button.scrollIntoView({ block: 'center' }); const r = button.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }, cover);
    await page.clickAt(removeBox.x, removeBox.y);
    await saveAndReload('자료 삭제', () => { assert.equal(t.server.state.lessons.find((x) => x.lesson_id === uuid(2)).materials[0].targets.length, 0); });
  });
});

import assert from 'node:assert/strict';
import test from 'node:test';
import { workSuite } from '../support/work-suite.mjs';

workSuite('레슨 소개 영상', (t, k) => {
  const { page } = k; const NAMES = ['크몽', '숨고', '뮬', '힙합LE', '힙합플레이야', '프람피', '탈잉'];
  const open = async (size) => { t.server.state.platforms = NAMES.map((name, i) => ({ ...t.server.state.platforms[0], platform_id: i + 1, name })); await k.start('#/videos', { lessons: 1, size }); await k.seen('.video-platforms'); t.server.calls.length = 0; };
  const link = async (id) => { await k.type('#video-url', `https://youtu.be/${id}`); await k.press('링크 추가'); }; const row = (name) => page.run((n) => [...document.querySelectorAll('.video-platforms li')].find((x) => x.querySelector('strong').textContent === n).innerText, name);
  const files = (list) => page.run((l) => { const d = new DataTransfer(); for (const [name, type] of l) d.items.add(new File([new Uint8Array(2048)], name, { type })); const i = document.querySelector('input[type=file]'); i.files = d.files; i.dispatchEvent(new Event('change')); }, list);
  const choose = async (name, n) => { await k.press(`${name} 영상 고르기`); await k.seen('dialog'); for (let i = 0; i < n; i += 1) await page.run((x) => document.querySelectorAll('dialog[open] input')[x].click(), i); await k.press('이 영상 사용', 'dialog'); await k.until('닫힘', async () => (await k.count('dialog')) === 0); };

  test('영상을 모아 두고 플랫폼마다 받는 형식만 고른다', async () => {
    await open(); assert.match(await k.text('.app-main'), /저장되지 않고 플랫폼에도 보내지 않습니다/); await link('aaaaaaaaaaa'); await link('bbbbbbbbbbb'); await files([['보컬 소개.mp4', 'video/mp4'], ['메모.txt', 'text/plain']]); assert.match(await k.text('.video-boxes'), /2 \/ 20개[\s\S]*1 \/ 6개[\s\S]*메모\.txt: MP4 파일만/);
    await choose('탈잉', 2); await choose('크몽', 1); await choose('숨고', 1); await choose('힙합LE', 2); await choose('힙합플레이야', 1);
    assert.match(await row('탈잉'), /유튜브 영상 2\/5개 선택/); assert.match(await row('크몽'), /MP4 파일 1\/6개 선택 · 합계 2KB \/ 500MB/); assert.match(await row('숨고'), /유튜브 영상 1개 선택\. 이미 올린 사진·영상 수는 확인하지 못했어요/); assert.doesNotMatch(await row('숨고'), /\d+\/20/); assert.match(await row('뮬'), /아직 확인하지 못했습니다/); assert.match(await row('프람피'), /유튜브 영상 0개/);
    await k.press('힙합LE 글 미리보기'); assert.match(await k.text('dialog'), /힙합LE 글 미리보기[\s\S]*aaaaaaaaaaa[\s\S]*bbbbbbbbbbb/); await k.press('닫기', '.modal__foot'); await k.press('힙합플레이야 글 미리보기'); assert.doesNotMatch(await k.text('dialog'), /힙합LE|bbbbbbbbbbb/); await k.press('닫기', '.modal__foot');
    await k.press('유튜브 영상 aaaaaaaaaaa 빼기'); assert.match(await row('탈잉'), /1\/5개/); assert.deepEqual(await k.lowContrast(), []); assert.deepEqual(t.server.calls.filter((c) => c.id !== 'P01'), [], '저장하거나 보내지 않는다'); assert.equal(await page.run(() => sessionStorage.length), 0); k.clean();
  });
  test('다른 화면에 다녀와도 남고, 새로고침 전에는 묻고, 로그아웃하면 사라진다', async () => {
    await open(); await link('aaaaaaaaaaa'); await k.go('#/lessons'); await k.seen('.lesson-list'); await k.go('#/videos'); await k.shows('.video-list', /aaaaaaaaaaa/); const asked = page.asked; await page.go(`${t.server.origin}/?r#/videos`); await k.seen('.video-platforms'); assert.equal(page.asked, asked + 1); assert.doesNotMatch(await k.text('.app-main'), /aaaaaaaaaaa/);
    await link('ccccccccccc'); await k.go('#/settings'); await k.seen('.switch'); await k.press('로그아웃'); await k.seen('.login'); assert.equal(page.asked, asked + 1); k.clean();
  });
  test('잘못된 주소는 이유를 알리고, 한도에 닿으면 나머지를 잠그며, 좁은 화면에서도 넘치지 않는다', async () => {
    await open([360, 740]); await k.type('#video-url', 'https://example.com/x'); await k.press('링크 추가'); assert.match(await k.text('#video-url-error'), /유튜브 영상 주소를/); assert.equal(await page.run(() => document.activeElement.id), 'video-url'); for (const c of 'abcdef') await link(c.repeat(11)); assert.equal(await k.text('#video-url-error'), '');
    await k.press('탈잉 영상 고르기'); for (let i = 0; i < 5; i += 1) await page.run((x) => document.querySelectorAll('dialog[open] input')[x].click(), i); assert.deepEqual(await page.run(() => [...document.querySelectorAll('dialog[open] input')].map((x) => x.disabled)), [false, false, false, false, false, true]); await k.press('이 영상 사용', 'dialog'); await k.fits(); k.clean();
  });
  test('플랫폼 목록을 읽지 못하면 비었다고 하지 않는다', async () => { await open(); await k.go('#/settings'); await k.seen('.switch'); t.server.fail('P01', 'before', 'UNAVAILABLE'); await k.go('#/videos'); await k.main(/플랫폼 목록을 불러오지 못했습니다/); await k.press('다시 조회'); await k.seen('.video-platforms'); });
});

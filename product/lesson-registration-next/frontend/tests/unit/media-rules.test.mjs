import assert from 'node:assert/strict';
import test from 'node:test';
import { checkUse, useName, usesFor, USES } from '../../src/core/media-rules.js';
import { factsOf, setSize, setUses, usesOf } from '../../src/core/material-uses.js';

const MB = 1024 * 1024; const photo = (more) => ({ video: false, type: 'image/jpeg', size: MB, width: 1200, height: 900, ...more });
const check = (id, facts) => checkUse(USES.find((u) => u.id === id), facts); const state = (id, facts) => check(id, facts)?.state ?? null;

test('S58 WebP 사진은 크몽 메인·상세와 숨고 프로필에 잠기고 이유와 다음 행동을 알린다', () => {
  const webp = photo({ type: 'image/webp' });
  assert.deepEqual(check('kmong-main', webp), { state: 'no', text: '이 사진은 WebP라 크몽 메인 이미지로 쓸 수 없습니다. PNG 또는 JPG 사진을 선택해 주세요.' });
  assert.match(check('kmong-detail', webp).text, /PNG, JPG 또는 GIF 사진을 선택해 주세요/); assert.equal(state('soomgo-profile', webp), 'no');
  assert.equal(state('prompie', webp), 'check', '목록이 "등"으로 끝나는 곳은 막지 않는다');
  for (const id of ['soomgo-portfolio', 'mule-main', 'mule-body', 'hiphople', 'hiphopplaya']) { assert.equal(state(id, webp), 'unknown', id); assert.match(check(id, webp).text, /막지 않습니다/, id); }
});
test('확인된 용량과 크기에 맞지 않으면 막고, 안내 크기와 다른 것은 확인 필요로 둔다', () => {
  assert.deepEqual(check('kmong-main', photo()), { state: 'check', text: '크몽은 652×488px로 안내합니다. 이 사진은 1200×900px입니다.' }); assert.equal(state('kmong-main', photo({ width: 652, height: 488 })), 'ok');
  assert.deepEqual(check('kmong-detail', photo()), { state: 'ok', text: '조건에 맞습니다.' });
  for (const [width, height, want] of [[651, 900, 'no'], [652, 3000, 'ok'], [2000, 3000, 'ok'], [2001, 900, 'no'], [652, 3001, 'no']]) assert.equal(state('kmong-detail', photo({ width, height })), want, `${width}×${height}`);
  for (const [size, want] of [[8 * MB, 'ok'], [8 * MB + 1, 'no']]) assert.equal(state('prompie', photo({ size })), want); assert.match(check('prompie', photo({ size: 8 * MB + 1 })).text, /8\.1MB라 .*8MB 이하 사진을 선택/);
  assert.equal(state('prompie', photo({ width: 299 })), 'no'); assert.equal(state('prompie', photo({ width: 300, height: 300 })), 'ok'); assert.equal(state('soomgo-profile', photo({ size: 10 * MB })), 'ok');
});
test('형식·용량·크기를 모르면 막지 않고 확인 필요로 둔다', () => {
  const unknown = { video: false }; assert.ok(usesFor(unknown).every(({ result }) => ['check', 'unknown'].includes(result.state)));
  assert.match(check('kmong-main', unknown).text, /형식과 크기를 확인하지 못했습니다/); assert.match(check('soomgo-profile', unknown).text, /형식과 용량을 확인하지 못했습니다/);
  assert.equal(state('kmong-detail', { video: false, width: 1, height: 1 }), 'no', '아는 값이 맞지 않으면 알린다');
});
test('S59 유튜브 주소는 영상을 쓰는 곳만 보이고 크몽 동영상은 잠긴다', () => {
  const video = { video: true }; const list = usesFor(video); const ids = list.map(({ use }) => use.id);
  assert.deepEqual(ids, ['kmong-video', 'soomgo-profile', 'soomgo-portfolio', 'prompie', 'mule-body', 'hiphople', 'hiphopplaya']);
  assert.deepEqual(list.filter(({ result }) => result.state === 'no').map(({ use }) => use.id), ['kmong-video']); assert.match(check('kmong-video', video).text, /MP4 파일만 받습니다/);
  assert.equal(state('soomgo-portfolio', video), 'unknown'); assert.equal(usesFor(photo()).some(({ use }) => use.id === 'kmong-video'), false);
});
test('사용처는 저장 요청의 자료 두 칸을 건드리지 않고, 쓸 수 없게 된 곳은 빠진다', () => {
  const m = { url: 'https://files.mock.example/a', targets: ['/lesson'], type: 'image/png', size: 10 }; assert.deepEqual(usesOf(m), []);
  setUses(m, ['kmong-detail', 'mule-main']); assert.deepEqual(usesOf(m), ['kmong-detail', 'mule-main']); assert.deepEqual([m.url, m.targets], ['https://files.mock.example/a', ['/lesson']]);
  setSize(m, 10, 10); assert.deepEqual(usesOf(m), ['mule-main']); assert.equal(factsOf(m).width, 10); assert.equal(factsOf({ url: 'https://youtu.be/abcdefghijk' }).video, true); assert.equal(useName('kmong-main'), '크몽 메인 이미지');
});

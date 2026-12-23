import assert from 'node:assert/strict';
import test from 'node:test';
import { createVideoLibrary, videoRule, youtubeUrl } from '../../src/core/video-library.js';

const MB = 1024 * 1024; const link = (n) => `https://youtu.be/video${String(n).padStart(6, '0')}`; const mp4 = (name, size) => ({ name, size, type: 'video/mp4' });
test('유튜브 영상 주소만 한 모양으로 바꿔 받는다', () => {
  for (const u of ['https://youtu.be/abcdefghijk?si=x', 'youtube.com/watch?v=abcdefghijk&t=3', 'https://m.youtube.com/shorts/abcdefghijk', 'https://www.youtube.com/live/abcdefghijk']) assert.equal(youtubeUrl(u), 'https://www.youtube.com/watch?v=abcdefghijk', u);
  for (const u of ['', 'abc', 'https://youtube.com/', 'https://youtube.com/@channel', 'https://youtube.com.evil.example/watch?v=abcdefghijk', 'javascript:alert(1)', 'https://youtu.be/short', 'https://vimeo.com/abcdefghijk']) assert.equal(youtubeUrl(u), null, u);
});
test('영상 한도: 유튜브 20개, MP4 6개와 합계 500MB, 겹침과 다른 형식은 받지 않는다', () => {
  const v = createVideoLibrary(); for (let i = 0; i < 20; i += 1) assert.equal(v.addLink(link(i)), null); assert.match(v.addLink(link(99)), /20개까지/); assert.match(v.addLink(link(0)), /이미/);
  assert.match(v.addFile({ name: 'a.mov', size: 1, type: 'video/quicktime' }), /MP4 파일만/); assert.match(v.addFile(mp4('0.mp4', 0)), /빈 파일/); assert.equal(v.addFile(mp4('a.mp4', 400 * MB)), null); assert.match(v.addFile(mp4('a.mp4', 400 * MB)), /이미/); assert.match(v.addFile(mp4('b.mp4', 100 * MB + 1)), /500MB/); assert.equal(v.addFile(mp4('b.mp4', 100 * MB)), null);
  const w = createVideoLibrary(); for (let i = 0; i < 6; i += 1) assert.equal(w.addFile(mp4(`${i}.mp4`, 1)), null); assert.match(w.addFile(mp4('7.mp4', 1)), /6개까지/);
});
test('플랫폼마다 따로 고르고, 영상을 빼면 고른 곳에서도 빠진다', () => {
  const v = createVideoLibrary(); v.addLink(link(1)); v.addLink(link(2)); const [a, b] = v.of('link'); v.pick(5, [a.key, b.key]); v.pick(6, [b.key]); v.remove(b.key); assert.deepEqual(v.picked(5), [a]); assert.deepEqual(v.picked(6), []); assert.equal(v.empty, false); v.clear(); assert.equal(v.empty, true); assert.deepEqual(v.picked(5), []);
});
test('확인하지 못한 조건을 제한 없음으로 적지 않는다', () => { assert.equal(videoRule('뮬'), null); assert.match(videoRule('힙합플레이야').note, /확인하지 못했습니다/); assert.match(videoRule('힙합LE').note, /10MB/); assert.equal(videoRule('탈잉').max, 5); assert.equal(videoRule('숨고').shared && videoRule('프람피').shared, true); });

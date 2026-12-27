import assert from 'node:assert/strict';
import test from 'node:test';
import { youtubeUrl } from '../../src/core/youtube.js';

test('유튜브 영상 주소만 한 모양으로 바꿔 받는다', () => {
  for (const u of ['https://youtu.be/abcdefghijk?si=x', 'youtube.com/watch?v=abcdefghijk&t=3', 'https://m.youtube.com/shorts/abcdefghijk', 'https://www.youtube.com/live/abcdefghijk']) assert.equal(youtubeUrl(u), 'https://www.youtube.com/watch?v=abcdefghijk', u);
  for (const u of ['', 'abc', 'https://youtube.com/', 'https://youtube.com/@channel', 'https://youtube.com.evil.example/watch?v=abcdefghijk', 'javascript:alert(1)', 'https://youtu.be/short', 'https://vimeo.com/abcdefghijk']) assert.equal(youtubeUrl(u), null, u);
});

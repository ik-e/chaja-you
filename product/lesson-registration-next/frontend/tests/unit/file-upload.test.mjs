import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import test from 'node:test';
import { fileProblem, fileSize, internalFileId, uploadFile } from '../../src/core/file-upload.js';
import { materialAt, uuid } from '../support/sample-lessons.mjs';

const file = (text = 'hello', type = 'image/png') => new File([text], 'a.png', { type });
const GRANT = { file_id: uuid(1), url: materialAt(1), upload: { url: 'https://s3.example/', fields: { key: 'k', policy: 'p' }, expires_at: '2026-12-22T00:00:00Z' } };
const run = async (over = {}) => { const calls = []; const sent = []; const result = await uploadFile(over.file ?? file(), { api: { call: async (...a) => { calls.push(a); return over.answer ?? { ok: true, data: GRANT }; } }, send: async (url, form) => { sent.push([url, form]); return over.sent ?? true; } }); return { calls, sent, result }; };

test('형식과 크기를 올리기 전에 알린다', () => {
  assert.equal(fileProblem(file()), null); assert.match(fileProblem({ type: 'image/svg+xml', size: 5 }), /PNG/); assert.match(fileProblem({ type: 'image/png', size: 10 * 1024 * 1024 + 1 }), /10MB/); assert.equal(fileProblem({ type: 'image/webp', size: 10 * 1024 * 1024 }), null); assert.match(fileProblem({ type: 'image/png', size: 0 }), /빈 파일/);
  assert.deepEqual([500, 420 * 1024, 1.25 * 1024 * 1024].map(fileSize), ['500B', '420KB', '1.3MB']);
});
test('해시와 크기로 허가를 받고, 받은 필드 다음에 파일을 붙여 보낸다', async () => {
  const { calls, sent, result } = await run(); assert.deepEqual(calls, [['F01', { body: { size_bytes: 5, media_type: 'image/png', sha256: createHash('sha256').update('hello').digest('base64') } }]]);
  assert.equal(sent[0][0], 'https://s3.example/'); assert.deepEqual([...sent[0][1].keys()], ['key', 'policy', 'file']); assert.deepEqual(result, { ok: true, url: materialAt(1) }, '업로드 주소는 돌려주지 않는다');
});
test('거절과 전송 실패는 이유를 알리고, 형식이 틀리면 요청하지 않는다', async () => {
  const no = await run({ answer: { ok: false, status: 429, message: '업로드 한도를 초과했습니다.' } }); assert.equal(no.sent.length, 0); assert.deepEqual(no.result, { ok: false, message: '업로드 한도를 초과했습니다.' });
  assert.match((await run({ answer: { ok: false, status: null, message: 'x' } })).result.message, /올리지 못했습니다/); assert.match((await run({ sent: false })).result.message, /올리지 못했습니다/); assert.equal((await run({ file: file('a', 'text/plain') })).calls.length, 0);
});
test('차자유 자료 주소에서만 번호를 꺼낸다', () => {
  assert.equal(internalFileId(materialAt(7)), uuid(7)); for (const u of ['https://a.example/x.png', `${materialAt(7)}/x`, `${materialAt(7)}?a=1`, 'javascript:alert(1)', '']) assert.equal(internalFileId(u), null, u);
});

test('MP4는 500MB까지, 이미지는 10MB까지 검증한다', () => {
  assert.equal(fileProblem({ type: 'video/mp4', size: 500 * 1024 * 1024 }), null);
  assert.match(fileProblem({ type: 'video/mp4', size: 500 * 1024 * 1024 + 1 }), /500MB/);
  assert.match(fileProblem({ type: 'image/png', size: 10 * 1024 * 1024 + 1 }), /10MB/);
});

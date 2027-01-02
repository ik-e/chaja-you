import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import test from 'node:test';
import { lessonImageDimensionsProblem, lessonMediaGroupProblem, lessonImageProblem, LESSON_IMAGE_TYPES, fileProblem, fileSize, internalFileId, uploadFile } from '../../src/core/file-upload.js';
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

test('new lesson images have one common PNG/JPEG format; legacy storage contract remains intact',()=>{assert.deepEqual(LESSON_IMAGE_TYPES,['image/png','image/jpeg']);assert.equal(lessonImageProblem({type:'image/png',size:100}),null);assert.equal(lessonImageProblem({type:'image/jpeg',size:100}),null);assert.match(lessonImageProblem({type:'image/webp',size:100}),/PNG 또는 JPEG/);assert.equal(fileProblem({type:'image/webp',size:100}),null);});

test('올리오 공통 자료 규격은 파일 용량·실제 크기·항목별 개수·영상 총량을 제한한다',()=>{
 const mb=1024**2;
 assert.equal(lessonImageProblem({type:'image/png',size:5*mb}),null);
 assert.match(lessonImageProblem({type:'image/png',size:5*mb+1}),/5MB/);
 for(const [w,h] of [[652,488],[2000,3000]])assert.equal(lessonImageDimensionsProblem(w,h),null);
 for(const [w,h] of [[651,488],[652,487],[2001,488],[652,3001]])assert.match(lessonImageDimensionsProblem(w,h),/652/);
 for(const [purpose,max] of Object.entries({cover_image:4,detail_image:9,curriculum_image:1,intro_video:6})){
  assert.equal(lessonMediaGroupProblem(purpose,Array(max-1).fill({size:1}),{size:1}),null);
  assert.match(lessonMediaGroupProblem(purpose,Array(max).fill({size:1}),{size:1}),/최대/);
 }
 assert.equal(lessonMediaGroupProblem('intro_video',[{size:400*mb}],{size:100*mb}),null);
 assert.match(lessonMediaGroupProblem('intro_video',[{size:400*mb}],{size:100*mb+1}),/합계/);
});

export const LESSON_IMAGE_TYPES = ['image/png', 'image/jpeg'];
// Allio's new lesson media standard, within observed platform limits.
// Storage and previously imported media retain their wider contract.
const MIB = 1024 ** 2;
export const LESSON_MEDIA = Object.freeze({
  imageBytes: 5 * MIB, minWidth: 652, maxWidth: 2000, minHeight: 488, maxHeight: 3000,
  videoBytes: 500 * MIB, counts: Object.freeze({cover_image:4, detail_image:9, curriculum_image:1, intro_video:6}),
});
export const LESSON_IMAGE_FORMAT = 'PNG·JPEG, 장당 5MB 이하, 가로 652~2,000px·세로 488~3,000px';
export function lessonImageDimensionsProblem(width,height) {
  const r=LESSON_MEDIA;
  return width<r.minWidth||width>r.maxWidth||height<r.minHeight||height>r.maxHeight
    ? '이미지는 가로 652~2,000px, 세로 488~3,000px로 선택해 주세요.' : null;
}
export function lessonMediaGroupProblem(purpose,existing,file) {
  const max=LESSON_MEDIA.counts[purpose];
  if(max&&existing.length>=max)return purpose==='intro_video'?'영상 파일은 최대 6개까지 추가할 수 있습니다.':`이미지는 최대 ${max}장까지 추가할 수 있습니다.`;
  if(purpose==='intro_video'&&existing.reduce((total,m)=>total+(m.size??0),0)+file.size>LESSON_MEDIA.videoBytes)return '영상 파일 합계는 500MB 이하여야 합니다.';
  return null;
}
export const FILE_TYPES = ['image/png', 'image/jpeg', 'image/gif', 'image/webp', 'video/mp4'];
// Common new lesson image input. The wider storage contract remains for
// legacy uploads and import/reconciliation; no existing file is rewritten.
export function lessonImageProblem(file) {
  return !LESSON_IMAGE_TYPES.includes(file.type) ? '이미지는 PNG 또는 JPEG 파일을 선택해 주세요.' : file.size > LESSON_MEDIA.imageBytes ? '이미지는 장당 5MB 이하로 선택해 주세요.' : fileProblem(file);
}
const MAX_BYTES = 10 * 1024 * 1024;
const MAX_VIDEO_BYTES = 500 * 1024 * 1024;
const LOST = '파일을 올리지 못했습니다. 연결을 확인하고 다시 시도해 주세요.';

export function fileProblem({ type, size }) {
  if (!FILE_TYPES.includes(type)) return 'PNG, JPEG, GIF, WebP 이미지 또는 MP4 영상만 올릴 수 있습니다.';
  if (type === 'video/mp4' ? size > MAX_VIDEO_BYTES : size > MAX_BYTES) return type === 'video/mp4' ? '500MB 이하 영상만 올릴 수 있습니다.' : '10MB 이하 파일만 올릴 수 있습니다.';
  return size > 0 ? null : '빈 파일은 올릴 수 없습니다.';
}
export const fileSize = (n) => (n < 1024 ? `${n}B` : n < 1024 * 1024 ? `${Math.round(n / 1024)}KB` : `${(n / 1024 / 1024).toFixed(1)}MB`);
/** 올리오가 보관한 자료면 파일 번호, 바깥 주소면 null */
export const internalFileId = (url) => /^https?:\/\/[^/?#]+\/(?:[^?#]*\/)?materials\/([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})$/i.exec(url)?.[1] ?? null;

async function sha256(file) {
  const bytes = new Uint8Array(await crypto.subtle.digest('SHA-256', await file.arrayBuffer()));
  return btoa(String.fromCharCode(...bytes));
}
/** 허가(F01)를 받아 저장소로 바로 보낸다. 허가 주소는 이 함수 밖으로 내보내지 않는다. 다시 시도할 때는 허가부터 새로 받는다. */
export async function uploadFile(file, { api, send = sendForm, onProgress, signal } = {}) {
  const problem = fileProblem(file);
  if (problem) return { ok: false, message: problem };
  let hash;
  // HTTPS나 localhost가 아니면 브라우저가 crypto.subtle을 주지 않는다. 파일이 옮겨졌을 때도 여기서 실패한다.
  try { hash = await sha256(file); } catch { return { ok: false, message: '파일을 읽지 못했습니다. 파일을 다시 선택해 주세요.' }; }
  const grant = await api.call('F01', { body: { size_bytes: file.size, media_type: file.type, sha256: hash } });
  if (!grant.ok) return { ok: false, message: grant.status >= 400 && grant.status < 500 ? grant.message : LOST };
  const { url, upload } = grant.data; const form = new FormData();
  for (const [name, value] of Object.entries(upload.fields)) form.append(name, value);
  form.append('file', file); // 저장소는 file 뒤의 필드를 읽지 않는다.
  return await send(upload.url, form, { onProgress, signal }) ? { ok: true, url } : { ok: false, message: LOST };
}
/** fetch는 보낸 양을 알려 주지 않아 XMLHttpRequest를 쓴다. */
function sendForm(url, form, { onProgress, signal } = {}) {
  return new Promise((resolve) => {
    if (signal?.aborted) { resolve(false); return; }
    const request = new XMLHttpRequest();
    request.open('POST', url); request.timeout = 300_000;
    request.upload.onprogress = (e) => { if (e.lengthComputable) onProgress?.(e.loaded, e.total); };
    request.onload = () => resolve(request.status >= 200 && request.status < 300);
    request.onerror = request.ontimeout = request.onabort = () => resolve(false);
    signal?.addEventListener('abort', () => request.abort(), { once: true });
    request.send(form);
  });
}

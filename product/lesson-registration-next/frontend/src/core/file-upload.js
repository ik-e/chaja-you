export const FILE_TYPES = ['image/png', 'image/jpeg', 'image/gif', 'image/webp', 'video/mp4'];
const MAX_BYTES = 10 * 1024 * 1024;
const MAX_VIDEO_BYTES = 500 * 1024 * 1024;
const LOST = '파일을 올리지 못했습니다. 연결을 확인하고 다시 시도해 주세요.';

export function fileProblem({ type, size }) {
  if (!FILE_TYPES.includes(type)) return 'PNG, JPEG, GIF, WebP 이미지 또는 MP4 영상만 올릴 수 있습니다.';
  if (type === 'video/mp4' ? size > MAX_VIDEO_BYTES : size > MAX_BYTES) return type === 'video/mp4' ? '500MB 이하 영상만 올릴 수 있습니다.' : '10MB 이하 파일만 올릴 수 있습니다.';
  return size > 0 ? null : '빈 파일은 올릴 수 없습니다.';
}
export const fileSize = (n) => (n < 1024 ? `${n}B` : n < 1024 * 1024 ? `${Math.round(n / 1024)}KB` : `${(n / 1024 / 1024).toFixed(1)}MB`);
/** 차자유가 보관한 자료면 파일 번호, 바깥 주소면 null */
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

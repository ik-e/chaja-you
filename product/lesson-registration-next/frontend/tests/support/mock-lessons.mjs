import { videoReference } from '../../src/core/youtube.js';
// 레슨(L01~L07)과 자료(F01, F02), 저장소 대역. 저장본별 연결만 바꾸는 규칙은 서버(services/lesson)와 같다.
import { createHash, randomUUID } from 'node:crypto';
import { FILE_ORIGIN, summaryOf } from './sample-lessons.mjs';

export const STORAGE = 'https://storage.mock.example/upload';
const TYPES = ['image/png', 'image/jpeg', 'image/gif', 'image/webp', 'video/mp4'];
const resolves = (row, pointer) => { let node = row; for (const t of pointer.slice(1).split('/')) { if (node === null || typeof node !== 'object' || !Object.hasOwn(node, t)) return false; node = node[t]; } return node !== null && typeof node === 'object' && !Array.isArray(node); };

export function lessonHandlers(state, MockError) {
  const find = (id) => { const l = state.lessons.find((x) => x.lesson_id === id); if (!l) throw new MockError('NOT_FOUND'); return l; };
  const free = (l) => { if (state.working.has(l.lesson_id)) throw new MockError('CONFLICT', '이 레슨을 처리하는 업무가 있어 바꿀 수 없습니다.'); };
  function save(l, kind, { content, materials }) {
    const seen = new Set();
    for (const m of materials) {
      if (seen.has(m.url)) throw new MockError('UNPROCESSABLE'); seen.add(m.url);
      const prior = l.materials.find((x) => x.url === m.url); if (prior && prior.purpose !== m.purpose) throw new MockError('UNPROCESSABLE','자료의 용도를 바꾸려면 새 자료를 업로드해 주세요.');
      if (m.purpose && m.targets.some((t) => m.purpose === 'curriculum_image' ? !/^\/(draft|latest)\/lesson\/packages\/\d+\/curriculum(?:\/items\/(?:0|[1-9][0-9]*)|\/classes\/(?:0|[1-9][0-9]*)\/stages\/(?:0|[1-9][0-9]*))?$/.test(t) : t !== `/${kind}/lesson`)) throw new MockError('UNPROCESSABLE','자료 용도에 맞지 않는 위치입니다.');
      if (m.targets.some((t) => !t.startsWith(`/${kind}/`))) throw new MockError('UNPROCESSABLE', '자료는 저장하는 저장본에만 연결할 수 있고 URL이 중복될 수 없습니다.');
      const file = m.url.startsWith(FILE_ORIGIN) && !l.materials.some((x) => x.url === m.url) ? state.files.get(m.url.split('/').at(-1)) : undefined;
      if (m.purpose) {
        const facts = state.files.get(m.url.split('/').at(-1));
        const internal = m.url.startsWith(FILE_ORIGIN);
        const valid = m.purpose === 'intro_video' ? (internal ? facts?.media_type === 'video/mp4' : videoReference(m.url) === m.url) : internal && facts?.media_type?.startsWith('image/');
        if (!valid) throw new MockError('UNPROCESSABLE', '자료 용도에 맞는 파일 또는 URL이 아닙니다.');
      }
      if (file && !file.bytes) throw new MockError('CONFLICT', '업로드가 끝나지 않은 파일이 있습니다.');
    }
    const next = l.materials.map((m) => ({ ...m, targets: m.targets.filter((t) => !t.startsWith(`/${kind}/`)) }));
    for (const m of materials) { const had = next.find((x) => x.url === m.url); if (had) had.targets.push(...m.targets); else next.push(structuredClone(m)); }
    const row = { ...l, [kind]: content, materials: next };
    if (next.some((m) => m.targets.some((t) => !resolves(row, t)))) throw new MockError('UNPROCESSABLE', '자료 연결 위치가 올바르지 않습니다.');
    Object.assign(l, row);
  }
  const put = (kind) => ({ params, body }) => { const l = find(params.lesson_id); free(l); save(l, kind, body); return { message: '저장했습니다.', data: null }; };
  return {
    L01({ body }) { const l = { lesson_id: randomUUID(), draft: null, latest: null, applied: null, materials: [], observations: [] }; save(l, body.snapshot_type, body); state.lessons.push(l); return { message: '저장했습니다.', data: { lesson_id: l.lesson_id } }; },
    L02: () => ({ message: '조회했습니다.', data: state.lessons.map(summaryOf) }),
    L03: ({ params }) => ({ message: '조회했습니다.', data: structuredClone(find(params.lesson_id)) }),
    L04: put('draft'), L05: put('latest'),
    L06({ params }) { const l = find(params.lesson_id); free(l); state.lessons = state.lessons.filter((x) => x !== l); return { message: '삭제했습니다.', data: null }; },
    L07({ params }) {
      const l = find(params.lesson_id); free(l); if (l.draft && !l.latest && !l.applied) throw new MockError('CONFLICT', '레슨에 다른 저장본이 없어 초안만 삭제할 수 없습니다. 레슨 삭제를 이용해 주세요.');
      l.draft = null; l.materials = l.materials.map((m) => ({ ...m, targets: m.targets.filter((t) => !t.startsWith('/draft/')) })); return { message: '삭제했습니다.', data: null };
    },
    F01({ body }) {
      if (!TYPES.includes(body.media_type)) throw new MockError('UNSUPPORTED_MEDIA_TYPE'); if (body.size_bytes > (body.media_type === 'video/mp4' ? 500 : 10) * 1024 * 1024) throw new MockError('PAYLOAD_TOO_LARGE');
      const id = randomUUID(); const key = randomUUID(); state.files.set(id, { ...body, key });
      return { message: '업로드할 수 있습니다.', data: { file_id: id, url: `${FILE_ORIGIN}/materials/${id}`, upload: { url: STORAGE, fields: { key, 'Content-Type': body.media_type, 'x-amz-meta-sha256': body.sha256 }, expires_at: new Date(Date.now() + 600_000).toISOString() } } };
    },
    F02({ params, res }) {
      const file = state.files.get(params.file_id); const used = state.lessons.some((l) => l.materials.some((m) => m.url.endsWith(params.file_id) && m.targets.length > 0)); if (!file?.bytes || !used) throw new MockError('NOT_FOUND');
      res.writeHead(303, { Location: `/__storage/${params.file_id}`, 'Cache-Control': 'no-store' }).end();
    },
  };
}

/** 저장소 대역. 화면이 보낸 multipart를 실제로 풀어 크기와 해시를 확인한다. state.storage: ok | fail | hold */
export async function storageRequest(state, req, url, res) {
  if (req.method === 'GET') { const file = state.files.get(url.pathname.split('/').at(-1)); if (!file?.bytes) return res.writeHead(404).end(); return res.writeHead(200, { 'Content-Type': file.media_type }).end(file.bytes); }
  const chunks = []; for await (const c of req) chunks.push(c);
  const form = await new Response(Buffer.concat(chunks), { headers: { 'Content-Type': req.headers['content-type'] } }).formData();
  if (state.storage === 'hold') await new Promise((release) => { state.release = release; });
  const file = [...state.files.values()].find((f) => f.key === form.get('key')); const bytes = Buffer.from(await form.get('file').arrayBuffer());
  const right = file && [...form.keys()].at(-1) === 'file' && bytes.length === file.size_bytes && createHash('sha256').update(bytes).digest('base64') === file.sha256;
  if (state.storage === 'fail' || !right) return res.writeHead(403).end();
  file.bytes = bytes; return res.writeHead(204).end();
}

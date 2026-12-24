// OpenAPI 17.5를 따르는 모의 서버. 요청과 자기 응답을 모두 계약으로 검사해, 틀린 모양에 화면을 맞추는 일을 막는다.
// 실제 플랫폼이나 Google에는 연결하지 않는다. 시험과 견본 화면에서만 쓰며 제품 이미지에는 들어가지 않는다.
import http from 'node:http';
import { randomUUID } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { operations, validate } from './contract.mjs';
import { lessonHandlers, storageRequest } from './mock-lessons.mjs';
import { freshWorks, workHandlers } from './mock-works.mjs';
import { PLATFORM_NAMES, SAMPLE_FILE, SAMPLE_POLICY, SUPPORTED, sampleLessons, sampleListings } from './sample-lessons.mjs';

const FRONTEND = fileURLToPath(new URL('../../', import.meta.url));
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png' };
const ERRORS = {
  BAD_REQUEST: [400, '요청 형식이 올바르지 않습니다.'], AUTH_REQUIRED: [401, '다시 로그인해 주세요.'], ACCOUNT_RETIRED: [403, '폐기된 계정입니다.'],
  CSRF_INVALID: [403, '요청을 확인할 수 없습니다. 페이지를 새로고침해 주세요.'], NOT_FOUND: [404, '대상을 찾을 수 없습니다.'],
  CONFLICT: [409, '다른 작업이 진행 중입니다.'], UNPROCESSABLE: [422, '값이 조건에 맞지 않습니다.'], INTERNAL_ERROR: [500, '일시적인 오류가 발생했습니다.'],
  PAYLOAD_TOO_LARGE: [413, '파일이 허용 크기를 넘습니다.'], UNSUPPORTED_MEDIA_TYPE: [415, '지원하지 않는 파일 형식입니다.'], UPLOAD_QUOTA_EXCEEDED: [429, '업로드 한도를 초과했습니다. 잠시 후 다시 시도해 주세요.'],
  UNAVAILABLE: [503, '잠시 후 다시 시도해 주세요.'], MUTATION_UNKNOWN: [503, '처리 결과를 확인하지 못했습니다. 다시 조회해 확인해 주세요.'],
};
export class MockError extends Error { constructor(code, message) { super(code); this.code = code; this.text = message; } }

const routes = operations.map((o) => ({ ...o, regex: new RegExp(`^${o.path.replace(/\{(\w+)\}/g, '(?<$1>[^/]+)')}$`) }));
const cookiesOf = (req) => Object.fromEntries((req.headers.cookie ?? '').split(/;\s*/).filter(Boolean).map((c) => { const i = c.indexOf('='); return [c.slice(0, i), c.slice(i + 1)]; }));
const cookie = (name, value, { age = 86400, httpOnly = false } = {}) => `${name}=${value}; Max-Age=${age}; Path=/; SameSite=Lax${httpOnly ? '; HttpOnly' : ''}`;
const CLEAR = [cookie('session', '', { age: 0, httpOnly: true }), cookie('XSRF-TOKEN', '', { age: 0 })];
const bodyOf = async (req) => { const chunks = []; for await (const c of req) chunks.push(c); return Buffer.concat(chunks).toString('utf8'); };

function baseHandlers(state) {
  return {
    A01({ form, cookies, res }) {
      const back = (code) => { res.writeHead(303, { Location: `/login?error=${code}`, 'Cache-Control': 'no-store' }).end(); };
      if (!form?.credential || !form?.g_csrf_token) return back('BAD_REQUEST');
      if (cookies.g_csrf_token !== form.g_csrf_token) return back('LOGIN_CSRF_INVALID');
      if (form.credential !== 'mock-credential') return back('INVALID_GOOGLE_PROOF');
      if (state.retired) return back('ACCOUNT_RETIRED');
      const { session, csrf } = state.login();
      res.writeHead(303, { Location: '/', 'Cache-Control': 'no-store', 'Set-Cookie': [cookie('session', session, { httpOnly: true }), cookie('XSRF-TOKEN', csrf)] }).end();
      return undefined;
    },
    A02: () => ({ message: '인증되었습니다.', data: { settings: { ...state.settings } } }),
    A03: () => { state.retired = true; return { message: '계정이 폐기되었습니다.', data: null, cookies: CLEAR }; },
    A04: () => ({ message: '로그아웃되었습니다.', data: null, cookies: CLEAR }),
    A05: ({ body }) => { state.settings = { ...body }; return { message: '설정이 변경되었습니다.', data: { settings: { ...state.settings } } }; },
    ...lessonHandlers(state, MockError), ...workHandlers(state, MockError),
    P01: () => ({ message: '조회했습니다.', data: state.platforms }),
  };
}

export async function startMockServer({ port = 0 } = {}) {
  const calls = []; const faults = []; const contractErrors = []; const sessions = new Map();
  const state = {
    settings: { background_access: false }, lessons: [], files: new Map(), working: new Set(), storage: 'ok', retired: false, gis: 'mock', policy: null, works: freshWorks(),
    platforms: PLATFORM_NAMES.map((name, i) => ({ platform_id: i + 1, name, operations: { CREATE: 'unverified', READ: 'unverified', UPDATE: 'unverified', DELETE: 'unsupported', IMPORT: 'unverified' } })),
    login() { const pair = { session: randomUUID(), csrf: randomUUID() }; sessions.set(pair.session, pair.csrf); return pair; },
  };
  const handlers = baseHandlers(state);
  let origin;

  const send = (res, status, payload, headers = {}) => { res.writeHead(status, { 'Content-Type': 'application/json', 'X-Request-ID': randomUUID().replaceAll('-', ''), ...headers }).end(JSON.stringify(payload)); };
  const sendError = (res, code, message) => { const [status, text] = ERRORS[code]; send(res, status, { code, message: message ?? text, data: null }); };

  // Google 버튼은 외부에서 받아 오므로 모의 버튼으로 바꿔 넣는다. gis: mock | unset(클라이언트 ID 없음) | real(대역 없음)
  const dressLogin = (html) => (state.gis === 'unset' ? html : html.replace('name="google-client-id" content=""', 'name="google-client-id" content="mock-client"')
    .replace('</head>', state.gis === 'mock' ? '<script src="/tests/support/mock-gis.js"></script></head>' : '</head>'));

  // 약관 주소는 배포할 때 두 문서에 넣는 값이다. policy: null(받기 전) | { terms, privacy }
  const dressPolicy = (html) => (state.policy ? html.replace('name="terms-url" content=""', `name="terms-url" content="${state.policy.terms}"`).replace('name="privacy-url" content=""', `name="privacy-url" content="${state.policy.privacy}"`) : html);

  async function serveFile(url, res) {
    if (url.pathname === '/login') { res.writeHead(301, { Location: `/login/${url.search}` }).end(); return undefined; }
    if (url.pathname === '/login/') { res.writeHead(200, { 'Content-Type': MIME['.html'], 'Cache-Control': 'no-store' }).end(dressPolicy(dressLogin(await readFile(join(FRONTEND, 'login/index.html'), 'utf8')))); return undefined; }
    if (url.pathname === '/') { res.writeHead(200, { 'Content-Type': MIME['.html'], 'Cache-Control': 'no-store' }).end(dressPolicy(await readFile(join(FRONTEND, 'index.html'), 'utf8')).replace('</head>', '<script src="/tests/support/mock-storage.js"></script></head>')); return undefined; }
    // 원격 로그인 화면(R05)의 대역. 실제 로그인 정보는 받지 않는다. '로그인 끝내기'를 누르면 기다리던 업무가 이어진다.
    if (url.pathname.startsWith('/viewer/')) {
      if (url.searchParams.has('done')) state.works.hold = null; const open = state.works.hold === 'login';
      res.writeHead(200, { 'Content-Type': MIME['.html'], 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer', 'Content-Security-Policy': "default-src 'none'; frame-ancestors 'self'" }).end(`<!doctype html><html lang="ko"><meta charset="utf-8"><title>모의 로그인</title><p>${open ? '모의 플랫폼 로그인 화면입니다. <a href="?done">로그인 끝내기</a>' : '로그인 화면이 끝났습니다. 작업 화면에서 진행 상태를 확인해 주세요.'}</p></html>`); return undefined;
    }
    const path = normalize(decodeURIComponent(url.pathname)); const file = join(FRONTEND, path.endsWith(sep) ? `${path}index.html` : path);
    if (!file.startsWith(FRONTEND)) return sendError(res, 'NOT_FOUND');
    try { const data = await readFile(file); res.writeHead(200, { 'Content-Type': MIME[extname(file)] ?? 'application/octet-stream', 'Cache-Control': 'no-store' }).end(data); } catch { sendError(res, 'NOT_FOUND'); }
    return undefined;
  }

  function authorize(op, req, cookies) {
    if (op.id === 'A01') return;
    const csrf = sessions.get(cookies.session); const write = req.method !== 'GET';
    if (write && req.headers.origin !== origin) throw new MockError('CSRF_INVALID');
    if (!csrf) { if (op.id === 'A04') return; throw new MockError('AUTH_REQUIRED'); }
    if (state.retired) throw new MockError('ACCOUNT_RETIRED');
    if (write && (cookies['XSRF-TOKEN'] !== csrf || req.headers['x-csrf-token'] !== csrf)) throw new MockError('CSRF_INVALID');
  }

  const server = http.createServer(async (req, res) => {
    res.setHeader('Connection', 'close'); // Chrome은 재사용한 연결이 끊기면 스스로 다시 보내므로 장애 주입이 흔들린다.
    const url = new URL(req.url, origin);
    if (url.pathname.startsWith('/__storage/')) return storageRequest(state, req, url, res);
    const route = routes.find((r) => r.method === req.method && r.regex.test(url.pathname));
    if (!route) return req.method === 'GET' ? serveFile(url, res) : sendError(res, 'NOT_FOUND');
    const text = await bodyOf(req); const call = { id: route.id, headers: req.headers, body: text }; calls.push(call);
    const at = faults.findIndex((f) => f.op === route.id); const fault = at < 0 ? null : faults.splice(at, 1)[0];
    const strike = () => {
      if (fault.kind === 'drop') return req.socket.destroy();
      if (fault.kind === 'html') return res.writeHead(502, { 'Content-Type': 'text/html' }).end('<h1>Bad Gateway</h1>');
      if (fault.kind === 'hang') return undefined;
      return sendError(res, fault.kind);
    };
    try {
      if (fault?.when === 'before') return strike();
      const cookies = cookiesOf(req); authorize(route, req, cookies);
      const content = route.op.requestBody?.content ?? {}; let body; let form;
      if (content['application/x-www-form-urlencoded']) form = Object.fromEntries(new URLSearchParams(text));
      else if (content['application/json']) {
        try { body = JSON.parse(text); } catch { throw new MockError('BAD_REQUEST'); }
        const errors = validate(content['application/json'].schema, body);
        if (errors.length || !req.headers['content-type']?.startsWith('application/json')) throw new MockError('BAD_REQUEST', errors.join(' / ') || undefined);
      } else if (text) throw new MockError('BAD_REQUEST');
      const handler = handlers[route.id];
      if (!handler) throw new Error(`모의 서버에 ${route.id} 처리가 없음`);
      const result = await handler({ body, form, cookies, params: { ...route.regex.exec(url.pathname).groups }, req, res, state });
      call.done = true;
      if (!result) return undefined;
      const [status, spec] = Object.entries(route.op.responses).find(([s]) => s.startsWith('2'));
      const payload = { code: 'SUCCESS', message: result.message, data: result.data };
      const errors = validate(spec.content['application/json'].schema, payload);
      if (errors.length) throw new Error(`${route.id} 응답이 계약과 다름: ${errors.join(' / ')}`);
      if (fault) return strike();
      return send(res, Number(status), payload, { ...result.headers, ...(result.cookies ? { 'Set-Cookie': result.cookies } : {}) });
    } catch (error) {
      if (error instanceof MockError) return sendError(res, error.code, error.text);
      contractErrors.push(error.message); return sendError(res, 'INTERNAL_ERROR');
    }
  });
  await new Promise((resolve, reject) => { server.once('error', reject); server.listen(port, '127.0.0.1', resolve); });
  origin = `http://127.0.0.1:${server.address().port}`;

  return {
    origin, state, calls, contractErrors,
    /** 다음 단계의 화면이 필요한 API를 등록한다. 함수는 { message, data }를 돌려준다. */
    handle: (id, fn) => { if (!routes.some((r) => r.id === id)) throw new Error(`계약에 없는 API: ${id}`); handlers[id] = fn; },
    /** 장애 주입 1회. when: before(효과 전) | after(효과 후), kind: drop | hang | html | 오류 코드 */
    fail: (op, when, kind) => faults.push({ op, when, kind }),
    close: () => { server.closeAllConnections(); return new Promise((resolve) => { server.close(resolve); }); },
  };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const server = await startMockServer({ port: Number(process.env.PORT ?? 15174) });
  server.state.lessons = sampleLessons(); server.state.files.set(...SAMPLE_FILE);
  server.state.works.listings = sampleListings(); for (const p of server.state.platforms) p.operations = { ...SUPPORTED };
  server.state.policy = SAMPLE_POLICY;
  // HOLD=login으로 켜면 조회와 등록이 모의 로그인을 기다린다.
  server.state.works.hold = process.env.HOLD ?? null;
  console.log(`제품 화면: ${server.origin}/\n견본 화면: ${server.origin}/tests/gallery/`);
}

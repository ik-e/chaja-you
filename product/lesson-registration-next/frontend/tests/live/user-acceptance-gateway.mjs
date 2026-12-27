// 화면과 API를 HTTPS 주소 하나에 모으는 시험용 중계 서버(D-6의 R04 제안을 확인하는 용도). 인증서는 매번 임시로 만든다.
import { execFileSync, spawn } from 'node:child_process';
import http from 'node:http';
import https from 'node:https';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { createServer } from 'node:net';
import { tmpdir } from 'node:os';
import { extname, join, normalize, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { operations } from '../support/contract.mjs';
import { dressPolicy } from '../support/sample-lessons.mjs';

const FRONTEND = fileURLToPath(new URL('../../', import.meta.url));
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };
const routes = operations.map((o) => [o.method, new RegExp(`^${o.path.replace(/\{\w+\}/g, '[^/]+')}$`), o.id]);
const freePort = () => new Promise((done) => { const s = createServer().listen(0, '127.0.0.1', () => { const { port } = s.address(); s.close(() => done(port)); }); });
const bytesOf = async (req) => { const parts = []; for await (const p of req) parts.push(p); return Buffer.concat(parts); };

export async function startLive({ python, dsn, listenPort = 0 }) {
  const dir = mkdtempSync(join(tmpdir(), 'cju-live-')); const [key, cert] = [join(dir, 'k.pem'), join(dir, 'c.pem')];
  execFileSync('openssl', ['req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1', '-subj', '/CN=localhost', '-keyout', key, '-out', cert], { stdio: 'ignore' });
  const calls = []; const drops = []; const scene = { policy: null }; const log = []; const port = await freePort(); let origin;
  const ask = (path, { method = 'GET', headers = {}, body } = {}) => new Promise((yes, no) => { const r = http.request({ host: '127.0.0.1', port, path, method, headers }, (res) => { const parts = []; res.on('data', (p) => parts.push(p)); res.on('end', () => yes({ status: res.statusCode, headers: res.headers, body: Buffer.concat(parts) })); }); r.on('error', no); r.end(body); });
  const server = https.createServer({ key: readFileSync(key), cert: readFileSync(cert) }, async (req, res) => {
    res.setHeader('Connection', 'close'); const url = new URL(req.url, origin);
    const op = routes.find(([m, r]) => m === req.method && r.test(url.pathname))?.[2];
    if (op) {
      const body = await bytesOf(req); const started = performance.now(); const answer = await ask(req.url, { method: req.method, headers: { ...req.headers, 'content-length': body.length }, body });
      calls.push({ op, status: answer.status, ms: Math.round(performance.now() - started), body: body.toString(), answer: answer.body.toString(), location: answer.headers.location });
      // 서버는 처리했지만 응답이 화면에 닿지 않는 경우
      const at = drops.indexOf(op); if (at >= 0) { drops.splice(at, 1); req.socket.destroy(); return; }
      delete answer.headers.connection; res.writeHead(answer.status, answer.headers).end(answer.body); return;
    }
    if (url.pathname === '/__storage/upload') { const form = await new Response(await bytesOf(req), { headers: { 'Content-Type': req.headers['content-type'] } }).formData(); const r = await ask('/__live/upload', { method: 'POST', headers: { 'x-key': form.get('key') }, body: Buffer.from(await form.get('file').arrayBuffer()) }); res.writeHead(JSON.parse(r.body).ok ? 204 : 403).end(); return; }
    if (url.pathname.startsWith('/viewer/')) { res.writeHead(200, { 'Content-Type': MIME['.html'], 'Content-Security-Policy': "default-src 'none'; frame-ancestors 'self'" }).end('<!doctype html><html lang="ko"><meta charset="utf-8"><title>모의 로그인</title><p>모의 플랫폼 로그인 화면입니다.</p></html>'); return; }
    if (url.pathname === '/login') { res.writeHead(301, { Location: `/login/${url.search}` }).end(); return; }
    const path = normalize(url.pathname); const file = join(FRONTEND, path.endsWith(sep) ? `${path}index.html` : path);
    try {
      let data = await readFile(file); if (url.pathname.startsWith('/login')) data = data.toString().replace('name="google-client-id" content=""', 'name="google-client-id" content="mock-client"').replace('</head>', '<script src="/tests/support/mock-gis.js"></script></head>');
      if (extname(file) === '.html') data = dressPolicy(data.toString(), scene.policy);
      res.writeHead(200, { 'Content-Type': MIME[extname(file)] ?? 'application/octet-stream', 'Cache-Control': 'no-store' }).end(data);
    } catch { res.writeHead(404).end(); }
  });
  await new Promise((r) => { server.listen(listenPort, '127.0.0.1', r); }); origin = `https://localhost:${server.address().port}`;
  const backend = spawn(python, [fileURLToPath(new URL('./user-acceptance-backend.py', import.meta.url))], { env: { PATH: process.env.PATH, PYTHONDONTWRITEBYTECODE: '1', LIVE_ORIGIN: origin, LIVE_DSN: dsn, LIVE_PORT: String(port) } });
  for (const s of [backend.stdout, backend.stderr]) s.on('data', (d) => log.push(d.toString()));
  const close = async () => { backend.kill(); server.closeAllConnections(); await new Promise((r) => { server.close(r); }); rmSync(dir, { recursive: true, force: true }); };
  for (let i = 0; i < 100; i += 1) { if (await ask('/health').then((r) => r.status === 200, () => false)) return { origin, calls, log, scene, close, drop: (op) => drops.push(op), set: async (body) => JSON.parse((await ask('/__live/set', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) })).body) }; if (backend.exitCode !== null) break; await new Promise((r) => { setTimeout(r, 100); }); }
  await close(); throw new Error(`백엔드가 켜지지 않음: ${log.join('')}`);
}

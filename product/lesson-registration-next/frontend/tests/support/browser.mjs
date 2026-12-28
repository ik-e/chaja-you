// 설치된 Chrome을 CDP로 직접 움직인다. 패키지를 추가하지 않으려고 Playwright 대신 쓴다.
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const CANDIDATES = [process.env.CHROME_PATH, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'];
export const chromePath = CANDIDATES.find((p) => p && existsSync(p)) ?? null;
export const sleep = (ms) => new Promise((r) => { setTimeout(r, ms); });
const KEYS = { Tab: 9, Enter: 13, Escape: 27, Space: 32 };

export async function openBrowser() {
  // 이전 실행의 강조색·접힘 상태가 섞이지 않게 매번 새 프로필을 쓴다.
  const profile = await mkdtemp(join(tmpdir(), 'cju-e2e-'));
  const chrome = spawn(chromePath, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  let diagnostics = '', ended = false;
  chrome.stderr.on('data', (chunk) => { diagnostics = (diagnostics + chunk.toString()).slice(-4000); });
  chrome.on('error', (error) => { diagnostics = (diagnostics + error.message).slice(-4000); });
  const exited = new Promise((r) => { chrome.once('close', (code, signal) => { ended = true; diagnostics = (diagnostics + `\nChrome exited: ${code ?? signal}`).slice(-4000); r(); }); });
  const close = async () => { if (!ended) chrome.kill(); await exited; await rm(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }); };
  try {
    let port;
    for (let i = 0; i < 100 && !port && !ended; i += 1) { await sleep(100); port = (await readFile(join(profile, 'DevToolsActivePort'), 'utf8').catch(() => '')).split('\n')[0]; }
    if (!port) throw new Error(`Chrome이 열리지 않음\n${diagnostics}`);
    const target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page');
    const socket = new WebSocket(target.webSocketDebuggerUrl); await new Promise((r, no) => { socket.onopen = r; socket.onerror = no; });
    let seq = 0; const waiting = new Map(); const listeners = new Set(); const errors = [];
    socket.onmessage = ({ data }) => {
      const m = JSON.parse(data);
      if (m.id) { const [yes, no] = waiting.get(m.id); waiting.delete(m.id); if (m.error) no(new Error(m.error.message)); else yes(m.result); return; }
      if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
      if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(`${m.params.entry.text} ${m.params.entry.url ?? ''}`);
      if (m.method === 'Page.javascriptDialogOpening') { page.asked += 1; send('Page.handleJavaScriptDialog', { accept: true }); } // 저장 안 한 입력이 있을 때의 새로고침 확인
      listeners.forEach((f) => f(m));
    };
    const send = (method, params = {}) => new Promise((yes, no) => { seq += 1; waiting.set(seq, [yes, no]); socket.send(JSON.stringify({ id: seq, method, params })); });
    for (const domain of ['Page', 'Runtime', 'Log']) await send(`${domain}.enable`);
    const run = async (fn, ...args) => {
      const expression = typeof fn === 'string' ? fn : `(${fn})(...${JSON.stringify(args)})`;
      const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
      return r.result.value;
    };
    // 두 설정은 한 번에 보내야 한다. 하나만 보내면 다른 하나가 이 컴퓨터의 설정으로 돌아간다.
    const media = { 'prefers-reduced-motion': 'no-preference', 'prefers-color-scheme': 'light' };
    const emulate = (name, value) => { media[name] = value; return send('Emulation.setEmulatedMedia', { features: Object.entries(media).map(([n, v]) => ({ name: n, value: v })) }); };
    const page = {
      errors, run, send, close, asked: 0,
      size: (width, height) => send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false }),
      calm: (on) => emulate('prefers-reduced-motion', on ? 'reduce' : 'no-preference'),
      /** 기기의 어두운 화면 설정 */
      night: (on) => emulate('prefers-color-scheme', on ? 'dark' : 'light'),
      /** 앞으로 여는 모든 문서에서 제품 코드보다 먼저 실행한다. 돌려준 함수를 부르면 그만둔다. */
      async before(source) { const { identifier } = await send('Page.addScriptToEvaluateOnNewDocument', { source }); return () => send('Page.removeScriptToEvaluateOnNewDocument', { identifier }); },
      async go(url) { const loaded = new Promise((r) => { const f = (m) => { if (m.method === 'Page.loadEventFired') { listeners.delete(f); r(); } }; listeners.add(f); }); await send('Page.navigate', { url }); await loaded; await sleep(120); },
      async key(name, { shift = false } = {}) {
        const code = KEYS[name]; const base = { key: name === 'Space' ? ' ' : name, code: name, windowsVirtualKeyCode: code, modifiers: shift ? 8 : 0 };
        const text = { Enter: '\r', Space: ' ' }[name];
        await send('Input.dispatchKeyEvent', { type: text ? 'keyDown' : 'rawKeyDown', ...base, ...(text ? { text } : {}) }); await send('Input.dispatchKeyEvent', { type: 'keyUp', ...base }); await sleep(20);
      },
      move: (x, y) => send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y }),
      async clickAt(x, y) { await page.move(x, y); for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 }); await sleep(30); },
      async box(selector) { const b = await run((s) => { const e = document.querySelector(s); if (!e) return null; e.scrollIntoView({ block: 'nearest', behavior: 'instant' }); const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; }, selector); if (!b || !b.w) throw new Error(`보이지 않음: ${selector}`); return b; },
      async click(selector) { const b = await page.box(selector); await page.clickAt(b.x + b.w / 2, b.y + b.h / 2); },
      shot: async () => Buffer.from((await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false })).data, 'base64'),
    };
    return page;
  } catch (error) { await close(); throw error; }
}

import assert from 'node:assert/strict';
import test from 'node:test';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { chromePath, openBrowser, sleep } from '../support/browser.mjs';

const ROOT = resolve(process.cwd(), '..');
const PYTHON = process.env.LIVE_PYTHON || resolve(ROOT, process.platform === 'win32' ? 'backend/.venv/Scripts/python.exe' : 'backend/.venv/bin/python');
const FIXTURE = resolve(process.cwd(), 'tests/integration/actual-backend-fixture.py');
const ORIGIN = 'http://127.0.0.1:18178';
async function stop(server) {
  if (server.exitCode === null && server.signalCode === null) { const exited = once(server, 'exit'); server.kill(); await exited; }
}
const json = async (path, options) => {
  const response = await fetch(ORIGIN + path, options);
  return { status: response.status, body: await response.json() };
};

test('실제 A W02 목록 응답은 로컬 합성 adapter 실행 뒤 W04 ended로 반환된다', { skip: !existsSync(PYTHON) }, async () => {
  const server = spawn(PYTHON, [FIXTURE], { cwd: ROOT, stdio: 'ignore' });
  try {
    let ready = false;
    for (let i = 0; i < 100; i += 1) {
      try { ready = (await fetch(ORIGIN + '/__fixture/state')).ok; if (ready) break; } catch { /* wait */ }
      await sleep(100);
    }
    assert.equal(ready, true);
    const signed = await json('/__fixture/signin', { method: 'POST' });
    await json('/__fixture/control', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ platform_id: 1, login: 'ok', create_listing: true, title: 'Actual A W02 synthetic listing' }) });
    const headers = { 'Content-Type': 'application/json', Origin: ORIGIN, Cookie: `session=${signed.body.session}; XSRF-TOKEN=${signed.body.csrf}`, 'X-CSRF-Token': signed.body.csrf };
    const accepted = await json('/external-targets/observe', { method: 'POST', headers, body: JSON.stringify({ targets: [{ platform_id: 1 }] }) });
    assert.equal(accepted.status, 202, JSON.stringify(accepted.body));
    const result = await json(`/works/${accepted.body.data.work_id}`, { headers: { Cookie: `session=${signed.body.session}` } });
    assert.equal(result.status, 200);
    assert.equal(result.body.data.operation, 'READ');
    assert.equal(result.body.data.status, 'ended');
    assert.equal(result.body.data.results[0].read_status, 'confirmed');
    assert.equal(result.body.data.results[0].items[0].title, 'Actual A W02 synthetic listing');
    const state = await json('/__fixture/state');
    assert.equal(state.body.synthetic, true);
    assert.equal(state.body.external_effects.length, 0);
  } finally { await stop(server); }
});

test('실제 A FastAPI와 B 브라우저가 격리 origin에서 W02 조회부터 W01·W03·W04 준비·승인·결과까지 연결한다', { skip: !chromePath || !existsSync(PYTHON) }, async () => {
  const server = spawn(PYTHON, [FIXTURE], { cwd: ROOT, stdio: 'ignore' });
  let page;
  try {
    let ready = false;
    for (let i = 0; i < 100; i += 1) {
      try { const r = await fetch(ORIGIN + '/__fixture/state'); ready = r.ok; if (ready) break; } catch { /* wait for loopback server */ }
      await sleep(100);
    }
    assert.equal(ready, true, 'isolated A server starts');
    const signed = await json('/__fixture/signin', { method: 'POST' });
    assert.equal(signed.status, 200);
    const accountId = signed.body.account_id;
    const controlled = await json('/__fixture/control', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ platform_id: 1, login: 'ok', create_listing: true, title: 'Synthetic UI integration listing' }) });
    assert.equal(controlled.body.synthetic, true);
    const lesson = await json('/lessons', { method: 'POST', headers: { 'Content-Type': 'application/json', Origin: ORIGIN, Cookie: `session=${signed.body.session}; XSRF-TOKEN=${signed.body.csrf}`, 'X-CSRF-Token': signed.body.csrf }, body: JSON.stringify({ snapshot_type: 'latest', content: { lesson: { title: 'Actual API integration lesson', description: 'synthetic local only' }, profile: { activity_name: 'Synthetic instructor' } }, materials: [] }) });
    assert.equal(lesson.status, 201, JSON.stringify(lesson.body));
    const lessonList = await json('/lessons', { headers: { Cookie: `session=${signed.body.session}` } });
    assert.equal(lessonList.body.data.length, 1);

    page = await openBrowser();
    await page.send('Network.setCookie', { name: 'session', value: signed.body.session, url: ORIGIN, httpOnly: true, sameSite: 'Lax' });
    await page.send('Network.setCookie', { name: 'XSRF-TOKEN', value: signed.body.csrf, url: ORIGIN, sameSite: 'Lax' });
    await page.before(`(() => { const original = window.fetch.bind(window); window.__actualApi = []; window.fetch = async (...args) => { const response = await original(...args); const body = await response.clone().json().catch(() => null); window.__actualApi.push({ url: String(args[0]), method: args[1]?.method ?? 'GET', request: JSON.parse(args[1]?.body ?? 'null'), body }); return response; }; })()`);
    await page.go(ORIGIN + '/#/platforms/1');
    for (let i = 0; i < 60 && !(await page.run(() => Boolean(document.querySelector('.app-nav__platforms[aria-current]')))); i += 1) await sleep(50);
    const buttons = await page.run(() => [...document.querySelectorAll('.app-main button')].filter((e) => e.checkVisibility()).map((e) => e.textContent.trim()));
    const lookup = buttons.find((x) => x === '로그인 요청' || x === '다시 조회' || x === '등록물 조회');
    assert.ok(lookup, `real API platform page loaded: ${buttons.join(',')}`);
    await page.run((label) => [...document.querySelectorAll('button')].find((e) => e.checkVisibility() && e.textContent.trim() === label).click(), lookup);
    for (let i = 0; i < 60 && !(await page.run(() => document.body.innerText.includes('Synthetic UI integration listing'))); i += 1) await sleep(50);
    const actual = await page.run(() => window.__actualApi.filter((x) => x.url.includes('/external-targets/observe')));
    assert.equal(actual.length, 1, 'browser made one real W02 request');
    assert.equal(actual[0].method, 'POST');
    assert.deepEqual(actual[0].request, { targets: [{ platform_id: 1 }] });
    assert.match(await page.run(() => document.body.innerText), /Synthetic UI integration listing/);
    const state = await json('/__fixture/state');
    assert.equal(state.body.synthetic, true);
    assert.equal(state.body.account_id, accountId);
    assert.equal(state.body.platform_listings.length, 1);
    assert.equal(state.body.external_effects.length, 0, 'read-only UI flow made no external write');

    const until = async (label, predicate) => {
      for (let i = 0; i < 100; i += 1) { if (await predicate()) return; await sleep(70); }
      assert.fail(`${label}: ${await page.run(() => document.body.innerText.slice(0, 1400))}`);
    };
    const click = (label, selector = 'body') => page.run((l, s) => {
      const e = [...document.querySelectorAll(`${s} button`)].find((b) => b.checkVisibility() && !b.disabled && b.textContent.trim() === l);
      if (!e) throw new Error(`visible button missing: ${l}`); e.click();
    }, label, selector);
    const has = (label, selector = 'body') => page.run((l, s) => [...document.querySelectorAll(`${s} button`)].some((b) => b.checkVisibility() && !b.disabled && b.textContent.trim() === l), label, selector);
    const lessonId = lesson.body.data.lesson_id;
    await page.run((id) => { location.hash = `#/lessons/${id}`; }, lessonId);
    await until('lesson editor', () => has('등록할 플랫폼 고르기', '.app-foot'));
    await click('등록할 플랫폼 고르기', '.app-foot');
    await until('registration precheck or selection', () => page.run(() => Boolean(document.querySelector('.targets')) || document.body.innerText.includes('등록 전 입력 확인')));
    if (await has('플랫폼 고르기', 'dialog')) await click('플랫폼 고르기', 'dialog');
    await until('synthetic platform selection', () => page.run(() => [...document.querySelectorAll('.targets input')].some((e) => e.getAttribute('aria-label') === 'Synthetic Platform 고르기' && !e.disabled)));
    await page.run(() => [...document.querySelectorAll('.targets input')].find((e) => e.getAttribute('aria-label') === 'Synthetic Platform 고르기').click());
    await until('prepare button', () => has('1곳 준비 검사', '.app-foot'));
    await click('1곳 준비 검사', '.app-foot');
    await until('approval review', () => page.run(() => document.body.innerText.includes('등록 내용 확인') && [...document.querySelectorAll('.app-main label')].some((e) => e.textContent.includes('대상, 내용, 실행 효과를 확인했습니다'))));
    const preparedBeforeApproval = await json('/__fixture/state');
    assert.equal(preparedBeforeApproval.body.external_effects.length, 0);
    await page.run(() => [...document.querySelectorAll('.app-main label')].find((e) => e.textContent.includes('대상, 내용, 실행 효과를 확인했습니다')).querySelector('input').click());
    await until('approve button', () => has('Synthetic Platform 1곳에 등록 승인', '.app-foot'));
    await click('Synthetic Platform 1곳에 등록 승인', '.app-foot');
    await until('UI result', () => page.run(() => document.querySelector('.page-head h1')?.textContent.includes('결과 확인')));
    const trace = await page.run(() => window.__actualApi.filter((x) => x.url.includes('/preparations') || x.url.includes('/executions') || /\/works\/\d+/.test(x.url)));
    const approval = trace.filter((x) => x.url === '/executions');
    assert.equal(approval.length, 1);
    assert.deepEqual(approval[0].request.targets, [{ lesson_id: lessonId, platform_id: 1 }]);
    assert.ok(trace.some((x) => x.url.includes('/preparations') && x.body?.data?.targets?.some((t) => t.executable)));
    assert.ok(trace.some((x) => x.url.includes('/works/') && x.body?.data?.status === 'ended' && x.body?.data?.results?.some((t) => t.external_effect === 'confirmed')));
    const final = await json('/__fixture/state');
    assert.equal(final.body.synthetic, true);
    assert.equal(final.body.external_effects.length, 1, 'one synthetic write only');
    assert.equal(final.body.platform_listings.length, 2);
    assert.ok(final.body.platform_listings.some((x) => x.title === 'Actual API integration lesson'));

  } finally {
    await page?.close();
    await stop(server);
  }
});

test('실제 A FastAPI와 B API 클라이언트는 W01→W03→W04 준비·승인·결과를 합성 외부 환경에서 연동한다', { skip: !existsSync(PYTHON) }, async () => {
  const { createApiClient } = await import('../../src/core/api-client.js');
  const { cookieFetch } = await import('../support/cookie-fetch.mjs');
  const server = spawn(PYTHON, [FIXTURE], { cwd: ROOT, stdio: 'ignore' });
  try {
    let ready = false;
    for (let i = 0; i < 100; i += 1) {
      try { ready = (await fetch(ORIGIN + '/__fixture/state')).ok; if (ready) break; } catch { /* wait */ }
      await sleep(100);
    }
    assert.equal(ready, true);
    const signed = await json('/__fixture/signin', { method: 'POST' });
    assert.equal(signed.status, 200);
    const web = cookieFetch(ORIGIN);
    web.jar.set('session', signed.body.session);
    web.jar.set('XSRF-TOKEN', signed.body.csrf);
    const api = createApiClient({ fetch: web.fetch, readCookies: web.cookies });
    const control = await json('/__fixture/control', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ platform_id: 1, login: 'ok' }) });
    assert.equal(control.body.synthetic, true);
    const created = await api.call('L01', { body: { snapshot_type: 'latest', content: { lesson: { title: 'Synthetic B W01 W03 lesson' } }, materials: [] } });
    assert.equal(created.status, 201, JSON.stringify(created));
    const target = { lesson_id: created.data.lesson_id, platform_id: 1 };
    const prep = await api.call('W01', { body: { operation: 'CREATE', targets: [target] } });
    assert.equal(prep.status, 200, JSON.stringify(prep));
    assert.equal(prep.data.targets[0].executable, true);
    assert.deepEqual(prep.data.targets[0].effects, ['EXTERNAL_CREATE']);
    const before = await json('/__fixture/state');
    assert.equal(before.body.external_effects.length, 0, 'preparation alone must not create a listing');
    const submitted = await api.call('W03', { body: { preparation_id: prep.data.preparation_id, targets: [target] } });
    assert.equal(submitted.status, 202, JSON.stringify(submitted));
    let done;
    for (let i = 0; i < 60; i += 1) {
      done = await api.call('W04', { params: { work_id: submitted.data.work_id } });
      assert.equal(done.status, 200, JSON.stringify(done));
      if (done.data.status === 'ended') break;
      await sleep(100);
    }
    assert.equal(done.data.status, 'ended', JSON.stringify(done));
    assert.equal(done.data.results[0].external_effect, 'confirmed', JSON.stringify(done));
    const after = await json('/__fixture/state');
    assert.equal(after.body.synthetic, true);
    assert.equal(after.body.external_effects.length, 1, 'exactly one synthetic effect');
    assert.equal(after.body.platform_listings.length, 1);
    assert.equal(after.body.platform_listings[0].title, 'Synthetic B W01 W03 lesson');
    const reread = await api.call('W02', { body: { targets: [{ platform_id: 1 }] } });
    assert.equal(reread.status, 202);
    const observed = await api.call('W04', { params: { work_id: reread.data.work_id } });
    assert.equal(observed.data.results[0].items[0].title, 'Synthetic B W01 W03 lesson');
  } finally {
    await stop(server);
  }
});

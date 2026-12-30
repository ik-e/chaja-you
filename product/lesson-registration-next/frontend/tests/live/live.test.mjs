// 실제 백엔드와 PostgreSQL에 화면을 연결해 본다. 환경 변수가 없으면 건너뛰며, 이는 통과가 아니라 NOT_RUN이다. 켜는 법은 README.
import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { chromePath, openBrowser, sleep } from '../support/browser.mjs';
import { SAMPLE_POLICY } from '../support/sample-lessons.mjs';
import { startLive } from './gateway.mjs';

const { LIVE_PYTHON: python, LIVE_DSN: dsn } = process.env;
describe('I5 실제 서버 연동', { skip: python && dsn && chromePath ? false : 'LIVE_PYTHON, LIVE_DSN 또는 Chrome 없음: NOT_RUN' }, () => {
  let live; let page; let ids;
  const slow = new Map(); const keep = () => { for (const c of live?.calls ?? []) slow.set(c.op, Math.max(slow.get(c.op) ?? 0, c.ms)); };
  before(async () => { live = await startLive({ python, dsn }); page = await openBrowser(); await page.send('Security.enable'); await page.send('Security.setIgnoreCertificateErrors', { ignore: true }); await page.size(1440, 900); await page.calm(true); });
  after(async () => { await page?.close(); await live?.close(); });

  const until = async (what, check, ms = 8000) => { const end = Date.now() + ms; while (Date.now() < end) { if (await check().catch(() => false)) return; await sleep(50); } assert.fail(`되지 않음: ${what}\n${await page.run(() => (document.querySelector('dialog') ?? document.querySelector('main'))?.innerText.slice(0, 500))}\n${JSON.stringify(live.calls.slice(-2)).slice(0, 900)}\n${live.log.join('').slice(-1500)}`); };
  const shows = (pattern, ms) => until(pattern, async () => pattern.test(await page.run(() => ([...document.querySelectorAll('dialog:modal')].at(-1) ?? document.body).innerText)), ms);
  const heading = (pattern) => until(`제목 ${pattern}`, async () => pattern.test(await page.run(() => document.querySelector('h1').innerText)), 15_000);
  const press = async (label) => { await until(`버튼 ${label}`, () => page.run((l) => { const top = [...document.querySelectorAll('dialog:modal')].at(-1) ?? document; const e = [...top.querySelectorAll('button, a, summary')].find((x) => x.checkVisibility() && !x.disabled && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) return false; e.click(); return true; }, label)); };
  const tick = (label) => until(`체크 ${label}`, () => page.run((l) => { const top = [...document.querySelectorAll('dialog:modal')].at(-1) ?? document; const e = [...top.querySelectorAll('label, input')].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label')?.includes(l))); if (!e) return false; (e.matches('input') ? e : e.querySelector('input')).click(); return true; }, label));
  const write = async (field, value) => { await until(field, () => page.run((s) => { const e = document.querySelector(s); if (!e) return false; e.focus(); e.select(); return true; }, `[data-field="${field}"] :is(input, textarea)`)); await page.send('Input.insertText', { text: value }); await page.run(() => document.activeElement.blur()); };
  const of = (op) => live.calls.filter((c) => c.op === op); const go = (hash) => page.run((h) => { location.hash = h; }, hash);
  const ended = () => JSON.parse(of('W04').at(-1).answer).data.results;
  /** 새 사람으로 로그인한다. 앞 시험의 레슨과 업무가 섞이지 않는다. */
  const signIn = async (login = 'ok') => {
    await page.go(`${live.origin}/login/`); await page.run(() => sessionStorage.clear()); await page.go('about:blank'); await page.send('Network.clearBrowserCookies'); await live.set({ sub: `live-${crypto.randomUUID()}`, supported: true });
    await page.go(`${live.origin}/login/`); await press('Google로 로그인'); await shows(/첫 레슨 작성하기/); ({ ids } = await live.set({ login: Object.fromEntries(['크몽', '프람피', '숨고'].map((n) => [n, login])), fault: { 크몽: null, 프람피: null, 숨고: null } })); keep(); live.calls.length = 0; page.errors.length = 0;
  };
  const newLesson = async (title) => { await go('#/lessons/new'); await write('lesson.title', title); await press('저장'); await until('L01', async () => of('L01').at(-1)?.status === 201); await until('주소', () => page.run(() => /#\/lessons\/[0-9a-f-]{36}$/.test(location.hash))); };
  const consent = async () => { await go('#/settings'); await until('스위치', () => page.run(() => { const s = document.querySelector('.switch'); s.click(); return true; })); await press('동의하고 켜기'); await until('A05', async () => of('A05').at(-1)?.status === 200); await until('창 닫힘', () => page.run(() => !document.querySelector('dialog'))); };
  const prepare = async (...names) => { await press('등록할 플랫폼 고르기'); await shows(/플랫폼/); for (const n of names) await tick(`${n} 고르기`); await press(`${names.length}곳 준비 검사`); await until('W01', async () => of('W01').at(-1)?.status === 200); };
  const approve = async (label) => { await tick('대상, 내용, 실행 효과를 확인했습니다'); await press(label); };

  test('전체 흐름: 로그인, 작성, 등록, 결과, 조회, 불러오기, 로그아웃', async () => {
    await signIn(); await newLesson('실제 연동 레슨'); const hash = await page.run(() => location.hash); await consent(); await go(hash); await prepare('크몽', '숨고'); await shows(/서비스 제목\s*실제 연동 레슨/); await approve('크몽·숨고 2곳에 등록 승인'); await heading(/결과 확인/);
    assert.deepEqual(ended().map((r) => [r.external_effect, r.applied_update]), [['confirmed', 'confirmed'], ['confirmed', 'confirmed']]); assert.equal(of('W03').length, 1);
    await live.set({ listing: ['프람피', '플랫폼에만 있는 레슨'] }); await go(`#/platforms/${ids['프람피']}`); await press('로그인 요청'); await shows(/플랫폼에만 있는 레슨/, 15_000); await tick('플랫폼에만 있는 레슨'); await press('선택한 1건 불러오기'); await until('I01', async () => of('I01').at(-1)?.status === 202); await until('불러오기 결과', async () => ended()[0].result === 'confirmed', 15_000);
    await go('#/lessons'); await shows(/플랫폼에만 있는 레슨/); await go('#/settings'); await press('로그아웃'); await until('A04', async () => of('A04').at(-1)?.status === 200); await until('로그인 화면', () => page.run(() => location.pathname === '/login/')); assert.deepEqual(page.errors, []); assert.equal(await page.run(() => sessionStorage.length), 0);
  });
  test('저장 왕복: 임시저장, 최신본, 두 창 충돌, 삭제', async () => {
    await signIn(); await newLesson('왕복 레슨'); await write('lesson.notice', '공지'); await press('임시저장'); await until('L04', async () => of('L04').at(-1)?.status === 200); await write('lesson.summary', '요약'); await press('저장'); await until('L05', async () => of('L05').at(-1)?.status === 200);
    const { id, csrf } = await page.run(() => ({ id: location.hash.split('/').at(-1), csrf: decodeURIComponent(/XSRF-TOKEN=([^;]+)/.exec(document.cookie)[1]) })); assert.equal(await page.run((i, c) => fetch(`/lessons/${i}/latest`, { method: 'PUT', headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': c }, body: JSON.stringify({ content: { lesson: { title: '다른 창' } }, materials: [] }) }).then((r) => r.status), id, csrf), 200);
    const before = of('L05').length; await write('lesson.title', '내 제목'); await press('저장'); await shows(/다른 창/); assert.equal(of('L05').length, before, '비교하기 전에는 쓰지 않는다'); await press('내 내용으로 저장'); await until('저장', async () => of('L05').length === before + 1); await until('창 닫힘', () => page.run(() => !document.querySelector('dialog')));
    await press('내부 레슨 삭제'); await press('레슨 삭제'); await until('L06', async () => of('L06').at(-1)?.status === 200); assert.deepEqual(page.errors, []);
  });
  test('사진: 허가, 저장소, 연결, 다시 읽기. 연결한 레슨은 등록되지 않는다', async () => {
    await signIn(); await newLesson('사진 레슨'); await page.run(async () => { const c = document.createElement('canvas'); c.width = 4; c.height = 4; c.getContext('2d').fillRect(0, 0, 4, 4); const blob = await new Promise((r) => { c.toBlob(r, 'image/png'); }); const d = new DataTransfer(); d.items.add(new File([blob], '사진.png', { type: 'image/png' })); const input = document.querySelector('input[type=file]'); input.files = d.files; input.dispatchEvent(new Event('change')); });
    await until('업로드', () => page.run(() => document.querySelector('.file-list').textContent.includes('업로드 완료'))); await press('저장'); await until('L05', async () => of('L05').at(-1)?.status === 200); assert.equal(JSON.parse(of('L05').at(-1).body).materials.length, 1);
    await consent(); await page.run(() => history.back()); await prepare('크몽'); const [target] = JSON.parse(of('W01').at(-1).answer).data.targets; assert.equal(target.executable, false); assert.deepEqual(target.errors.map((e) => e.code), ['MATERIALS_NOT_SUPPORTED']);
    await shows(/자동 등록 불가/); await press('직접 등록용 작성안 열기'); await shows(/크몽 직접 등록용 작성안/); assert.equal(of('W03').length, 0); assert.deepEqual((await live.set({})).effects.filter(([, url]) => /사진/.test(url)), []);
  });
  test('유튜브 주소: 임시저장과 저장에 연결하고 다시 읽는다. 연결한 레슨은 등록되지 않고, 연결을 풀어도 자료는 남는다', async () => {
    const url = 'https://www.youtube.com/watch?v=abcdefghijk'; const openFiles = () => until('사진·자료', () => page.run(() => { const s = document.querySelectorAll('.ed-section')[3]; if (!s) return false; s.open = true; return true; }));
    const stored = () => page.run((i) => fetch(`/lessons/${i}`).then((r) => r.json()).then((r) => r.data.materials), id); await signIn(); await newLesson('유튜브 레슨'); const id = await page.run(() => location.hash.split('/').at(-1));
    await openFiles(); await until('주소 칸', () => page.run(() => { const e = document.querySelector('#video-url'); e.focus(); return document.activeElement === e; })); await page.send('Input.insertText', { text: 'https://youtu.be/abcdefghijk?si=x' }); await press('영상 추가');
    await press('임시저장'); await until('L04', async () => of('L04').at(-1)?.status === 200); assert.deepEqual(await stored(), [{ url, targets: ['/draft/lesson'] }]); await until('저장 버튼', () => page.run(() => [...document.querySelectorAll('.app-foot button')].some((b) => b.textContent === '저장' && !b.disabled)));
    await press('저장'); await until('L05', async () => of('L05').at(-1)?.status === 200); const [saved, ...rest] = await stored(); assert.deepEqual([saved.url, [...saved.targets].sort(), rest], [url, ['/draft/lesson', '/latest/lesson'], []]); assert.equal(of('F01').length, 0);
    await page.go(`${live.origin}/?r#/lessons/${id}`); await openFiles(); await shows(/유튜브 영상 abcdefghijk/); await prepare('크몽'); const [target] = JSON.parse(of('W01').at(-1).answer).data.targets; assert.equal(target.executable, false); assert.deepEqual(target.errors.map((e) => e.code), ['MATERIALS_NOT_SUPPORTED']); await shows(/자동 등록 불가/);
    await go(`#/lessons/${id}`); await openFiles(); await press('유튜브 영상 abcdefghijk 미리보기'); await press('연결 해제'); await press('저장'); await until('해제', async () => JSON.stringify(await stored()) === JSON.stringify([{ url, targets: ['/draft/lesson'] }])); const before = of('W01').length; await press('등록할 플랫폼 고르기'); await press('1곳 준비 검사'); await until('다시 준비', async () => of('W01').length > before && of('W01').at(-1).status === 200); assert.equal(JSON.parse(of('W01').at(-1).answer).data.targets[0].executable, true); assert.deepEqual(page.errors, []);
  });
  test('플랫폼 로그인: 창을 열고, 로그인되면 스스로 닫히며 결과로 간다', async () => {
    await signIn('login_required'); await newLesson('로그인 레슨'); await consent(); await page.run(() => history.back()); await prepare('크몽'); await approve('크몽 1곳에 등록 승인'); await press('크몽 로그인 열기'); await until('로그인 화면', () => page.run(() => /모의 플랫폼 로그인/.test(document.querySelector('iframe').contentDocument.body.innerText)));
    assert.doesNotMatch(await page.run(() => JSON.stringify({ ...sessionStorage, ...localStorage })), /viewer/); await live.set({ login: { 크몽: 'ok' } }); await heading(/결과 확인/); await until('창 닫힘', () => page.run(() => !document.querySelector('dialog, iframe'))); assert.equal(ended()[0].external_effect, 'confirmed'); assert.deepEqual(page.errors, []);
  });
  test('외부 반영 중인 레슨은 서버가 삭제를 거절하고(409), 화면은 그 업무로 가는 링크를 보인다', async () => {
    await signIn(); await newLesson('삭제 거절 레슨'); const lesson = await page.run(() => location.hash); await prepare('크몽');
    try {
      await live.set({ held: true }); await approve('크몽 1곳에 등록 승인'); await until('외부 반영 시작', async () => (await live.set({})).executing); const work = await page.run(() => location.hash); await go(lesson); await press('내부 레슨 삭제'); await until('확인 창', () => page.run(() => Boolean(document.querySelector('dialog:modal')))); await press('레슨 삭제');
      await until('L06', async () => of('L06').at(-1)?.status === 409); await shows(/끝난 다음 변경해 주세요/); assert.equal(await page.run(() => document.querySelector('dialog .modal__status a').getAttribute('href')), work); await press('업무 진행 상태 보기'); await shows(/차례대로 처리하고 있습니다/); assert.equal(await page.run(() => location.hash), work);
    } finally { await live.set({ held: false }); }
    await heading(/결과 확인/); assert.equal(ended()[0].external_effect, 'confirmed'); assert.equal(of('W03').length, 1); assert.deepEqual(page.errors.filter((e) => !/409/.test(e)), []);
  });
  test('장애: 응답 유실은 같은 업무를 찾고, 결과 불명에는 다시 준비가 없다', async () => {
    await signIn(); await newLesson('장애 레슨'); await consent(); await page.run(() => history.back()); await prepare('크몽'); live.drop('W03'); await approve('크몽 1곳에 등록 승인'); await shows(/처리됐는지 확인하지 못했습니다/); assert.equal(of('W03').length, 1); await press('현재 상태 확인'); await heading(/결과 확인/); const [a, b] = of('W03').map((c) => JSON.parse(c.answer).data.work_id); assert.equal(a, b);
    await newLesson('불명 레슨'); await live.set({ fault: { 크몽: 'lose_response' } }); await prepare('크몽'); await approve('크몽 1곳에 등록 승인'); await heading(/결과 확인/); assert.equal(ended()[0].external_effect, 'unknown'); assert.equal(await page.run(() => [...document.querySelectorAll('button, a')].filter((e) => /다시 준비/.test(e.textContent)).length), 0);
  });
  test('보관에 동의하지 않아도 등록된다(D-1)', async () => {
    await signIn(); await newLesson('동의 없는 레슨'); await prepare('크몽'); await approve('크몽 1곳에 등록 승인'); await heading(/결과 확인/); const [r] = ended(); assert.deepEqual([r.external_effect, r.applied_update], ['confirmed', 'confirmed']); assert.deepEqual(page.errors, []);
  });
  test('빠진 값과 지원 확인 전: 서버의 lesson_path로 그 칸을 연다', async () => {
    await signIn(); await go('#/lessons/new'); await write('lesson.summary', '제목 없음'); await press('저장'); await until('L01', async () => of('L01').at(-1)?.status === 201); await until('주소', () => page.run(() => /#\/lessons\/[0-9a-f-]{36}$/.test(location.hash))); await prepare('크몽'); await press('보완하기'); await until('제목 칸', () => page.run(() => document.activeElement.closest('[data-field]')?.dataset.field === 'lesson.title'));
    await live.set({ supported: false }); await go('#/platforms'); await go('#/lessons'); await sleep(300); await newLesson('지원 전'); await press('등록할 플랫폼 고르기'); await shows(/지원 여부 확인 전/); assert.deepEqual(page.errors, []);
  });
  test('탈퇴: 같은 사람이 다시 로그인하면 폐기된 계정으로 안내한다', async () => { await signIn(); await go('#/settings'); await press('계정 탈퇴'); await press('계정 탈퇴'); await until('A03', async () => of('A03').at(-1)?.status === 200); await until('로그인 화면', () => page.run(() => location.pathname === '/login/')); await press('Google로 로그인'); await until('폐기 안내', async () => /error=ACCOUNT_RETIRED/.test(await page.run(() => location.search))); });
  test('만료 뒤 로그인하면 앞의 입력이 남지 않고, 그 사람의 저장된 레슨을 서버에서 읽는다', async () => {
    for (const same of [true, false]) {
      await signIn(); await newLesson('앞 사람 레슨'); await write('lesson.title', '쓰던 제목'); await page.send('Network.clearBrowserCookies'); await press('저장'); await until('로그인 화면', () => page.run(() => /state=auth/.test(location.search)));
      if (!same) await live.set({ sub: `live-${crypto.randomUUID()}` }); await press('Google로 로그인'); await until('첫 화면', () => page.run(() => Boolean(document.querySelector('.ob, .lesson-list'))));
      const body = await page.run(() => document.body.innerText); assert.equal(await page.run(() => sessionStorage.length), 0); assert.doesNotMatch(body, /쓰던 제목/); assert.equal(/앞 사람 레슨/.test(body), same);
    }
  });
  test('탈퇴 응답을 잃은 뒤 다른 사람으로 로그인하면 탈퇴 결과를 판정하지 않는다', async () => {
    await signIn(); await newLesson('탈퇴할 사람'); await go('#/settings'); live.drop('A03'); await press('계정 탈퇴'); await press('계정 탈퇴'); await until('확인 못함', () => page.run(() => /state=retire-unknown/.test(location.search))); await live.set({ sub: `live-${crypto.randomUUID()}` }); await press('Google로 로그인');
    await until('첫 화면', () => page.run(() => Boolean(document.querySelector('.ob, .lesson-list')))); assert.doesNotMatch(await page.run(() => document.body.innerText), /탈퇴되지 않았습니다|탈퇴가 처리/);
  });
  test('I7 사용처: 고른 곳은 저장 요청에 싣지 않고, 서버는 주소와 연결만 받아 저장한다', async () => {
    const files = () => until('사진·자료', () => page.run(() => { const s = document.querySelectorAll('.ed-section')[3]; if (!s) return false; s.open = true; return true; })); const chips = () => page.run(() => [...document.querySelectorAll('.file-row__use .ui-chip')].map((e) => e.textContent));
    const url = 'https://www.youtube.com/watch?v=abcdefghijk'; const name = '유튜브 영상 abcdefghijk'; await signIn(); await newLesson('사용처 레슨'); const id = await page.run(() => location.hash.split('/').at(-1)); await files(); await until('주소 칸', () => page.run(() => { const e = document.querySelector('#video-url'); e.focus(); return document.activeElement === e; })); await page.send('Input.insertText', { text: url }); await press('영상 추가');
    await press(`${name} 사용처 고르기`); await until('고르기', () => page.run(() => { const o = [...document.querySelectorAll('dialog .option')].find((x) => x.querySelector('strong').textContent === '뮬 본문'); if (!o) return false; o.querySelector('input').click(); return true; })); await press('사용처 정하기'); await until('칩', async () => (await chips()).join() === '뮬 본문');
    await press('저장'); await until('L05', async () => of('L05').at(-1)?.status === 200); assert.deepEqual(JSON.parse(of('L05').at(-1).body).materials, [{ url, targets: ['/latest/lesson'] }]); assert.deepEqual((await page.run((i) => fetch(`/lessons/${i}`).then((r) => r.json()), id)).data.materials.map((m) => Object.keys(m).sort()), [['targets', 'url']]);
    assert.deepEqual(await chips(), ['뮬 본문']); await page.go('about:blank'); await page.go(`${live.origin}/#/lessons/${id}`); await files(); await shows(/사용처는 아직 저장되지 않습니다/); await shows(/유튜브 영상 abcdefghijk/); assert.deepEqual(await chips(), [], '다시 열면 남지 않는다'); assert.deepEqual(page.errors, []);
  });
  test('I7 진행 중인 업무 안내: 레슨 화면에서 서버의 상태를 보이고, 끝나면 치우고 결과로 간다', async () => {
    const box = () => page.run(() => document.querySelector('.works-now:not([hidden])')?.innerText ?? ''); await signIn(); await newLesson('진행 안내 레슨'); await go('#/lessons'); await until('목록', () => page.run(() => Boolean(document.querySelector('.lesson-list')))); assert.equal(await box(), ''); assert.equal(of('W04').length, 0);
    await go(`#/lessons/${JSON.parse(of('L01').at(-1).answer).data.lesson_id}`); await prepare('크몽'); let work;
    try { await live.set({ held: true }); await approve('크몽 1곳에 등록 승인'); await until('외부 반영 시작', async () => (await live.set({})).executing); work = await page.run(() => location.hash); await go('#/lessons'); await until('안내', async () => /진행 중인 업무 1건[\s\S]*진행 안내 레슨[\s\S]*크몽에 등록[\s\S]*실행 중/.test(await box())); assert.equal(await page.run(() => document.querySelector('.works-now a').getAttribute('href')), work); } finally { await live.set({ held: false }); }
    await until('줄 치움', async () => (await box()) === '', 15_000); await shows(/업무가 끝났습니다/); await press('진행 중 업무 1'); await heading(/결과 확인/); assert.equal(await page.run(() => location.hash), work); assert.equal(ended()[0].external_effect, 'confirmed'); assert.equal(of('W03').length, 1); assert.deepEqual(page.errors, []);
  });
  test('I7 진행 중인 업무 안내: 로그인을 기다리는 업무는 이어서 하기로 돌아간다', async () => {
    await signIn('login_required'); await newLesson('이어서 할 레슨'); await prepare('크몽'); await approve('크몽 1곳에 등록 승인'); await until('로그인 요청', () => page.run(() => [...document.querySelectorAll('button')].some((b) => b.textContent.trim() === '크몽 로그인 열기'))); const work = await page.run(() => location.hash);
    try { await go('#/lessons'); await shows(/크몽 로그인 필요/); await until('이어서 하기', () => page.run(() => { const a = document.querySelector('.works-now a'); if (a?.textContent !== '이어서 하기') return false; a.click(); return true; })); await until('업무 화면', () => page.run((h) => location.hash === h, work)); await shows(/크몽 로그인 열기/); } finally { await live.set({ login: { 크몽: 'ok' } }); }
    await press('크몽 로그인 열기'); await heading(/결과 확인/); assert.equal(ended()[0].external_effect, 'confirmed'); assert.deepEqual(page.errors, []);
  });
  test('I7 약관 링크와 화면 밝기: 두 문서와 실제 로그인·로그아웃을 지나도 이어지고 서버로 보내지 않는다', async () => {
    const links = () => page.run(() => [...document.querySelectorAll('.policy-links a')].map((a) => [a.href, a.target])); const look = () => page.run(() => document.documentElement.dataset.theme); const both = [[SAMPLE_POLICY.terms, '_blank'], [SAMPLE_POLICY.privacy, '_blank']]; await signIn(); await go('#/settings'); await until('밝기', () => page.run(() => Boolean(document.querySelector('.app-bar .app-theme')))); assert.deepEqual(await links(), [], '주소를 받기 전');
    try {
      live.scene.policy = SAMPLE_POLICY; await page.go('about:blank'); await page.go(`${live.origin}/#/settings`); await page.run(() => { const e = document.querySelector('.app-theme'); for (let i = 0; i < 3 && e.dataset.mode !== 'dark'; i++) e.click(); }); assert.equal(await look(), 'dark'); assert.deepEqual(await links(), both);
      await press('로그아웃'); await until('A04', async () => of('A04').at(-1)?.status === 200); await until('로그인 화면', () => page.run(() => location.pathname === '/login/' && Boolean(document.querySelector('.login')))); assert.equal(await look(), 'dark'); assert.deepEqual(await links(), both); await press('Google로 로그인'); await shows(/첫 레슨 작성하기/); assert.equal(await look(), 'dark');
      assert.doesNotMatch(JSON.stringify(live.calls.map((c) => c.body)), /theme|dark/); assert.deepEqual(page.errors, []);
    } finally { live.scene.policy = null; await page.run(() => localStorage.removeItem('cju.theme')); }
  });
  test('서비스 이용 안내 A02/A05: 현재 상태 확인과 응답 유실 처리', async () => {
    await signIn(); await go('#/settings'); await until('안내 링크', () => page.run(() => Boolean(document.querySelector('#service-policy-link'))));
    assert.equal(await page.run(() => document.querySelectorAll('.switch').length), 1);
    const background = () => page.run(() => document.querySelector('[aria-labelledby="keep-title"]')?.getAttribute('aria-checked'));
    await press('서비스 이용 안내'); await shows(/미동의/);
    assert.equal(await background(), 'false');
    await press('안내 확인 및 동의'); await until('안내 닫힘', () => page.run(() => !document.querySelector('dialog:modal')));
    assert.deepEqual(JSON.parse(of('A05').at(-1).body), { ai_data_transfer: { allowed: true, policy_version: 'ai-test-v1' } });
    assert.equal(await background(), 'false');
    await page.go('about:blank'); await page.go(`${live.origin}/#/settings`);
    await press('서비스 이용 안내'); await shows(/확인: 완료/);
    live.drop('A05'); await press('데이터 처리 동의 철회'); await shows(/변경 결과를 확인하지 못했습니다/);
    await press('현재 상태 확인'); await shows(/미동의/);
    assert.equal(await background(), 'false');
    assert.equal(of('A05').length, 2, 'no duplicate consent mutation on response loss');
  });
  after(() => { keep(); console.log(`# 요청별 가장 긴 서버 처리 시간(ms): ${JSON.stringify(Object.fromEntries(slow))}`); });
});

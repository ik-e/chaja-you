// 계획안 v0.8의 화면 그림을 캡처한다. 같은 폴더의 to-be.patch를 적용한 저장소 사본에서만 돌린다(제품에 적용하지 않는다).
// 실행: 저장소 루트에서 WIDTH=1440 OUT=<PNG를 둘 폴더> node --test <이 파일>  (WIDTH=360도 같다). PART=0/2처럼 나눠 동시에 돌리거나 ONLY=이름으로 고를 수 있다.
import assert from 'node:assert/strict';
import { mkdirSync, writeFileSync } from 'node:fs';
import test from 'node:test';
const S = new URL('../../../../../../product/lesson-registration-next/frontend/tests/support/', import.meta.url);
const { scenes } = await import(new URL('scenes.mjs', S)); const { workSuite, workLessons } = await import(new URL('work-suite.mjs', S));
const { FULL, SUPPORTED, lesson, materialAt, sampleLessons, sampleListings, uuid } = await import(new URL('sample-lessons.mjs', S));

const WIDTH = Number(process.env.WIDTH ?? 1440); const OUT = process.env.OUT; const size = WIDTH >= 860 ? [WIDTH, 900] : [WIDTH, 740];
if (!OUT) throw new Error('OUT이 필요합니다.'); mkdirSync(OUT, { recursive: true });
// 시험용 예시에는 지원 대상에서 뺀 탈잉이 있어 프람피로 바꿔 보인다.
const NAMES = ['크몽', '프람피', '숨고', '뮬', '힙합LE', '힙합플레이야'];
const swap = (v) => (typeof v === 'string' ? v.replaceAll('탈잉', '프람피') : v);
const swapAll = (v) => (v && typeof v === 'object' ? JSON.parse(swap(JSON.stringify(v))) : v);

workSuite(`화면 캡처 ${WIDTH}`, (t, raw) => {
  const k = { ...raw }; for (const n of ['press', 'approve', 'prepare', 'pick', 'step', 'tick']) k[n] = (...a) => raw[n](...a.map(swap));
  k.start = (hash, more = {}) => raw.start(hash, { ...more, lessons: swapAll(more.lessons) ?? 0 });
  k.open = (n, more = {}) => raw.open(n, { ...more, lessons: swapAll(more.lessons ?? workLessons()) });
  const { page } = k; const all = scenes(t, k); const dialog = () => k.seen('dialog:modal'); const inDialog = (p) => k.shows('dialog', p);
  const TITLE = '[data-field="lesson.title"] input';
  const at = async (hash, wait, lessons = sampleLessons()) => { await k.start('#/settings', { lessons, size }); k.works().listings = sampleListings(); await k.go(hash); await k.seen(wait); };
  const edit = async (n = 2) => { await at(`#/lessons/${uuid(n)}`, '.ed-section'); await k.type(TITLE, '재즈 피아노 입문 (고침)'); };
  const login = async (q = '') => { await k.start('', { login: false, size }); await page.go(`${t.server.origin}/login${q}`); await k.seen('.login'); await k.seen('.login__google button'); };
  const card = (label) => page.run((l) => { [...document.querySelectorAll('.listing button')].find((b) => b.textContent.trim() === l).click(); }, label);
  const remove = async () => { await k.start('#/platforms/1', { lessons: [workLessons()[2]], size }); await k.seen('.listing'); await card('외부 등록물 삭제'); await k.seen('.targets'); await k.press('1곳 준비 검사', '.app-foot'); await k.heading(/확인하고 승인/); };
  const pickTwo = async () => {
    await all['조회 결과'](size); await k.seen('.pick'); for (const n of [1, 2]) await page.click(`.pick tbody tr:nth-child(${n}) input`);
    await page.run((v) => { const s = document.querySelector('.pick tbody tr:nth-child(2) select'); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }, uuid(2)); await k.press('선택한 2건 불러오기'); await dialog();
  };
  const PHOTOS = [901, 902].map((n) => ({ url: materialAt(n), targets: ['/latest/lesson', '/draft/lesson'] }));
  const withPhotos = () => sampleLessons().map((l) => (l.lesson_id === uuid(1) ? { ...l, materials: PHOTOS } : l));
  const dark = async () => { await page.run(() => { document.documentElement.dataset.theme = 'dark'; }); await page.run(() => new Promise((r) => { setTimeout(r, 400); })); assert.deepEqual(await k.lowContrast(), []); };
  const media = async () => { await at(`#/lessons/${uuid(1)}`, '.ed-section', withPhotos()); await page.run(() => { document.querySelectorAll('.ed-section').forEach((s, i) => { s.open = i === 3; }); }); await k.type('#video-url', 'https://youtu.be/abcdefghijk'); await k.press('영상 추가'); await k.seen('.file-row:nth-child(3)'); };
  const pickVideo = async () => { await k.press('유튜브 영상 abcdefghijk 사용처 고르기'); await dialog(); await page.run(() => [...document.querySelectorAll('dialog[open] input:not(:disabled)')].slice(0, 3).forEach((i) => i.click())); await k.press('사용처 정하기', 'dialog'); await k.until('닫힘', async () => (await k.count('dialog')) === 0); };
  const own = {
    로그인: () => login(), '로그인 실패': () => login('?error=INVALID_GOOGLE_PROOF'), '로그아웃 확인 못 함': () => login('?state=logout-unknown'),
    '레슨 목록': () => at('#/lessons', '.lesson-list'), '새 레슨': () => at('#/lessons/new', '.ed-section'),
    '모든 구역 펼침': async () => { await at(`#/lessons/${uuid(1)}`, '.ed-section'); await page.run(() => document.querySelectorAll('.ed-section, .ed-section details').forEach((d) => { d.open = true; })); },
    '화면 가이드': async () => { await at('#/platforms/1', '.listing'); if (WIDTH < 860) { await page.click('.app-guide'); await dialog(); } },
    '사진·자료와 함께 승인': async () => { await k.open(2, { size, lessons: [lesson(2, { latest: FULL, materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); await k.prepare('프람피'); },
    '삭제 거절': async () => { await all['실행 중'](size); await k.go(`#/lessons/${uuid(1)}`); await k.seen('.ed-section'); await k.press('레슨 삭제'); await dialog(); t.server.fail('L06', 'before', 'CONFLICT'); await k.press('레슨 삭제', 'dialog'); await k.seen('dialog a[href^="#/works/"]'); },
    '구역 3·4': async () => { await at(`#/lessons/${uuid(1)}`, '.ed-section'); await page.run(() => document.querySelectorAll('.ed-section').forEach((d, i) => { d.open = i >= 2; })); },
    '사진·자료와 사용처': async () => { await media(); await pickVideo(); },
    '사진 사용처 고르기': async () => { await media(); await k.press('수업 공간.webp 사용처 고르기'); await dialog(); },
    '영상 사용처 고르기': async () => { await media(); await pickVideo(); await k.press('유튜브 영상 abcdefghijk 사용처 고르기'); await dialog(); },
    ...(WIDTH >= 860 ? {} : { '휴대폰 로그인 창 640': () => all['로그인 창']([WIDTH, 640]), '휴대폰 로그인 창 800': () => all['로그인 창']([WIDTH, 800]) }),
    '어두운 레슨 편집': async () => { await at(`#/lessons/${uuid(1)}`, '.ed-section'); await dark(); },
    '어두운 확인하고 승인': async () => { await all['확인하고 승인'](size); await dark(); },
    '어두운 계정': async () => { await at('#/settings', '.ui-card'); await dark(); },
    '저장 충돌': async () => { await edit(); k.row(2).latest = { lesson: { title: '다른 창에서 고친 제목', summary: '재즈가 처음인 분' } }; await k.press('저장'); await inDialog(/어떤 내용으로 저장할까요/); },
    '저장 전 나가기': async () => { await edit(); if (WIDTH < 860) await page.click('.app-back'); else await k.press('플랫폼', '.app-bar'); await dialog(); },
    '처리 여부 확인': async () => { await edit(); t.server.fail('L05', 'after', 'drop'); await k.press('저장'); await inDialog(/처리됐는지/); },
    '화면 여는 중': async () => { await k.start('#/settings', { lessons: sampleLessons(), size }); t.server.fail('L02', 'before', 'hang'); await k.go('#/platforms/1'); await k.seen('.skeleton'); },
    '보완 필요': async () => { await k.open(2, { size }); k.works().prep.missing = { 2: [{ field_id: 'f1', label: '공지', required: true, lesson_path: '/latest/lesson/notice' }] }; await k.prepare('프람피', '숨고'); },
    '수정 검토': async () => { await k.start('#/platforms/1', { lessons: workLessons(), size }); await k.seen('.listing'); await card('수정'); await k.seen('.targets'); await k.press('1곳 준비 검사', '.app-foot'); await k.heading(/확인하고 승인/); },
    '외부 삭제 검토': remove, '외부 삭제 승인': async () => { await remove(); await k.press('외부 등록물 삭제', '.app-foot'); await dialog(); },
    '불러오기 확인': pickTwo, '불러온 결과': async () => { await pickTwo(); await k.press('불러오기', 'dialog'); await k.main(/기존 레슨에 연결했습니다/); },
    '강조색 바꾸기': async () => { await at('#/platforms/1', '.listing'); await page.click('.fab'); await k.seen('.accent'); },
  };
  const [part, parts] = (process.env.PART ?? '0/1').split('/').map(Number); const only = process.env.ONLY && new RegExp(process.env.ONLY);
  for (const [name, open] of Object.entries({ ...all, ...own }).filter(([n]) => n !== '자동 등록 불가').filter(([n], i) => (only ? only.test(n) : i % parts === part))) test(name, async () => {
    t.server.state.platforms = NAMES.map((n, i) => ({ platform_id: i + 1, name: n, operations: { ...SUPPORTED } }));
    await page.send('Emulation.setScrollbarsHidden', { hidden: true }); await open(size); await page.run(() => document.fonts.ready.then(() => true));
    // 잘린 곳 없이 보이게 화면 높이를 내용만큼 늘린다. 창이 떠 있으면 창 안의 내용이 다 들어갈 만큼만 늘린다.
    const fixed = name.startsWith('휴대폰 로그인 창');
    const height = await page.run((keep) => { if (keep) return innerHeight; const d = [...document.querySelectorAll('dialog:modal')].at(-1); if (!d) return Math.max(innerHeight, document.documentElement.scrollHeight); const more = [d, ...d.querySelectorAll('*')].filter((e) => /auto|scroll/.test(getComputedStyle(e).overflowY)).reduce((n, e) => n + e.scrollHeight - e.clientHeight, 0); return innerHeight + (more > 0 ? more + 40 : 0); }, fixed);
    const scale = WIDTH < 860 ? Math.min(2, 16000 / height) : 1;
    await page.send('Emulation.setDeviceMetricsOverride', { width: WIDTH, height, deviceScaleFactor: scale, mobile: false }); await page.run(() => { scrollTo(0, 0); return new Promise((r) => { setTimeout(r, 250); }); });
    assert.doesNotMatch(await k.text('body'), /탈잉/); assert.equal(await page.run(() => document.documentElement.scrollWidth <= innerWidth), true, '가로로 넘침'); assert.deepEqual(page.errors.filter((e) => !e.startsWith('Failed to load resource')), []); /* 일부러 끊은 응답은 오류로 세지 않는다 */
    const file = name.replace(/[^가-힣0-9A-Za-z]+/g, '-').replace(/^-|-$/g, ''); writeFileSync(`${OUT}/${file}.png`, await page.shot());
  });
});

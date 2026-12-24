// 12/24 회의에서 정한 방향대로 달라지는 화면만 캡처한다. 같은 폴더의 to-be.patch를 적용한 저장소 사본에서만 돌린다(제품에 적용하지 않는다).
// 실행: 저장소 루트에서 WIDTH=1440 OUT=<PNG를 둘 폴더> node --test <이 파일>  (WIDTH=360도 같다). ONLY=이름으로 고를 수 있다.
import assert from 'node:assert/strict';
import { mkdirSync, writeFileSync } from 'node:fs';
import test from 'node:test';
const S = new URL('../../../../../../product/lesson-registration-next/frontend/tests/support/', import.meta.url);
const { scenes } = await import(new URL('scenes.mjs', S)); const { workSuite, workLessons } = await import(new URL('work-suite.mjs', S));
const { FULL, SUPPORTED, lesson, materialAt, sampleLessons, sampleListings, uuid } = await import(new URL('sample-lessons.mjs', S));

const WIDTH = Number(process.env.WIDTH ?? 1440); const OUT = process.env.OUT; const WIDE = WIDTH >= 860; const size = WIDE ? [WIDTH, 900] : [WIDTH, 740];
if (!OUT) throw new Error('OUT이 필요합니다.'); mkdirSync(OUT, { recursive: true });
// 시험용 예시에는 지원 대상에서 뺀 탈잉이 있어 프람피로 바꿔 보인다.
const NAMES = ['크몽', '프람피', '숨고', '뮬', '힙합LE', '힙합플레이야'];
const swap = (v) => (typeof v === 'string' ? v.replaceAll('탈잉', '프람피') : v);
const swapAll = (v) => (v && typeof v === 'object' ? JSON.parse(swap(JSON.stringify(v))) : v);
const PHOTOS = [901, 902].map((n) => ({ url: materialAt(n), targets: ['/latest/lesson', '/draft/lesson'] }));

workSuite(`달라지는 화면 ${WIDTH}`, (t, raw) => {
  const k = { ...raw }; for (const n of ['press', 'approve', 'prepare', 'pick', 'step', 'tick']) k[n] = (...a) => raw[n](...a.map(swap));
  k.start = (hash, more = {}) => raw.start(hash, { ...more, lessons: swapAll(more.lessons) ?? 0 });
  k.open = (n, more = {}) => raw.open(n, { ...more, lessons: swapAll(more.lessons ?? workLessons()) });
  const { page } = k; const all = scenes(t, k); const dialog = () => k.seen('dialog:modal');
  const withPhotos = () => sampleLessons().map((l) => (l.lesson_id === uuid(1) ? { ...l, materials: PHOTOS } : l));
  const at = async (hash, wait, lessons = sampleLessons(), s = size) => { await k.start('#/settings', { lessons, size: s }); k.works().listings = sampleListings(); await k.go(hash); await k.seen(wait); };
  const dark = async () => { await page.run(() => { document.documentElement.dataset.theme = 'dark'; }); await page.run(() => new Promise((r) => { setTimeout(r, 400); })); assert.deepEqual(await k.lowContrast(), []); };
  const media = async () => { await at(`#/lessons/${uuid(1)}`, '.ed-section', withPhotos()); await page.run(() => { document.querySelectorAll('.ed-section').forEach((s, i) => { s.open = i === 3; }); }); await k.type('#video-url', 'https://youtu.be/abcdefghijk'); await k.press('영상 추가'); await k.seen('.file-row:nth-child(3)'); };
  const pickVideo = async () => { await k.press('유튜브 영상 abcdefghijk 사용처 고르기'); await dialog(); await page.run(() => [...document.querySelectorAll('dialog[open] input:not(:disabled)')].slice(0, 3).forEach((i) => i.click())); await k.press('사용처 정하기', 'dialog'); await k.until('닫힘', async () => (await k.count('dialog')) === 0); };
  const login = async () => { await k.start('', { login: false, size }); await page.go(`${t.server.origin}/login`); await k.seen('.login'); await k.seen('.login__google button'); };
  const phone = (h) => async () => { await all['로그인 창']([WIDTH, h]); };
  const own = {
    '1-사진·자료와 사용처': async () => { await media(); await pickVideo(); await page.run(() => document.querySelector('.file-list').scrollIntoView({ block: 'center' })); },
    '1-사진 사용처 고르기': async () => { await media(); await k.press('수업 공간.webp 사용처 고르기'); await dialog(); },
    '1-영상 사용처 고르기': async () => { await media(); await pickVideo(); await k.press('유튜브 영상 abcdefghijk 사용처 고르기'); await dialog(); },
    '2-사진·자료와 함께 승인': async () => { await k.open(2, { size, lessons: [lesson(2, { latest: FULL, materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); await k.prepare('프람피'); },
    '3-레슨 화면의 진행 중 업무': () => at('#/lessons', '.lesson-list'),
    '5-로그인': login,
    '5-7-계정': () => at('#/settings', '.ui-card'),
    ...(WIDE ? {} : { '6-휴대폰 로그인 창 (높이 640)': phone(640), '6-휴대폰 로그인 창 (높이 800)': phone(800) }),
    '7-어두운 화면 (레슨 편집)': async () => { await at(`#/lessons/${uuid(1)}`, '.ed-section'); await dark(); },
    '7-어두운 화면 (확인하고 승인)': async () => { await all['확인하고 승인'](size); await dark(); },
    '7-어두운 화면 (계정)': async () => { await at('#/settings', '.ui-card'); await dark(); },
  };
  const only = process.env.ONLY && new RegExp(process.env.ONLY);
  for (const [name, open] of Object.entries(own).filter(([n]) => !only || only.test(n))) test(name, async () => {
    t.server.state.platforms = NAMES.map((n, i) => ({ platform_id: i + 1, name: n, operations: { ...SUPPORTED } }));
    await page.send('Emulation.setScrollbarsHidden', { hidden: true }); await open(size); await page.run(() => document.fonts.ready.then(() => true));
    // 잘린 곳 없이 보이게 화면 높이를 내용만큼 늘린다. 창이 떠 있으면 창 안의 내용이 다 들어갈 만큼만 늘린다. 휴대폰 로그인 창은 기기 높이 그대로 둔다.
    const fixed = name.startsWith('6-');
    const height = await page.run((keep) => { if (keep) return innerHeight; const d = [...document.querySelectorAll('dialog:modal')].at(-1); if (!d) return Math.max(innerHeight, document.documentElement.scrollHeight); const more = [d, ...d.querySelectorAll('*')].filter((e) => /auto|scroll/.test(getComputedStyle(e).overflowY)).reduce((n, e) => n + e.scrollHeight - e.clientHeight, 0); return innerHeight + (more > 0 ? more + 40 : 0); }, fixed);
    await page.send('Emulation.setDeviceMetricsOverride', { width: WIDTH, height, deviceScaleFactor: WIDE ? 1 : 2, mobile: false }); await page.run(() => { scrollTo(0, 0); return new Promise((r) => { setTimeout(r, 250); }); });
    assert.doesNotMatch(await k.text('body'), /탈잉/); assert.equal(await page.run(() => document.documentElement.scrollWidth <= innerWidth), true, '가로로 넘침'); assert.deepEqual(page.errors.filter((e) => !e.startsWith('Failed to load resource')), []); /* 예시 사진 한 장은 파일이 없어 글자로 보인다 */
    // 달라진 곳의 위치를 남겨 번호로 짚는다.
    const marks = await page.run(() => { const top = [...document.querySelectorAll('dialog:modal')].at(-1); return [...document.querySelectorAll('[data-agenda]')].filter((e) => e.checkVisibility() && (!top || top.contains(e))).map((e) => { const r = e.getBoundingClientRect(); return [Number(e.dataset.agenda), r.x, r.y, r.width, r.height].map(Math.round); }); });
    const frame = fixed ? await page.run(() => Math.round(document.querySelector('.login-frame').getBoundingClientRect().height)) : null;
    const file = name.replace(/[^가-힣0-9A-Za-z]+/g, '-').replace(/^-|-$/g, ''); writeFileSync(`${OUT}/${file}.json`, JSON.stringify({ height, marks, frame })); writeFileSync(`${OUT}/${file}.png`, await page.shot());
  });
});

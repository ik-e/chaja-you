import { FULL, SAMPLE_POLICY, SUPPORTED, applied, lesson, materialAt, sampleLessons, sampleListings, short, urlAt, uuid } from './sample-lessons.mjs';

/** 측정 시험이 함께 훑는 화면. 각 장면은 처음부터 다시 연다. */
export function scenes(t, k) {
  const ready = () => { for (const p of t.server.state.platforms) p.operations = { ...SUPPORTED }; };
  const at = (hash, wait, more = {}, hold = null) => async (size) => { ready(); await k.start('#/settings', { lessons: sampleLessons(), size, ...more }); t.server.state.works.listings = sampleListings(); t.server.state.works.hold = hold; await k.go(hash); await k.seen(wait); };
  const edit = at(`#/lessons/${uuid(1)}`, '.ed-section'); const review = async (size) => { await k.open(1, { size }); await k.prepare('탈잉', '숨고'); };
  const sent = (hold, outcomes = {}) => async (size) => { await k.open(1, { size }); t.server.state.works.hold = hold; t.server.state.works.outcomes = outcomes; await k.prepare('탈잉', '숨고'); await k.approve('탈잉·숨고 2곳에 등록 승인'); await k.heading(hold ? /필요 시 로그인/ : /결과 확인/); if(hold==='login') await k.main(/로그인이 필요합니다/); if(hold) await stableControls(); };
  const then = (open, ...more) => async (size) => { await open(size); for (const step of more) await step(); }; const press = (label, inside) => () => k.press(label, inside); const modal = () => k.seen('dialog:modal');
  // A platform lookup may still refresh link/list controls after the result first appears.
  // Start focus/visual measurements only when the displayed controls are stable.
  const stableControls = () => k.page.run(() => new Promise((resolve,reject)=>{
    const controls = () => [...document.querySelectorAll('.platform-list a,.app-main :is(button,a,input,select,textarea,summary),.app-foot :is(button,a)')].filter(e=>e.checkVisibility());
    let prior=controls(), stableSince=performance.now(), began=stableSince;
    const tick=()=>{const next=controls(), now=performance.now();if(next.length!==prior.length||next.some((e,i)=>e!==prior[i])){prior=next;stableSince=now;}
      if(now-stableSince>=350) resolve();else if(now-began>=3000) reject(new Error('platform controls did not settle'));else setTimeout(tick,50);};tick();
  }));
  return {
    '로그인(약관 링크)': async (size) => { await k.start('', { login: false, size, policy: SAMPLE_POLICY }); await k.page.go(`${t.server.origin}/login`); await k.seen('.login__google button'); }, '계정(약관 링크)': at('#/settings', '.policy-links', { policy: SAMPLE_POLICY }),
    '온보딩(로그인 전)': (size) => k.start('', { login: false, size }), '온보딩(첫 사용)': (size) => k.start('', { size }), '빈 레슨': async (size) => { await k.start('#/lessons', { size }); await k.seen('.empty'); },
    '레슨 편집': edit, '반영본 불러오기': then(edit, press('반영본 불러오기'), modal), '유튜브 주소 추가': then(edit, () => k.page.run(() => { const p=document.querySelector('[data-material-purpose="intro_video"]'); for(let n=p;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true; if(p.querySelector('details'))p.querySelector('details').open=true; }), () => k.type('[data-material-purpose="intro_video"] input[type=url]', 'https://youtu.be/abcdefghijk'), press('영상 추가'), () => k.until('유튜브 주소 표시', async () => /유튜브 영상 abcdefghijk/.test(await k.text('[data-material-purpose="intro_video"]')))),
    '기존 사진 입력 위치': then(edit, () => k.seen('[data-material-purpose="cover_image"][data-material-target="/lesson"]')),
    '자료 용도 입력 위치': then(edit, () => k.page.run(() => { document.querySelectorAll('.ed-section').forEach((s,i)=>s.open=i===0); document.querySelectorAll('[data-material-purpose]').forEach(s=>{const inner=s.querySelector('details');if(inner)inner.open=true;}); })),
    '임시저장본만 있음': then(at(`#/lessons/${uuid(3)}`, '.ed-section'), () => k.main(/임시저장본 불러오기/)), '삭제 확인': then(edit, press('내부 레슨 삭제'), modal), 계정: at('#/settings', '.switch'), '보관 동의': then(at('#/settings', '.switch'), () => k.page.click('.switch'), modal), 탈퇴: then(at('#/settings', '.switch'), press('계정 탈퇴'), modal),
    '연결된 등록물': then(at('#/platforms/1', '.listing'), stableControls), '조회 결과': then(at('#/platforms/1', '.pick .listing'), () => k.main(/방금 조회한 결과[\s\S]*재즈 화성학/), stableControls),
    '조회 중': then(at('#/platforms/1', '.skeleton', {}, 'running'), stableControls),
    '조회 로그인 대기': then(at('#/platforms/1', '.platform-login-actions', {}, 'login'), () => k.main(/로그인이 필요/), stableControls),
    '등록할 플랫폼 고르기': (size) => k.open(1, { size }), '확인하고 승인': review, '직접 등록용 작성안': then(async(size)=>{await k.open(1,{size,operation:'UPDATE',lessons:[lesson(1,{latest:FULL,applied:[applied(1,short('크몽판'))],materials:[{url:materialAt(901),targets:['/latest/lesson']}]})]});await k.prepare('크몽');},press('직접 등록용 작성안 열기','.app-foot'),modal),
    '자동 등록 불가': async (size) => { await k.open(2, { size, lessons: [lesson(2, { latest: FULL, materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); await k.prepare('탈잉'); },
    '로그인 대기': sent('login'), '로그인 창': then(sent('login'), press('탈잉 로그인 열기', '.app-foot'), modal), '승인 뒤 다시 보기': then(sent('login'), () => k.step('업무 확정 승인'), () => k.heading(/승인한 내용/)),
    '진행 중인 업무 안내': then(sent('login'), () => k.go('#/lessons'), () => k.shows('.works-now', /로그인 필요/)), '사진·자료와 함께 승인': async (size) => { await k.open(2, { size, lessons: [lesson(2, { latest: FULL, materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); t.server.state.works.prep.files = { 2: '커버 이미지에 사진 1장' }; await k.prepare('탈잉'); },
    '실행 중': sent('running'), '결과(완료·불명)': sent(null, { 3: 'unknown' }), '결과(시작 못 함)': sent(null, { 2: 'late', 3: 'unrecorded' }),
  };
}

/** 서버가 줄 수 있는 모든 글자에 넣어 보는 값 */
export const EVIL = '"><img src=x onerror="window.hacked=1"><script>window.hacked=1</script>';
/** 계약이 허용하는 글자 자리마다 EVIL을 넣은 레슨. 주소에는 계약의 형식 검사를 통과하는 가장 나쁜 값을 넣는다. */
export const evilLesson = () => { let n = 0; const swap = (v, key) => (typeof v === 'string' ? (/^(type|mode|day|start|end|start_month|end_month|price_time_unit|price_group_scope|venue_type|address_visibility)$/.test(key) ? v : `${EVIL}${n += 1}`) : Array.isArray(v) ? v.map((x) => swap(x, key)) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([n, x]) => [n, swap(x, n)])) : v); return lesson(1, { latest: swap(FULL), draft: swap(FULL), applied: [applied(1, short(EVIL))], materials: [{ url: 'https://a.example/"><svg/onload=window.hacked=1>', targets: ['/latest/lesson'] }], observations: [{ platform_id: 1, url: urlAt(1, 1), registration_status: { state: 'present', value: EVIL, observed_at: '2026-12-22T01:20:00Z' }, exposure_status: { state: 'unknown' }, review: { state: 'present', value: EVIL, observed_at: '2026-12-22T01:20:00Z' }, student_requests: { state: 'unknown' }, error: { code: EVIL, message: EVIL }, attempted_at: '2026-12-22T01:20:00Z' }] }); };

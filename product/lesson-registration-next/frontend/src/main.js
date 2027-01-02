import { createApiClient, csrfToken } from './core/api-client.js';
import { loadEntry } from './core/entry.js';
import { tabStore } from './core/prefs.js';
import { lessonIdOf, parseRoute, platformIdOf, workIdOf, membershipIdOf, membershipWorkIdOf } from './core/routes.js';
import { createDesk } from './core/work-desk.js';
import { mountAccent } from './ui/accent-picker.js';
import { lessonsPage } from './ui/pages/lessons.js';
import { loadingPage } from './ui/pages/loading.js';
import { failedPage, waitingPage } from './ui/pages/notice.js';
import { onboardingPage } from './ui/pages/onboarding.js';
import { platformsPage } from './ui/pages/platforms.js';
import { settingsPage } from './ui/pages/settings.js';
import { workRunPage } from './ui/pages/work-run.js';
import { membershipWorkPage } from './ui/pages/membership-work.js';
import { workPage } from './ui/pages/work.js';
import { showWorks } from './ui/shell.js';
import { mountTheme } from './ui/theme.js';
import { createToaster } from './ui/toast.js';
import { createRetentionPrompt } from './ui/overlays/retention.js';

const root = document.getElementById('root');
const client = createApiClient({ releaseId: document.querySelector('meta[name="deployment-release"]')?.content ?? '' });
const toast = createToaster();
const theme = mountTheme();
function refreshWorkLinks(list=desk.works){
  const membership=tabStore.entries('cju.prompie-membership.').flatMap(([key,value])=>{
    try{const p=JSON.parse(value),id=Number(key.split('.').at(-1));if(p?.kind!=='platform-membership'||!Number.isSafeInteger(id)||id<1)return [];return [{href:`#/work/service/${id}`+(Number.isSafeInteger(p.id)?'/'+p.id:'')}];}catch{return [];}
  });
  showWorks([...list,...membership]);
}
const desk = createDesk(tabStore, refreshWorkLinks);
let token = null; // 이 문서를 연 로그인. 로그인할 때마다 바뀌는 값이라 다른 탭에서 새로 로그인했는지 알 수 있다.
let signedIn = false;
let turn = 0;
let membershipPrepared = null;
let current = null;
let section = null; // 지금 보이는 화면이 속한 메뉴
const SECTIONS = { lessons: 'lessons', lesson: 'lessons', 'lesson-new': 'lessons', platforms: 'platforms', platform: 'platforms' };
const PATIENCE = 200; // 이보다 빨리 열리면 자리 표시가 번쩍이기만 하므로 보이지 않는다.

const show = (page) => { current?.dispose?.(); current = page; root.replaceChildren(page.element); document.title = page.title; };
/** 로그인이 끝나면(로그아웃, 만료, 탈퇴) 사용자 상태를 모두 지운다. 메모리의 값은 다른 문서로 옮기면서 사라진다. 화면은 응답을 기다리지 않고 먼저 지운다. */
function leave(query, text = '로그인 화면으로 옮기고 있습니다.') {
  turn += 1; retention.clear(); tabStore.clear(); document.querySelectorAll('dialog').forEach((d) => d.remove()); show(waitingPage(text));
  if (query) location.replace(new URL(`login/?${query}`, document.baseURI));
}
/** 다른 탭에서 새로 로그인하면 쿠키가 바뀐다. 이 문서의 내용이 다른 계정으로 저장되지 않게 상태를 지우고 처음부터 연다. */
const switched = () => { const now = csrfToken(document.cookie); return token !== null && now !== null && now !== token; };
function startOver() { leave(null, '로그인을 다시 확인하고 있습니다.'); history.replaceState(null, '', './'); location.reload(); return new Promise(() => {}); }
const REFUSED = { AUTH_REQUIRED: 'state=auth', ACCOUNT_RETIRED: 'error=ACCOUNT_RETIRED' };
/** 화면 안에서 쓰는 호출. 만료와 폐기는 여기서 로그인 화면으로 보내고, 옮기는 동안 화면이 오류를 그리지 않게 답을 돌려주지 않는다. */
const api = { async call(...args) {
  if (switched()) return startOver();
  const r = await client.call(...args);
  if (switched()) return startOver();
  if (r.ok || !REFUSED[r.code]) { if(args[0]==='W04')retention.observe(Number(args[1]?.params?.work_id),r); return r; }
  leave(REFUSED[r.code]); return new Promise(() => {});
} };
const retention=createRetentionPrompt({api,toast,store:tabStore,isCurrent:()=>signedIn&&!switched()});

async function logout() {
  leave(null, '로그아웃하고 있습니다.');
  const { ok } = await client.call('A04');
  leave(ok ? 'state=signed-out' : 'state=logout-unknown', '로그아웃하고 있습니다.');
}
const retired = (confirmed) => leave(confirmed ? 'state=retired' : 'state=retire-unknown');

function pageFor(route, entry) {
  if (entry.kind === 'failed') return failedPage(entry.failure, () => render());
  if (entry.kind === 'guest') return onboardingPage('guest');
  if (route === 'settings' || route === 'privacy-consent') return settingsPage({ api, settings: entry.settings, theme, toast, onLogout: logout, onRetired: retired, privacyConsent: route === 'privacy-consent' });
  if (route === 'platforms' || route === 'platform') { const id = platformIdOf(location.hash); const lookNow = desk.look !== null && desk.look === id; const detailTarget = desk.detailLook?.platform_id === id ? desk.detailLook.lesson_id : null; desk.look = null; desk.detailLook = null; return platformsPage({ lookNow, detailTarget, api, store: tabStore, platformId: platformIdOf(location.hash), lessons: entry.lessons, failed: entry.kind === 'lessons-failed', onRetry: () => render(), startWork, onMembershipPrepared: (p) => { membershipPrepared=p; go(`#/work/service/${p.platformId}`); }, resumeMembershipWork: (id) => go(`#/work/service/${id}`), lookAt: (id) => go(`#/platforms/${id}`), onDetailObserved: (observed) => { const key = `${observed.lesson_id}:${observed.platform_id}`; if (Number.isSafeInteger(observed.work_id)) desk.detailObservations.set(key, {...observed,verifiedAt:Date.now()}); else desk.detailObservations.delete(key); } }); }
  if (route === 'entry' && entry.kind === 'first') return onboardingPage('first');
  if (route === 'home') return onboardingPage(entry.kind === 'first' ? 'first' : 'member');
  if (route === 'membership') return membershipWorkPage({api,store:tabStore,platformId:membershipIdOf(location.hash),workId:membershipWorkIdOf(location.hash),prepared:membershipPrepared,clearPrepared:()=>{membershipPrepared=null;},onPendingChange:refreshWorkLinks,go});
  if (route === 'works') return workRunPage({ api, desk, toast, workId: workIdOf(location.hash), lessons: entry.lessons ?? [], go });
  if (route === 'work' || route === 'review') {
    // 이미 승인한 업무로 되돌아오면 고르거나 승인하는 화면 대신 그 업무를 읽기 전용으로 보인다.
    if (desk.session?.work) return workRunPage({ api, desk, toast, workId: desk.session.work, view: route === 'work' ? 'write' : 'approve', lessons: entry.lessons ?? [], go });
    return workPage({ api, desk, toast, review: route === 'review', settings: entry.settings, lessons: entry.lessons ?? [], failed: entry.kind === 'lessons-failed', go, onRetry: () => render() });
  }
  // 첫 화면을 정하다 실패했으면 다시 조회할 때도 처음부터 정한다. 레슨이 없는 사람은 온보딩을 봐야 한다.
  const onRetry = () => { if (route === 'entry') history.replaceState(null, '', './'); render(); };
  return lessonsPage({ api, desk, toast, route: route === 'entry' ? 'lessons' : route, lessonId: lessonIdOf(location.hash), lessons: entry.lessons, failed: entry.kind === 'lessons-failed', go, toWork, onRetry, externalApply: desk.externalApply });
}
function go(hash, { replace = false } = {}) { if (replace) location.replace(hash); else location.hash = hash; }
function startWork(start) { desk.fromPlatform(start); if (desk.session?.submit) { go('#/work/review'); return; } if (start.operation === 'UPDATE') { desk.auto = false; go(`#/lessons/${start.lesson_id}`); return; } desk.auto = start.operation === 'DELETE'; go('#/work'); }
/** 보완하러 갔던 레슨이면 고른 곳을 그대로 두고 바로 다시 준비한다. */
function toWork(lessonId, operation = null, intent = {}) { const returning = desk.fix?.lesson_id === lessonId && operation !== 'DELETE'; const again = returning && !desk.fix.beforeSelection; const selected = desk.session; if (!(operation === 'UPDATE' && !selected?.work && selected?.from.platform_id && selected.operation === 'UPDATE' && selected.lessons.includes(lessonId))) desk.fromLesson(lessonId, operation); if(!desk.session?.submit&&!desk.session?.work&&operation!=='DELETE'&&(!returning||intent.profileChanged))desk.change({soomgoProfileIntent:intent.profileChanged?lessonId:undefined}); desk.fix = null; desk.auto = again&&!desk.prep; go(again&&desk.prep?'#/work/review':'#/work'); }
/** 저장하지 않은 입력이 있으면 주소를 되돌리고 먼저 묻는다. 뒤로 가기로 왔는지는 알 수 없어 새 기록으로 되돌린다. */
function moved(e) {
  const why = current?.guard?.(); if (!why) { render({ moved: true }); return; }
  const target = location.hash; history.pushState(null, '', e.oldURL);
  if (why === 'busy') toast.show('저장하고 있습니다. 끝난 뒤 옮겨 주세요.', 'warn'); else if (!document.querySelector('dialog:modal')) current.leave(() => { location.hash = target || '#/'; });
}

async function render({ moved = false } = {}) {
  turn += 1; const mine = turn;
  const route = parseRoute(location.hash); let opening = null;
  /** 같은 메뉴 안에서 옮길 때는 보던 화면을 그대로 두는 편이 덜 흔들린다. */
  const wait = (next, list) => { if (opening || !next || next === section) return; opening = setTimeout(() => { if (mine !== turn) return; show(loadingPage(next, { list })); section = next; }, PATIENCE); };
  wait(SECTIONS[route], ['lessons', 'platforms'].includes(route));
  const entry = await loadEntry(client, { lessons: ['entry', 'home', 'lessons', 'lesson', 'lesson-new', 'platforms', 'platform', 'work', 'review', 'works', 'membership'].includes(route) });
  if (mine !== turn) return; // 기다리는 사이 다른 화면으로 옮겼다.
  if (switched()) { startOver(); return; }
  if (entry.kind === 'retired') { leave(REFUSED.ACCOUNT_RETIRED); return; }
  // 처음 온 사람에게는 온보딩을, 쓰던 중에 만료된 사람과 로그인이 필요한 주소에는 로그인을 보인다.
  if (entry.kind === 'guest' && (signedIn || !['entry', 'home'].includes(route))) { leave(REFUSED.AUTH_REQUIRED); return; }
  if (entry.settings) { signedIn = true; token ??= csrfToken(document.cookie); }
  if (route === 'entry' && entry.kind.startsWith('lessons')) { history.replaceState(null, '', '#/lessons'); wait('lessons', true); }
  const page = await pageFor(route, entry); clearTimeout(opening);
  if (mine !== turn) { page.dispose?.(); return; }
  show(page); section = SECTIONS[parseRoute(location.hash)] ?? null;
  if (moved) { scrollTo(0, 0); document.getElementById('main').focus({ preventScroll: true }); }
  page.shown?.();
}

show(waitingPage('불러오고 있습니다.'));
mountAccent(theme);
refreshWorkLinks(desk.works);
addEventListener('hashchange', moved);
document.addEventListener('visibilitychange', () => { if (!document.hidden && switched()) startOver(); });
// 저장하지 않은 입력은 어디에도 남기지 않으므로, 새로고침이나 탭 닫기로 잃기 전에 브라우저가 한 번 묻게 한다.
addEventListener('beforeunload', (e) => { if (current?.guard?.()) e.preventDefault(); });
// 뒤로 가기로 되살아난 문서에는 로그아웃 전의 개인 화면이 남아 있을 수 있다.
addEventListener('pageshow', (e) => { if (e.persisted) location.reload(); });
render();

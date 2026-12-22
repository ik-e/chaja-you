import { createApiClient } from './core/api-client.js';
import { loadEntry } from './core/entry.js';
import { RETIRE_CHECK, tabStore } from './core/prefs.js';
import { parseRoute } from './core/routes.js';
import { mountAccent } from './ui/accent-picker.js';
import { button } from './ui/button.js';
import { el } from './ui/dom.js';
import { failedPage, waitingPage } from './ui/pages/notice.js';
import { onboardingPage } from './ui/pages/onboarding.js';
import { pendingPage } from './ui/pages/pending.js';
import { settingsPage } from './ui/pages/settings.js';
import { createToaster } from './ui/toast.js';

const root = document.getElementById('root');
const client = createApiClient();
const toast = createToaster();
let signedIn = false;
let turn = 0;

const show = ({ element, title }) => { root.replaceChildren(element); document.title = title; };
/** 로그인 화면은 다른 문서라서 옮기는 것만으로 메모리의 개인 정보가 사라진다. 화면은 응답을 기다리지 않고 먼저 지운다. */
function leave(query, text = '로그인 화면으로 옮기고 있습니다.') {
  turn += 1; document.querySelectorAll('dialog').forEach((d) => d.remove()); show(waitingPage(text));
  if (query) location.replace(new URL(`login/?${query}`, document.baseURI));
}
const REFUSED = { AUTH_REQUIRED: 'state=auth', ACCOUNT_RETIRED: 'error=ACCOUNT_RETIRED' };
/** 화면 안에서 쓰는 호출. 만료와 폐기는 여기서 로그인 화면으로 보내고, 옮기는 동안 화면이 오류를 그리지 않게 답을 돌려주지 않는다. */
const api = { async call(...args) { const r = await client.call(...args); if (r.ok || !REFUSED[r.code]) return r; leave(REFUSED[r.code]); return new Promise(() => {}); } };

async function logout() {
  tabStore.clear(); leave(null, '로그아웃하고 있습니다.');
  const { ok } = await client.call('A04');
  leave(ok ? 'state=signed-out' : 'state=logout-unknown', '로그아웃하고 있습니다.');
}
function retired(confirmed) {
  tabStore.clear();
  if (!confirmed) tabStore.remember(RETIRE_CHECK, '1');
  leave(confirmed ? 'state=retired' : 'state=retire-unknown');
}
function tellStillActive() {
  tabStore.clear();
  const box = el('div', { class: 'ui-alert ui-alert--warn app-notice', role: 'alert' }, el('span', {}, '탈퇴되지 않았습니다. 지금 이 계정을 쓸 수 있습니다. 탈퇴하려면 계정 화면에서 다시 요청해 주세요.'), button('확인', { grade: 'tertiary', onClick: () => box.remove() }));
  root.prepend(box);
}

function pageFor(route, entry) {
  if (entry.kind === 'failed') return failedPage(entry.failure, () => render());
  if (entry.kind === 'guest') return onboardingPage('guest');
  if (route === 'settings') return settingsPage({ api, settings: entry.settings, toast, onLogout: logout, onRetired: retired });
  if (route === 'platforms') return pendingPage('platforms');
  if (route === 'entry' && entry.kind === 'first') return onboardingPage('first');
  if (route === 'home') return onboardingPage(entry.kind === 'first' ? 'first' : 'member');
  // 첫 화면을 정하다 실패했으면 다시 조회할 때도 처음부터 정한다. 레슨이 없는 사람은 온보딩을 봐야 한다.
  const onRetry = () => { if (route === 'entry') history.replaceState(null, '', './'); render(); };
  return pendingPage('lessons', { failed: entry.kind === 'lessons-failed', onRetry });
}

async function render({ moved = false } = {}) {
  turn += 1; const mine = turn;
  const route = parseRoute(location.hash);
  const entry = await loadEntry(client, { lessons: ['entry', 'home', 'lessons'].includes(route) });
  if (mine !== turn) return; // 기다리는 사이 다른 화면으로 옮겼다.
  if (entry.kind === 'retired') { leave(REFUSED.ACCOUNT_RETIRED); return; }
  // 처음 온 사람에게는 온보딩을, 쓰던 중에 만료된 사람과 로그인이 필요한 주소에는 로그인을 보인다.
  if (entry.kind === 'guest' && (signedIn || !['entry', 'home'].includes(route))) { leave(REFUSED.AUTH_REQUIRED); return; }
  if (entry.settings) signedIn = true;
  if (route === 'entry' && entry.kind.startsWith('lessons')) history.replaceState(null, '', '#/lessons');
  show(pageFor(route, entry));
  if (signedIn && tabStore.getItem(RETIRE_CHECK) !== null) tellStillActive();
  if (moved) { scrollTo(0, 0); document.getElementById('main').focus({ preventScroll: true }); }
}

show(waitingPage('불러오고 있습니다.'));
mountAccent();
addEventListener('hashchange', () => render({ moved: true }));
// 뒤로 가기로 되살아난 문서에는 로그아웃 전의 개인 화면이 남아 있을 수 있다.
addEventListener('pageshow', (e) => { if (e.persisted) location.reload(); });
render();

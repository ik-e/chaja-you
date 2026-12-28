import { createApiClient } from './core/api-client.js';
import { loginNotice } from './core/login-notice.js';
import { tabStore } from './core/prefs.js';
import { mountAccent } from './ui/accent-picker.js';
import { button, linkButton, setButtonBusy } from './ui/button.js';
import { el } from './ui/dom.js';
import { googleButton } from './ui/google-button.js';
import { policyNav } from './ui/policy-links.js';
import { createBar } from './ui/shell.js';
import { mountTheme } from './ui/theme.js';

// SCR-070. A01이 303으로 여기에 돌려보내므로 본 화면과 다른 문서로 둔다.
const api = createApiClient({ releaseId: document.querySelector('meta[name="deployment-release"]')?.content ?? '' });
const TONES = { error: 'ui-alert--error', warn: 'ui-alert--warn', info: '' };

function noticeBox(notice) {
  const title = el('strong', { tabindex: -1 }, notice.title);
  const again = notice.action === 'logout' && button('다시 로그아웃', { grade: 'tertiary', onClick: () => logout(again) });
  return el('div', { class: `ui-alert login__notice ${TONES[notice.tone]}`, role: notice.tone === 'error' ? 'alert' : 'status' }, el('div', {}, title, el('p', {}, notice.text)), again);
}
async function logout(trigger) {
  setButtonBusy(trigger, true);
  const { ok } = await api.call('A04');
  setButtonBusy(trigger, false);
  if (!ok) { trigger.focus(); return; }
  history.replaceState(null, '', '?state=signed-out');
  const box = noticeBox(loginNotice(location.search)); slot.replaceChildren(box); box.querySelector('strong').focus();
}

// 누가 로그인할지 모르므로, 앞 로그인이 이 탭에 남긴 값은 로그인 전에 모두 지운다.
tabStore.clear();
const notice = loginNotice(location.search);
const slot = el('div', { class: 'ui-slot' }, notice && noticeBox(notice));

document.getElementById('root').replaceChildren(el('div', { class: 'app' }, createBar({ home: '../' }), el('main', { class: 'login', id: 'main', tabindex: -1 },
  el('span', { class: 'login__script', 'aria-hidden': 'true' }, 'hello'), el('h1', {}, '차자유'), el('p', { class: 'login__value' }, '레슨 정보는 한 번만 작성하고,', el('br'), '여러 플랫폼에서 관리하세요.'), slot,
  googleButton({ clientId: document.querySelector('meta[name="google-client-id"]').content, loginUri: `${location.origin}/auth/google` }), linkButton('첫 화면으로 돌아가기', { grade: 'secondary', href: '../' }),
  el('p', { class: 'ui-sub' }, '차자유에 로그인합니다. 크몽·숨고·프람피 같은 플랫폼 로그인과는 다릅니다.'), policyNav(),
  notice?.code && el('details', { class: 'ui-details' }, el('summary', {}, '오류 상세 코드 보기'), el('p', {}, el('code', {}, notice.code))))));
mountAccent(mountTheme());

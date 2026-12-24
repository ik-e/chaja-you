import { button } from './button.js';
import { el } from './dom.js';

const SCRIPT = 'https://accounts.google.com/gsi/client';
const WAIT = 10_000;

function loadGoogle() {
  if (window.google?.accounts?.id) return Promise.resolve();
  return new Promise((resolve, reject) => {
    const script = el('script', { src: SCRIPT, async: true, on: { load: resolve, error: reject } });
    setTimeout(reject, WAIT); document.head.append(script);
  });
}

/**
 * Google이 직접 그리는 로그인 버튼. 누르면 Google이 credential과 g_csrf_token을 A01로 전송한다.
 * One Tap(prompt)과 자동 선택은 쓰지 않는다. 로그아웃 직후 저절로 다시 로그인되면 안 된다.
 */
export function googleButton({ clientId, loginUri }) {
  const element = el('div', { class: 'login__google' });
  const note = (text) => el('p', { class: 'ui-sub', role: 'status' }, text);
  async function draw() {
    if (!clientId) { element.replaceChildren(button('Google로 로그인', { grade: 'secondary', disabled: true }), note('Google 로그인이 아직 연결되지 않았습니다.')); return; }
    element.replaceChildren(note('Google 로그인 버튼을 불러오고 있습니다.'));
    try {
      await loadGoogle();
      const slot = el('div'); element.replaceChildren(slot);
      window.google.accounts.id.initialize({ client_id: clientId, ux_mode: 'redirect', login_uri: loginUri, auto_select: false });
      window.google.accounts.id.renderButton(slot, { type: 'standard', theme: 'outline', size: 'large', shape: 'rectangular', text: 'signin_with', locale: 'ko', width: 300 });
    } catch { element.replaceChildren(note('Google 로그인 버튼을 불러오지 못했습니다.'), button('다시 불러오기', { grade: 'tertiary', onClick: draw })); }
  }
  draw();
  return element;
}

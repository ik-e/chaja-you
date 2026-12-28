import { button, linkButton, setButtonBusy } from '../button.js';
import { tabStore } from '../../core/prefs.js';
import { openPolicyNotice } from '../policy-notice.js';
import { el } from '../dom.js';
import { guideContent } from '../guide.js';
import { CONSENT_USES, askConsent, askRetire } from '../overlays/account.js';
import { createPanel } from '../panels.js';
import { policyNav } from '../policy-links.js';
import { createShell } from '../shell.js';
import { themeChoice } from '../theme.js';

/** SCR-060. onLogout과 onRetired(확인됨 여부)는 개인 화면을 지우고 로그인 화면으로 옮긴다. */
export function settingsPage({ api, settings, theme, toast, onLogout, onRetired }) {
  let saved = settings.background_access;
  const state = el('span', { class: 'switch-row__state' });
  const toggle = el('button', { type: 'button', role: 'switch', class: 'switch', 'aria-labelledby': 'keep-title', 'aria-describedby': 'keep-note', on: { click: () => askConsent(!saved, change) } }, el('i', { 'aria-hidden': 'true' }));
  const checkButton = button('현재 상태 확인', { grade: 'tertiary', onClick: check });
  const checkText = el('span');
  const unknown = el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, checkText, checkButton);
  const slot = el('div', { class: 'ui-slot' });

  function show(value) { saved = value; toggle.disabled = false; toggle.setAttribute('aria-checked', String(value)); state.textContent = value ? '켜짐' : '꺼짐'; slot.replaceChildren(); }
  function showUnknown() {
    toggle.disabled = true; state.textContent = '확인 필요';
    checkText.textContent = '변경됐는지 확인하지 못했습니다. 현재 상태를 확인해 주세요.'; slot.replaceChildren(unknown); checkButton.focus();
  }
  async function change(modal) {
    const next = !saved;
    modal.setBusy(true, '바꾸고 있습니다.');
    const r = await api.call('A05', { body: { background_access: next } });
    if (!r.ok && r.effect === 'none') { modal.setBusy(false, '바꾸지 못했습니다. 이전 설정이 그대로 있습니다. 다시 시도해 주세요.', { error: true }); return; }
    modal.setBusy(false); modal.close('done');
    if (!next) tabStore.forgetPrefix('cju.lookup-auth.'); // withdrawal invalidates previous external-auth hints, not active work IDs
    if (!r.ok) { showUnknown(); return; }
    show(r.data.settings.background_access); toast.show(saved ? '로그인 정보 보관을 켰습니다.' : '보관을 끄고 정보를 지우도록 했습니다.', 'ok');
  }
  async function check() {
    setButtonBusy(checkButton, true);
    const r = await api.call('A02');
    setButtonBusy(checkButton, false);
    if (!r.ok) { checkText.textContent = '현재 상태도 확인하지 못했습니다. 잠시 후 다시 확인해 주세요.'; checkButton.focus(); return; }
    if(saved&&!r.data.settings.background_access)tabStore.forgetPrefix('cju.lookup-auth.'); show(r.data.settings.background_access); toggle.focus(); toast.show(`지금은 보관이 ${saved ? '켜져' : '꺼져'} 있습니다.`);
  }
  async function retire(modal) {
    modal.setBusy(true, '탈퇴를 처리하고 있습니다.');
    const r = await api.call('A03');
    if (r.ok) onRetired(true);
    else if (r.effect === 'unknown') onRetired(false);
    else modal.setBusy(false, r.code === 'CONFLICT' ? '진행 중인 업무가 있어 탈퇴하지 못했습니다. 업무가 끝난 뒤 다시 시도해 주세요.' : '탈퇴하지 못했습니다. 잠시 후 다시 시도해 주세요.', { error: true });
  }

  const back = () => linkButton('레슨으로 돌아가기', { grade: 'primary', href: '#/lessons' });
  const card = (title, ...children) => el('section', { class: 'ui-card' }, el('h2', {}, title), ...children);
  const policies = policyNav();
  const { element } = createShell({
    current: 'account', right: createPanel({ side: 'right', title: '이 화면 가이드', content: guideContent('settings'), sheetAction: back }),
    footStart: [button('계정 탈퇴', { grade: 'danger-entry', onClick: () => askRetire(retire) })], footEnd: [button('로그아웃', { grade: 'secondary', onClick: onLogout }), back()],
    main: [
      el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true' }, 'account'), el('h1', {}, '계정'), el('p', {}, '로그인 정보 보관과 로그아웃, 탈퇴, 화면 밝기를 관리합니다.')),
      el('section', { class: 'ui-card' }, el('div', { class: 'switch-row' }, el('h2', { id: 'keep-title' }, '플랫폼 로그인 정보 보관'), state, toggle),
        el('p', { class: 'ui-sub', id: 'keep-note' }, '켜면 로그인을 덜 하고, 등록물 상태를 매일 확인합니다. 끄면 보관한 로그인 정보를 모두 지웁니다. 꺼져 있어도 등록과 수정은 할 수 있으며, 그때마다 플랫폼에 직접 로그인합니다.'), slot,
        el('details', { class: 'ui-details' }, el('summary', {}, '동의 내용 보기'), el('p', {}, '보관한 정보는 아래에만 씁니다.'), el('ul', { class: 'ui-list' }, CONSENT_USES.map((x) => el('li', {}, x))),
          el('p', {}, '암호화해 보관하고 비밀번호는 저장하지 않습니다. 보관 동의는 등록 승인이 아닙니다. 등록과 수정은 그때마다 따로 승인합니다.'))),
      card('로그아웃', el('p', { class: 'ui-sub' }, '공용 PC에서는 작업이 끝나면 로그아웃해 주세요. 이미 승인한 업무는 취소되지 않습니다. 로그인을 기다리던 플랫폼은 시작하지 못한 것으로 끝납니다.')),
      card('탈퇴', el('p', { class: 'ui-sub' }, '계정과 레슨이 폐기되며 되돌릴 수 없습니다. 플랫폼에 올린 등록물은 지워지지 않습니다.')),
      card('화면 밝기', ...themeChoice(theme)),
      (policies || settings.ai_data_transfer) && card('약관과 개인정보', policies, button('서비스 이용 안내', { grade: 'link', id: 'service-policy-link', onClick: () => openPolicyNotice({ api, toast }) })),
    ],
  });
  show(saved);
  return { element, title: '계정 · 차자유 레슨' };
}

import { button, linkButton, setButtonBusy } from '../button.js';
import { tabStore } from '../../core/prefs.js';
import { openDataConsent } from '../policy-notice.js';
import { el } from '../dom.js';
import { askConsent, askRetire } from '../overlays/account.js';
import { policyNav } from '../policy-links.js';
import { createShell } from '../shell.js';

/** SCR-060. onLogout과 onRetired(확인됨 여부)는 개인 화면을 지우고 로그인 화면으로 옮긴다. */
export function settingsPage({ api, settings, toast, onLogout, onRetired, privacyConsent = false }) {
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

  const back = () => linkButton('레슨으로 돌아가기', { grade: 'secondary', href: '#/lessons' });
  const card = (title, ...children) => el('section', { class: 'ui-card' }, el('h2', {}, title), ...children);
  const caution = (title, message, action, extraClass = '') => el('div', { class: 'account-caution ' + extraClass }, el('div', { class: 'account-caution__copy' }, el('h3', {}, title), el('p', { class: 'ui-sub' }, message)), action);
  const policies = policyNav();
  const { element } = createShell({
    current: 'account',
    footEnd: [back()],
    main: [
      el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true', hidden:true }, 'account'), el('h1', {}, '계정')),
      el('section', { class: 'ui-card' }, el('div', { class: 'switch-row' }, el('h2', { id: 'keep-title' }, '플랫폼 인증 정보 보관'), state, toggle),
        el('p', { class: 'ui-sub', id: 'keep-note' }, '켜면 로그인 상태를 보관하고 등록물을 정기적으로 확인합니다. 꺼도 대행업무를 이용할 수 있으며 필요하면 다시 로그인합니다.'), slot),
      card('주의사항',
        caution('로그아웃', '공용 PC에서는 작업이 끝나면 로그아웃해 주세요. 이미 승인한 업무는 취소되지 않습니다. 로그인을 기다리던 플랫폼은 시작하지 못한 것으로 끝납니다.', button('로그아웃', { grade: 'secondary', onClick: onLogout })),
        caution('계정 탈퇴', '계정과 레슨이 폐기되며 되돌릴 수 없습니다. 플랫폼에 올린 등록물은 지워지지 않습니다.', button('계정 탈퇴', { grade: 'danger-entry', onClick: () => askRetire(retire) }), 'account-caution--danger')),
      policies && card('약관과 개인정보', policies),
    ],
  });
  show(saved);
  let consent;
  return { element, title: '계정 · 올리오',
    shown: privacyConsent ? () => { consent = openDataConsent({ api, toast, onClose: () => { if (location.hash === '#/settings/privacy-consent') history.replaceState(null, '', '#/settings'); } }); } : null,
    dispose: () => consent?.element.remove(),
  };
}

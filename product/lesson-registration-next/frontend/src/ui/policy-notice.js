import { button } from './button.js';
import { el } from './dom.js';
import { openModal } from './modal.js';
import { policyNav } from './policy-links.js';

const deferredVersions = new Set();

/** User-facing policy notice, not an account AI setting. A05 records only an explicit choice. */
export function openPolicyNotice({ api, toast, onChanged = () => {} }) {
  const summary = el('p', { class: 'ui-sub', role: 'status' }, '현재 안내 확인 상태를 조회하고 있습니다.');
  const action = el('div');
  const modal = openModal({ title: '서비스 이용 및 개인정보 처리 안내', size: 'md', focusCancel: true,
    body: [
      policyNav(),
      el('h3', {}, '서비스 이용'),
      el('p', {}, '승인한 레슨 등록·수정·삭제만 외부 플랫폼에서 수행합니다. 처리 결과를 확인할 수 없으면 임의로 다시 실행하지 않습니다.'),
      el('h3', {}, '오류 복구와 데이터 처리'),
      el('p', {}, '외부 플랫폼 화면 구조가 바뀌어 일반 코드가 처리하지 못하는 경우, 오류 판단에 필요한 제한된 레슨 정보와 화면 구조 정보가 OpenAI에 전송될 수 있습니다. 로그인 쿠키와 비밀번호는 전송하지 않습니다. 모델은 복구 후보만 제안하고 실제 변경은 코드로 검증합니다.'),
      el('p', { class: 'ui-sub' }, '동의하지 않아도 일반 업무를 이용할 수 있습니다. 동의 철회는 이후 새로운 모델 호출에 적용되며 이미 전송된 정보를 소급 삭제하지는 않습니다.'),
      summary, action,
    ], actions: [{ label: '닫기', grade: 'secondary', cancel: true }] });
  let pending = false;
  async function refresh() {
    if (pending) return;
    pending = true; action.replaceChildren(); summary.textContent = '현재 안내 확인 상태를 조회하고 있습니다.';
    const r = await api.call('A02'); pending = false;
    if (!modal.element.isConnected) return;
    if (!r.ok) { summary.textContent = '현재 상태를 확인하지 못했습니다.'; action.replaceChildren(button('다시 확인', { grade: 'secondary', onClick: refresh })); return; }
    const stored = r.data.settings.ai_data_transfer;
    if (stored) onChanged(stored);
    render(stored);
  }
  function render(consent) {
    action.replaceChildren();
    if (!consent) { summary.textContent = '현재 외부 모델 연동 안내가 제공되지 않습니다.'; return; }
    summary.textContent = `처리 안내 확인: ${consent.allowed ? '완료' : '미동의'} · 버전 ${consent.policy_version}`;
    action.append(button(consent.allowed ? '데이터 처리 동의 철회' : '안내 확인 및 동의', { grade: consent.allowed ? 'secondary' : 'primary', onClick: () => change(consent) }));
  }
  async function change(consent) {
    if (pending) return;
    pending = true; modal.setBusy(true, '처리하고 있습니다.');
    const wanted = !consent.allowed;
    const r = await api.call('A05', { body: { ai_data_transfer: { allowed: wanted, policy_version: consent.policy_version } } });
    pending = false; modal.setBusy(false);
    if (!modal.element.isConnected) return;
    const actual = r.ok ? r.data.settings.ai_data_transfer : null;
    if (actual?.allowed === wanted && actual.policy_version === consent.policy_version) {
      onChanged(actual); toast.show(wanted ? '서비스 데이터 처리 안내를 확인했습니다.' : '데이터 처리 동의를 철회했습니다.', 'ok'); modal.close('done');
    } else {
      // A lost response must be read back before another write can be offered.
      action.replaceChildren(button('현재 상태 확인', { grade: 'secondary', onClick: refresh }));
      summary.textContent = '변경 결과를 확인하지 못했습니다. 현재 상태를 먼저 조회해 주세요.';
    }
  }
  refresh();
  return modal;
}

/** Non-blocking notice for a signed-in user who has not acknowledged the current version. */
export function policyNoticeBanner({ api, settings, toast }) {
  if (!settings?.ai_data_transfer || settings.ai_data_transfer.allowed || deferredVersions.has(settings.ai_data_transfer.policy_version)) return null;
  const banner = el('aside', { class: 'ui-card', id: 'service-policy-notice' },
    el('p', { class: 'ui-sub' }, '서비스 이용 및 개인정보 처리 안내를 확인해 주세요. 일반 업무는 바로 이용할 수 있습니다.'),
    button('이용 안내 확인', { grade: 'secondary', onClick: () => openPolicyNotice({ api, toast, onChanged: (value) => { if (value.allowed) banner.remove(); } }) }),
    button('나중에', { grade: 'tertiary', onClick: () => { deferredVersions.add(settings.ai_data_transfer.policy_version); banner.remove(); } }));
  return banner;
}

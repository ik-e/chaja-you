import { button } from './button.js';
import { el } from './dom.js';
import { openModal } from './modal.js';
import { policyNav } from './policy-links.js';

/** Explicit consent management reached from the privacy policy. A05 records only an explicit choice. */
export function openDataConsent({ api, toast, onChanged = () => {}, onClose }) {
  const summary = el('p', { class: 'ui-sub', role: 'status' }, '현재 동의 상태를 조회하고 있습니다.');
  const action = el('div');
  const modal = openModal({ title: '오류 복구 데이터 처리 동의', size: 'md', focusCancel: true, onClose,
    body: [
      policyNav(),
      el('p', {}, '개인정보 처리방침의 인공지능 활용 및 국외 이전 안내를 확인해 주세요. 동의하면 허용된 오류 복구에 필요한 최소 정보가 OpenAI에 전송될 수 있습니다.'),
      el('p', { class: 'ui-sub' }, '동의하지 않아도 일반 업무를 이용할 수 있습니다. 철회는 이후 새로운 모델 호출에 적용되며 이미 전송된 정보를 소급 삭제하지는 않습니다.'),
      summary, action,
    ], actions: [{ label: '닫기', grade: 'secondary', cancel: true }] });
  let pending = false;
  async function refresh() {
    if (pending) return;
    pending = true; action.replaceChildren(); summary.textContent = '현재 동의 상태를 조회하고 있습니다.';
    const r = await api.call('A02'); pending = false;
    if (!modal.element.isConnected) return;
    if (!r.ok) { summary.textContent = '현재 상태를 확인하지 못했습니다.'; action.replaceChildren(button('다시 확인', { grade: 'secondary', onClick: refresh })); return; }
    const stored = r.data.settings.ai_data_transfer;
    if (stored) onChanged(stored);
    render(stored);
  }
  function render(consent) {
    action.replaceChildren();
    if (!consent) { summary.textContent = '현재 외부 모델 데이터 처리 동의 정책이 제공되지 않습니다.'; return; }
    summary.textContent = `동의 상태: ${consent.allowed ? '동의' : '미동의'}`;
    action.append(button(consent.allowed ? '데이터 처리 동의 철회' : '동의하기', { grade: consent.allowed ? 'secondary' : 'primary', onClick: () => change(consent) }));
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
      onChanged(actual); toast.show(wanted ? '데이터 처리에 동의했습니다.' : '데이터 처리 동의를 철회했습니다.', 'ok'); modal.close('done');
    } else {
      // A lost response must be read back before another write can be offered.
      action.replaceChildren(button('현재 상태 확인', { grade: 'secondary', onClick: refresh }));
      summary.textContent = '변경 결과를 확인하지 못했습니다. 현재 상태를 먼저 조회해 주세요.';
    }
  }
  refresh();
  return modal;
}

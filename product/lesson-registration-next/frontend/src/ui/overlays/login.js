import { button } from '../button.js';
import { el, externalUrl } from '../dom.js';
import { openModal } from '../modal.js';
import { createCountdown } from '../platform/waiting.js';

/**
 * SCR-024 플랫폼 로그인. 화면 전송과 입력은 R05의 화면이 맡고, 닫는 때는 W04 상태를 보는 쪽이 정한다.
 * 주소는 한 번 쓰는 값이라 창이 열려 있는 동안 iframe에만 있고 저장하지 않는다. onCheck()는 W04를 한 번 확인한다.
 */
export function openLogin({ name, interaction, note, onCheck, onClose, onCancel }) {
  const badge = createCountdown(); let url = externalUrl(interaction.url); badge.show(interaction.expires_at);
  const frame = el('iframe', { class: 'login-frame', title: `${name} 로그인 화면`, referrerpolicy: 'no-referrer', sandbox: 'allow-scripts allow-same-origin', src: url });
  const connectionStatus = el('span', {}, '로그인 interaction이 발급되었습니다. 브라우저에서 화면 연결을 기다립니다.');
  const connection = el('div', { class: 'login-connection', role: 'status', 'aria-live': 'polite' }, connectionStatus);
  let cancelButton = null; let cancellationPending = false;
  if (onCancel) {
    cancelButton = button('로그인 취소', { grade: 'tertiary', onClick: async () => {
      cancelButton.disabled = true; cancellationPending = true; connectionStatus.textContent = '로그인 취소를 요청하고 있습니다. 최종 상태를 확인 중입니다.';
      const result = await onCancel();
      connectionStatus.textContent = result.ok ? '취소 요청을 접수했습니다. 업무의 최종 결과를 확인하고 있습니다.' : '취소 여부를 확인하지 못했습니다. 지금 상태를 다시 확인해 주세요.';
      // Accepted cancellation remains pending until a fresh W04 closes/replaces this viewer.
      if (!result.ok) { cancellationPending = false; cancelButton.disabled = false; }
    } });
  }
  frame.addEventListener('load', () => { if (cancellationPending) return; connectionStatus.textContent = '로그인 화면 응답을 받았습니다. 로그인 여부는 서버 상태 확인으로 판정합니다.'; });
  frame.addEventListener('error', () => { if (cancellationPending) return; connectionStatus.textContent = '로그인 화면 interaction은 발급됐지만 브라우저 연결에 실패했습니다. 다시 연결을 시도해 주세요.'; });
  const check = async (modal) => { modal.setBusy(true, '지금 상태를 확인하고 있습니다.'); await onCheck(); modal.setBusy(false, modal.element.open ? '아직 로그인을 기다리고 있습니다.' : ''); };
  const modal = openModal({
    title: `${name} 로그인`, size: 'lg', onClose: () => { badge.stop(); frame.remove(); onClose?.(); },
    body: [el('div', { class: 'ui-row login-head' }, el('p', {}, `아래 ${name} 화면에서 직접 로그인해 주세요. 차자유는 비밀번호와 인증번호를 저장하지 않습니다.`), el('p', { class: 'login-short' }, '비밀번호와 인증번호는 저장하지 않습니다.'), badge.element), frame, connection, el('p', { class: 'ui-sub' }, `로그인이 확인되면 이 창은 자동으로 닫힙니다. 창을 닫아도 업무는 계속되며, 시간이 남아 있으면 다시 열 수 있습니다. ${note}`)],
    actions: [{ label: '닫기', grade: 'tertiary', start: true, cancel: true }, { label: '다시 연결', grade: 'tertiary', start: true, onClick: async (m) => { await check(m); if (m.element.open) frame.src = url; } },
      { label: '새 창으로 열기 ↗', grade: 'secondary', onClick: () => window.open(url, '_blank', 'noopener') }, { label: '지금 상태 확인', grade: 'primary', onClick: check }],
  });
  modal.element.classList.add('modal--login');
  if (cancelButton) {
    cancelButton.classList.add('login-cancel');
    const head = modal.element.querySelector('.modal__head');
    head.insertBefore(cancelButton, head.querySelector('button'));
  }
  return {
    platformId: interaction.platform_id,
    /** 같은 로그인이 이어지면 새로 받은 주소와 만료 시각만 바꾼다. 입력하던 화면은 다시 열지 않는다. */
    update(next) { url = externalUrl(next.url); badge.show(next.expires_at); },
    /** 상태를 확인하는 중에도 닫아야 하므로 처리 중 표시부터 푼다. */
    close() { modal.setBusy(false); modal.close('done'); },
  };
}
/** 로그인을 기다리는 동안의 창 하나를 관리한다. W04가 알려 줄 때마다 sync를 부른다. */
export function createLogin({ note, onCheck, onCancel }) {
  let now = null; let open = null; let prompted = false;
  const close = () => { open?.close(); open = null; };
  const show = () => { if (now && !open && Date.parse(now.interaction.expires_at) > Date.now()) { prompted = true; const opened = openLogin({ ...now, note, onCheck, onCancel, onClose: () => { if (open === opened) open = null; } }); open = opened; } };
  return {
    close,
    active: () => Boolean(now && Date.parse(now.interaction.expires_at) > Date.now()),
    expiresAt: () => now?.interaction.expires_at ?? null,
    /** Open only once per login episode. A manual close is respected until a new episode. */
    prompt() { if (!prompted) show(); },
    /** interaction이 없거나 다른 플랫폼이면 열린 창을 닫는다. */
    sync(interaction, name) { if (!interaction || now?.interaction.platform_id !== interaction.platform_id) prompted = false; now = interaction && { interaction, name }; if (!interaction || (open && open.platformId !== interaction.platform_id)) close(); else open?.update(interaction); },
    button: (name) => { const active = Date.parse(now?.interaction.expires_at ?? '') > Date.now(); return button(active ? `${name} 로그인 열기` : `${name} 로그인 시간 만료`, { grade: 'primary', disabled: !active, onClick: show }); },
  };
}

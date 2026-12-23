import { button, iconButton } from './button.js';
import { el } from './dom.js';

let sequence = 0;

/**
 * actions: { label, grade, onClick(modal), cancel, start } — start는 왼쪽에 두는 서드 버튼.
 * 처리 중(setBusy)에는 Esc·바깥 누르기·닫기를 모두 막아, 결과를 모른 채 창만 사라지는 일을 막는다.
 */
export function openModal({ title, body, actions, size = 'sm', focusCancel = false, onClose }) {
  sequence += 1;
  const titleId = `modal-title-${sequence}`;
  let busy = false;
  let locked = [];
  let returnTo = null;

  const nodes = actions.map((a) => ({ start: a.start, node: button(a.label, { grade: a.grade, autofocus: focusCancel && a.cancel, onClick: () => (a.cancel ? close('cancel') : a.onClick(modal)) }) }));
  const status = el('p', { class: 'modal__status', role: 'status' });
  const dialog = el('dialog', { class: `modal modal--${size}`, 'aria-labelledby': titleId, tabindex: -1 },
    el('header', { class: 'modal__head' }, el('h2', { id: titleId, tabindex: -1, autofocus: !focusCancel }, title), iconButton('✕', '닫기', { class: 'modal__close', on: { click: () => close('cancel') } })),
    el('div', { class: 'modal__body' }, body), status,
    el('footer', { class: 'modal__foot' }, nodes.filter((n) => n.start).map((n) => n.node), el('span', { class: 'ui-push' }), nodes.filter((n) => !n.start).map((n) => n.node)));

  function close(result) { if (!busy && dialog.open) { dialog.returnValue = result; dialog.close(); } }
  /** action: 이유 옆에 둘 링크. 다른 화면으로 옮기므로 누르면 창을 먼저 닫는다. */
  function setBusy(next, text = '', { error = false, action = null } = {}) {
    status.classList.toggle('is-error', error); status.replaceChildren(text, ...(action ? [' ', action] : [])); action?.addEventListener('click', () => close('done'));
    if (busy === next) return;
    busy = next; dialog.setAttribute('aria-busy', String(busy)); dialog.setAttribute('closedby', busy ? 'none' : 'closerequest');
    if (busy) {
      returnTo = document.activeElement;
      locked = [...dialog.querySelectorAll('button, input, select, textarea')].filter((n) => !n.disabled);
      locked.forEach((n) => { n.disabled = true; });
      dialog.focus(); // 누른 버튼이 잠기면 초점이 창 밖으로 나간다.
    } else { locked.forEach((n) => { n.disabled = false; }); returnTo?.focus(); }
  }
  dialog.addEventListener('cancel', (e) => { if (busy) e.preventDefault(); else dialog.returnValue = 'cancel'; });
  dialog.addEventListener('keydown', (e) => { if (e.key === 'Escape' && busy) e.preventDefault(); });
  dialog.addEventListener('click', (e) => { if (e.target === dialog) close('cancel'); });
  dialog.addEventListener('close', () => {
    if (busy) { dialog.showModal(); return; } // Chrome은 Esc가 이어지면 cancel을 막아도 닫는다.
    dialog.remove(); onClose?.(dialog.returnValue);
  });
  const modal = { element: dialog, close, setBusy };
  document.body.append(dialog);
  dialog.showModal();
  return modal;
}

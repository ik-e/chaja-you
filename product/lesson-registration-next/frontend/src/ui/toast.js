import { el } from './dom.js';

const TONES = { info: 'ℹ', ok: '✓', warn: '!', error: '✕' };
const MAX = 4;
const LIFE = 3000;

/** 지나가도 되는 소식에만 쓴다. 오류와 불명은 본문 안내나 모달로 알린다(RULE-NTF-01). */
export function createToaster() {
  // popover로 두어 모달이 열려 있어도 그 위에 보이게 한다.
  const box = el('div', { class: 'toasts', role: 'status', popover: 'manual' });
  document.body.append(box);
  box.showPopover();
  function expire(node, wait) {
    setTimeout(() => { if (!node.isConnected) return; if (node.parentElement.querySelector('.toast:hover')) expire(node, 1000); else node.remove(); }, wait);
  }
  return {
    show(text, tone = 'info') {
      if (!(tone in TONES)) throw new TypeError(`알림 종류가 없습니다: ${tone}`);
      if (document.querySelector('dialog:modal')) { box.hidePopover(); box.showPopover(); }
      const node = el('div', { class: `toast toast--${tone}` }, el('span', { class: 'toast__mark', 'aria-hidden': 'true' }, TONES[tone]), el('span', {}, text));
      box.append(node);
      while (box.children.length > MAX) box.firstElementChild.remove();
      expire(node, LIFE);
    },
  };
}

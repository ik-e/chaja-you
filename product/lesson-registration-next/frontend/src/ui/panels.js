import { prefs } from '../core/prefs.js';
import { button, iconButton } from './button.js';
import { el } from './dom.js';

const SIDES = {
  left: { inflow: '(min-width: 860px)', shut: '‹', open: '›' },
  right: { inflow: '(min-width: 1100px)', shut: '›', open: '‹' },
};

/**
 * 본문 옆에서 접고 펴는 패널. 접힌 내용은 hidden이라 초점이 가지 않는다.
 * 오른쪽은 좁은 화면에서 같은 내용을 <dialog>로 옮겨 겹쳐 연다(초점 가둠과 Esc를 브라우저가 처리).
 * sheetAction()은 모바일 판 아래에 다시 보여 줄 본문의 주 버튼을 만든다. 누르면 판을 먼저 닫는다.
 * 왼쪽은 860px 미만에서 별도 화면이 되므로 접지 않는다. 겹쳐 연 상태는 기억하지 않는다.
 */
export function createPanel({ side, title, content, count = null, openAtFirst = true, sheetAction = null }) {
  const spec = SIDES[side];
  const key = `cju.panel.${side}`;
  const media = matchMedia(spec.inflow);
  let open = { open: true, shut: false }[prefs.getItem(key)] ?? openAtFirst;

  const shutButton = iconButton(spec.shut, `${title} 접기`, { class: 'panel__toggle', 'aria-expanded': 'true', on: { click: () => (sheet.open ? closeSheet() : set(false)) } });
  const openButton = iconButton(spec.open, `${title} 펼치기`, { 'aria-expanded': 'false', on: { click: () => (media.matches ? set(true) : openSheet()) } });
  const body = el('div', { class: 'panel__body' }, el('div', { class: 'panel__head' }, el('h2', {}, title), shutButton), content);
  const rail = el('div', { class: 'panel__rail' }, openButton, el('span', { class: 'panel__name', 'aria-hidden': 'true' }, title), count !== null && el('span', { class: 'panel__count' }, String(count)));
  const element = el('aside', { class: `panel panel--${side}`, 'aria-label': title }, rail, body);
  const sheet = el('dialog', { class: 'sheet', 'aria-label': title });
  const action = sheetAction?.();
  action?.addEventListener('click', () => closeSheet(), { capture: true });
  const sheetFoot = el('footer', { class: 'sheet__foot' }, button('닫기', { grade: 'secondary', onClick: () => closeSheet() }), action);
  sheet.addEventListener('close', restore);
  sheet.addEventListener('click', (e) => { if (e.target === sheet) closeSheet(); });

  function render() {
    const page = side === 'left' && !media.matches;
    const shown = page || (media.matches && open);
    body.hidden = !shown; rail.hidden = shown;
    element.toggleAttribute('data-shut', !shown);
  }
  function restore() { if (body.parentElement === sheet) { element.append(body); sheet.remove(); render(); } }
  function closeSheet() { if (sheet.open) sheet.close(); restore(); }
  function openSheet() {
    if (sheet.open) return;
    document.body.append(sheet); sheet.append(body, sheetFoot); body.hidden = false; sheet.showModal();
  }
  function set(next) {
    open = next; prefs.remember(key, open ? 'open' : 'shut'); render();
    (open ? shutButton : openButton).focus({ preventScroll: true });
  }
  media.addEventListener('change', () => { closeSheet(); render(); });
  render();
  return { element, title, openSheet };
}

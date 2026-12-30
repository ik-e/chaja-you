import { el } from './dom.js';

const GRADES = ['primary', 'secondary', 'tertiary', 'add', 'link', 'danger', 'danger-entry'];

export function button(label, { grade, onClick, disabled = false, id, autofocus = false } = {}) {
  if (!GRADES.includes(grade)) throw new TypeError(`버튼 등급이 없습니다: ${label}`);
  return el('button', { type: 'button', class: `ui-btn ui-btn--${grade}`, id, disabled, autofocus, on: onClick && { click: onClick } }, label);
}
/** 다른 화면으로 가는 버튼. 새 탭 열기와 주소 복사가 되도록 링크로 만든다. */
export function linkButton(label, { grade, href }) {
  if (!GRADES.includes(grade)) throw new TypeError(`버튼 등급이 없습니다: ${label}`);
  return el('a', { href, class: `ui-btn ui-btn--${grade}` }, label);
}
/** 처리 중에는 문구를 그대로 두고 회전 표시를 더하며, 두 번 눌리지 않게 막는다. */
export function setButtonBusy(node, busy) {
  node.disabled = busy;
  if (busy) node.setAttribute('aria-busy', 'true'); else node.removeAttribute('aria-busy');
}
export const iconButton = (glyph, label, props = {}) => el('button', { type: 'button', 'aria-label': label, title: label, ...props, class: `icon-btn ${props.class ?? ''}`.trim() }, el('span', { 'aria-hidden': 'true' }, glyph));

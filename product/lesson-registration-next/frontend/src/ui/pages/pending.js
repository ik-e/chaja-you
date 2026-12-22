import { button } from '../button.js';
import { el } from '../dom.js';
import { createShell } from '../shell.js';

// 레슨(I2)과 플랫폼(I3) 화면이 들어오기 전까지 자리를 지킨다.
const PAGES = { lessons: ['write', '레슨'], platforms: ['platform', '플랫폼'] };

export function pendingPage(id, { failed = false, onRetry } = {}) {
  const [script, title] = PAGES[id];
  const body = failed ? el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, '레슨 목록을 불러오지 못했습니다. 저장한 레슨은 그대로 있습니다.'), button('다시 조회', { grade: 'tertiary', onClick: onRetry }))
    : el('p', { class: 'ui-sub' }, '이 화면은 아직 준비하고 있습니다.');
  const { element } = createShell({ current: id, main: [el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true' }, script), el('h1', {}, title)), body] });
  return { element, title: `${title} · 차자유 레슨` };
}

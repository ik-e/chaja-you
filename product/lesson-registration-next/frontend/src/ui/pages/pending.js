import { linkButton } from '../button.js';
import { el } from '../dom.js';
import { createShell } from '../shell.js';

// 플랫폼(I3)과 대행 업무(I4) 화면이 들어오기 전까지 자리를 지킨다.
const PAGES = { platforms: ['platforms', 'platform', '플랫폼'], work: ['lessons', 'write', '올릴 곳 고르기'] };

export function pendingPage(id, { back = null } = {}) {
  const [current, script, title] = PAGES[id];
  const { element } = createShell({ current, main: [el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true' }, script), el('h1', {}, title)), el('p', { class: 'ui-sub' }, '이 화면은 아직 준비하고 있습니다.'), back && el('div', {}, linkButton('레슨 내용 고치기', { grade: 'secondary', href: back }))].filter(Boolean) });
  return { element, title: `${title} · 차자유 레슨` };
}

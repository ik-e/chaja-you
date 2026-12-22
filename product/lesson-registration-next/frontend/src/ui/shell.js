import { button } from './button.js';
import { disclosure, el } from './dom.js';

const MENU = [['lessons', '레슨', '#/lessons'], ['platforms', '플랫폼', '#/platforms'], ['account', '계정', '#/account']];

/** 로그인 후 공통 틀. view는 860px 미만에서 목록과 내용 중 무엇을 보일지 정한다. */
export function createShell({ current, main, steps = null, left = null, right = null, footStart = [], footEnd = [], view = 'main' }) {
  const nav = el('nav', { class: 'app-nav', 'aria-label': '메뉴' }, MENU.map(([id, name, href]) => el('a', { href, class: `app-nav__${id}`, 'aria-current': id === current ? 'page' : null }, name)));
  const menu = el('button', { type: 'button', class: 'app-menu', 'aria-label': '메뉴' }, el('span', { 'aria-hidden': 'true' }, '☰'));
  disclosure(menu, nav);
  const guide = right && button('가이드', { grade: 'tertiary', onClick: () => right.openSheet() });
  guide?.classList.add('app-guide');
  const content = el('main', { class: 'app-main', id: 'main', tabindex: -1 }, main);
  const skip = el('a', { class: 'skip-link', href: '#main', on: { click: (e) => { e.preventDefault(); content.focus(); } } }, '본문으로 바로 가기'); // 해시는 화면 주소로 쓴다.
  const foot = footStart.length + footEnd.length > 0 && el('footer', { class: 'app-foot' }, footStart, el('span', { class: 'ui-push' }), el('div', { class: 'ui-row app-foot__end' }, footEnd));

  const element = el('div', { class: `app ${steps ? 'app--steps' : ''}`, 'data-view': view },
    skip,
    el('header', { class: 'app-bar' }, el('a', { class: 'logo', href: '#/' }, 'chajayou', el('span', {}, 'Lesson')), nav, steps?.miniElement, guide, menu),
    steps?.segmentBar, steps?.element,
    el('div', { class: 'app-work' }, left?.element, content, right?.element), foot);
  if (foot) {
    // 버튼이 두 줄로 늘어나도 떠 있는 버튼과 패널이 하단 줄에 가리지 않게 실제 높이를 쓴다.
    new ResizeObserver(() => document.documentElement.style.setProperty('--foot-now', `${foot.isConnected ? foot.offsetHeight : 0}px`)).observe(foot);
  }
  return { element, showView: (next) => { element.dataset.view = next; } };
}

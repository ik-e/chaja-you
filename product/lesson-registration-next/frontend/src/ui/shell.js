import { disclosure, el } from './dom.js';
import { themeModeButton } from './theme.js';

const MENU = [['lessons', '레슨', '#/lessons'], ['platforms', '플랫폼', '#/platforms'], ['account', '계정', '#/settings']];

/** 결과를 아직 확인하지 않은 대행 업무. 화면을 옮겨도 남아야 해서 화면마다 다시 넘기지 않는다. */
let works = [];
function drawWorks(link) { const href=w=>w.href??`#/works/${w.id}`; const next = works.find((w) => location.hash !== href(w)) ?? works[0]; link.hidden = !next; if (next) { link.href = href(next); link.textContent = `진행 중 업무 ${works.length}`; } return link; }
export function showWorks(list) { works = list; document.querySelectorAll('.app-works').forEach(drawWorks); }

/** 상단바. end를 주면 로그인 전 모양이고, home을 주면 로고만 남는다. */
export function createBar({ current = null, steps = null, middle = null, end = null, home = null, back = null } = {}) {
  const skip = el('a', { class: 'skip-link', href: '#main', on: { click: (e) => { e.preventDefault(); document.getElementById('main').focus(); } } }, '본문으로 바로 가기'); // 해시는 화면 주소로 쓴다.
  const logo = el('a', { class: 'logo', href: home ?? '#/' }, 'allio', el('span', {}, '올리오'));
  if (end || home) return el('header', { class: 'app-bar' }, skip, logo, middle, themeModeButton({ standalone: true }), end);
  const nav = el('nav', { class: 'app-nav', 'aria-label': '메뉴' }, MENU.map(([id, name, href]) => el('a', { href, class: `app-nav__${id}`, 'aria-current': id === current ? 'page' : null }, name)), drawWorks(el('a', { class: 'app-works' })));
  const menu = el('button', { type: 'button', class: 'app-menu', 'aria-label': '메뉴' }, el('span', { 'aria-hidden': 'true' }, '☰'));
  disclosure(menu, nav);
  return el('header', { class: `app-bar ${back ? 'app-bar--back' : ''}` }, skip, back && el('a', { class: 'app-back', href: back.href, 'aria-label': back.label }, el('span', { 'aria-hidden': 'true' }, '←')), logo, nav, steps?.element, themeModeButton(), menu);
}
/** 버튼이 두 줄로 늘어나도 떠 있는 버튼과 패널이 하단 줄에 가리지 않게 실제 높이를 쓴다. */
export function trackFoot(foot) {
  new ResizeObserver(() => document.documentElement.style.setProperty('--foot-now', `${foot.isConnected ? foot.offsetHeight : 0}px`)).observe(foot);
}

/** 로그인 후 공통 틀. view는 860px 미만에서 목록과 내용 중 무엇을 보일지 정한다. */
export function createShell({ current, main, steps = null, left = null, right = null, footStart = [], footEnd = [], view = 'main', back = null }) {
  const foot = footStart.length + footEnd.length > 0 && el('footer', { class: 'app-foot' }, footStart, el('span', { class: 'ui-push' }), el('div', { class: 'ui-row app-foot__end' }, footEnd));
  const bar = createBar({ current, steps, back });
  const element = el('div', { class: `app ${steps ? 'app--steps' : ''}`, 'data-view': view }, bar,
    el('div', { class: 'app-work' }, left?.element, el('main', { class: 'app-main', id: 'main', tabindex: -1 }, main), right?.element), foot);
  // Phones have no side columns: keep their guide accessible in the compact bar.
  if (right) {
    const narrow = matchMedia('(max-width: 859.98px)');
    const placeGuide = () => {
      if (narrow.matches) bar.insertBefore(right.control, bar.querySelector('.app-theme-wrap'));
      else right.rail.append(right.control);
    };
    narrow.addEventListener('change', placeGuide);
    placeGuide();
  }
  if (foot) trackFoot(foot);
  return { element, showView: (next) => { element.dataset.view = next; } };
}

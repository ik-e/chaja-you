import { mountAccent } from './ui/accent-picker.js';
import { el } from './ui/dom.js';

// 온보딩과 로그인(I1)이 들어오기 전까지 보이는 화면이다.
document.getElementById('root').replaceChildren(el('div', { class: 'focus-page' }, el('p', { class: 'logo' }, 'chajayou', el('span', {}, 'Lesson')), el('h1', {}, '화면을 준비하고 있습니다')));
mountAccent();

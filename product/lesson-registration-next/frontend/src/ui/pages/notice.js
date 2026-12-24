import { button } from '../button.js';
import { el } from '../dom.js';

/** 로그인 여부조차 확인하지 못했을 때. 온보딩을 대신 보이면 로그아웃된 것으로 오해한다. */
export function failedPage(failure, onRetry) {
  const element = el('main', { class: 'focus-page', id: 'main', tabindex: -1 }, el('p', { class: 'logo' }, 'chajayou', el('span', {}, 'Lesson')), el('h1', {}, '연결하지 못했습니다'),
    el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, '로그인 상태를 확인하지 못했습니다. 잠시 후 다시 시도해 주세요.'), button('다시 시도', { grade: 'primary', onClick: onRetry }),
    el('details', { class: 'ui-details' }, el('summary', {}, '자세히'), el('p', {}, el('code', {}, [failure.code, failure.requestId].filter(Boolean).join(' · ')))));
  return { element, title: '연결하지 못했습니다 · 차자유 레슨' };
}
export const waitingPage = (text) => ({ element: el('main', { class: 'focus-page', id: 'main', tabindex: -1 }, el('p', { class: 'ui-sub', role: 'status' }, text)), title: '차자유 레슨' });

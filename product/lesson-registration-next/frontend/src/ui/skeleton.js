import { el } from './dom.js';

/** 불러오는 동안 카드가 들어올 자리. 장식이라 읽지 않으므로 상태 글자를 따로 함께 둔다. */
export const skeletonCards = (count) => el('div', { class: 'skeletons', 'aria-hidden': 'true' }, Array.from({ length: count }, () => el('div', { class: 'skeleton' }, el('i'), el('i'), el('i'))));

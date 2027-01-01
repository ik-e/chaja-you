import { linkButton } from '../button.js';
import { el, svg } from '../dom.js';
import { createBar } from '../shell.js';
import { policyNav } from '../policy-links.js';
import { STEPS, stepPicture } from '../step-cards.js';

const DESCRIPTIONS = {
  write: '레슨 정보를 한 번 입력합니다.',
  approve: '플랫폼을 선택하고 필요한 경우 로그인합니다.',
  login: '전달할 내용을 확인하고 승인합니다.',
  result: '플랫폼별 처리 결과를 확인합니다.',
};
const IMPORT = ['플랫폼에서 가져오기', '#/platforms'];
const VARIANTS = {
  guest: { primary: ['시작하기 →', './login/'] },
  first: { primary: ['첫 레슨 작성하기 →', '#/lessons/new'], secondary: IMPORT },
  member: { primary: ['레슨으로 가기 →', '#/lessons'], secondary: IMPORT },
};

export function onboardingPage(kind) {
  const { primary, secondary } = VARIANTS[kind];
  const flowHead = el('h2', {}, '진행 절차');
  const cards = STEPS.map(({ id, name, picture }, i) =>
    el('li', {}, el('article', { class: 'ui-card ob-step' },
      el('div', { class: 'ob-step__header' }, el('span', { class: 'step-card__number' }, String(i + 1)), el('h3', { class: 'step-card__name' }, name)),
      el('p', { class: 'ob-step__note' }, DESCRIPTIONS[id]),
      stepPicture(picture ?? i))));
  const steps = el('ol', { class: 'ob-steps' }, cards);
  const spool = el('div', { class: 'ob-spool', 'aria-hidden': 'true' }, el('i'), el('b'), el('i'));
  const line = svg('path'); const thread = svg('svg', { class: 'ob-thread', 'aria-hidden': 'true' }, line);
  const actions = el('div', { class: 'ob-hero__actions' }, linkButton(primary[0], { grade: 'primary', href: primary[1] }), secondary && linkButton(secondary[0], { grade: 'secondary', href: secondary[1] }));
  const main = el('main', { class: 'ob', id: 'main', tabindex: -1 }, thread,
    el('section', { class: 'ob-hero' }, el('h1', {}, el('mark', {}, 'Write ONCE!'), el('span', { class: 'ob-chip', 'aria-hidden': 'true' }, 'allio')),
      el('p', { class: 'ob-hero__value' }, '레슨을 한 번 작성하고 ', el('b', {}, '여러 플랫폼에 등록·수정·관리'), '하세요.'), actions, spool),
    el('div', { class: 'ob-flow' }, flowHead), steps);
  const element = el('div', { class: 'app' }, createBar(kind === 'guest' ? { end: linkButton('로그인', { grade: 'tertiary', href: './login/' }) } : {}), main,
    el('footer', { class: 'ob-end', id: 'landing-policy' }, policyNav()));
  const observer = new ResizeObserver(() => {
    if (main.isConnected && spool.checkVisibility()) drawThread({ main, thread, line, spool, steps, flowHead });
  });
  observer.observe(main);
  return { element, title: '올리오', dispose: () => observer.disconnect() };
}

/** 실타래 장식은 읽는 내용을 가리지 않도록 카드 뒤의 빈 공간에서 마무리한다. */
function drawThread({ main, thread, line, spool, steps, flowHead }) {
  const base = main.getBoundingClientRect(); const w = base.width;
  const box = (node) => { let top = 0; let left = 0; for (let n = node; n !== main; n = n.offsetParent) { top += n.offsetTop; left += n.offsetLeft; } return { top, left, bottom: top + node.offsetHeight, right: left + node.offsetWidth }; };
  const reel = box(spool); const row = box(steps); const head = box(flowHead);
  const loop = 'c -44 12, -66 46, -28 54 s 60 -52, 4 -58';
  const d = `M ${reel.right - 60} ${reel.bottom - 20} C ${w - 10} ${reel.bottom + 100}, ${w * 0.89} ${head.top - 60}, ${w * 0.76} ${head.top - 20} ${loop} S ${w * 0.62} ${row.top - 10}, ${w * 0.60} ${row.top + 20} L ${w * 0.60} ${row.bottom - 10}`;
  thread.setAttribute('viewBox', `0 0 ${w} ${base.height}`); line.setAttribute('d', d);
}

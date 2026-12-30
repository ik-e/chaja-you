import { button, linkButton } from '../button.js';
import { el, svg } from '../dom.js';
import { createBar } from '../shell.js';
import { policyNav } from '../policy-links.js';
import { STEPS, playStep, stepPicture } from '../step-cards.js';

const DETAILS = {
  write: { card: '내용을 적고 등록할 플랫폼 고르기', wait: '지금 할 차례입니다', lead: '레슨 내용을 한 번 적고, 등록할 플랫폼을 고릅니다.',
    does: ['채운 항목 수를 막대로 보여 드려 남은 양을 바로 알 수 있습니다.', '작성 중인 내용, 저장한 레슨, 플랫폼에 올린 내용을 섞지 않고 따로 보관합니다.', '서버 내용이 바뀌어 있으면 자동으로 덮어쓰지 않고 비교해 보여 드립니다.', '이미 올린 레슨은 플랫폼에서 제목을 불러와 이어서 쓸 수 있습니다.'],
    side: ['저장해도 플랫폼은 그대로', '저장은 차자유에만 합니다. 승인하기 전에는 플랫폼에 아무것도 보내지 않습니다.'] },
  approve: { card: '플랫폼 선택과 로그인 확인', wait: '레슨 작성 후 진행합니다', lead: '등록하거나 수정할 플랫폼을 고르고 로그인 상태와 등록물을 확인합니다.',
    does: ['필요한 플랫폼을 여러 개 선택합니다.', '로그인이 필요한 경우 직접 로그인합니다.', '로그인이 확인되면 등록물과 현재 입력값을 확인합니다.'],
    side: ['비밀번호는 저장하지 않습니다', '인증이 필요한 경우에만 로그인 화면을 엽니다.'] },
  login: { card: '변경할 내용 확인하고 승인', wait: '플랫폼 확인 후 진행합니다', lead: '플랫폼에 전달할 값을 확인하고 승인합니다.',
    does: ['등록할 내용과 수정할 항목을 확인합니다.', '입력 보완이 필요하면 레슨 입력폼에서 수정합니다.', '승인한 작업만 외부에 반영합니다.'],
    side: ['승인 전에는 외부 변경이 없습니다', '확인되지 않은 작업은 실행하지 않습니다.'] },
  result: { card: '플랫폼 반영과 차자유 기록을 나눠 표시', wait: '처리가 끝나면 열립니다', lead: '플랫폼에 반영됐는지와 차자유에 기록됐는지를 나눠 보여 드립니다.',
    does: ['결과를 확인하지 못하면 다시 올리지 않고 현재 상태부터 확인합니다.', '등록, 노출, 심사, 수강 요청을 등록물마다 봅니다.', '기존 등록물도 불러와 함께 관리합니다.'] },
};
const IMPORT = ['플랫폼에서 가져오기', '#/platforms'];
/** guest: 로그인 전, first: 레슨 0개, member: 로고로 다시 보는 경우 */
const VARIANTS = {
  guest: { primary: ['시작하기 →', './login/'], note: 'Google 계정으로 시작 · 승인하기 전에는 플랫폼에 아무것도 올라가지 않습니다' },
  first: { primary: ['첫 레슨 작성하기 →', '#/lessons/new'], secondary: IMPORT, note: '이미 올린 레슨이 있으면 플랫폼에서 가져올 수 있습니다' },
  member: { primary: ['레슨으로 가기 →', '#/lessons'], secondary: IMPORT, note: '승인하기 전에는 플랫폼에 아무것도 올라가지 않습니다' },
};

export function onboardingPage(kind) {
  const { primary, secondary, note } = VARIANTS[kind];
  const cta = (grade) => linkButton(primary[0], { grade, href: primary[1] });

  const parts = STEPS.map(({ id, name }, i) => {
    const { lead, does, side } = DETAILS[id];
    const heading = el('h2', { tabindex: -1 }, el('b', { class: 'ob-number' }, String(i + 1)), el('span', {}, name));
    const aside = side ? el('div', { class: 'ui-card ob-side' }, el('h3', {}, side[0]), el('p', { class: 'ui-sub' }, side[1]))
      : el('div', { class: 'ob-verdict' }, el('p', {}, '결과 예시'), el('h3', {}, '등록했습니다'), el('p', {}, '플랫폼 반영과 차자유 기록을 모두 확인했습니다.'));
    return { heading, element: el('section', { class: 'ob-part' }, el('span', { class: 'ob-part__script', 'aria-hidden': 'true' }, id), heading, el('p', { class: 'ob-part__lead' }, lead),
      el('div', { class: 'ob-part__cards' }, el('div', { class: 'ui-card' }, el('h3', {}, '이 단계에서 하는 일'), el('ol', {}, does.map((x) => el('li', {}, x)))), aside)) };
  });
  const flowHead = el('h2', { tabindex: -1 }, '한눈에 보는 진행 절차');
  const cards = STEPS.map(({ id, name, picture }, i) => {
    const now = kind === 'first' && i === 0; const locked = kind === 'first' && i > 0;
    const card = el('button', { type: 'button', class: `step-card step-card--tall ${now ? 'is-now' : ''} ${locked ? 'is-locked' : ''}`, 'aria-current': now ? 'step' : null, on: { click: () => jump(parts[i].heading), pointerenter: () => playStep(card) } },
      stepPicture(picture ?? i), el('span', { class: 'step-card__top' }, el('span', { class: 'step-card__number' }, String(i + 1)), kind === 'first' ? el('span', { class: 'step-card__state' }, now ? '지금 단계' : '아직 잠김') : el('span', { class: 'step-card__state', 'aria-hidden': 'true' }, id)),
      el('strong', { class: 'step-card__name' }, name), el('span', { class: 'step-card__note' }, kind === 'first' ? DETAILS[id].wait : DETAILS[id].card));
    return el('li', {}, card);
  });
  const spool = el('div', { class: 'ob-spool', 'aria-hidden': 'true' }, el('i'), el('b'), el('i'));
  const steps = el('ol', { class: 'ob-steps' }, cards);
  const vow = el('section', { class: 'ob-vow' }, el('div', {}, el('h2', {}, '차자유의 약속'), el('p', { class: 'ui-sub' }, '플랫폼 비밀번호와 인증번호를 저장하지 않습니다.'), el('p', { class: 'ui-sub' }, '강사님이 승인하지 않으면 등록·수정·삭제하지 않습니다.')));
  const line = svg('path'); const thread = svg('svg', { class: 'ob-thread', 'aria-hidden': 'true' }, line);
  const actions = el('div', { class: 'ob-hero__actions' }, cta('primary'), secondary ? linkButton(secondary[0], { grade: 'secondary', href: secondary[1] }) : button('진행 절차 보기', { grade: 'secondary', onClick: () => jump(flowHead) }));
  const main = el('main', { class: 'ob', id: 'main', tabindex: -1 }, thread,
    el('section', { class: 'ob-hero' }, el('p', { class: 'ob-hero__eyebrow' }, 'One Lesson, Every Platform.'), el('h1', {}, el('mark', {}, 'Write ONCE!'), el('span', { class: 'ob-chip', 'aria-hidden': 'true' }, 'chajayou')),
      el('p', { class: 'ob-hero__value' }, '레슨을 한 번만 쓰면 ', el('b', {}, '여러 플랫폼 등록과 관리'), '까지 차자유가 이어 드립니다.'), el('p', { class: 'ob-hero__flow' }, '레슨 작성 → 플랫폼 선택 및 로그인 → 업무 확정 승인 → 결과 확인', el('span', {}, ', 한 줄로 따라가 볼까요?')), actions, el('p', { class: 'ui-sub' }, note), spool),
    el('div', { class: 'ob-flow' }, flowHead, el('p', { class: 'ui-sub' }, '카드를 누르면 아래 설명으로 이동합니다.')), steps, parts.map((p) => p.element), vow);

  const middle = kind === 'guest' ? el('nav', { class: 'ob-nav', 'aria-label': '진행 절차' }, STEPS.map(({ name }, i) => el('button', { type: 'button', on: { click: () => jump(parts[i].heading) } }, el('b', {}, String(i + 1)), el('span', {}, name)))) : null;
  const element = el('div', { class: 'app' }, createBar(kind === 'guest' ? { middle, end: linkButton('로그인', { grade: 'tertiary', href: './login/' }) } : {}), main,
    el('footer', { class: 'ob-end', id: 'landing-policy' }, el('p', {}, 'chajayou · 음악 레슨 강사를 위한 여러 플랫폼 등록·관리'), policyNav()));

  const appear = new IntersectionObserver((entries) => { for (const e of entries) if (e.isIntersecting) { e.target.classList.remove('is-waiting'); appear.unobserve(e.target); } });
  for (const { element: part } of parts) { part.classList.add('is-waiting'); appear.observe(part); }
  new ResizeObserver(() => { if (main.isConnected && spool.checkVisibility()) drawThread({ main, thread, line, spool, steps, flowHead, parts, vow }); }).observe(main);
  return { element, title: '차자유 레슨' };
}

const pace = () => (matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth');
function jump(heading) { heading.focus({ preventScroll: true }); heading.scrollIntoView({ block: 'start', behavior: pace() }); }

/** 실타래에서 시작해 각 설명의 오른쪽 빈 곳을 돌아 약속까지 잇는다. 좌표는 카드 위치에서 계산한다. */
function drawThread({ main, thread, line, spool, steps, flowHead, parts, vow }) {
  const base = main.getBoundingClientRect(); const w = base.width;
  // 나타나는 동안의 이동은 빼고 멈춘 자리를 재야 해서 offset 값을 쓴다.
  const box = (node) => { let top = 0; let left = 0; for (let n = node; n !== main; n = n.offsetParent) { top += n.offsetTop; left += n.offsetLeft; } return { top, left, bottom: top + node.offsetHeight, right: left + node.offsetWidth }; };
  const loop = 'c -44 12, -66 46, -28 54 s 60 -52, 4 -58'; const reel = box(spool); const row = box(steps); const head = box(flowHead);
  let x = w * 0.6; let y = row.bottom - 10;
  const d = [`M ${reel.right - 60} ${reel.bottom - 20} C ${w - 10} ${reel.bottom + 120}, ${w * 0.84} ${head.top - 44}, ${w * 0.76} ${head.top - 34} ${loop} S ${w * 0.62} ${row.top - 10}, ${x} ${row.top + 20} L ${x} ${y}`];
  for (const { element } of parts) {
    const cards = box(element.querySelector('.ob-part__cards'));
    d.push(`C ${x + 30} ${y + 80}, ${w * 1.04} ${cards.top - 142}, ${w * 0.88} ${cards.top - 92} ${loop} S ${w * 0.8} ${cards.top - 10}, ${w * 0.78} ${cards.top + 20}`);
    x = w * 0.5; y = cards.bottom - 10; d.push(`L ${x} ${y}`);
  }
  const end = box(vow); d.push(`C ${x} ${y + 50}, ${w * 0.8} ${end.top - 50}, ${w * 0.84} ${end.top + 10}`);
  thread.setAttribute('viewBox', `0 0 ${w} ${base.height}`); line.setAttribute('d', d.join(' '));
}

import { disclosure, el, svg } from './dom.js';

// 온보딩, 레슨, 대행 업무, 모바일이 모두 이 이름을 쓴다. 다른 파일에 다시 적지 않는다.
export const STEPS = Object.freeze([
  { id: 'write', name: '레슨 작성', picture:0 }, { id: 'approve', name: '플랫폼 선택 및 로그인', picture:2 },
  { id: 'login', name: '업무 확정 승인', picture:1 }, { id: 'result', name: '결과 확인', picture:3 },
].map(Object.freeze));
const STATES = { now: '지금 단계', done: '완료', running: '진행 중', open: '열 수 있음', locked: '아직 잠김' };

const ACCENT = 'var(--c-cta-primary)';
const SURFACE = 'var(--c-surface)';
const p = (d, props) => svg('path', { d, ...props });
const rect = (x, y, width, height, rx, props) => svg('rect', { x, y, width, height, rx, ...props });
const circle = (cx, cy, r, props) => svg('circle', { cx, cy, r, ...props });
const drawn = (d, delay = '', stroke = ACCENT) => p(d, { class: `m-draw ${delay}`, pathLength: 1, stroke, 'stroke-width': 3 });
const PICTURES = [
  () => [rect(20, 6, 44, 48, 5, { fill: SURFACE }), drawn('M28 18h26'), drawn('M28 28h28', 'd1'), drawn('M28 38h16', 'd2'), svg('g', { class: 'm-slide' }, p('M76 20l7 7-21 21-10 3 3-10z', { fill: 'var(--c-pink-2)' }))],
  () => [rect(12, 6, 72, 48, 5, { fill: SURFACE }), rect(20, 13, 11, 11, 3), drawn('M22.5 18.5l2.500 2.500 4-5'), p('M38 19h34'), rect(20, 29, 11, 11, 3), drawn('M22.5 34.5l2.500 2.500 4-5', 'd2'), p('M38 35h20'), rect(56, 43, 22, 7, 3.5, { class: 'm-press', fill: ACCENT, stroke: 'none' })],
  () => [rect(12, 6, 72, 48, 5, { fill: SURFACE }), p('M12 15h72'), rect(26, 20, 44, 9, 3), svg('g', { fill: ACCENT, stroke: 'none' }, circle(33, 24.5, 2, { class: 'm-pop' }), circle(40, 24.5, 2, { class: 'm-pop d1' }), circle(47, 24.5, 2, { class: 'm-pop d2' })), rect(26, 35, 44, 11, 5.5, { class: 'm-press', fill: ACCENT, stroke: 'none' }), p('M42 40.5h12', { stroke: SURFACE })],
  () => [rect(18, 6, 44, 48, 5, { fill: SURFACE }), p('M26 18h22M26 27h28M26 36h14'), circle(66, 40, 13, { class: 'm-pop', fill: ACCENT, stroke: SURFACE, 'stroke-width': 3 }), drawn('M60 40l4.500 4.500 8-9', 'd2', SURFACE)],
];
export const stepPicture = (index) => el('span', { class: 'step-card__picture', 'aria-hidden': 'true' },
  svg('svg', { viewBox: '0 0 96 60', fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, ...PICTURES[index]()));

/** One compact progress list in the header, with a dropdown on narrow screens. */
export function createStepCards({ onOpen, onLocked, definitions = STEPS }) {
  let states = [];
  const choose = (i) => {
    const wasOpen = element.hasAttribute('data-open');
    mini.close();
    if (wasOpen && toggle.checkVisibility()) toggle.focus({ preventScroll: true });
    const s = states[i];
    if (s.state === 'locked') onLocked(definitions[i].id, s.note); else onOpen(definitions[i].id);
  };
  const items = definitions.map((step, i) => {
    const number = el('b', { 'aria-hidden': 'true' });
    const note = el('span', { class: 'mini-step__note' });
    return { element: el('button', { type: 'button', class: 'mini-step', on: { click: () => choose(i) } }, number, el('span', { class: 'mini-step__name' }, step.name), note), number, note };
  });
  const toggle = el('button', { type: 'button', class: 'steps-mini__toggle' });
  const element = el('nav', { class: 'steps-mini', 'aria-label': '진행 단계' }, toggle, el('ol', {}, items.map((m) => el('li', {}, m.element))));
  const mini = disclosure(toggle, element);
  function update(next) {
    if (next.length !== definitions.length || next.some((s) => !(s.state in STATES))) throw new TypeError('단계와 상태 수가 일치해야 합니다.');
    const viewed = next.findIndex((s) => s.state === 'now');
    const at = viewed >= 0 ? viewed : Math.max(0, next.findIndex((s) => s.state === 'running'));
    next.forEach(({ state, note }, i) => {
      const item = items[i];
      item.number.textContent = state === 'done' ? '✓' : String(i + 1);
      item.note.textContent = note ? `${STATES[state]} · ${note}` : STATES[state];
      item.element.title = `${definitions[i].name}: ${item.note.textContent}`;
      item.element.setAttribute('aria-label', item.element.title);
      for (const s of Object.keys(STATES)) item.element.classList.toggle(`is-${s}`, s === state);
      if (i === at) item.element.setAttribute('aria-current', 'step'); else item.element.removeAttribute('aria-current');
      if (state === 'locked') item.element.setAttribute('aria-disabled', 'true'); else item.element.removeAttribute('aria-disabled');
    });
    states = next;
    toggle.replaceChildren(el('b', {}, `${at + 1}/${definitions.length}`), ` ${definitions[at].name}`, el('span', { 'aria-hidden': 'true' }, ' ▾'));
  }
  return { element, update };
}

 /** Visible workflow: select/login + verify, approve, execute and see results. */
export function createWorkStepCards({onOpen,onLocked,includeLesson=true}) {
  let resultView='login';
  const definitions=[...(includeLesson?[{id:'lesson',name:STEPS[0].name,picture:0}]:[]),{id:'write',name:STEPS[1].name,picture:2},{id:'approve',name:STEPS[2].name,picture:1},{id:'result',name:STEPS[3].name,picture:3}];
  const cards=createStepCards({definitions,onOpen:id=>onOpen(id==='result'?resultView:id),onLocked});
  const update=cards.update;
  return {...cards,update(states){
    const [write,approve,login,result]=states;
    resultView=result.state==='locked'?'login':'result';
    const running=login.state==='now'||result.state==='locked'&&login.state==='running';
    const execution=running?{...login,note:login.note,state:login.state}:result;
    update([...(includeLesson?[{state:'done',note:'레슨 작성 내용 보기'}]:[]),write,approve,execution]);
  }};
}

import { prefs } from '../core/prefs.js';
import { iconButton } from './button.js';
import { disclosure, el, svg } from './dom.js';
import { progressBar } from './progress.js';

// 온보딩, 레슨, 대행 업무, 모바일이 모두 이 이름을 쓴다. 다른 파일에 다시 적지 않는다.
export const STEPS = Object.freeze([
  { id: 'write', name: '레슨 작성' }, { id: 'approve', name: '확인하고 승인' },
  { id: 'login', name: '플랫폼 로그인' }, { id: 'result', name: '제출 결과' },
].map(Object.freeze));
const STATES = { now: '지금 단계', done: '완료', running: '진행 중', open: '열 수 있음', locked: '아직 잠김' };
const FOLD_KEY = 'cju.steps.folded';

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

// 그림은 단계가 바뀌거나 가리킬 때 한 번만 움직인다. 같은 클래스를 다시 붙이려면 배치를 한 번 읽어야 처음부터 재생된다.
export function playStep(card) { card.classList.remove('is-playing'); card.getBoundingClientRect(); card.classList.add('is-playing'); }

export function createStepCards({ onOpen, onLocked, definitions = STEPS }) {
  const compact = definitions.length === 3;
  let states = [];
  const choose = (i) => { mini.close(); const s = states[i]; if (s.state === 'locked') onLocked(definitions[i].id, s.note); else onOpen(definitions[i].id); };

  const cards = definitions.map((step, i) => {
    const number = el('span', { class: 'step-card__number' }); const state = el('span', { class: 'step-card__state' }); const note = el('span', { class: 'step-card__note' });
    const bar = progressBar({ label: `${step.name} 진행`, value: 0, unit: '%' });
    const element = el('button', { type: 'button', class: 'step-card', on: { click: () => choose(i), pointerenter: () => playStep(element) } },
      stepPicture(step.picture ?? i), el('span', { class: 'step-card__top' }, number, state), el('strong', { class: 'step-card__name' }, step.name), note);
    return { element, number, state, note, bar };
  });
  const minis = definitions.map((step, i) => {
    const number = el('b'); const note = el('span', { class: 'mini-step__note' });
    return { element: el('button', { type: 'button', class: 'mini-step', on: { click: () => choose(i) } }, number, el('span', { class: 'mini-step__name' }, step.name), note), number, note };
  });
  const segments = definitions.map(() => el('i'));
  const foldButton = iconButton('⌃', '단계 카드 접기', { on: { click: () => fold(true) } });
  const unfoldButton = iconButton('⌄', '단계 카드 펼치기', { class: 'steps-mini__unfold', on: { click: () => fold(false) } });
  // 막대는 버튼 밖에 둔다. 버튼 안의 역할은 보조공학에서 사라진다.
  const element = el('nav', { class: 'steps', 'data-work-flow': compact ? '1' : null, 'aria-label': '진행 단계' }, el('ol', {}, cards.map((c) => el('li', {}, c.element, c.bar.element))), foldButton);
  const segmentBar = el('div', { class: 'steps-segments', 'data-work-flow': compact ? '1' : null, 'aria-hidden': 'true' }, segments);
  const toggle = el('button', { type: 'button', class: 'steps-mini__toggle' });
  const miniElement = el('nav', { class: 'steps-mini', 'aria-label': '진행 단계 줄여 보기' }, toggle, el('ol', {}, minis.map((m) => el('li', {}, m.element))), unfoldButton);
  const mini = disclosure(toggle, miniElement);

  function fold(folded, { focus = true } = {}) {
    for (const node of [element, miniElement]) node.toggleAttribute('data-folded', folded);
    if (focus) { (folded ? unfoldButton : foldButton).focus({ preventScroll: true }); prefs.remember(FOLD_KEY, folded ? '1' : '0'); }
  }
  fold(prefs.getItem(FOLD_KEY) === '1', { focus: false });

  /** 네 단계의 { state: now|done|running|open|locked, note, percent }. 요소를 다시 만들지 않아 초점과 그림이 유지된다. */
  function update(next) {
    if (next.length !== definitions.length || next.some((s) => !(s.state in STATES))) throw new TypeError('단계와 상태 수가 일치해야 합니다.');
    next.forEach(({ state, note, percent }, i) => {
      const changed = states[i]?.state !== state; const mark = state === 'done' ? '✓' : String(i + 1); const card = cards[i];
      card.number.textContent = mark; card.state.textContent = STATES[state]; card.note.textContent = note; card.note.title = note;
      card.bar.set(state === 'running' ? null : { done: 100, open: 0, locked: 0 }[state] ?? percent ?? null);
      minis[i].number.textContent = mark; minis[i].note.textContent = state === 'locked' ? note : STATES[state];
      for (const node of [card.element, minis[i].element, segments[i]]) for (const s of Object.keys(STATES)) node.classList.toggle(`is-${s}`, s === state);
      for (const node of [card.element, minis[i].element]) {
        if (state === 'now' || state === 'running') node.setAttribute('aria-current', 'step'); else node.removeAttribute('aria-current');
        if (state === 'locked') node.setAttribute('aria-disabled', 'true'); else node.removeAttribute('aria-disabled');
      }
      if (changed && (state === 'now' || state === 'running')) playStep(card.element);
    });
    states = next;
    const at = Math.max(0, next.findIndex((s) => s.state === 'now' || s.state === 'running'));
    toggle.replaceChildren(el('b', {}, `${at + 1}/${definitions.length}`), ` ${definitions[at].name}`, el('span', { 'aria-hidden': 'true' }, ' ▾'));
  }
  return { element, miniElement, segmentBar, update };
}

/** Selection and confirmation are one visible phase; internal approval remains mandatory. */
export function createWorkStepCards({onOpen,onLocked}) {
  let selectionView='write';
  const definitions=[{id:'selection',name:'대상 선택·확인',picture:1},{id:'login',name:'필요 시 로그인',picture:2},{id:'result',name:'결과 확인',picture:3}];
  const cards=createStepCards({definitions,onOpen:id=>onOpen(id==='selection'?selectionView:id),onLocked});
  const update=cards.update;
  return {...cards,update(states){
    const [write,approve,login,result]=states;
    selectionView=write.state==='now'?'write':approve.state==='now'||approve.state==='done'||approve.state==='open'?'approve':'write';
    const selected=write.state==='now'?write:approve.state==='now'?approve:write.state==='done'&&(approve.state==='done'||approve.state==='locked')?{...write,state:'done',note:'대상 확인 완료'}:write;
    update([selected,login,result]);
  }};
}

import { el } from '../dom.js';
import { guideContent } from '../guide.js';
import { createPanel } from '../panels.js';
import { createShell } from '../shell.js';
import { skeletonCards } from '../skeleton.js';
import { createStepCards } from '../step-cards.js';

const PAGES = { lessons: ['write', '레슨', '레슨 목록'], platforms: ['platform', '플랫폼', '플랫폼 목록'] };

/** 레슨이나 플랫폼 화면을 여는 동안. 단계 카드와 좌우 패널의 자리를 미리 잡아 내용이 들어올 때 흔들리지 않게 한다. */
export function loadingPage(section, { list = false } = {}) {
  const [script, name, listName] = PAGES[section]; const status = el('p', { class: 'ui-sub', role: 'status' }, `${name} 화면을 불러오고 있습니다.`);
  const steps = section === 'lessons' ? createStepCards({ onOpen: () => {}, onLocked: () => {} }) : null; steps?.update([{state:'now',note:'불러오는 중',percent:0},{state:'locked',note:'플랫폼 선택으로 진행하면 열림'},{state:'locked',note:'플랫폼 로그인 및 등록물 확인 후 열림'},{state:'locked',note:'처리가 끝나면 열림'}]);
  // 좁은 화면에서는 목록과 내용 중 하나만 보이므로 상태 글자를 보이는 쪽에 둔다.
  const left = createPanel({ side: 'left', title: listName, content: [list && status, skeletonCards(4)].filter(Boolean) }); const right = createPanel({ side: 'right', title: '이 화면 가이드', content: guideContent(section) });
  const head = el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true', hidden:true }, script), el('h1', {}, name));
  return { element: createShell({ current: section, steps, left, right, main: [head, !list && status, skeletonCards(2)].filter(Boolean), view: list ? 'list' : 'main' }).element, title: `${name} · 올리오` };
}

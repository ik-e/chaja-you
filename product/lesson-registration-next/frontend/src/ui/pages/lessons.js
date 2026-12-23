import { forgetEdit, readEdit } from '../../core/draft-recovery.js';
import { FILTERS, filterLessons, lessonLines, titleOf } from '../../core/lesson-list.js';
import { stepStates } from '../../core/work-steps.js';
import { button, linkButton } from '../button.js';
import { el } from '../dom.js';
import { createEditView } from '../lesson/edit-view.js';
import { createSide } from '../lesson/side.js';
import { createPanel } from '../panels.js';
import { createShell } from '../shell.js';
import { createStepCards } from '../step-cards.js';

// 다른 레슨이나 모바일의 편집 화면에 다녀와도 목록의 필터와 위치를 잃지 않게 한다. 문서가 바뀌면(로그아웃) 사라진다.
const memory = { filter: 'all', query: '', panel: 0, page: 0 };
const NEW = '#/lessons/new';
export const editHash = (edit) => (edit.lessonId ? `#/lessons/${edit.lessonId}` : NEW);

/** 대행 업무의 첫 단계도 같은 목록을 접어 둔 채로 쓴다. */
export function createList({ lessons, names, currentId, notice = null, openAtFirst = true }) {
  let all = lessons; const rows = el('div', { class: 'lesson-list' });
  const chips = FILTERS.map((f) => el('button', { type: 'button', class: 'ui-filter', on: { click: () => { memory.filter = f.id; draw(); } } }));
  const search = el('input', { class: 'ui-input', type: 'search', placeholder: '레슨 제목 검색', 'aria-label': '레슨 제목 검색', on: { input: () => { memory.query = search.value; draw(); } } }); search.value = memory.query;
  const panel = createPanel({ side: 'left', title: '레슨 목록', count: all.length, openAtFirst, content: [notice, linkButton('＋ 새 레슨', { grade: 'tertiary', href: NEW }), search, el('div', { class: 'ui-row', role: 'group', 'aria-label': '레슨 거르기' }, chips), rows].filter(Boolean) });
  const row = (l) => { const { saved, news, changed } = lessonLines(l, names); return el('a', { class: 'list-item', href: `#/lessons/${l.lesson_id}`, 'aria-current': l.lesson_id === currentId ? 'page' : null, on: { click: () => { memory.panel = panel.body.scrollTop; memory.page = scrollY; } } }, el('strong', {}, titleOf(l)), el('span', {}, saved), news && el('span', {}, news, changed && el('b', { class: 'ui-badge ui-badge--accent' }, '새 소식'))); };
  function draw() {
    FILTERS.forEach((f, i) => { chips[i].textContent = `${f.name} ${filterLessons(all, { filter: f.id, query: '' }).length}`; chips[i].setAttribute('aria-pressed', String(f.id === memory.filter)); });
    const shown = filterLessons(all, memory); rows.replaceChildren(...(shown.length > 0 ? shown.map(row) : [el('p', { class: 'ui-sub', role: 'status' }, '조건에 맞는 레슨이 없습니다.'), button('필터 초기화', { grade: 'tertiary', onClick: () => { Object.assign(memory, { filter: 'all', query: '' }); search.value = ''; draw(); search.focus(); } })])); panel.setCount(all.length);
  }
  draw();
  return { panel, update(next, id) { all = next; currentId = id; draw(); } };
}

/** SCR-010. route: lessons(목록) | lesson | lesson-new */
export async function lessonsPage({ api, store, desk, toast, route, lessonId, lessons, failed = false, go, toWork, onRetry }) {
  const head = (title, text) => el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true' }, 'write'), el('h1', {}, title), text && el('p', {}, text));
  let now = null; let made = null; // 지금 서버에 있는 레슨과 마지막 진행률
  const steps = createStepCards({ onOpen: (id) => { if (id === 'approve') go('#/work/review'); else scrollTo({ top: 0 }); }, onLocked: (_, note) => toast.show(`아직 열 수 없습니다. ${note}`, 'warn') });
  const progress = (p) => { made = p; steps.update(stepStates({ stage: 'write', view: 'write', readable: Boolean(now) && desk.covers(now), notes: { write: p ? `입력 ${p.done}/${p.total}` : '레슨을 고르거나 새로 작성' }, percents: { write: p?.percent ?? 0 } })); }; progress(null);
  const title = (text) => `${text} · 차자유 레슨`;
  const error = (text, retry = onRetry) => el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, text), retry && button('다시 조회', { grade: 'tertiary', onClick: retry }));
  const plain = (main, more) => ({ ...createShell({ current: 'lessons', steps, main, ...more }), title: title('레슨') });
  if (failed) return plain([head('레슨'), error('레슨 목록을 불러오지 못했습니다. 저장한 레슨은 그대로 있습니다.')]);

  const kept = readEdit(store); const mine = kept && route !== 'lessons' && kept.lessonId === lessonId ? kept : null;
  const notice = kept && !mine && el('div', { class: 'ui-alert ui-alert--warn' }, el('span', {}, `저장하지 않은 입력이 이 탭에 있습니다: ${kept.form.lesson?.title || '(제목 없는 레슨)'}`), el('div', { class: 'ui-row' }, linkButton('이어서 쓰기', { grade: 'tertiary', href: editHash(kept) }), button('버리기', { grade: 'tertiary', onClick: () => { forgetEdit(store); notice.remove(); } })));
  if (route === 'lessons' && lessons.length === 0) {
    return plain([notice, el('section', { class: 'empty' }, el('h1', {}, '아직 레슨이 없습니다'), el('p', { class: 'ui-sub' }, '새로 작성하거나, 플랫폼에 올린 레슨을 가져올 수 있습니다.'), linkButton('＋ 새 레슨 작성', { grade: 'primary', href: NEW }), linkButton('플랫폼에서 가져오기', { grade: 'secondary', href: '#/platforms' }))].filter(Boolean));
  }
  const [platforms, read] = await Promise.all([api.call('P01'), route === 'lesson' ? api.call('L03', { params: { lesson_id: lessonId } }) : null]);
  const names = new Map((platforms.data ?? []).map((p) => [p.platform_id, p.name]));
  const list = createList({ lessons, names, currentId: lessonId, notice });
  if (route === 'lessons' || !read?.ok && route === 'lesson') {
    const side = createSide({ guide: 'lessons' }); const pick = route === 'lessons'; const gone = read?.code === 'NOT_FOUND';
    const footEnd = [linkButton('플랫폼에서 가져오기', { grade: 'secondary', href: '#/platforms' }), linkButton('＋ 새 레슨', { grade: 'primary', href: NEW })];
    const main = pick ? [head('레슨', '왼쪽 목록에서 레슨을 고르거나 새 레슨을 작성합니다.')] : [head('레슨'), error(gone ? '이 레슨을 찾을 수 없습니다. 삭제되었을 수 있습니다. 목록에서 다른 레슨을 골라 주세요.' : '레슨 내용을 불러오지 못했습니다. 저장한 내용은 그대로 있습니다.', gone ? null : onRetry)];
    return { ...plain(main, { left: list.panel, right: { element: side.panel.element, openSheet: side.openGuide }, footEnd, view: pick ? 'list' : 'main', back: pick ? null : { href: '#/lessons', label: '레슨 목록으로' } }), shown: () => { if (pick) { list.panel.body.scrollTop = memory.panel; scrollTo(0, memory.page); } } };
  }

  now = read?.data ?? null; const fix = desk.fix?.lesson_id === lessonId && lessonId ? desk.fix : null;
  let view = null; let sheetButton = null; const page = { title: title('레슨') };
  const side = createSide({ guide: 'lesson', onGo: (m) => view.goTo(m), onUnlink: (m) => view.unlink(m), sheetAction: () => { sheetButton = button('저장하고 등록할 플랫폼 고르기', { grade: 'primary', onClick: () => view.next() }); return sheetButton; } });
  side.syncAction = (from) => { sheetButton.textContent = from.textContent; sheetButton.disabled = from.disabled; };
  view = createEditView({
    api, store, toast, names, lesson: now, restored: mine, side, fix, onProgress: progress, onTitle: (text) => { page.title = title(text); if (page.element?.isConnected) document.title = page.title; },
    async onSaved(saved) {
      now = saved; desk.lessonSaved(saved); progress(made);
      if (location.hash === NEW) history.replaceState(null, '', `#/lessons/${saved.lesson_id}`);
      const next = await api.call('L02'); if (next.ok) list.update(next.data, saved.lesson_id); // 저장은 끝났으므로 목록을 못 읽어도 알리지 않는다.
    },
    onDeleted: () => go('#/lessons'), onNext: toWork,
  });
  const shell = createShell({ current: 'lessons', steps, left: list.panel, right: { element: side.panel.element, openSheet: side.openGuide }, main: view.main, footStart: view.footStart, footEnd: view.footEnd, back: { href: '#/lessons', label: '레슨 목록으로' } });
  return Object.assign(page, { element: shell.element, guard: view.guard, leave: view.leave, dispose: view.dispose, shown: () => { list.panel.body.scrollTop = memory.panel; view.showFix(); } });
}

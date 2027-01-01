// 공통 부품을 한 화면에서 확인하는 견본. 제품 이미지에는 들어가지 않는다. 내용은 모두 예시다.
import { mountAccent } from '../../src/ui/accent-picker.js';
import { mountTheme } from '../../src/ui/theme.js';
import { button } from '../../src/ui/button.js';
import { el, externalUrl } from '../../src/ui/dom.js';
import { openModal } from '../../src/ui/modal.js';
import { createPanel } from '../../src/ui/panels.js';
import { progressBar } from '../../src/ui/progress.js';
import { createShell } from '../../src/ui/shell.js';
import { createStepCards } from '../../src/ui/step-cards.js';
import { createToaster } from '../../src/ui/toast.js';

const toast = createToaster();
const log = [];
window.gallery = { log, toast, externalUrl };

const STATES = {
  write: [{ state: 'now', note: '입력 18/22', percent: 82 }, { state: 'locked', note: '저장하고 등록할 플랫폼을 고르면 열림' }, { state: 'locked', note: '승인하면 열림' }, { state: 'locked', note: '처리가 끝나면 열림' }],
  review: [{ state: 'done', note: '저장함' }, { state: 'now', note: '승인한 내용 보기' }, { state: 'running', note: '처리 중' }, { state: 'locked', note: '처리가 끝나면 열림' }],
  login: [{ state: 'done', note: '저장함' }, { state: 'done', note: '2곳 승인함' }, { state: 'running', note: '탈잉 로그인을 기다리는 중' }, { state: 'locked', note: '처리가 끝나면 열림' }],
};
const steps = createStepCards({ onOpen: (id) => { log.push(`open:${id}`); }, onLocked: (id, note) => { log.push(`locked:${id}`); toast.show(`아직 열 수 없습니다. ${note}`, 'warn'); } });
steps.update(STATES.write);
window.gallery.steps = (name) => steps.update(STATES[name]);

const item = (title, note, current) => el('button', { type: 'button', class: 'list-item', 'aria-current': current ? 'page' : null }, el('strong', {}, title), el('span', {}, note));
const left = createPanel({
  side: 'left', title: '레슨 목록', count: 5,
  content: [button('＋ 새 레슨', { grade: 'tertiary' }), el('input', { class: 'ui-input', type: 'search', placeholder: '레슨 제목 검색', 'aria-label': '레슨 제목 검색' }),
    item('힙합 기초 1:1 레슨', '저장함 · 작성 중', true), item('재즈 피아노 입문', '저장함'), item('랩 메이킹 클래스', '작성 중인 내용만 있음'), item('(제목 없는 레슨)', '작성 중인 내용만 있음'), item('보컬 코칭', '크몽에 올린 내용만 있음')],
});
const right = createPanel({
  side: 'right', title: '이 화면 가이드', sheetAction: () => button('플랫폼 선택', { grade: 'primary', onClick: () => steps.update(STATES.login) }),
  content: [el('section', { class: 'guide-box guide-box--now' }, el('h3', {}, '지금 할 일'), el('ol', {}, el('li', {}, '네 구역의 입력 항목을 채웁니다.'), el('li', {}, '플랫폼 선택을 누릅니다.'))),
    el('section', { class: 'guide-box' }, el('h3', {}, '알아 두세요'), el('ul', {}, el('li', {}, '저장은 차자유에만 합니다. 플랫폼에는 아무것도 보내지 않습니다.'))),
    el('section', { class: 'guide-box' }, el('h3', {}, '막혔을 때'), el('details', {}, el('summary', {}, '임시저장과 저장은 무엇이 다른가요?'), el('p', {}, '임시저장은 작성 중인 내용을, 저장은 올릴 때 쓸 레슨을 남깁니다.')))],
});

const askDelete = () => openModal({
  title: '레슨을 삭제할까요?', focusCancel: true,
  body: [el('p', {}, '차자유에 저장한 내용만 지웁니다. 플랫폼에 올린 등록물은 그대로 남습니다.')],
  actions: [{ label: '취소', grade: 'secondary', cancel: true }, {
    label: '레슨 삭제', grade: 'danger',
    onClick: async (modal) => { log.push('delete'); modal.setBusy(true, '삭제하고 있습니다.'); await new Promise((r) => { window.gallery.finish = r; }); modal.setBusy(false); modal.close('done'); toast.show('삭제했습니다(예시)', 'ok'); },
  }],
});
const field = (label, input, note, error) => el('label', { class: 'ui-field' }, el('span', { class: 'ui-field__label' }, label), input, note && el('span', { class: 'ui-field__note' }, note), error && el('span', { class: 'ui-field__error' }, error));
const card = (title, ...children) => el('section', { class: 'ui-card' }, el('h2', {}, title), ...children);
const row = (...children) => el('div', { class: 'ui-row' }, ...children);

const main = [
  el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true' }, 'write'), el('h1', {}, '공통 화면 견본'), el('p', {}, '버튼, 단계 카드, 좌우 패널, 강조색을 직접 눌러 확인합니다. 내용은 모두 예시입니다.')),
  card('작성 진행', el('p', { class: 'ui-sub' }, '입력 항목 22개 중 18개'), progressBar({ value: 18, max: 22, label: '작성 진행' }).element),
  el('div', { class: 'ui-alert ui-alert--warn' }, el('span', {}, '작성 중이던 레슨이 따로 있습니다.'), button('작성 중이던 레슨 가져오기', { grade: 'tertiary' })),
  el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, '저장하지 못했습니다. 입력한 내용은 그대로 있습니다.')),
  card('입력', field('레슨 제목', el('input', { class: 'ui-input', id: 'title', value: '힙합 기초 1:1 레슨' }), '12자'), field('금액', el('input', { class: 'ui-input', value: '오만 원', 'aria-invalid': 'true' }), null, '숫자만 적어 주세요. 예: 50000')),
  card('버튼', row(button('추가', { grade: 'add' }), button('임시저장', { grade: 'tertiary' }), button('상품 삭제', { grade: 'danger-entry' }), button('등록물 열기', { grade: 'link' }), button('지금은 누를 수 없음', { grade: 'tertiary', disabled: true }))),
  card('상태', row(...[['확인됨', 'ok'], ['확인 필요', 'warn'], ['진행 중', 'accent'], ['대기', 'idle'], ['임시저장 2', 'outline']].map(([t, k]) => el('span', { class: `ui-badge ui-badge--${k}` }, t)))),
  card('처리 중', el('p', { class: 'ui-sub' }, '탈잉에서 처리하고 있습니다.'), progressBar({ label: '탈잉 처리' }).element),
  card('알림', row(...[['info', '안내'], ['ok', '완료'], ['warn', '확인 필요'], ['error', '실패']].map(([tone, t]) => button(`${t} 알림`, { grade: 'tertiary', onClick: () => toast.show(`${t} 알림 예시`, tone) })))),
  card('단계 바꾸기', row(button('레슨 작성 중', { grade: 'tertiary', onClick: () => steps.update(STATES.write) }), button('로그인 대기 중', { grade: 'tertiary', onClick: () => steps.update(STATES.login) }))),
];
const shell = createShell({
  current: 'lessons', steps, left, right, main,
  footStart: [button('레슨 삭제', { grade: 'danger-entry', id: 'ask-delete', onClick: askDelete })],
  footEnd: [button('임시저장', { grade: 'tertiary', onClick: () => toast.show('임시저장했습니다(예시)', 'ok') }), button('저장', { grade: 'secondary', onClick: () => toast.show('저장했습니다(예시)', 'ok') }), button('플랫폼 선택', { grade: 'primary', onClick: () => steps.update(STATES.login) })],
});
document.getElementById('root').append(shell.element);
window.gallery.shell = shell;
mountAccent(mountTheme());

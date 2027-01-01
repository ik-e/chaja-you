import { compareRows } from '../../core/draft-recovery.js';
import { button } from '../button.js';
import { el } from '../dom.js';
import { openModal } from '../modal.js';
import { optionList } from '../option-list.js';

const CANCEL = { label: '취소', grade: 'secondary', cancel: true };

/** SCR-013. 고르기 전에는 아무것도 보내지 않는다. */
export function askConflict({ mine, theirs, onMine, onTheirs }) {
  const rows = compareRows(mine, theirs); let every = false; const body = el('tbody'); const note = el('span', { class: 'ui-sub' });
  const cell = (name, value) => el('td', { 'data-label': name }, value ?? el('span', { class: 'ui-sub' }, '없음'));
  const toggle = button('전체 항목 보기', { grade: 'tertiary', onClick: () => { every = !every; draw(); } });
  function draw() {
    const shown = rows.filter((r) => every || r.differs); toggle.textContent = every ? '다른 항목만 보기' : '전체 항목 보기'; note.textContent = every ? '다른 항목은 굵게 표시합니다.' : shown.length > 0 ? '같은 항목은 표시하지 않습니다.' : '화면에 보이는 값은 모두 같고 저장된 모양만 다릅니다.';
    body.replaceChildren(...shown.map((r) => el('tr', { class: r.differs ? 'is-different' : '' }, el('th', { scope: 'row' }, r.label), cell('내가 작성한 내용', r.mine), cell('서버에 저장된 내용', r.theirs))));
  }
  draw();
  return openModal({
    title: '어떤 내용으로 저장할까요?', size: 'md',
    body: [el('p', {}, '편집하는 동안 서버에 저장된 내용이 바뀌었습니다. 자동으로 합치지 않습니다.'), el('table', { class: 'compare' }, el('thead', {}, el('tr', {}, ['항목', '내가 작성한 내용', '서버에 저장된 내용'].map((x) => el('th', { scope: 'col' }, x)))), body), el('div', { class: 'ui-row' }, note, toggle)],
    actions: [{ label: '계속 편집', grade: 'tertiary', cancel: true, start: true }, { label: '서버 내용 불러오기', grade: 'secondary', onClick: (m) => { m.close('theirs'); onTheirs(); } }, { label: '내 내용으로 저장', grade: 'primary', onClick: (m) => { m.close('mine'); onMine(); } }],
  });
}
/** SCR-014와 변형 */
export const askDeleteLesson = ({ title, kinds, platforms, reason, onConfirm }) => openModal({
  title: '이 레슨을 올리오에서 삭제할까요?', focusCancel: true, actions: [CANCEL, { label: '레슨 삭제', grade: 'danger', onClick: onConfirm }],
  body: [reason && el('p', {}, reason), el('div', { class: 'ui-card' }, el('h3', {}, title), el('p', { class: 'ui-sub' }, `${kinds.join(', ')} 기록이 함께 폐기됩니다.`)), el('div', { class: 'ui-alert ui-alert--warn' }, el('span', {}, `되돌릴 수 없습니다. ${platforms ? `${platforms}에 올린` : '플랫폼에 올린'} 등록물은 지워지지 않습니다.`))],
});
export const askRestore = (onConfirm) => openModal({ title:'저장본을 불러올까요?', focusCancel:true, body:[el('p',{},'현재 작성 중인 내용이 사라지고 선택한 저장본으로 바뀝니다. 불러오기만으로 서버에 저장되거나 외부 등록물이 바뀌지는 않습니다.')], actions:[CANCEL,{label:'불러오기',grade:'primary',onClick:m=>{m.close('done');onConfirm();}}] });
export const askOverwrite = (onConfirm) => openModal({ title: '작성 중이던 레슨을 바꿀까요?', focusCancel: true, actions: [CANCEL, { label: '바꾸기', grade: 'primary', onClick: (m) => { m.close('done'); onConfirm(); } }], body: [el('p', {}, '가져오지 않은 작성 중이던 레슨이 지금 내용으로 바뀝니다.')] });
/** onSave가 없으면 임시저장하고 나가는 길을 보이지 않는다. */
export const askLeave = ({ verb = '나가기', onDiscard, onSave }) => openModal({
  title: '저장하지 않은 내용이 있습니다', focusCancel: true, body: [el('p', {}, verb === '나가기' ? '나가면 지금 입력한 내용이 사라집니다.' : '가져오면 지금 입력한 내용이 사라집니다.')],
  actions: [{ label: `버리고 ${verb}`, grade: 'danger-entry', start: true, onClick: (m) => { m.close('discard'); onDiscard(); } }, onSave && { label: `임시저장하고 ${verb}`, grade: 'secondary', onClick: (m) => { m.close('save'); onSave(); } }, { label: '계속 편집', grade: 'primary', cancel: true }].filter(Boolean),
});
/** 저장된 내용 가져오기. 고를 수 없는 줄도 이유와 함께 보인다. */
export function askSource({ groups, value, onPick }) {
  const list = optionList({ label: '가져올 내용', groups, value });
  return openModal({ title: '저장된 내용 가져오기', size: 'md', body: [el('p', { class: 'ui-sub' }, '가져온 내용으로 지금 쓰는 레슨이 바뀝니다. 가져오기만으로 저장되지는 않습니다.'), list.element], actions: [{ label: '닫기', grade: 'secondary', cancel: true }, { label: '이 내용 가져오기', grade: 'primary', onClick: (m) => { m.close('done'); onPick(list.value); } }] });
}
/** 새 레슨 저장 결과를 모르고 새로 생긴 레슨이 하나로 정해지지 않을 때 */
export function askWhichLesson({ options, onPick, onNone }) {
  const list = optionList({ label: '새로 생긴 레슨', options, value: options[0].value });
  return openModal({ title: '방금 저장한 레슨을 골라 주세요', body: [el('p', {}, '저장하는 동안 목록에 생긴 레슨입니다. 고르면 그 레슨에 이어서 편집합니다. 지금 입력한 내용은 그대로 있습니다.'), list.element], actions: [{ label: '이 중에 없음', grade: 'tertiary', start: true, onClick: (m) => { m.close('none'); onNone(); } }, { label: '닫기', grade: 'secondary', cancel: true }, { label: '이 레슨으로 이어서', grade: 'primary', onClick: (m) => { m.close('done'); onPick(list.value); } }] });
}

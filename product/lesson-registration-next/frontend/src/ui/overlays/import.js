import { el } from '../dom.js';
import { openModal } from '../modal.js';

/** SCR-031. 기존 레슨에 연결하는 항목이 있을 때만 연다. rows: { title, to: 레슨 제목 또는 null } */
export function askImport({ rows, onConfirm }) {
  const cell = (name, ...value) => el('td', { 'data-label': name }, value);
  return openModal({
    title: `${rows.length}건을 불러올까요?`, actions: [{ label: '취소', grade: 'secondary', cancel: true }, { label: '불러오기', grade: 'primary', onClick: onConfirm }],
    body: [el('table', { class: 'compare compare--two' }, el('thead', {}, el('tr', {}, ['등록물', '연결할 곳'].map((x) => el('th', { scope: 'col' }, x)))), el('tbody', {}, rows.map((r) => el('tr', {}, cell('등록물', r.title), cell('연결할 곳', r.to ? el('strong', {}, `${r.to}에 연결`) : '새 레슨 작성'))))),
      el('div', { class: 'ui-alert ui-alert--warn' }, el('span', {}, '기존 레슨에 연결하면 올리오에서 연결만 따로 끊을 수 없습니다. 같은 레슨이 맞는지 확인해 주세요.')),
      el('p', { class: 'ui-sub' }, rows.some((r) => !r.to) && '플랫폼에서 확인할 수 있는 정보만 가져옵니다. 일부 속성이나 원본 파일은 복원되지 않을 수 있으니 불러온 내용을 확인해 주세요.', '이미 저장한 레슨과 작성 중이던 내용, 플랫폼 등록물은 바뀌지 않습니다.')],
  });
}

import { button } from '../button.js';
import { el } from '../dom.js';

const stateText = { same: '동일', changed: '차이 있음', unobserved: '상세 응답에서 미관측', unsupported: '편집본과 안전하게 대응 불가', unknown: '조회 여부 미확인', partial: '일부 조회 실패', blocked: '조회 차단', auth_required: '로그인 필요', not_found: '대상 없음' };
const display = (value, unit = '') => {
  if (value === null || value === undefined) return '값 없음';
  if (Array.isArray(value)) return value.map((item, index) => `${index + 1}. ${display(item)}`).join('\n');
  if (typeof value === 'object') return Object.entries(value).map(([key, item]) => `${key}: ${display(item)}`).join('\n');
  if (typeof value === 'number') return `${new Intl.NumberFormat('ko-KR').format(value)}${unit}`;
  return `${String(value)}${unit}`;
};

/** Common compare presentation for platform scoped, individually observed fields. */
export function detailComparison({ platformName, rows, onApply }) {
  const selected = new Map();
  const list = el('div', { class: 'detail-comparison', role: 'group', 'aria-label': `${platformName} 상세 비교` });
  const heading = el('h2', {}, `${platformName} 상세 비교`);
  const hint = el('p', { class: 'ui-sub' }, '목록 조회와 개별 상세 확인은 다릅니다. 외부 관측은 차자유 저장값을 바꾸지 않습니다. 선택한 값은 편집본에만 반영하며, 저장을 눌러야 차자유에 저장됩니다.');
  const body = el('div', { class: 'detail-comparison__rows' });
  const apply = button('외부값을 편집본에 적용', { grade: 'secondary', disabled: true, onClick: () => onApply([...selected.values()]) });
  for (const row of rows) {
    const status = stateText[row.state] ?? '미확인';
    const cells = [el('strong', {}, row.label), el('span', { class: 'ui-badge' }, status)];
    if (row.state === 'changed' || row.state === 'same') {
      cells.push(el('div', { class: 'detail-comparison__values' },
        el('div', {}, el('span', { class: 'ui-sub' }, '외부 관측값'), el('p', {}, display(row.external, row.unit))),
        el('div', {}, el('span', { class: 'ui-sub' }, '차자유 저장값'), el('p', {}, display(row.saved, row.unit)))));
      if (row.observed_at) cells.push(el('span', { class: 'ui-sub' }, `외부 확인 ${new Date(row.observed_at).toLocaleString('ko-KR')}`));
      if (row.evidence_ref) cells.push(el('span', { class: 'ui-sub' }, `출처 ${row.evidence_ref}`));
      if (row.state === 'changed' && row.values?.length) {
        const check = el('input', { type: 'checkbox', 'aria-label': `${row.label} 외부값 가져오기`, on: { change: () => {
          if (check.checked) selected.set(row.fieldIds.join('|'), { field_ids: row.fieldIds, label: row.label, values: row.values });
          else selected.delete(row.fieldIds.join('|'));
          apply.disabled = selected.size === 0;
        } } });
        cells.push(el('label', { class: 'ui-check' }, check, el('span', {}, '이 외부값을 편집본에 적용')));
      }
    } else if (row.state === 'unsupported' && row.external !== null && row.external !== undefined) {
      cells.push(el('p', { class: 'ui-sub' }, `외부 관측: ${display(row.external, row.unit)} · 차자유 입력과 의미를 잃지 않고 대응할 수 없어 가져오기를 제공하지 않습니다.`));
      if (row.observed_at) cells.push(el('span', { class: 'ui-sub' }, `외부 확인 ${new Date(row.observed_at).toLocaleString('ko-KR')}`));
    }
    body.append(el('section', { class: 'detail-comparison__row' }, ...cells));
  }
  list.append(heading, hint, body, el('div', { class: 'ui-row' }, apply));
  return list;
}

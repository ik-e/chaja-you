import { el } from '../dom.js';
import { openModal } from '../modal.js';

/** SCR-029. 처리 여부를 모를 때 다시 보내지 않고 현재 상태부터 확인한다. onCheck(modal)이 확인을 맡는다. */
export function askUnknown({ response, onCheck }) {
  const at = new Date().toLocaleString('ko-KR');
  return openModal({
    title: '처리됐는지 확인하지 못했습니다', actions: [{ label: '닫기', grade: 'secondary', cancel: true }, { label: '현재 상태 확인', grade: 'primary', onClick: onCheck }],
    body: [el('p', {}, '연결이 끊겨 결과를 받지 못했습니다. 두 번 처리되는 것을 막기 위해 자동으로 다시 보내지 않았습니다.'),
      el('details', { class: 'ui-details' }, el('summary', {}, '요청 번호와 시각'), el('p', {}, el('code', {}, response.requestId ?? '번호를 받지 못함'), ` · ${at}`))],
  });
}

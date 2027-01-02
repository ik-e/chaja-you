import { el } from '../dom.js';
import { openModal } from '../modal.js';

export const CONSENT_USES = ['다음 로그인 줄이기', '하루 한 번 등록물 상태 확인', '플랫폼 로그인 세션 유지'];
const CANCEL = { label: '취소', grade: 'secondary', cancel: true };

/** SCR-061. onConfirm(modal)은 요청과 결과 처리를 맡는다. */
export function askConsent(next, onConfirm) {
  if (next) {
    return openModal({
      title: '로그인 정보를 보관할까요?', actions: [CANCEL, { label: '동의하고 켜기', grade: 'primary', onClick: onConfirm }],
      body: [el('p', {}, '보관한 정보는 아래에만 씁니다.'), el('ul', { class: 'ui-list' }, CONSENT_USES.map((x) => el('li', {}, x))),
        el('p', { class: 'ui-sub' }, '암호화해 보관하고 비밀번호는 저장하지 않습니다. 동의하지 않아도 등록과 수정은 플랫폼에 직접 로그인해 할 수 있습니다.')],
    });
  }
  return openModal({
    title: '동의를 철회할까요?', focusCancel: true, actions: [CANCEL, { label: '철회하고 지우기', grade: 'danger', onClick: onConfirm }],
    body: [el('p', {}, '모든 플랫폼의 보관 정보를 지우고 매일 상태 확인을 멈춥니다.'), el('p', { class: 'ui-sub' }, '등록과 수정은 플랫폼에 직접 로그인해 계속할 수 있습니다.')],
  });
}
/** SCR-063 */
export const askRetire = (onConfirm) => openModal({
  title: '계정을 영구 탈퇴할까요?', focusCancel: true, actions: [CANCEL, { label: '계정 영구 탈퇴', grade: 'danger', onClick: onConfirm }],
  body: [el('div', { class: 'retire-warning', role: 'note' }, el('strong', {}, '복구할 수 없는 작업입니다.'), el('p', {}, '계정과 레슨이 모두 폐기되며 복구할 수 없습니다.')), el('p', {}, '플랫폼에 올린 등록물은 지워지지 않습니다.')],
});

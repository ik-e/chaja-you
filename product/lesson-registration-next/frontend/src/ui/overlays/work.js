import { materialUrl } from '../../core/api-client.js';
import { describe, viewOf } from '../../core/draft-recovery.js';
import { internalFileId } from '../../core/file-upload.js';
import { effectText } from '../../core/preparation.js';
import { youtubeUrl } from '../../core/youtube.js';
import { button, linkButton } from '../button.js';
import { el, externalUrl } from '../dom.js';
import { openModal } from '../modal.js';
import { listingLink } from '../platform/listings.js';
import { facts } from '../work/frame.js';

const CLOSE = { label: '닫기', grade: 'secondary', cancel: true };
const table = (rows) => el('dl', { class: 'facts' }, facts(rows));

/** SCR-023 직접 등록용 작성안. 마지막으로 저장한 레슨을 그대로 보이며 플랫폼에 맞춰 바꾸지 않는다. */
export function openDraft({ name, lesson, linked = false, onPlatform }) {
  const view = viewOf(lesson, 'latest'); const rows = describe({ content: view.content, links: [] }); const list = el('table', { class: 'draft' });
  const copy = async (text, node) => {
    try { await navigator.clipboard.writeText(text); modal.setBusy(false, '복사했습니다.'); } catch { getSelection().selectAllChildren(node); modal.setBusy(false, '복사하지 못했습니다. 선택된 글자를 직접 복사해 주세요.', { error: true }); }
  };
  list.append(el('tbody', {}, rows.map(([label, value]) => { const cell = el('td', {}, value); const b = button('복사', { grade: 'tertiary', onClick: () => copy(value, cell) }); b.setAttribute('aria-label', `${label} 복사`); return el('tr', {}, el('th', { scope: 'row' }, label), cell, el('td', {}, b)); }),
    view.links.map((m, i) => { const id = internalFileId(m.url); const href = id ? materialUrl(id) : externalUrl(m.url); const link = href && linkButton('열기 ↗', { grade: 'tertiary', href }); if (link) { link.target = '_blank'; link.rel = 'noopener noreferrer'; link.setAttribute('aria-label', `사진·자료 ${i + 1} 열기`); } return el('tr', {}, el('th', { scope: 'row' }, `사진·자료 ${i + 1}`), el('td', {}, youtubeUrl(m.url) ? `유튜브 영상: ${m.url}` : '새 탭에서 열어 내려받을 수 있습니다.'), el('td', {}, link)); })));
  const modal = openModal({
    title: `${name} 직접 등록용 작성안`, size: 'lg', actions: [{ label: '닫기', grade: 'tertiary', start: true, cancel: true }, { label: '플랫폼 화면으로 이동', grade: 'secondary', onClick: (m) => { m.close('platform'); onPlatform(); } }, { label: '전체 복사', grade: 'primary', onClick: () => copy(rows.map(([label, value]) => `${label}: ${value}`).join('\n'), list) }],
    body: [el('div', { class: 'ui-alert' }, el('span', {}, `마지막으로 저장한 레슨입니다. ${name} 입력 규격에 맞춘 값은 아닙니다. 차자유는 직접 등록했는지 추측해서 완료로 표시하지 않습니다.`)), list, el('p', { class: 'ui-sub' }, linked ? '이미 올린 등록물을 플랫폼에서 열어 고쳐 주세요. 새로 등록하면 같은 레슨이 두 번 올라갑니다.' : '등록한 뒤 플랫폼 화면에서 조회하면 이 레슨에 연결할 수 있습니다.')],
  });
}
/** SCR-027 외부 등록물 삭제 승인. targets: { name, title, url, effects } */
export function askRemoval({ targets, label, onConfirm }) {
  const retired = targets.filter((t) => t.effects.includes('LESSON_RETIRE')); let confirm = null;
  const box = el('input', { type: 'checkbox', on: { change: () => { confirm.disabled = !box.checked; } } });
  const modal = openModal({
    title: targets.length === 1 ? `${targets[0].name} 등록물을 삭제할까요?` : `등록물 ${targets.length}건을 삭제할까요?`, size: 'md', focusCancel: true, actions: [{ label: '취소', grade: 'secondary', cancel: true }, { label, grade: 'danger', onClick: onConfirm }],
    body: [retired.length > 0 && el('div', { class: 'ui-alert ui-alert--error' }, el('span', {}, el('strong', {}, targets.length === 1 ? '이 레슨도 차자유에서 함께 삭제됩니다.' : `레슨 ${retired.length}개도 차자유에서 함께 삭제됩니다: ${retired.map((t) => t.title).join(', ')}`), el('br'), '차자유에 저장하거나 작성 중인 내용이 없고 연결된 등록물이 이것뿐입니다.')),
      ...targets.map((t) => table([['등록물', [el('strong', {}, t.title), listingLink(t.url)]], ['실행 효과', t.effects.filter((e) => e !== 'LESSON_RETIRE').map((e) => effectText(e, t.name)).join(', ')]])),
      el('p', { class: 'ui-sub' }, '삭제한 등록물은 차자유에서 되돌릴 수 없습니다. 승인하면 중간에 멈출 수 없습니다.'), el('label', { class: 'ui-check' }, box, el('span', {}, '삭제할 등록물과 효과를 확인했습니다'))].filter(Boolean),
  });
  confirm = modal.element.querySelector('.ui-btn--danger'); confirm.disabled = true;
}
export function askRegistrationLessons({ options, onPick }) {
  let confirm;
  const chosen = new Set();
  const rows = options.map((o) => {
    const input = el('input', { type: 'checkbox', 'aria-label': o.title, disabled: o.disabled, on: { change: () => {
      if (input.checked) chosen.add(o.value); else chosen.delete(o.value);
      confirm.disabled = chosen.size === 0;
    } } });
    return el('label', { class: 'option' }, el('span', {}, el('strong', {}, o.title), el('span', { class: 'ui-sub' }, o.note)), input);
  });
  const modal = openModal({ title: '등록할 레슨 선택', body: [el('p', { class: 'ui-sub' }, '저장한 레슨을 선택해 주세요.'), rows.length ? el('div', { class: 'option-list', role: 'group', 'aria-label': '등록할 레슨' }, rows) : el('p', {}, '아직 저장한 레슨이 없습니다.'), linkButton('레슨 목록으로 이동', { grade: 'link', href: '#/lessons' })], actions: [CLOSE, { label: '다음', grade: 'primary', onClick: (m) => { if (!chosen.size) return; m.close('done'); onPick([...chosen]); } }] });
  confirm = modal.element.querySelector('.modal__foot .ui-btn--primary'); confirm.disabled = true;
  modal.element.querySelector('a[href="#/lessons"]').addEventListener('click', () => modal.close('done'));
}
/** 문의할 때 쓰는 번호와 오류. errors: { title, error } */
export const showDetails = ({ title, workId, requestId, errors = [] }) => openModal({ title, actions: [CLOSE], body: [table([['업무 번호', String(workId)], ['요청 번호', requestId ?? '이 화면에서 승인하지 않아 알 수 없음'], ...errors.map((x) => [x.title, [x.error.message, el('code', {}, x.error.code)]])])] });

import { factsOf, usesOf } from '../../core/material-uses.js';
import { usesFor } from '../../core/media-rules.js';
import { el } from '../dom.js';
import { openModal } from '../modal.js';

const WORDS = { ok: ['쓸 수 있음', 'ok'], no: ['쓸 수 없음', 'warn'], check: ['확인 필요', 'accent'], unknown: ['조건 미확인', 'idle'] };

/** SCR-017 자료 하나의 사용처 고르기. summary: 형식·용량·크기 가운데 아는 것. 여러 곳을 고르므로 체크 칸을 쓴다. */
export function askUses({ material, summary, onPick, onClose }) {
  const facts = factsOf(material); const list = usesFor(facts); const picked = new Set(usesOf(material));
  // 목록이 길어도 늘 보이도록 고른 수는 버튼 바로 위의 상태 줄에 적는다.
  const showCount = () => modal.setBusy(false, `${picked.size}곳을 골랐습니다.`);
  const row = ({ use, result }) => {
    const [word, tone] = WORDS[result.state];
    const input = el('input', { type: 'checkbox', disabled: result.state === 'no', on: { change: () => { if (input.checked) picked.add(use.id); else picked.delete(use.id); showCount(); } } }); input.checked = picked.has(use.id);
    return el('label', { class: 'option use-option' }, input, el('span', {}, el('span', { class: 'use-option__head' }, el('strong', {}, `${use.platform} ${use.name}`), el('span', { class: `ui-badge ui-badge--${tone}` }, word)),
      el('span', { class: 'ui-sub' }, use.note), el('span', { class: `use-option__why use-option__why--${result.state}` }, result.text)));
  };
  const platforms = [...new Set(list.map(({ use }) => use.platform))];
  const groups = platforms.map((name, i) => el('div', { class: 'option-group', role: 'group', 'aria-labelledby': `use-group-${i}` }, el('h3', { id: `use-group-${i}` }, name), list.filter(({ use }) => use.platform === name).map(row)));
  const modal = openModal({
    title: `${material.name} 사용처`, size: 'lg', onClose,
    body: [el('p', { class: 'use-facts' }, facts.video ? '유튜브 영상 주소' : summary || '형식과 용량을 확인하지 못한 사진입니다.'), el('div', { class: 'option-list' }, groups),
      el('p', { class: 'ui-sub' }, '조건은 플랫폼 화면의 안내를 기준으로 했습니다. 확인하지 못한 조건으로는 막지 않습니다.'),
      el('p', { class: 'ui-sub' }, '사용처는 아직 저장되지 않습니다. 이 화면을 떠나거나 새로고침하면 다시 골라야 합니다.')],
    actions: [{ label: '닫기', grade: 'secondary', cancel: true }, { label: '사용처 정하기', grade: 'primary', onClick: () => { onPick([...picked]); modal.close('done'); } }],
  });
  showCount(); return modal;
}

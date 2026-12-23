import { fileSize } from '../../core/file-upload.js';
import { el } from '../dom.js';
import { openModal } from '../modal.js';

/** 한 플랫폼에서 쓸 영상을 고른다. 한도에 닿으면 나머지 칸을 잠근다. */
export function askVideos({ name, rule, items, chosen, onPick }) {
  const picked = new Set(chosen.map((x) => x.key)); const count = el('p', { class: 'ui-sub', role: 'status' });
  const boxes = items.map((x) => { const input = el('input', { type: 'checkbox', on: { change: () => { if (input.checked) picked.add(x.key); else picked.delete(x.key); draw(); } } }); input.checked = picked.has(x.key); return { x, input, node: el('label', { class: 'option' }, el('span', {}, el('strong', {}, x.name), el('span', { class: 'ui-sub' }, x.url ?? fileSize(x.size))), input) }; });
  function draw() { count.textContent = `${picked.size}개 골랐습니다. 이 플랫폼은 ${rule.shared ? '이미 올린 사진·영상과 합쳐 ' : ''}${rule.max}개까지입니다.`; for (const { x, input } of boxes) input.disabled = picked.size >= rule.max && !picked.has(x.key); }
  const none = rule.kind === 'file' ? 'MP4 파일을 먼저 추가해 주세요. 이 플랫폼은 유튜브 주소를 쓰지 않습니다.' : '유튜브 영상을 먼저 추가해 주세요. 이 플랫폼에는 MP4 파일을 쓰지 않습니다.';
  if (items.length === 0) return openModal({ title: `${name}에 쓸 영상`, body: [el('p', {}, none)], actions: [{ label: '닫기', grade: 'secondary', cancel: true }] });
  draw();
  return openModal({ title: `${name}에 쓸 영상`, body: [el('p', { class: 'ui-sub' }, rule.note), el('div', { class: 'option-list', role: 'group', 'aria-label': '영상' }, boxes.map((b) => b.node)), count], actions: [{ label: '닫기', grade: 'secondary', cancel: true }, { label: '이 영상 사용', grade: 'primary', onClick: (m) => { m.close('done'); onPick(picked); } }] });
}
/** 자유 형식 게시판은 글마다 따로 올리므로 미리보기도 플랫폼마다 따로 연다. */
export const showPost = ({ name, links }) => openModal({
  title: `${name} 글 미리보기`, body: [el('div', { class: 'ui-card video-post' }, el('p', { class: 'ui-sub' }, '(레슨 소개 글이 들어갈 자리)'), links.map((x) => el('p', {}, x.url))), el('p', { class: 'ui-sub' }, '영상 링크가 들어갈 위치를 보여 드리는 예시입니다. 실제 글의 모양은 플랫폼마다 다를 수 있습니다.')],
  actions: [{ label: '닫기', grade: 'secondary', cancel: true }],
});

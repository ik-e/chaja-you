import { materialUrl } from '../../core/api-client.js';
import { placeName } from '../../core/draft-recovery.js';
import { FILE_TYPES, fileProblem, fileSize, internalFileId, uploadFile } from '../../core/file-upload.js';
import { setSize, setUses, usesOf } from '../../core/material-uses.js';
import { useName } from '../../core/media-rules.js';
import { youtubeUrl } from '../../core/youtube.js';
import { button } from '../button.js';
import { el, externalUrl } from '../dom.js';
import { askUses } from '../overlays/uses.js';
import { progressBar } from '../progress.js';

const TYPE_NAMES = { 'image/png': 'PNG', 'image/jpeg': 'JPEG', 'image/gif': 'GIF', 'image/webp': 'WebP' };

/** 화면에 보일 수 있는 주소. 저장 전에는 이 브라우저의 파일만, 저장 뒤에는 차자유 자료 주소만 쓴다. 바깥 주소의 그림은 자동으로 불러오지 않는다. */
export function viewOfFile(m) {
  const id = internalFileId(m.url);
  return { image: m.preview ?? (id && !m.fresh ? materialUrl(id) : null), open: id ? m.preview ?? (m.fresh ? null : materialUrl(id)) : externalUrl(m.url), outside: !id };
}
/** 이 자료의 저장 상태. 바깥 주소는 올린 파일이 아니므로 업로드라고 적지 않는다. */
export const savedState = (m) => (!m.fresh ? '저장됨' : internalFileId(m.url) ? '업로드 완료' : '저장 전');
const videoName = (url) => { const video = youtubeUrl(url); return video && `유튜브 영상 ${video.slice(-11)}`; };
export const fileFacts = (m) => [m.size && fileSize(m.size), TYPE_NAMES[m.type], m.width && `${m.width}×${m.height}px`].filter(Boolean).join(' · ');

/**
 * 사진·자료 구역. links는 연결된 자료, uploads는 아직 끝나지 않은 파일이다.
 * 끝나지 않은 파일이나 추가하지 않은 유튜브 주소가 있으면 저장을 막는다(blocked). 적은 주소가 말없이 빠지지 않게 하기 위해서다.
 */
export function createMaterials({ links, form, api, onChange, onPreview }) {
  const uploads = []; const rows = el('div', { class: 'file-list' }); let named = 0; let gone = false;
  for (const m of links) { named += 1; m.name ??= videoName(m.url) ?? `사진·자료 ${named}`; }
  const picker = el('input', { type: 'file', accept: FILE_TYPES.join(','), multiple: true, hidden: true, on: { change: () => { take([...picker.files]); picker.value = ''; } } });
  const drop = el('div', { class: 'file-drop', on: {
    dragover: (e) => { e.preventDefault(); drop.classList.add('is-over'); }, dragleave: (e) => { if (!drop.contains(e.relatedTarget)) drop.classList.remove('is-over'); },
    drop: (e) => { e.preventDefault(); drop.classList.remove('is-over'); take([...e.dataTransfer.files]); } } },
  el('strong', {}, '이미지를 끌어 놓거나 파일을 선택하세요'), el('span', { class: 'ui-sub' }, 'PNG · JPEG · GIF · WebP, 10MB 이하'), el('span', { class: 'ui-sub' }, '올릴 때는 차자유 공통 조건만 확인합니다. 플랫폼마다 다른 조건은 사용처를 고를 때 알려 드립니다.'), button('파일 선택', { grade: 'tertiary', onClick: () => picker.click() }), picker);
  const videoError = el('span', { class: 'ui-field__error', id: 'video-url-error', role: 'alert' });
  const video = el('input', { class: 'ui-input', id: 'video-url', type: 'url', placeholder: 'https://youtu.be/영상번호', autocomplete: 'off', 'aria-describedby': 'video-url-note video-url-error', on: { input: () => { problem(''); draw(); onChange(); }, keydown: (e) => { if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); addVideo(); } } } });
  const videoField = el('div', { class: 'ui-field' }, el('label', { class: 'ui-field__label', for: 'video-url' }, '유튜브 영상 주소'), el('div', { class: 'ui-field__line' }, video, button('영상 추가', { grade: 'tertiary', onClick: () => addVideo() })),
    el('span', { class: 'ui-field__note', id: 'video-url-note' }, '숨고·프람피·뮬과 게시판 글에 쓸 수 있습니다. 크몽 동영상은 MP4 파일만 받습니다. 주소만 저장하며, 영상을 연결한 레슨은 아직 자동으로 올릴 수 없어 직접 등록해야 합니다.'), videoError);
  const note = el('p', { class: 'ui-sub' }); const element = el('div', { class: 'ed-block' }, drop, videoField, rows, note);

  function problem(text) { videoError.textContent = text; if (text) { video.setAttribute('aria-invalid', 'true'); video.focus(); } else video.removeAttribute('aria-invalid'); }
  /** 주소는 파일과 같은 자료(materials)로 저장된다. 제목이나 썸네일을 받으려고 유튜브에 요청하지 않는다. */
  function addVideo() {
    const url = youtubeUrl(video.value); if (!url) { problem('유튜브 영상 주소를 붙여 넣어 주세요. 예: https://youtu.be/영상번호'); return; }
    if (links.some((m) => (youtubeUrl(m.url) ?? m.url) === url)) { problem('이미 추가한 영상입니다.'); return; }
    links.push({ url, targets: ['/lesson'], name: videoName(url), fresh: true }); video.value = ''; problem(''); draw(); onChange(); video.focus();
  }

  const thumb = (src, text = '사진', onSize) => { const box = el('span', { class: 'file-row__thumb', 'aria-hidden': 'true' }, text); if (src) { const img = el('img', { src, alt: '', on: { error: () => img.replaceWith(text), load: () => onSize?.(img.naturalWidth, img.naturalHeight) } }); box.replaceChildren(img); } return box; };
  const targetsNow = () => [['/lesson', '레슨 전체'], ['/profile', '강사 소개'], ...form.packages.map((p, i) => [`/lesson/packages/${i}`, `상품 ${i + 1}${p.title ? ` · ${p.title}` : ''}`])];
  function linkRow(m) {
    const options = targetsNow(); const now = m.targets.length === 1 && options.some(([v]) => v === m.targets[0]) ? m.targets[0] : '';
    // 한 자료가 여러 곳이나 더 안쪽에 연결되어 있으면 그대로 두고, 다른 곳을 고를 때만 바꾼다.
    const where = el('select', { class: 'ui-input', 'aria-label': `${m.name} 연결 위치`, on: { change: () => { m.targets.splice(0, Infinity, where.value); draw(); onChange(); rows.querySelectorAll('select')[links.indexOf(m)]?.focus(); } } }, now === '' && el('option', { value: '', disabled: true }, [...new Set(m.targets.map(placeName))].join(', ')), options.map(([v, name]) => el('option', { value: v }, name))); where.value = now;
    const see = button('미리보기', { grade: 'tertiary', onClick: () => onPreview(m) }); see.setAttribute('aria-label', `${m.name} 미리보기`);
    const facts = el('span', { class: 'ui-sub' }, fileFacts(m)); const use = el('div', { class: 'file-row__use' }); drawUse(m, use);
    // 크기는 그림을 불러온 뒤에 안다. 줄을 새로 그리면 연결 위치를 고르던 초점이 사라져 바뀐 글자만 고친다.
    const sized = (width, height) => { if (m.width === width && m.height === height) return; const before = usesOf(m).length; setSize(m, width, height); facts.textContent = fileFacts(m); if (usesOf(m).length !== before) drawUse(m, use); };
    return el('div', { class: 'file-row' }, thumb(viewOfFile(m).image, videoName(m.url) ? '영상' : '사진', sized), el('div', { class: 'file-row__main' }, el('strong', {}, m.name), facts), where, el('span', { class: `ui-badge ui-badge--${savedState(m) === '저장 전' ? 'accent' : 'ok'}` }, savedState(m)), see, use);
  }
  function drawUse(m, box) {
    const names = usesOf(m).map(useName); const open = button('사용처 고르기', { grade: 'tertiary', onClick: () => askUses({ material: m, summary: fileFacts(m), onPick: (ids) => { setUses(m, ids); draw(); }, onClose: () => rows.querySelectorAll('.file-row__use .ui-btn')[links.indexOf(m)]?.focus() }) }); open.setAttribute('aria-label', `${m.name} 사용처 고르기`);
    box.replaceChildren(el('span', { class: 'ui-sub' }, '사용처'), names.length > 0 ? el('ul', { class: 'use-chips' }, names.map((n) => el('li', { class: 'ui-chip' }, n))) : el('span', { class: 'ui-sub' }, '아직 고르지 않았습니다.'), open);
  }
  function uploadRow(u) {
    const cancel = button(u.failed ? '삭제' : '올리기 취소', { grade: 'danger-entry', onClick: () => { u.stop.abort(); URL.revokeObjectURL(u.preview); uploads.splice(uploads.indexOf(u), 1); draw(); onChange(); } }); cancel.setAttribute('aria-label', `${u.file.name} ${cancel.textContent}`);
    return el('div', { class: 'file-row' }, thumb(u.failed ? null : u.preview), el('div', { class: 'file-row__main' }, el('strong', {}, u.file.name), u.failed ? el('span', { class: 'ui-field__error', role: 'alert' }, u.failed) : [u.text, u.bar.element]),
      el('span', { class: `ui-badge ui-badge--${u.failed ? 'warn' : 'accent'}` }, u.failed ? '올리지 못함' : '올리는 중'), u.failed && !fileProblem(u.file) && button('다시 시도', { grade: 'tertiary', onClick: () => send(u) }), cancel);
  }
  const reason = () => (uploads.some((u) => u.failed) ? '올리지 못한 파일을 다시 시도하거나 삭제하면 저장할 수 있습니다.' : uploads.length > 0 ? '업로드가 끝나야 저장할 수 있습니다.' : video.value.trim() !== '' ? '적은 유튜브 주소를 추가하거나 지우면 저장할 수 있습니다.' : null);
  function draw() { rows.replaceChildren(...links.map(linkRow), ...uploads.map(uploadRow)); note.textContent = reason() ?? (links.length > 0 ? `사진·자료를 연결한 레슨은 아직 자동으로 올릴 수 없습니다. 2단계에서 직접 등록용 작성안을 드립니다.${links.some((m) => usesOf(m).length > 0) ? ' 고른 사용처는 아직 저장되지 않습니다. 이 화면을 떠나면 다시 골라야 합니다.' : ''}` : '업로드만으로 레슨이 저장되지는 않습니다.'); }

  function take(files) { for (const file of files) { const u = { file, preview: URL.createObjectURL(file), bar: progressBar({ label: `${file.name} 올리기`, value: 0, unit: '%' }), text: el('span', { class: 'ui-sub' }) }; uploads.push(u); send(u); } }
  async function send(u) {
    u.failed = null; u.stop = new AbortController(); const stop = u.stop;
    const show = (sent, all) => { const p = Math.min(100, Math.round((sent / all) * 100)); u.bar.set(p, 100); u.text.textContent = `${fileSize(u.file.size)} 중 ${fileSize(Math.min(u.file.size, sent))} · ${p}%`; }; show(0, 1); draw(); onChange();
    const r = await uploadFile(u.file, { api, onProgress: show, signal: stop.signal });
    if (gone || stop.signal.aborted) return;
    if (r.ok) { uploads.splice(uploads.indexOf(u), 1); links.push({ url: r.url, targets: ['/lesson'], name: u.file.name, size: u.file.size, type: u.file.type, preview: u.preview, fresh: true }); } else u.failed = r.message;
    draw(); onChange();
  }
  draw();
  return {
    element, draw, blocked: reason,
    unlink(m) { links.splice(links.indexOf(m), 1); draw(); onChange(); },
    /** 내용이 없는 상품은 저장되지 않아 그 자료는 레슨 전체에 연결된다. 화면도 저장된 대로 맞추고 옮긴 수를 돌려준다. */
    markSaved(sent) {
      let moved = 0;
      for (const m of links) { const s = sent.find((x) => x.url === m.url); if (!s) continue; m.fresh = false; if (s.targets.includes('/lesson') && !m.targets.includes('/lesson')) { m.targets.splice(0, Infinity, '/lesson'); moved += 1; } }
      draw(); return moved;
    },
    dispose() { gone = true; for (const u of uploads) { u.stop.abort(); URL.revokeObjectURL(u.preview); } for (const m of links) if (m.preview) URL.revokeObjectURL(m.preview); },
  };
}

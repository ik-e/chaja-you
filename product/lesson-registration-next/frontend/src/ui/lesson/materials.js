import { materialUrl } from '../../core/api-client.js';
import { placeName } from '../../core/draft-recovery.js';
import { FILE_TYPES, fileProblem, fileSize, internalFileId, uploadFile } from '../../core/file-upload.js';
import { button } from '../button.js';
import { el, externalUrl } from '../dom.js';
import { progressBar } from '../progress.js';

const TYPE_NAMES = { 'image/png': 'PNG', 'image/jpeg': 'JPEG', 'image/gif': 'GIF', 'image/webp': 'WebP' };

/** 화면에 보일 수 있는 주소. 저장 전에는 이 브라우저의 파일만, 저장 뒤에는 차자유 자료 주소만 쓴다. 바깥 주소의 그림은 자동으로 불러오지 않는다. */
export function viewOfFile(m) {
  const id = internalFileId(m.url);
  return { image: m.preview ?? (id && !m.fresh ? materialUrl(id) : null), open: id ? m.preview ?? (m.fresh ? null : materialUrl(id)) : externalUrl(m.url), outside: !id };
}
export const fileFacts = (m) => [m.size && fileSize(m.size), TYPE_NAMES[m.type]].filter(Boolean).join(' · ');

/**
 * 사진·자료 구역. links는 연결된 자료, uploads는 아직 끝나지 않은 파일이다.
 * 끝나지 않은 파일이 하나라도 있으면 저장을 막는다(blocked).
 */
export function createMaterials({ links, form, api, onChange, onPreview }) {
  const uploads = []; const rows = el('div', { class: 'file-list' }); let named = 0; let gone = false;
  for (const m of links) { named += 1; m.name ??= `사진·자료 ${named}`; }
  const picker = el('input', { type: 'file', accept: FILE_TYPES.join(','), multiple: true, hidden: true, on: { change: () => { take([...picker.files]); picker.value = ''; } } });
  const drop = el('div', { class: 'file-drop', on: {
    dragover: (e) => { e.preventDefault(); drop.classList.add('is-over'); }, dragleave: (e) => { if (!drop.contains(e.relatedTarget)) drop.classList.remove('is-over'); },
    drop: (e) => { e.preventDefault(); drop.classList.remove('is-over'); take([...e.dataTransfer.files]); } } },
  el('strong', {}, '이미지를 끌어 놓거나 파일을 선택하세요'), el('span', { class: 'ui-sub' }, 'PNG · JPEG · GIF · WebP, 10MB 이하'), button('파일 선택', { grade: 'tertiary', onClick: () => picker.click() }), picker);
  const note = el('p', { class: 'ui-sub' }); const element = el('div', { class: 'ed-block' }, drop, rows, note);

  const thumb = (src) => { const box = el('span', { class: 'file-row__thumb', 'aria-hidden': 'true' }, '사진'); if (src) { const img = el('img', { src, alt: '', on: { error: () => img.replaceWith('사진') } }); box.replaceChildren(img); } return box; };
  const targetsNow = () => [['/lesson', '레슨 전체'], ['/profile', '강사 소개'], ...form.packages.map((p, i) => [`/lesson/packages/${i}`, `상품 ${i + 1}${p.title ? ` · ${p.title}` : ''}`])];
  function linkRow(m) {
    const options = targetsNow(); const now = m.targets.length === 1 && options.some(([v]) => v === m.targets[0]) ? m.targets[0] : '';
    // 한 자료가 여러 곳이나 더 안쪽에 연결되어 있으면 그대로 두고, 다른 곳을 고를 때만 바꾼다.
    const where = el('select', { class: 'ui-input', 'aria-label': `${m.name} 연결 위치`, on: { change: () => { m.targets.splice(0, Infinity, where.value); draw(); onChange(); rows.querySelectorAll('select')[links.indexOf(m)]?.focus(); } } }, now === '' && el('option', { value: '', disabled: true }, [...new Set(m.targets.map(placeName))].join(', ')), options.map(([v, name]) => el('option', { value: v }, name))); where.value = now;
    const see = button('미리보기', { grade: 'tertiary', onClick: () => onPreview(m) }); see.setAttribute('aria-label', `${m.name} 미리보기`);
    return el('div', { class: 'file-row' }, thumb(viewOfFile(m).image), el('div', { class: 'file-row__main' }, el('strong', {}, m.name), el('span', { class: 'ui-sub' }, fileFacts(m))), where, el('span', { class: 'ui-badge ui-badge--ok' }, m.fresh ? '업로드 완료' : '저장됨'), see);
  }
  function uploadRow(u) {
    const cancel = button(u.failed ? '삭제' : '올리기 취소', { grade: 'danger-entry', onClick: () => { u.stop.abort(); URL.revokeObjectURL(u.preview); uploads.splice(uploads.indexOf(u), 1); draw(); onChange(); } }); cancel.setAttribute('aria-label', `${u.file.name} ${cancel.textContent}`);
    return el('div', { class: 'file-row' }, thumb(u.failed ? null : u.preview), el('div', { class: 'file-row__main' }, el('strong', {}, u.file.name), u.failed ? el('span', { class: 'ui-field__error', role: 'alert' }, u.failed) : [u.text, u.bar.element]),
      el('span', { class: `ui-badge ui-badge--${u.failed ? 'warn' : 'accent'}` }, u.failed ? '올리지 못함' : '올리는 중'), u.failed && !fileProblem(u.file) && button('다시 시도', { grade: 'tertiary', onClick: () => send(u) }), cancel);
  }
  const reason = () => (uploads.some((u) => u.failed) ? '올리지 못한 파일을 다시 시도하거나 삭제하면 저장할 수 있습니다.' : uploads.length > 0 ? '업로드가 끝나야 저장할 수 있습니다.' : null);
  function draw() { rows.replaceChildren(...links.map(linkRow), ...uploads.map(uploadRow)); note.textContent = reason() ?? (links.length > 0 ? '사진·자료를 연결한 레슨은 아직 자동으로 올릴 수 없습니다. 2단계에서 직접 등록용 작성안을 드립니다.' : '업로드만으로 레슨이 저장되지는 않습니다.'); }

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

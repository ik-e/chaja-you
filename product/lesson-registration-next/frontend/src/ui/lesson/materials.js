import { attachFieldHelp } from './field-help.js';
import { materialUrl } from '../../core/api-client.js';
import { placeName } from '../../core/draft-recovery.js';
import { moveOffRow } from '../../core/lesson-schema.js';
import { LESSON_IMAGE_TYPES, lessonImageProblem, lessonImageDimensionsProblem, lessonMediaGroupProblem, fileProblem, fileSize, internalFileId, uploadFile } from '../../core/file-upload.js';
import { youtubeUrl, videoReference } from '../../core/youtube.js';
import { button } from '../button.js';
import { el, externalUrl } from '../dom.js';
import { progressBar } from '../progress.js';
import { focusNearby } from './fields.js';

const TYPE_NAMES = { 'image/png': 'PNG', 'image/jpeg': 'JPEG', 'image/gif': 'GIF', 'image/webp': 'WebP', 'video/mp4': 'MP4' };

/** 화면에 보일 수 있는 주소. 저장 전에는 이 브라우저의 파일만, 저장 뒤에는 올리오 자료 주소만 쓴다. 바깥 주소의 그림은 자동으로 불러오지 않는다. */
export function viewOfFile(m) {
  const id = internalFileId(m.url);
  return { image: m.type === 'video/mp4' || m.purpose === 'intro_video' ? null : m.preview ?? (id && !m.fresh ? materialUrl(id) : null), open: id ? m.preview ?? (m.fresh ? null : materialUrl(id)) : externalUrl(m.url), outside: !id };
}
/** 이 자료의 저장 상태. 바깥 주소는 올린 파일이 아니므로 업로드라고 적지 않는다. */
const validFilename = (name) => !!name && [...name].length <= 255 && !name.includes("/") && !name.includes("\\") && ![...name].some((c) => c.codePointAt(0) < 32 || (c.codePointAt(0) >= 127 && c.codePointAt(0) <= 159)) && ![".", ".."].includes(name);
export const savedState = (m) => (!m.fresh ? (m.purpose === 'intro_video' && !internalFileId(m.url) ? '주소 저장됨' : '저장됨') : internalFileId(m.url) ? '업로드 완료' : '저장 전');
const videoName = (url) => { const video = youtubeUrl(url); const vimeo = /^https:\/\/player\.vimeo\.com\/video\/(\d+)$/.exec(url); return video ? `유튜브 영상 ${video.slice(-11)}` : vimeo ? `Vimeo 영상 주소 ${vimeo[1]}` : null; };
export const fileFacts = (m) => [m.size && fileSize(m.size), TYPE_NAMES[m.type], m.width && `${m.width}×${m.height}px`].filter(Boolean).join(' · ');

/** 항목별 자료 입력. 새 자료는 정확히 한 객체에 연결한다. */
export function createMaterials({ links, form, api, onChange, onUnlink }) {
  const uploads = []; const panels = new Map(); let named = 0; let gone = false; let serial = 0; let uploadSerial=0;
  const panelKey = (target, purpose) => `${purpose}:${target}`;
  const legacyAreas = new Map();
  for (const m of links) { named += 1; m.name ??= m.original_filename ?? videoName(m.url) ?? (m.purpose==='intro_video'&&videoReference(m.url)?'영상 주소 · '+new URL(m.url).hostname:`사진·자료 ${named}`); }
  const thumb = (src, text = '사진', onSize) => { const box = el('span', { class: 'file-row__thumb', 'aria-hidden': 'true' }, text); if (src) { const img = el('img', { src, alt: '', on: { error: () => img.replaceWith(text), load: () => onSize?.(img.naturalWidth, img.naturalHeight) } }); box.replaceChildren(img); } return box; };
  function linkRow(m, target, legacy = false) {
    const remove = button('삭제', { grade: 'danger-entry', onClick: () => unlink({ url: m.url, targets: [target] }) }); remove.setAttribute('aria-label', `${m.name}${legacy ? ' · '+placeName(target) : ''} 삭제`);remove.dataset.materialFocus=m.uiFocusId??JSON.stringify([m.url,target]);
    return el('div', { class: 'file-row', 'data-legacy-target':legacy ? target : null }, thumb(viewOfFile(m).image, videoName(m.url) || m.type === 'video/mp4' || m.purpose === 'intro_video' ? '영상' : '사진',(width,height)=>{if(m.width!==width||m.height!==height){m.width=width;m.height=height;onChange();}}), el('div', { class: 'file-row__main' }, el('strong', {}, m.name), legacy && el('span',{class:'ui-sub'},placeName(target))), el('span',{class:'ui-badge ui-badge--ok'},savedState(m)), remove);
  }
  function cancelUpload(u) { u.stop.abort(); URL.revokeObjectURL(u.preview); uploads.splice(uploads.indexOf(u), 1); }
  function uploadRow(u) {
    const cancel = button('삭제', { grade: 'danger-entry', onClick: () => { cancelUpload(u); draw(); onChange(); } }); cancel.setAttribute('aria-label', `${u.file.name} ${cancel.textContent}`);cancel.dataset.materialFocus=u.focusId;
    return el('div', { class: 'file-row' }, thumb(u.failed || u.file.type === 'video/mp4' ? null : u.preview, u.file.type === 'video/mp4' ? '영상' : '사진'), el('div', { class: 'file-row__main' }, el('strong', {}, u.file.name), u.failed ? el('span', { class: 'ui-field__error', role: 'alert' }, u.failed) : [u.text, u.bar.element]), el('span', { class: `ui-badge ui-badge--${u.failed ? 'warn' : 'accent'}` }, u.failed ? '올리지 못함' : '올리는 중'), cancel);
  }
  function panel(target, purpose, label) {
    const key = panelKey(target, purpose); let p = panels.get(key);
    if (p) { p.label.textContent = label; return p.element; }
    const id = `video-url-${++serial}`; const videoFile = purpose === 'intro_video'; const videoLink = videoFile; const types = videoFile ? ['video/mp4'] : LESSON_IMAGE_TYPES;
    p = { target, purpose, label: el('span', {}, label), count: el('span', { class: 'ui-sub' }), rows: el('div', { class: 'file-list', 'aria-label': videoFile ? '동영상 파일 목록' : `${label} 목록` }), urls: el('div', { class: 'file-list', 'aria-label': '동영상 URL 목록' }) };
    const picker = el('input', { type: 'file', accept: types.join(','), multiple: true, hidden: true, on: { change: () => { take([...picker.files], p.target, p.purpose); picker.value = ''; } } });
    const drop = el('div', { class: 'file-drop', on: { dragover: (e) => { e.preventDefault(); drop.classList.add('is-over'); }, dragleave: (e) => { if (!drop.contains(e.relatedTarget)) drop.classList.remove('is-over'); }, drop: (e) => { e.preventDefault(); drop.classList.remove('is-over'); take([...e.dataTransfer.files], p.target, p.purpose); } } }, el('span', { class: 'ui-sub' }, videoFile ? '동영상 파일' : '이미지 파일'), button(videoFile ? '동영상 추가' : '이미지 추가', { grade: 'tertiary', onClick: () => picker.click() }), picker);
    p.error = el('span', { class: 'ui-field__error', id: `${id}-error`, role: 'alert' });
    let videoTimer;const checkVideo=()=>{clearTimeout(videoTimer);if(p.video?.isConnected)showVideoError(p,p.video.value.trim()?videoProblem(p):'');};
    p.video = videoLink && el('input', { class: 'ui-input', id, type: 'url', placeholder: '영상 주소를 입력하세요', autocomplete: 'off', 'aria-describedby': `${id}-error`, on: { input: (e) => { showVideoError(p,'');clearTimeout(videoTimer);if(!e.isComposing)videoTimer=setTimeout(checkVideo,450);onChange(); }, compositionend:()=>{clearTimeout(videoTimer);videoTimer=setTimeout(checkVideo,450);}, blur:checkVideo, keydown: (e) => { if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); addVideo(p); } } } });
    const videoField = videoLink && el('div', { class: 'ui-field' }, el('label', { class: 'ui-field__label', for: id }, '영상 주소'), el('div', { class: 'ui-field__line' }, p.video, button('영상 추가', { grade: 'tertiary', onClick: () => addVideo(p) })), p.error);
    if(videoField)attachFieldHelp(videoField,'material:video_url',{label:'영상 주소'},[p.video]);
    attachFieldHelp(drop,'material:'+purpose,{label},[drop.querySelector('button')]);
    const detail = el('div', { class: 'ed-material' }, el('h4', {}, p.label, ' ', p.count), drop, p.rows, videoField, videoLink && p.urls);
    p.element = el('div', { class: 'ed-block', 'data-material-target': target, 'data-material-purpose': purpose }, detail); panels.set(key, p); drawPanel(p); return p.element;
  }
  function videoProblem(p) {
    const url=videoReference(p.video.value);
    return !url ? '공개 HTTPS 영상 주소를 입력해 주세요.' : links.some((m) => (videoReference(m.url) ?? m.url) === url) ? '이미 추가한 영상입니다. 다른 항목과 자료를 공유하지 않습니다.' : '';
  }
  function showVideoError(p,error) {p.error.textContent=error;if(error)p.video.setAttribute('aria-invalid','true');else p.video.removeAttribute('aria-invalid');}
  function addVideo(p) {
    const error=videoProblem(p); const url=videoReference(p.video.value);
    showVideoError(p,error);if(error){focusNearby(p.video);return;}
    links.push({ url, targets: [p.target], purpose: p.purpose, name: videoName(url)??'영상 주소 · '+new URL(url).hostname, fresh: true }); p.video.value = ''; p.video.removeAttribute('aria-invalid'); draw(); onChange(); focusNearby(p.video);
  }
  const reason = () => uploads.some((u) => u.failed) ? '올리지 못한 파일을 삭제하고 다시 추가해 주세요.' : uploads.length > 0 ? '업로드가 끝나야 저장할 수 있습니다.' : [...panels.values()].some((p) => Boolean(p.video && p.video.value.trim() !== '')) ? '입력한 영상 주소를 추가하거나 지우면 저장할 수 있습니다.' : null;
  function actualTarget(m,p) {
    if (m.purpose !== p.purpose) return null;
    if (m.targets.includes(p.target)) return p.target;
    // Existing package-level curriculum image can be displayed at its only
    // possible row without rewriting the old pointer or deleting the file.
    if (p.purpose === 'curriculum_image') {
      const x=/^\/lesson\/packages\/(\d+)\/curriculum\/items\/0$/.exec(p.target);
      if (x && form?.packages[Number(x[1])]?.items.length===1) {
        const legacy=p.target.replace(/\/items\/0$/,'');
        if(m.targets.includes(legacy))return legacy;
      }
    }
    return null;
  }
  function matches(m,p) { return actualTarget(m,p)!==null; }
  function drawPanel(p) {
    const here=links.filter(m=>matches(m,p)), waiting=uploads.filter(u=>u.target===p.target&&u.purpose===p.purpose);
    const files=p.purpose==='intro_video'?here.filter(m=>internalFileId(m.url)):here;
    const urls=p.purpose==='intro_video'?here.filter(m=>!internalFileId(m.url)):[];
    p.count.textContent=waiting.length?`(${here.length}개 · 업로드 ${waiting.length}개)`:`(${here.length}개)`;
    p.rows.replaceChildren(...files.map(m=>linkRow(m,actualTarget(m,p))),...waiting.map(uploadRow));
    p.urls.replaceChildren(...urls.map(m=>linkRow(m,actualTarget(m,p))));
  }
  function legacyArea(prefix,label) {
    const element=el('section',{class:'ed-material-legacy',tabindex:-1,hidden:true});
    legacyAreas.set(prefix,{element,label}); return element;
  }
  function draw() {
    // Upload completion/unlink may replace rows. Only restore focus if the user
    // was in a replaced row; never steal focus from another editor input.
    const old=document.activeElement;
    const key=old?.dataset.materialFocus;
    const container=key?old.closest('[data-material-target],.ed-material-legacy'):null;
    const enclosing=container?.closest('details');
    const top=key?old.getBoundingClientRect().top:null;
    const oldIndex=container?[...container.querySelectorAll('[data-material-focus]')].indexOf(old):-1;
    for(const p of panels.values())drawPanel(p);
    const grouped=new Map();
    for(const m of links)for(const target of m.targets){
      if([...panels.values()].some(p=>actualTarget(m,p)===target))continue;
      const prefix=[...legacyAreas.keys()].filter(k=>target===k||target.startsWith(k+'/')).sort((a,b)=>b.length-a.length)[0];
      if(prefix){if(!grouped.has(prefix))grouped.set(prefix,[]);grouped.get(prefix).push(linkRow(m,target,true));}
    }
    for(const [prefix,{element,label}] of legacyAreas){const rows=grouped.get(prefix)??[];element.hidden=!rows.length;element.replaceChildren(...(rows.length?[el('h4',{},label),...rows]:[]));}
    if(key&&container?.isConnected){
      const actions=[...container.querySelectorAll('[data-material-focus]')].filter(x=>x.checkVisibility());
      const matching=actions.find(x=>x.dataset.materialFocus===key);
      const nearby=enclosing&&[...enclosing.querySelectorAll('button,input,select,textarea,summary')].filter(x=>x.checkVisibility()&&!x.disabled).sort((a,b)=>Math.abs(a.getBoundingClientRect().top-top)-Math.abs(b.getBoundingClientRect().top-top))[0];
      const next=matching??actions[Math.min(Math.max(oldIndex,0),actions.length-1)]??(container.checkVisibility()?container.querySelector('button'):nearby);
      if(next){
        focusNearby(next,{scroll:!matching});
        if(matching&&Number.isFinite(top)&&top>=0&&top<window.innerHeight){
          const delta=matching.getBoundingClientRect().top-top;if(Math.abs(delta)>1)window.scrollBy({top:delta,behavior:'instant'});
        }
      }
    }
  }
  function take(files, target, purpose) { for (const file of files) { const u = { file, target, purpose, focusId:`upload-${++uploadSerial}`, preview: URL.createObjectURL(file), bar: progressBar({ label: `${file.name} 올리기`, value: 0, unit: '%' }), text: el('span', { class: 'ui-sub' }) }; uploads.push(u); send(u); } }
  function problemFor(u) {
    const problem=u.purpose==='intro_video' ? (u.file.type!=='video/mp4'?'소개 동영상 파일은 MP4만 첨부할 수 있습니다.':fileProblem(u.file)) : (!u.file.type.startsWith('image/')?'이 항목에는 이미지 파일만 첨부할 수 있습니다.':lessonImageProblem(u.file));
    if(problem)return problem;
    const p=panels.get(panelKey(u.target,u.purpose));
    const existing=links.filter(m=>(p?matches(m,p):m.purpose===u.purpose&&m.targets.includes(u.target))&&(u.purpose!=='intro_video'||internalFileId(m.url)));
    // Reserve a slot before decoding/uploading; concurrent selections cannot
    // exceed the group limit. Failed entries do not reserve a slot.
    const prior=uploads.slice(0,uploads.indexOf(u)).filter(x=>x.target===u.target&&x.purpose===u.purpose&&!x.failed).map(x=>x.file);
    return lessonMediaGroupProblem(u.purpose,[...existing,...prior],u.file);
  }
  async function dimensionsProblem(u) {
    if(u.purpose==='intro_video')return null;
    try {
      const bitmap=await createImageBitmap(u.file);
      try{return lessonImageDimensionsProblem(bitmap.width,bitmap.height);}
      finally{bitmap.close();}
    } catch {return '이미지 파일을 읽지 못했습니다. PNG 또는 JPEG 파일을 다시 선택해 주세요.';}
  }
  async function send(u) {
    u.failed = null; u.stop = new AbortController(); const stop = u.stop;
    const show = (sent, all) => { const p = Math.min(100, Math.round((sent / all) * 100)); u.bar.set(p, 100); u.text.textContent = `${fileSize(u.file.size)} 중 ${fileSize(Math.min(u.file.size, sent))} · ${p}%`; }; show(0, 1); draw(); onChange();
    const problem = problemFor(u) || await dimensionsProblem(u); if(gone||stop.signal.aborted)return; const r = problem ? { ok: false, message: problem } : await uploadFile(u.file, { api, onProgress: show, signal: stop.signal });
    if (gone || stop.signal.aborted) return;
    if (r.ok) { uploads.splice(uploads.indexOf(u), 1); links.push({ url: r.url, targets: [u.target], purpose: u.purpose, name: u.file.name, ...(validFilename(u.file.name) ? { original_filename: u.file.name } : {}), size: u.file.size, type: u.file.type, preview: u.preview, fresh: true,uiFocusId:u.focusId }); } else u.failed = r.message;
    draw(); onChange();
  }
  function unlink({ url, targets }) {
    const m = links.find((x) => x.url === url); if (!m) return;
    m.targets = m.targets.filter((t) => !targets.includes(t)); if (!m.targets.length) { if (m.preview) URL.revokeObjectURL(m.preview); links.splice(links.indexOf(m), 1); }
    draw(); onUnlink?.(); onChange();
  }
  /** Row 삭제는 해당 연결만 제거하고, 뒤의 row 포인터와 진행 중 업로드를 함께 이동한다. */
  function dropRow(list, index) {
    let removed = 0;
    for (const m of [...links]) { const next = moveOffRow(m.targets, list, index); removed += next.lost.length; m.targets = next.targets; if (!m.targets.length) { if (m.preview) URL.revokeObjectURL(m.preview); links.splice(links.indexOf(m), 1); } }
    for (const u of [...uploads]) { const next = moveOffRow([u.target], list, index); if (next.lost.length) cancelUpload(u); else u.target = next.targets[0]; }
    const prior = [...panels]; panels.clear(); for (const [, p] of prior) { const next = moveOffRow([p.target], list, index); if (next.lost.length) continue; p.target = next.targets[0]; p.element.dataset.materialTarget = p.target; panels.set(panelKey(p.target,p.purpose), p); }
    const previous=[...legacyAreas];legacyAreas.clear();for(const [target,area] of previous){const next=moveOffRow([target],list,index);if(!next.lost.length)legacyAreas.set(next.targets[0],area); }
    onUnlink?.();
    return removed;
  }
  return { panel, legacyArea, draw, dropRow, blocked: reason, unlink,
    markSaved() { for (const m of links) m.fresh = false; draw(); return 0; },
    openFiles() {
      const found=[...panels.values()].find(p=>links.some(m=>matches(m,p)));
      const target=found?.element??[...legacyAreas.values()].find(x=>!x.element.hidden)?.element??panels.get(panelKey('/lesson','cover_image'))?.element;
      if(!target)return;for(let n=target;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;
      focusNearby(target.querySelector('button')??target);
    },
    dispose() { gone = true; for (const u of [...uploads]) cancelUpload(u); for (const m of links) if (m.preview) URL.revokeObjectURL(m.preview); },
  };
}

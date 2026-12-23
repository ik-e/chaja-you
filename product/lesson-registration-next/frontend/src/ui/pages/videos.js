import { fileSize } from '../../core/file-upload.js';
import { FILE_LIMIT, MAX_LINKS, videoRule } from '../../core/video-library.js';
import { button } from '../button.js';
import { el } from '../dom.js';
import { guideContent } from '../guide.js';
import { askVideos, showPost } from '../overlays/videos.js';
import { createPanel } from '../panels.js';
import { createShell } from '../shell.js';

const UNKNOWN_SHARED = '이미 올린 사진·영상 수는 확인하지 못했어요.';

/** 레슨 소개 영상. 영상을 한곳에 모으고 플랫폼마다 쓸 영상을 고른다. API에 저장할 곳이 생기기 전까지는 저장하지 않는다. */
export async function videosPage({ api, library, toast, onRetry }) {
  const title = '소개 영상 · 차자유 레슨';
  const head = el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true' }, 'video'), el('h1', {}, '레슨 소개 영상'), el('p', {}, '영상을 한곳에 모으고 플랫폼마다 사용할 영상을 고릅니다.'));
  const right = createPanel({ side: 'right', title: '이 화면 가이드', content: guideContent('videos') });
  const listed = await api.call('P01');
  if (!listed.ok) return { ...createShell({ current: 'videos', right, main: [head, el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, '플랫폼 목록을 불러오지 못했습니다.'), button('다시 조회', { grade: 'tertiary', onClick: onRetry }))] }), title };

  const linkCount = el('span', { class: 'video-count' }); const fileCount = el('span', { class: 'video-count' }); const links = el('ul', { class: 'video-list' }); const files = el('ul', { class: 'video-list' }); const rows = el('ul', { class: 'video-platforms' });
  const input = el('input', { class: 'ui-input', id: 'video-url', type: 'url', placeholder: '유튜브 영상 주소 붙여넣기', autocomplete: 'off', 'aria-label': '유튜브 영상 주소', 'aria-describedby': 'video-url-error' }); const linkError = el('span', { class: 'ui-field__error', id: 'video-url-error', role: 'alert' }); const fileError = el('span', { class: 'ui-field__error', role: 'alert' });
  const form = el('form', { class: 'video-add', novalidate: true, on: { submit: (e) => { e.preventDefault(); addLink(); } } }, input, button('링크 추가', { grade: 'secondary', onClick: () => addLink() }));
  const chooser = el('input', { type: 'file', accept: 'video/mp4,.mp4', multiple: true, hidden: true, 'aria-label': 'MP4 파일', on: { change: () => { addFiles([...chooser.files]); chooser.value = ''; } } });
  const addButton = button('MP4 파일 추가', { grade: 'secondary', onClick: () => chooser.click() });

  function addLink() {
    const why = library.addLink(input.value); linkError.textContent = why ?? ''; input.toggleAttribute('aria-invalid', false); if (why) input.setAttribute('aria-invalid', 'true'); else { input.value = ''; draw(); } input.focus();
  }
  function addFiles(list) { fileError.textContent = list.map((f) => library.addFile(f)).filter(Boolean).join(' '); draw(); }
  function remove(x) { library.remove(x.key); draw(); toast.show('영상을 목록에서 뺐습니다. 고른 플랫폼에서도 빠집니다.'); (x.kind === 'link' ? input : addButton).focus(); }
  const item = (x) => { const drop = button('빼기', { grade: 'tertiary', onClick: () => remove(x) }); drop.setAttribute('aria-label', `${x.name} 빼기`); return el('li', {}, el('span', { class: 'video-mark', 'aria-hidden': 'true' }, '▶'), el('span', { class: 'video-name' }, el('strong', {}, x.name), x.kind === 'link' ? el('a', { href: x.url, target: '_blank', rel: 'noopener noreferrer' }, '유튜브에서 열기 ↗') : el('span', { class: 'ui-sub' }, fileSize(x.size))), drop); };
  const fill = (list, kind, empty) => { const items = library.of(kind); list.replaceChildren(...(items.length > 0 ? items.map(item) : [el('li', { class: 'ui-sub' }, empty)])); };

  /** 고른 결과 한 줄. 모르는 수는 0이나 합계로 적지 않는다. */
  function resultOf(rule, chosen) {
    const n = el('b', {}, String(chosen.length));
    if (rule.kind === 'file') return ['MP4 파일 ', n, `/${rule.max}개 선택 · 합계 ${chosen.length > 0 ? fileSize(library.bytes(chosen)) : '0MB'} / 500MB`];
    if (rule.post) return ['글에 넣을 영상 링크 ', n, '개 선택'];
    return rule.shared ? ['유튜브 영상 ', n, `개 선택. ${UNKNOWN_SHARED}`] : ['유튜브 영상 ', n, `/${rule.max}개 선택`];
  }
  function platformRow({ platform_id: id, name }) {
    const rule = videoRule(name); if (!rule) return el('li', {}, el('strong', {}, name), el('span', { class: 'video-result' }, '받는 영상 조건을 아직 확인하지 못했습니다.'));
    const chosen = library.picked(id); const again = (label) => rows.querySelector(`[aria-label="${CSS.escape(`${name} ${label}`)}"]`)?.focus();
    const choose = button('영상 고르기', { grade: 'secondary', onClick: () => askVideos({ name, rule, items: library.of(rule.kind), chosen, onPick: (keys) => { library.pick(id, keys); draw(); again('영상 고르기'); } }) }); choose.setAttribute('aria-label', `${name} 영상 고르기`);
    const look = rule.post && button('글 미리보기', { grade: 'tertiary', disabled: chosen.length === 0, onClick: () => showPost({ name, links: chosen }) }); if (look) look.setAttribute('aria-label', `${name} 글 미리보기`);
    return el('li', {}, el('strong', {}, name), el('span', { class: 'video-result' }, el('span', {}, resultOf(rule, chosen)), el('span', { class: 'ui-sub' }, rule.note)), el('span', { class: 'ui-row' }, look, choose));
  }
  function draw() {
    linkCount.replaceChildren(el('b', {}, String(library.of('link').length)), ` / ${MAX_LINKS}개`); fileCount.replaceChildren(el('b', {}, String(library.of('file').length)), ` / ${FILE_LIMIT.count}개`);
    fill(links, 'link', '아직 추가한 유튜브 영상이 없습니다.'); fill(files, 'file', '아직 추가한 MP4 파일이 없습니다.'); rows.replaceChildren(...listed.data.map(platformRow));
  }
  draw();
  const main = [head, el('div', { class: 'ui-alert ui-alert--warn', role: 'note' }, el('span', {}, el('strong', {}, '아직 저장되지 않는 화면입니다. '), '여기서 고른 영상은 서버에 저장되지 않고 플랫폼에도 보내지 않습니다. 새로고침하거나 로그아웃하면 사라집니다.')),
    el('div', { class: 'video-boxes' },
      el('section', { class: 'ui-card' }, el('div', { class: 'ui-row' }, el('h2', {}, '유튜브 링크'), el('span', { class: 'ui-push' }), linkCount), form, linkError, links),
      el('section', { class: 'ui-card' }, el('div', { class: 'ui-row' }, el('h2', {}, 'MP4 파일'), el('span', { class: 'ui-push' }), fileCount), el('p', { class: 'ui-sub' }, '크몽용 · 파일 합계 500MB 이하'), addButton, chooser, fileError, files)),
    el('section', { class: 'ui-card' }, el('h2', {}, '플랫폼별 사용 영상'), rows)];
  return { ...createShell({ current: 'videos', right, main }), title };
}

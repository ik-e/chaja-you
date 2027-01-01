import { placeName } from '../../core/draft-recovery.js';
import { button, linkButton } from '../button.js';
import { el } from '../dom.js';
import { guideContent } from '../guide.js';
import { createPanel } from '../panels.js';
import { fileFacts, savedState, viewOfFile } from './materials.js';

/** 레슨 화면의 오른쪽 서랍. 가이드(SCR-016)와 자료 미리보기(SCR-015)를 같은 자리의 탭으로 바꿔 보인다. */
export function createSide({ guide, sheetAction, onGo, onUnlink }) {
  let shown = null;
  const guidePane = el('div', { class: 'side-pane', id: 'side-guide', role: 'tabpanel', 'aria-labelledby': 'tab-guide' }, guideContent(guide)); const filePane = el('div', { class: 'side-pane', id: 'side-file', role: 'tabpanel', 'aria-labelledby': 'tab-file', hidden: true });
  const tab = (id, name) => el('button', { type: 'button', role: 'tab', id: `tab-${id}`, 'aria-controls': `side-${id}`, on: { click: () => pick(id), keydown: (e) => { if (['ArrowLeft', 'ArrowRight'].includes(e.key)) { const next = id === 'guide' ? 'file' : 'guide'; pick(next); tabs[next].focus(); } } } }, name);
  const tabs = { guide: tab('guide', '가이드'), file: tab('file', '자료') };
  const list = el('div', { class: 'side-tabs', role: 'tablist', 'aria-label': '가이드와 자료', hidden: true }, tabs.guide, tabs.file);
  const panel = createPanel({ side: 'right', title: '이 화면 가이드', content: [list, guidePane, filePane], sheetAction });
  function pick(id) {
    for (const [key, node] of Object.entries(tabs)) { node.setAttribute('aria-selected', String(key === id)); node.tabIndex = key === id ? 0 : -1; }
    guidePane.hidden = id !== 'guide'; filePane.hidden = id !== 'file'; panel.retitle(id === 'file' ? '자료 미리보기' : '이 화면 가이드', { withAction: id === 'guide' });
  }
  pick('guide');
  panel.control.addEventListener('click',()=>{if(!matchMedia('(min-width: 1100px)').matches)pick('guide');},{capture:true});
  return {
    panel,
    preview(m) {
      shown = m; const { image, open, outside } = viewOfFile(m); const lost = () => el('span', {}, outside ? '바깥 주소의 자료입니다. 원본 열기로 확인해 주세요.' : image ? '미리보기를 불러오지 못했습니다.' : '저장하면 미리 볼 수 있습니다.');
      const view = el('div', { class: 'side-view' }, (m.type === 'video/mp4' || (m.purpose === 'intro_video' && !outside)) && open ? el('video', { src: open, controls: true, preload: 'metadata', 'aria-label': `${m.name} 미리보기`, on: { error: () => view.replaceChildren(el('span', {}, '영상을 미리 볼 수 없습니다. 원본 열기로 확인해 주세요.')) } }) : image ? el('img', { src: image, alt: `${m.name} 미리보기`, on: { error: () => view.replaceChildren(lost()) } }) : lost());
      const link = open && linkButton('원본 열기 ↗', { grade: 'tertiary', href: open }); if (link) { link.target = '_blank'; link.rel = 'noopener noreferrer'; }
      const facts = [['이름', m.name], ['크기', fileFacts(m)], ['상태', el('span', { class: `ui-badge ui-badge--${savedState(m) === '저장 전' ? 'accent' : 'ok'}` }, savedState(m) === '업로드 완료' ? '업로드 완료 · 저장 전' : savedState(m))], ['연결 위치', [...new Set(m.targets.map(placeName))].join(', ')]].filter(([, v]) => v);
      filePane.replaceChildren(view, el('dl', { class: 'side-facts' }, facts.flatMap(([k, v]) => [el('dt', {}, k), el('dd', {}, v)])), el('p', { class: 'ui-sub' }, `연결을 해제하면 편집 중인 내용에서만 빠집니다. 저장해야 반영됩니다.${m.fresh ? '' : ' 저장한 뒤에도 자료는 연결 없이 올리오에 남습니다.'}`), el('div', {}, button('연결 해제', { grade: 'danger-entry', onClick: () => { panel.closeSheet(); onUnlink(m); } })),
        el('div', { class: 'ui-row side-foot' }, link || button('원본 열기 ↗', { grade: 'tertiary', disabled: true }), el('span', { class: 'ui-push' }), button('위치로 이동', { grade: 'primary', onClick: () => { panel.closeSheet(); onGo(m); } })));
      list.hidden = false; pick('file'); panel.reveal(); tabs.file.focus({ preventScroll: true });
    },
    /** 보던 자료가 빠졌거나 내용이 바뀌면 가이드로 돌아간다. */
    clear(m = shown) { if (m !== shown) return; shown = null; list.hidden = true; filePane.replaceChildren(); pick('guide'); },
  };
}

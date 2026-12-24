import { THEMES, createTheme } from '../core/theme.js';
import { prefs } from '../core/prefs.js';
import { el } from './dom.js';

export const mountTheme = () => createTheme({ target: document.documentElement, storage: prefs, device: matchMedia('(prefers-color-scheme: dark)') });

/** 계정의 화면 밝기 구역(FN-COM-07). 고르는 즉시 바뀌고 이 브라우저에만 기억한다. */
export function themeChoice(theme) {
  const kept = '고른 값은 이 브라우저에만 남습니다.';
  const note = el('p', { class: 'ui-sub', role: 'status' }, kept);
  const buttons = THEMES.map(({ id, name }) => el('button', { type: 'button', class: 'ui-filter', on: { click: () => { note.textContent = theme.choose(id) ? kept : '이 브라우저가 저장을 막아 이번 화면에만 적용합니다.'; show(); } } }, name));
  const show = () => buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(THEMES[i].id === theme.choice)));
  show();
  return [note, el('div', { class: 'ui-row themes', role: 'group', 'aria-label': '화면 밝기' }, buttons)];
}

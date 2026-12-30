import { THEMES, createTheme } from '../core/theme.js';
import { prefs } from '../core/prefs.js';
import { el, svg } from './dom.js';

let mounted;
export const mountTheme = () => mounted ??= createTheme({ target: document.documentElement, storage: prefs, device: matchMedia('(prefers-color-scheme: dark)') });

const ICONS = {
  light: [svgPath('M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42'), ['circle', { cx: 12, cy: 12, r: 4 }]],
  dark: [svgPath('M20.8 15.4A9 9 0 0 1 8.6 3.2 9 9 0 1 0 20.8 15.4Z')],
  system: [['rect', { x: 3, y: 4, width: 18, height: 13, rx: 2 }], svgPath('M8 21h8m-4-4v4')],
};
function svgPath(d) { return ['path', { d }]; }
function modeIcon(id) {
  return svg('svg', { viewBox: '0 0 24 24', width: 22, height: 22, fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'aria-hidden': 'true', focusable: 'false' }, ICONS[id].map(([tag, props]) => svg(tag, props)));
}

/** 공통 상단바에서 화면 모드를 밝게 → 어둡게 → 기기 설정으로 순환한다. */
export function themeModeButton({ standalone = false } = {}) {
  const theme = mountTheme();
  const status = el('span', { class: 'app-theme-status', role: 'status', hidden: true });
  const next = () => THEMES[(THEMES.findIndex((item) => item.id === theme.choice) + 1) % THEMES.length];
  const control = el('button', { type: 'button', class: `app-theme${standalone ? ' app-theme--standalone' : ''}`, on: { click: () => {
    const saved = theme.choose(next().id);
    show(saved ? '' : '이 브라우저가 저장을 막아 이번 화면에만 적용합니다.');
  } } });
  function show(note = '') {
    const current = THEMES.find(({ id }) => id === theme.choice);
    const label = `화면 모드: ${current.name} (누르면 ${next().name})`;
    control.dataset.mode = current.id;
    control.setAttribute('aria-label', label);
    control.title = note ? `${label}. ${note}` : label;
    status.textContent = note;
    status.hidden = !note;
    control.replaceChildren(modeIcon(current.id));
  }
  show();
  return el('div', { class: 'app-theme-wrap' }, control, status);
}

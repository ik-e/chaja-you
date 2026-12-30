export const ACCENTS = Object.freeze([
  ['pink', '진분홍', '#be1e5a'], ['blue', '파랑', '#2457d6'], ['green', '초록', '#0b7a5b'], ['orange', '주황', '#b8440b'],
  ['purple', '보라', '#5b3fc4'], ['ink', '먹색', '#16202e'], ['sky', '하늘', '#0369a1'], ['olive', '올리브', '#4d7c0f'],
  ['red', '빨강', '#b91c1c'], ['brown', '갈색', '#854d0e'], ['magenta', '자홍', '#a21caf'], ['gray', '회색', '#475569'],
].map(([id, name, hex]) => Object.freeze({ id, name, hex })));
export const DEFAULT_ACCENT = ACCENTS[0];
export const MOCKUP_RED = Object.freeze({ id: 'original', name: '확정 시안 빨강', hex: '#e5322d' });
export const STORAGE_KEY = 'cju.accent';

const WHITE = '#ffffff';
const BLACK = '#000000';
const MIN_CONTRAST = 4.5;

export function normalizeHex(value) {
  const s = String(value ?? '').trim().replace(/^#/, '').toLowerCase();
  if (/^[0-9a-f]{3}$/.test(s)) return `#${[...s].map((c) => c + c).join('')}`;
  return /^[0-9a-f]{6}$/.test(s) ? `#${s}` : null;
}

const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
const mix = (from, to, t) => {
  const b = rgb(to);
  return `#${rgb(from).map((v, i) => Math.round(v + (b[i] - v) * t).toString(16).padStart(2, '0')).join('')}`;
};
const luminance = (hex) => {
  const [r, g, b] = rgb(hex).map((v) => v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
export function contrast(a, b) {
  const [x, y] = [luminance(a), luminance(b)];
  return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
}
// 고른 색을 되도록 지키려고, 글자가 읽히는 데 필요한 만큼만 어둡게 한다.
function readable(hex, background) {
  let color = hex;
  for (let t = 0.03; contrast(color, background) < MIN_CONTRAST && t < 1; t += 0.03) color = mix(hex, BLACK, t);
  return color;
}

export function deriveAccent(hex) {
  const cta = readable(hex, WHITE);
  const soft = mix(WHITE, hex, 0.14);
  const shadow = rgb(hex).join(',');
  return {
    '--c-accent': hex,
    '--c-cta-primary': cta,
    '--c-cta-primary-hover': mix(cta, BLACK, 0.16),
    '--c-accent-ink': readable(hex, soft),
    '--c-pink': mix(WHITE, hex, 0.07),
    '--c-pink-2': soft,
    '--c-dash': mix('#ececec', hex, 0.12),
    '--c-script': mix(hex, WHITE, 0.25),
    '--c-thread': mix(hex, WHITE, 0.45),
    '--c-spool-1': mix(hex, BLACK, 0.06),
    '--c-spool-2': mix(hex, WHITE, 0.12),
    '--sh-cta': `0 14px 30px rgba(${shadow},.28)`,
    '--sh-now': `0 8px 22px rgba(${shadow},.12)`,
  };
}

/** target은 style.setProperty를 가진 대상(보통 documentElement). 미리 적용과 기억을 나눈다. */
export function createAccent({ target, storage }) {
  const load = () => { try { return normalizeHex(storage.getItem(STORAGE_KEY)); } catch { return null; } };
  let saved = load() ?? DEFAULT_ACCENT.hex;
  let current = saved;
  const apply = (hex) => {
    current = hex;
    for (const [name, value] of Object.entries(deriveAccent(hex))) target.style.setProperty(name, value);
  };
  apply(saved);
  return {
    get current() { return current; },
    get saved() { return saved; },
    preview(value) { const hex = normalizeHex(value); if (hex) apply(hex); return hex !== null; },
    /** 저장소가 막힌 브라우저에서는 false를 돌려주고 이 화면에서만 색을 유지한다. */
    save() { saved = current; try { storage.setItem(STORAGE_KEY, current); return true; } catch { return false; } },
    revert() { apply(saved); },
  };
}

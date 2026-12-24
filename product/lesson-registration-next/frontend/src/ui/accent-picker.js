import { ACCENTS, DEFAULT_ACCENT, MOCKUP_RED, createAccent, deriveAccent, normalizeHex } from '../core/accent.js';
import { prefs } from '../core/prefs.js';
import { button, iconButton } from './button.js';
import { el } from './dom.js';

/** theme은 mountTheme()이 돌려준 밝기다. */
export function mountAccent(theme) {
  const accent = createAccent({ target: document.documentElement, storage: prefs, isDark: () => theme.dark });
  theme.watch(() => { accent.refresh(); if (!panel.hidden) render({ keepText: true }); });
  const swatches = ACCENTS.map(({ name, hex }) => {
    const node = el('button', { type: 'button', class: 'swatch', 'aria-label': `${name} ${hex.toUpperCase()}`, title: name, on: { click: () => choose(hex) } });
    node.style.setProperty('--swatch', hex);
    return { node, hex };
  });
  const note = el('p', { class: 'ui-sub', role: 'status' });
  const hexInput = el('input', { class: 'ui-input accent__hex', maxlength: 7, spellcheck: 'false', autocomplete: 'off', 'aria-describedby': 'accent-hex-error' });
  const hexError = el('span', { class: 'ui-field__error', id: 'accent-hex-error' });
  const colorInput = el('input', { class: 'accent__color', type: 'color' });
  const custom = el('div', { class: 'accent__custom', id: 'accent-custom', hidden: true },
    el('label', { class: 'ui-field' }, el('span', { class: 'ui-field__label' }, '색 번호'), hexInput, hexError),
    el('label', { class: 'ui-field' }, el('span', { class: 'ui-field__label' }, '색 판에서 고르기'), colorInput),
    button(MOCKUP_RED.name, { grade: 'tertiary', onClick: () => choose(MOCKUP_RED.hex) }));
  const more = button('직접 고르기', { grade: 'tertiary', onClick: () => { custom.hidden = !custom.hidden; more.setAttribute('aria-expanded', String(!custom.hidden)); } });
  more.classList.add('accent__more'); more.setAttribute('aria-expanded', 'false'); more.setAttribute('aria-controls', 'accent-custom');

  const panel = el('section', { class: 'accent', role: 'dialog', 'aria-label': '강조색', hidden: true },
    el('div', { class: 'accent__head' }, el('h2', {}, '강조색'), iconButton('✕', '강조색 닫기', { on: { click: () => close() } })),
    el('div', { class: 'accent__row', role: 'group', 'aria-label': '강조색 12가지' }, swatches.map((s) => s.node)), note, el('div', {}, more), custom,
    el('div', { class: 'ui-row accent__foot' }, button(`기본 ${DEFAULT_ACCENT.name}으로`, { grade: 'secondary', onClick: () => choose(DEFAULT_ACCENT.hex) }), button('이 색 쓰기', { grade: 'primary', onClick: use })));
  const fab = el('button', { type: 'button', class: 'fab', 'aria-label': '강조색 바꾸기', 'aria-expanded': 'false', on: { click: () => (panel.hidden ? open() : close()) } }, el('i', { 'aria-hidden': 'true' }), el('span', { class: 'fab__text' }, '강조색'));

  function render({ keepText = false } = {}) {
    const hex = accent.current; const used = deriveAccent(hex, { dark: theme.dark }); const cta = used['--c-cta-primary']; const known = [...ACCENTS, MOCKUP_RED].find((a) => a.hex === hex);
    for (const s of swatches) s.node.setAttribute('aria-pressed', String(s.hex === hex));
    if (!keepText) hexInput.value = hex.toUpperCase();
    hexInput.removeAttribute('aria-invalid'); hexError.textContent = ''; colorInput.value = hex;
    const bright = cta === hex ? '흰 바탕에서 글자까지 읽기 쉬운 색입니다.' : `글자가 읽히도록 버튼에는 더 짙은 ${cta.toUpperCase()}을 씁니다.`;
    note.textContent = `${known?.name ?? '직접 고른 색'} ${hex.toUpperCase()} · ${theme.dark ? `어두운 화면에서는 버튼에 ${cta.toUpperCase()}, 글자에 ${used['--c-accent-ink'].toUpperCase()} 색을 씁니다.` : bright}`;
  }
  function choose(hex) { accent.preview(hex); render(); }
  function open() { panel.hidden = false; fab.setAttribute('aria-expanded', 'true'); render(); (swatches.find((s) => s.hex === accent.current) ?? swatches[0]).node.focus(); }
  /** 쓰기를 누르지 않고 닫으면 미리 보던 색을 되돌린다. */
  function close({ focus = true } = {}) { if (panel.hidden) return; accent.revert(); panel.hidden = true; fab.setAttribute('aria-expanded', 'false'); if (focus) fab.focus(); }
  function use() {
    if (!normalizeHex(hexInput.value)) { invalid(); custom.hidden = false; more.setAttribute('aria-expanded', 'true'); hexInput.focus(); return; }
    if (accent.save()) close(); else note.textContent = '이 브라우저가 저장을 막아 이번 화면에만 적용합니다.';
  }
  const invalid = () => { hexInput.setAttribute('aria-invalid', 'true'); hexError.textContent = `숫자와 영문 a~f 여섯 자리로 적어 주세요. 예: ${DEFAULT_ACCENT.hex.toUpperCase()}`; };
  hexInput.addEventListener('input', () => { if (normalizeHex(hexInput.value)) { accent.preview(hexInput.value); render({ keepText: true }); } });
  hexInput.addEventListener('change', () => { if (!normalizeHex(hexInput.value)) invalid(); });
  colorInput.addEventListener('input', () => choose(colorInput.value));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
  document.addEventListener('click', (e) => { const path = e.composedPath(); if (!path.includes(panel) && !path.includes(fab)) close({ focus: false }); });
  document.body.append(panel, fab);
}

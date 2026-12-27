import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { ACCENTS, DEFAULT_ACCENT, MOCKUP_RED, createAccent, contrast, deriveAccent, normalizeHex } from '../../src/core/accent.js';

const css = readFileSync(new URL('../../src/styles/tokens.css', import.meta.url), 'utf8');
const [bright, dark] = css.split(':root[data-theme="dark"]');
const find = (from, name) => new RegExp(`${name}:\\s*([^;]+);`).exec(from)?.[1].trim().toLowerCase();
const token = (name) => find(bright, name);
const memory = (init = {}) => { const map = new Map(Object.entries(init)); return { getItem: (k) => map.get(k) ?? null, setItem: (k, v) => map.set(k, v), map }; };
const styleSpy = () => { const set = new Map(); return { set, style: { setProperty: (k, v) => set.set(k, v) } }; };

test('강조색은 12가지이고 기본은 진분홍이다', () => { assert.equal(ACCENTS.length, 12); assert.equal(DEFAULT_ACCENT.hex, '#be1e5a'); assert.equal(ACCENTS[0].id, DEFAULT_ACCENT.id); });
test('tokens.css의 강조색 묶음은 기본 진분홍의 계산값과 같다', () => {
  for (const [name, value] of Object.entries(deriveAccent(DEFAULT_ACCENT.hex))) assert.equal(token(name)?.replaceAll(' ', ''), value.toLowerCase().replaceAll(' ', ''), name);
});
test('S61 어두운 강조색 묶음도 기본 진분홍의 계산값과 같고, 계획안 10.4의 값이다', () => {
  const t = deriveAccent(DEFAULT_ACCENT.hex, { dark: true }); for (const [name, value] of Object.entries(t)) assert.equal(find(dark, name)?.replaceAll(' ', ''), value.toLowerCase().replaceAll(' ', ''), name);
  assert.deepEqual(['--c-accent', '--c-accent-ink', '--c-pink', '--c-pink-2', '--c-dash'].map((k) => t[k]), ['#ff8db4', '#ff9dbf', '#35202a', '#4a2636', '#4a3a41']); assert.deepEqual(Object.keys(t), Object.keys(deriveAccent(DEFAULT_ACCENT.hex)));
});
test('S61 어두운 화면에서도 12색과 직접 고른 색의 글자가 4.5:1, 버튼과 스위치가 바탕과 3:1 이상이다', () => {
  const at = (name) => find(dark, name);
  for (const hex of [...ACCENTS.map((a) => a.hex), MOCKUP_RED.hex, '#ffe600', '#ffffff', '#00ffcc', '#000000', '#0000ff']) {
    const t = deriveAccent(hex, { dark: true }); const ink = t['--c-accent-ink'];
    const pairs = [[token('--c-on-fill'), t['--c-cta-primary']], [token('--c-on-fill'), t['--c-cta-primary-hover']], ...['--c-bg', '--c-surface', '--c-surface-2', '--c-surface-3'].map((k) => [ink, at(k)]), [ink, t['--c-pink']], [ink, t['--c-pink-2']], ...['--c-ink', '--c-ink-2', '--c-sub'].flatMap((k) => [[at(k), t['--c-pink']], [at(k), t['--c-pink-2']]])];
    for (const [a, b] of pairs) assert.ok(contrast(a, b) >= 4.5, `${hex}: ${a} / ${b} = ${contrast(a, b).toFixed(2)}`);
    for (const [a, b] of [[t['--c-cta-primary'], at('--c-bg')], [t['--c-accent'], at('--c-surface')]]) assert.ok(contrast(a, b) >= 3, `${hex}: ${a} / ${b} = ${contrast(a, b).toFixed(2)}`);
  }
});
test('어떤 색을 골라도 글자 대비가 4.5:1 이상이다', () => {
  for (const hex of [...ACCENTS.map((a) => a.hex), MOCKUP_RED.hex, '#ffe600', '#ffffff', '#00ffcc', '#000000']) {
    const t = deriveAccent(hex);
    for (const [a, b] of [['#ffffff', t['--c-cta-primary']], ['#ffffff', t['--c-cta-primary-hover']], [t['--c-accent-ink'], '#ffffff'], [t['--c-accent-ink'], t['--c-pink']], [t['--c-accent-ink'], t['--c-pink-2']]]) {
      assert.ok(contrast(a, b) >= 4.5, `${hex}: ${a} / ${b} = ${contrast(a, b).toFixed(2)}`);
    }
  }
});
test('오류·위험·상태 색은 강조색 묶음에 들어 있지 않다', () => { assert.ok(!Object.keys(deriveAccent('#0b7a5b')).some((k) => /error|danger|ok|warn|idle|verdict/.test(k))); });
test('HEX 표기를 정리하고 잘못된 값은 거른다', () => {
  assert.equal(normalizeHex(' FFE '), '#ffffee'); assert.equal(normalizeHex('#2457D6'), '#2457d6');
  for (const bad of ['', null, '#12', 'red', '#2457d6;x', 'url(x)']) assert.equal(normalizeHex(bad), null);
});
test('미리 적용은 기억하지 않고, 되돌리면 기억한 색으로 돌아온다', () => {
  const storage = memory(); const el = styleSpy(); const accent = createAccent({ target: el, storage });
  accent.preview('#0b7a5b'); assert.equal(el.set.get('--c-accent'), '#0b7a5b'); assert.equal(storage.map.size, 0);
  accent.revert(); assert.equal(el.set.get('--c-accent'), '#be1e5a');
  accent.preview('#5b3fc4'); accent.save(); accent.preview('#000000'); accent.revert(); assert.equal(accent.current, '#5b3fc4');
  assert.equal(createAccent({ target: styleSpy(), storage }).current, '#5b3fc4');
});
test('기억한 값이 깨졌거나 저장소가 막혀도 기본색으로 열린다', () => {
  assert.equal(createAccent({ target: styleSpy(), storage: memory({ 'cju.accent': 'javascript:1' }) }).current, '#be1e5a');
  const blocked = { getItem() { throw new Error('막힘'); }, setItem() { throw new Error('막힘'); } };
  const accent = createAccent({ target: styleSpy(), storage: blocked }); accent.preview('#0b7a5b'); assert.equal(accent.save(), false); assert.equal(accent.current, '#0b7a5b');
});
test('S61 밝기를 바꾸면 고른 강조색을 그 바탕에 맞게 다시 계산한다', () => {
  let night = false; const el = styleSpy(); const accent = createAccent({ target: el, storage: memory(), isDark: () => night }); accent.preview('#2457d6');
  night = true; accent.refresh(); assert.equal(accent.current, '#2457d6'); assert.equal(el.set.get('--c-accent'), deriveAccent('#2457d6', { dark: true })['--c-accent']);
  night = false; accent.refresh(); assert.equal(el.set.get('--c-accent'), '#2457d6');
});

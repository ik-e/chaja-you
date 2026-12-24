import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';
import { contrast } from '../../src/core/accent.js';
import { THEMES, createTheme } from '../../src/core/theme.js';

const read = (path) => readFileSync(new URL(`../../${path}`, import.meta.url), 'utf8');
const memory = (value) => { let kept = value ?? null; return { getItem: () => kept, setItem: (_, v) => { kept = v; } }; };
const blocked = { getItem() { throw new Error('막힘'); }, setItem() { throw new Error('막힘'); } };
const device = (night) => { const heard = []; return { matches: night, addEventListener: (_, f) => heard.push(f), turn(next) { this.matches = next; heard.forEach((f) => f()); } }; };
const page = () => ({ dataset: {} });

test('S61 밝기는 세 가지이고, 기억한 값이 없거나 읽지 못하면 밝게 연다', () => {
  assert.deepEqual(THEMES.map((t) => t.name), ['밝게', '어둡게', '기기 설정 따르기']);
  for (const storage of [memory(), memory('navy'), memory(''), blocked]) { const target = page(); const theme = createTheme({ target, storage, device: device(true) }); assert.equal(theme.choice, 'light'); assert.equal(target.dataset.theme, 'light'); }
});
test('S61 고르면 바로 바뀌고 다음에도 그 값으로 열린다', () => {
  const target = page(); const storage = memory(); const theme = createTheme({ target, storage, device: device(false) }); let told = 0; theme.watch(() => { told += 1; });
  assert.equal(theme.choose('dark'), true); assert.equal(target.dataset.theme, 'dark'); assert.equal(theme.dark, true); assert.equal(told, 1); assert.equal(createTheme({ target: page(), storage, device: device(false) }).choice, 'dark');
});
test('S61 기기 설정 따르기는 기기 설정이 바뀔 때 함께 바뀌고, 다른 선택은 기기 설정에 흔들리지 않는다', () => {
  const target = page(); const d = device(false); const theme = createTheme({ target, storage: memory('system'), device: d }); assert.equal(target.dataset.theme, 'light'); d.turn(true); assert.equal(target.dataset.theme, 'dark');
  theme.choose('light'); d.turn(false); d.turn(true); assert.equal(target.dataset.theme, 'light');
});
test('S61 저장이 막힌 브라우저에서도 이번 화면에는 적용하고, 저장하지 못했다고 알린다', () => {
  const target = page(); const theme = createTheme({ target, storage: blocked, device: device(false) }); assert.equal(theme.choose('dark'), false); assert.equal(target.dataset.theme, 'dark');
});
test('S61 첫 그림 전에 도는 파일은 theme.js와 같은 판단을 하고, 모든 문서에서 스타일보다 먼저 읽힌다', () => {
  for (const night of [true, false]) for (const value of [null, 'light', 'dark', 'system', 'navy', 'blocked']) {
    const documentElement = page(); const localStorage = value === 'blocked' ? blocked : memory(value); const target = page(); createTheme({ target, storage: localStorage, device: device(night) });
    vm.runInNewContext(read('src/theme-boot.js'), { window: { localStorage }, document: { documentElement }, matchMedia: () => ({ matches: night }) }); assert.equal(documentElement.dataset.theme, target.dataset.theme, `${value} ${night}`);
  }
  for (const [file, src] of [['index.html', './src/theme-boot.js'], ['login/index.html', '../src/theme-boot.js']]) { const html = read(file); const i = html.indexOf(`<script src="${src}"></script>`); assert.ok(i > 0 && i < html.indexOf('rel="stylesheet"'), file); }
});
test('S61 어두운 값은 계획안 10.4와 같고, 글자·상태·위험 색이 모든 면에서 4.5:1 이상이다', () => {
  const css = read('src/styles/tokens.css').split(':root[data-theme="dark"]')[1]; const t = (name) => new RegExp(`--c-${name}:\\s*(#[0-9A-F]{6})`, 'i').exec(css)?.[1].toUpperCase();
  const plan = { bg: '#141414', surface: '#1E1E1E', 'surface-2': '#262626', 'surface-3': '#333333', ink: '#F2F2F2', 'ink-2': '#E2E2E2', sub: '#C4C4C4', muted: '#A8A8A8', line: '#333333', 'line-strong': '#454545', 'line-ctl': '#8A8A8A', ok: '#8FD9A8', warn: '#F0CC6A', 'error-ink': '#FF9A94' };
  for (const [name, value] of Object.entries(plan)) assert.equal(t(name), value, name);
  const pairs = [...['ink', 'ink-2', 'sub', 'muted', 'error-ink'].flatMap((a) => ['bg', 'surface', 'surface-2', 'surface-3'].map((b) => [a, b])), ['ok', 'ok-bg'], ['warn', 'warn-bg'], ['idle', 'idle-bg'], ['danger-ink', 'danger-bg'], ['surface', 'ok'], ['surface', 'warn'], ['surface', 'idle'], ['surface', 'ink-2']];
  for (const [a, b] of pairs) assert.ok(contrast(t(a), t(b)) >= 4.5, `${a}/${b} ${contrast(t(a), t(b)).toFixed(2)}`); for (const b of ['verdict-ok', 'idle-fill']) assert.ok(contrast('#FFFFFF', t(b)) >= 4.5, b);
  for (const b of ['bg', 'surface', 'surface-2']) assert.ok(contrast(t('line-ctl'), t(b)) >= 3, b); assert.equal(new Set(['error-ink', 'ok', 'warn', 'accent-ink'].map(t)).size, 4);
});

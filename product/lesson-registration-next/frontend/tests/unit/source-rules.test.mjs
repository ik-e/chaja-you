import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const SRC = fileURLToPath(new URL('../../src/', import.meta.url));
const files = readdirSync(SRC, { recursive: true }).filter((f) => /\.(js|css)$/.test(f)).map((f) => ({ name: f.split('\\').join('/'), text: readFileSync(join(SRC, f), 'utf8') }));
const COLOR = /#[0-9a-f]{3,8}\b(?=\s*[;,)'"\s}])|\b(?:rgb|hsl)a?\(/gi;

test('색상값은 tokens.css와 강조색 계산에만 있다', () => {
  for (const f of files) if (!['styles/tokens.css', 'core/accent.js'].includes(f.name)) assert.deepEqual(f.text.match(COLOR), null, f.name);
});
test('화면 글자는 HTML로 해석되는 방법으로 넣지 않는다', () => {
  for (const f of files) assert.doesNotMatch(f.text, /innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function/, f.name);
});
test('팀이 바꾸기로 한 옛 용어를 쓰지 않는다', () => { for (const f of files) assert.doesNotMatch(f.text, /가져올 곳|올릴 곳|올릴 플랫폼|새 레슨으로'/, f.name); });
test('CSS가 쓰는 변수는 모두 정의되어 있다', () => {
  const css = files.filter((f) => f.name.endsWith('.css')).map((f) => f.text).join('\n'); const js = files.filter((f) => f.name.endsWith('.js')).map((f) => f.text).join('\n');
  const defined = new Set([...css.matchAll(/(--[\w-]+)\s*:/g), ...js.matchAll(/setProperty\('(--[\w-]+)'/g)].map((m) => m[1]));
  for (const [, name] of `${css}\n${js}`.matchAll(/var\((--[\w-]+)/g)) assert.ok(defined.has(name), name);
});
test('core는 DOM 없이 읽을 수 있고 단계 이름은 한 곳에만 정의한다', () => {
  for (const f of files.filter((x) => x.name.startsWith('core/'))) assert.doesNotMatch(f.text, /from '\.\.\/ui|createElement|querySelector/, f.name);
  assert.deepEqual(files.filter((f) => f.text.includes("'업무 확정 승인'")).map((f) => f.name), ['ui/step-cards.js']);
});
test('공통 CI가 요구하는 파일 조건을 지킨다', () => {
  const root = join(SRC, '..'); const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8')); assert.equal(pkg.dependencies, undefined, '제품 화면은 패키지를 쓰지 않는다. 검사 도구만 devDependencies에 둔다'); assert.ok(existsSync(join(root, 'src/style.css')));
  assert.ok(readFileSync(join(root, 'index.html'), 'utf8').includes('./src/main.js'));
});

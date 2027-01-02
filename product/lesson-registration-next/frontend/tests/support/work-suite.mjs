import assert from 'node:assert/strict';
import { appSuite, continuePlatformPrecheck } from './gallery-suite.mjs';
import { FULL, SUPPORTED, applied, lesson, confirmedWorkListings, short } from './sample-lessons.mjs';

/** 파일이 연결되지 않은 레슨 1(크몽에 연결), 최신본만 있는 레슨 2, 크몽 반영본만 있는 레슨 5 */
export const workLessons = () => structuredClone([lesson(1, { latest: FULL, applied: [applied(1, short('힙합 기초 크몽판'))] }), lesson(2, { latest: short('재즈 피아노 입문') }), lesson(5, { applied: [applied(1, short('보컬 코칭'), 5)] })]);

/** 대행 업무 시험이 함께 쓰는 손놀림. 버튼은 보이고 잠기지 않은 것만 누른다. */
export function workSuite(name, define) {
  appSuite(name, (t, tools) => {
    const { page, text, until, start, called, count } = tools;
    const press = async (label, inside = 'body') => {await page.run((l, s) => { const top = [...document.querySelectorAll('dialog:modal')].at(-1); const e = [...document.querySelectorAll(`${s} :is(button, a, summary)`)].find((x) => (!top || top.contains(x)) && x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); if (e.disabled) throw new Error(`잠긴 버튼: ${l}`); e.focus(); e.click(); }, label, inside);if(label==="플랫폼 선택")await continuePlatformPrecheck(page);};
    const shows = (selector, pattern) => until(`${selector} ${pattern}`, async () => pattern.test(await text(selector))); const main = (pattern) => shows('.app-main', pattern); const foot = () => text('.app-foot');
    const works = () => t.server.state.works; const row = (n) => t.server.state.lessons.find((l) => l.lesson_id.endsWith(String(n))); const sent = (id) => t.server.calls.filter((c) => c.id === id).map((c) => JSON.parse(c.body)); const heading = (pattern) => shows('.page-head h1', pattern);
    const go = (hash) => page.run((h) => { location.hash = h; }, hash);
    const open = async (n = 1, { lessons = workLessons(), ready = SUPPORTED, operation = 'CREATE', ...more } = {}) => {
      for (const p of t.server.state.platforms) p.operations = { ...ready }; await start('#/lessons', { lessons, ...more }); works().listings = confirmedWorkListings(lessons);works().readHold=null; await go(`#/lessons/${lessons.find((l) => l.lesson_id.endsWith(String(n))).lesson_id}`); await tools.seen('.ed-section'); await press(operation==='DELETE'?'외부 등록물 삭제':'플랫폼 선택', '.app-foot');
      await heading(/플랫폼 선택|(?:등록|수정|삭제)할 플랫폼 고르기/); await tools.seen('.targets'); assert.equal(called('W01'),0,'플랫폼 선택 전 준비 검사 없음');
    };
    /** 플랫폼 줄의 체크칸을 실제로 누른다. */
    const pick = (label) => page.run((l) => { const e = [...document.querySelectorAll('.targets input')].find((x) => x.getAttribute('aria-label').includes(l)); if (e.disabled) throw new Error(`고를 수 없음: ${l}`); e.click(); }, label);
    const tick = (label) => page.run((l) => { const top = [...document.querySelectorAll('dialog:modal')].at(-1) ?? document; const e = [...top.querySelectorAll('label')].find((x) => x.checkVisibility() && x.textContent.trim() === l); if (!e) throw new Error(`체크칸 없음: ${l}`); e.querySelector('input').click(); }, label);
    const prepare = async (...names) => { for (const n of names) await pick(n); await press(`${names.length}곳 준비 검사`, '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); };
    const CHECK = '대상, 내용, 실행 효과를 확인했습니다'; const primary = () => page.run(() => { const e = [...document.querySelectorAll('.app-foot .ui-btn--primary, .app-foot .ui-btn--danger')].filter((x) => x.checkVisibility()); return e.map((x) => [x.textContent.trim(), x.disabled === true]); });
    const approve = async (label) => { await tick(CHECK); await press(label, '.app-foot'); };
    const stored = () => page.run(() => JSON.stringify({ ...sessionStorage, ...localStorage })); const steps = () => page.run(() => [...document.querySelectorAll('.mini-step')].map((c) => [...c.classList].find((x) => x.startsWith('is-') && x !== 'is-playing').slice(3)).join(' '));
    const step = (label) => page.run((l) => [...document.querySelectorAll('.mini-step')].find((c) => c.textContent.includes(l)).click(), label);
    const clean = () => { assert.deepEqual(page.errors, []); assert.deepEqual(t.server.contractErrors, []); };
    const fits = async () => { assert.equal(await page.run(() => document.documentElement.scrollWidth <= innerWidth), true, '가로로 넘침'); assert.deepEqual(await page.run(() => [...document.querySelectorAll('#root button, #root a, #root select, dialog[open] button, dialog[open] a')].filter((e) => e.checkVisibility() && !e.closest('p, .skip-link, .guide-box') && !e.matches('.skip-link, .logo, .facts a') && e.getBoundingClientRect().height < 43.5).map((e) => e.textContent.trim())), []); assert.deepEqual(await tools.lowContrast(), []); };
    define(t, { ...tools, press, shows, main, foot, works, row, sent, heading, go, open, pick, tick, prepare, approve, primary, stored, steps, step, clean, fits, CHECK, called, count });
  });
}

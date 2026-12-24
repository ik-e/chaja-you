// R02 의견(2026-12-23)을 반영한 화면과 불러오는 동안·제출 결과·삭제 거절(#/loading, #/results, #/delete)의 견본. 제품의 화면 코드를 그대로 쓰고 서버 응답만 예시로 바꿨다. 아무 곳에도 보내지 않는다.
import { createDesk } from '../../src/core/work-desk.js';
import { mountAccent } from '../../src/ui/accent-picker.js';
import { mountTheme } from '../../src/ui/theme.js';
import { button } from '../../src/ui/button.js';
import { el } from '../../src/ui/dom.js';
import { askSource } from '../../src/ui/overlays/lesson.js';
import { lessonsPage } from '../../src/ui/pages/lessons.js';
import { loadingPage } from '../../src/ui/pages/loading.js';
import { platformsPage } from '../../src/ui/pages/platforms.js';
import { workRunPage } from '../../src/ui/pages/work-run.js';
import { createToaster } from '../../src/ui/toast.js';

const LESSON = '00000000-0000-4000-8000-000000000001'; const day = '2026-12-23'; const none = { state: 'unknown' };
const url = (id) => `https://platform${id}.example/items/1`; const seen = (value) => ({ state: 'present', value, observed_at: `${day}T01:20:00Z` });
const watched = (platform_id, more) => ({ platform_id, url: url(platform_id), registration_status: none, exposure_status: none, review: none, student_requests: none, ...more });
const content = { lesson: { title: '힙합 기초 1:1 레슨' } };
const lesson = { lesson_id: LESSON, draft: null, latest: content, materials: [{ url: 'https://www.youtube.com/watch?v=sample00001', targets: ['/latest/lesson'] }], applied: [1, 2, 3].map((id) => ({ platform_id: id, url: url(id), content })), observations: [watched(1, { registration_status: seen('판매중'), review: seen('승인') }), watched(2, { registration_status: seen('공개') }), watched(3, { error: { code: 'OBSERVATION_UNKNOWN', message: '외부 조회 결과를 확인할 수 없습니다.' }, attempted_at: `${day}T02:10:00Z` })] };
const platforms = ['크몽', '프람피', '숨고', '뮬', '힙합LE', '힙합플레이야', '탈잉'].map((name, i) => ({ platform_id: i + 1, name, operations: { CREATE: 'supported', READ: 'supported', UPDATE: 'supported', DELETE: 'supported' } }));
const outcome = (platform_id, external_effect, applied_update, more) => ({ lesson_id: LESSON, platform_id, external_effect, applied_update, effects: external_effect === 'confirmed' ? ['EXTERNAL_CREATE'] : [], ...more });
const results = [outcome(1, 'confirmed', 'confirmed', { url: url(1) }), outcome(3, 'unknown', 'not_required', { error: { code: 'EXTERNAL_EFFECT_UNKNOWN', message: '외부 작업 효과를 확인하지 못했습니다.' } }), outcome(4, 'not_reached', 'not_required', { error: { code: 'EXTERNAL_AUTH_REQUIRED', message: '외부 플랫폼 로그인이 완료되지 않았습니다.' } })];
const ANSWERS = { W04: { ok: true, data: { operation: 'CREATE', status: 'ended', results } }, L06: { ok: false, code: 'CONFLICT', effect: 'none', message: '실행 중인 외부 작업이 끝난 다음 변경해 주세요.' } };
const api = { async call(id) { return ANSWERS[id] ?? (id === 'P01' ? { ok: true, data: platforms } : id === 'L03' ? { ok: true, data: lesson } : { ok: false, code: 'UNAVAILABLE', effect: 'none', message: '견본에서는 조회하지 않습니다.' }); } };
const memory = new Map(); const store = { getItem: (k) => memory.get(k) ?? null, remember: (k, v) => memory.set(k, v), forget: (k) => memory.delete(k) };
store.remember('cju.works', JSON.stringify([{ id: 101, operation: 'CREATE', targets: [{ lesson_id: LESSON, platform_id: 1 }], from: { lesson_id: LESSON } }]));
const toast = createToaster(); const desk = createDesk(store, () => {}); const root = document.getElementById('root'); let page = null;

const pick = () => askSource({
  value: 'draft', onPick: () => toast.show('가져왔습니다(예시). 아직 저장하지 않았습니다.', 'ok'),
  groups: [
    { title: '내가 작성한 내용', note: '내가 차자유에서 쓰거나 저장한 레슨을 가져옵니다.', options: [{ value: 'latest', title: '마지막으로 저장한 레슨', note: '지금 편집 중인 내용이에요.' }, { value: 'draft', title: '작성 중이던 레슨', note: '‘임시저장’을 눌렀을 때의 내용이에요.' }] },
    { title: '플랫폼에 올린 내용', note: '플랫폼에 실제로 올라간 것으로 확인된 레슨을 가져옵니다.', options: [{ value: '1', title: '크몽에 올린 레슨', note: '크몽에 올라간 것으로 확인된 내용이에요. 제목만 있을 수 있어요.' }, { value: '7', title: '탈잉 등록 확인 중', note: '확인되면 가져올 수 있어요.', disabled: true }] },
  ],
});
const listed = [{ lesson_id: LESSON, title: content.lesson.title, snapshots: ['latest', 'applied'], observations: lesson.observations }];
async function show() {
  document.querySelectorAll('dialog').forEach((d) => d.remove()); page?.dispose?.(); const id = Number(/^#\/platforms\/(\d)$/.exec(location.hash)?.[1] ?? 1);
  page = location.hash === '#/loading' ? loadingPage('platforms') : /^#\/(results|works\/101)$/.test(location.hash) ? await workRunPage({ api, desk, toast, workId: 101, lessons: listed, go: () => toast.show('견본에서는 옮기지 않습니다.') })
    : ['#/materials', '#/delete'].includes(location.hash) ? await lessonsPage({ api, desk, toast, route: 'lesson', lessonId: LESSON, lessons: [{ lesson_id: LESSON, title: content.lesson.title, snapshots: ['latest', 'applied'], observations: lesson.observations }], go: () => {}, toWork: () => toast.show('견본에서는 등록하지 않습니다.'), onRetry: show })
    : await platformsPage({ api, store, platformId: id, lessons: [{ lesson_id: LESSON, title: content.lesson.title, snapshots: ['latest', 'applied'], observations: lesson.observations }], onRetry: show, startWork: () => toast.show('견본에서는 등록하지 않습니다.'), lookAt: (n) => { location.hash = `#/platforms/${n}`; } });
  page.element.querySelector('.app-main').prepend(el('div', { class: 'ui-row' }, el('span', { class: 'ui-badge ui-badge--outline' }, '견본 · 내용은 모두 예시'), button('저장된 내용 가져오기 창 보기', { grade: 'tertiary', onClick: pick })));
  root.replaceChildren(page.element); if (location.hash === '#/materials') { const sections = document.querySelectorAll('.ed-section'); sections.forEach((s, i) => { s.open = i === 3; }); sections[3]?.scrollIntoView(); }
  if (location.hash === '#/delete') { const press = (label, inside) => [...document.querySelectorAll(`${inside} button`)].find((b) => b.textContent === label).click(); press('레슨 삭제', '#root'); press('레슨 삭제', 'dialog'); }
}
addEventListener('hashchange', show); await show(); mountAccent(mountTheme());

import { slotText } from '../../core/draft-recovery.js';
import { countProgress } from '../../core/lesson-progress.js';
import { CONTACTS, DAYS, MODES, SCOPES, UNITS, VENUES, VISIBILITIES, blankContact, blankCredential, blankFaq, blankPackage, blankPlace, moveOffRow, readForm, removeItem, slotError } from '../../core/lesson-schema.js';
import { button } from '../button.js';
import { el } from '../dom.js';
import { openModal } from '../modal.js';
import { progressBar } from '../progress.js';
import { TIDY, chip, createFields } from './fields.js';
import { createMaterials } from './materials.js';

const SECTIONS = ['기본 소개', '상품 · 가격 · 일정', '강사 · 안내', '사진 · 자료'];
// 크몽은 화면 안내와 JS, 프람피는 입력칸 제한, 이모지는 뮬 공지로 확인했다. 준비 검사가 문자까지 막아 주지는 않아 적을 때 알린다.
const TITLE_NOTE = '크몽 제목은 10~30자이고, 특수문자는 : + - # / . ( )만 쓸 수 있습니다. 프람피 제목은 30자까지입니다. 이모지는 쓰지 않는 것이 좋습니다.';
const CAREERS = ['공연', '수상', '학력', '수업', '자격', '기타'];

/**
 * 네 구역의 입력. form과 links를 직접 고치고 바뀔 때마다 onChange를 부른다.
 * 줄을 더하거나 지울 때는 그 구역만 다시 그려 다른 구역의 접힘과 초점을 지킨다.
 */
export function createEditor({ form, links, api, toast, onChange, onPreview }) {
  const fields = createFields({ onChange: changed });
  const materials = createMaterials({ links, form, api, onChange: changed, onPreview });
  const total = progressBar({ label: '작성 진행', value: 0, max: 22 }); const sum = el('span', { class: 'ui-sub' }); const percent = el('strong', { class: 'write-card__percent' });
  const parts = SECTIONS.map((name, i) => {
    const bar = progressBar({ label: `${name} 진행`, value: 0, max: 1 }); const mini = progressBar({ label: name, value: 0, max: 1 }); const text = el('span', { class: 'ui-sub' }); const count = el('span', { class: 'ed-section__count' }); const body = el('div', { class: 'ed-section__body' });
    mini.element.setAttribute('aria-hidden', 'true'); // 같은 값을 글자로도 적는다.
    return { bar, mini, text, count, body, element: el('details', { class: 'ed-section', open: i < 2 }, el('summary', {}, el('h2', {}, `${i + 1}. ${name}`), count, mini.element), body) };
  });
  const card = el('section', { class: 'ui-card write-card', 'aria-label': '작성 진행' }, el('div', { class: 'ui-row' }, el('h2', {}, '작성 진행'), sum, percent), total.element, el('div', { class: 'write-card__parts' }, parts.map((p) => el('div', {}, p.text, p.bar.element))));

  function changed() { const { errors } = readForm(form); fields.update(errors); count(); onChange(); }
  function count() {
    const p = countProgress(form, links.length); sum.textContent = `입력 항목 ${p.total}개 중 ${p.done}개`; percent.textContent = `${p.percent}%`; total.set(p.done, p.total);
    p.sections.forEach((s, i) => { const t = `${s.done}/${s.total}`; parts[i].text.textContent = `${i + 1}. ${SECTIONS[i]} ${t}`; parts[i].count.textContent = [i === 1 && `상품 ${form.packages.length}개`, i === 3 && '선택', t].filter(Boolean).join(' · '); parts[i].bar.set(s.done, s.total); parts[i].mini.set(s.done, s.total); });
  }
  const redraw = (i, prefix, focus) => { fields.forget(prefix); parts[i].body.replaceChildren(...build[i]()); changed(); if (focus) fields.focus(focus); };
  const grid = (n, ...children) => el('div', { class: `ed-grid ed-grid--${n}` }, ...children);
  const add = (label, onClick) => button(`＋ ${label} 추가`, { grade: 'add', onClick });
  const remove = (label, onClick, text = '삭제') => { const b = button(text, { grade: 'danger-entry', onClick }); b.setAttribute('aria-label', label); return b; };
  const block = (title, ...children) => el('div', { class: 'ed-block', role: 'group', 'aria-label': title }, el('h3', { class: 'ui-field__label' }, title), ...children);
  /** 여러 줄 입력. 마지막 한 줄을 지우면 빈 줄을 남긴다. */
  const lines = ({ list, at, name, prefix, section, blank, first, keep = 1, read }) => [
    ...list.map((row, i) => el('div', { class: 'ed-line' }, ...read(row, i, `${prefix}${i}`), (list.length > keep || JSON.stringify(row) !== JSON.stringify(blank())) && remove(`${name} ${i + 1} 삭제`, () => { dropRow(at, i); list.splice(i, 1); if (list.length < keep) list.push(blank()); redraw(section, prefix); }))),
    el('div', {}, add(name, () => { list.push(blank()); redraw(section, prefix, `${prefix}${list.length - 1}.${first}`); }))];

  function place(p, l, at, n) {
    const online = l.mode === 'ONLINE'; const o = (path, label, key, more) => ({ path: `${at}.${path}`, label, of: l, key, ...more });
    const times = el('div', { class: 'ui-row' }); const field = fields.register(`${at}.times`, el('div', { class: 'ui-field', role: 'group', 'aria-label': '가능 시간' }, el('span', { class: 'ui-field__label' }, '가능 시간'), times), []);
    const drawTimes = (focus) => {
      const chips = l.times.map((t, i) => chip(slotText(t), `${slotText(t)} 삭제`, () => { l.times.splice(i, 1); changed(); drawTimes('add'); }));
      const plus = add('시간', () => { l.adding = { day: l.times.at(-1)?.day ?? 'MON', start: '', end: '' }; drawTimes('input'); });
      if (!l.adding) { times.replaceChildren(...chips, plus); if (focus) plus.focus(); return; }
      const day = el('select', { class: 'ui-input', 'aria-label': '요일', on: { change: () => { l.adding.day = day.value; changed(); } } }, DAYS.map(([v, name]) => el('option', { value: v }, name))); day.value = l.adding.day;
      const time = (key, label, hint) => { const input = el('input', { class: 'ui-input', 'aria-label': label, placeholder: hint, inputmode: 'numeric', autocomplete: 'off', on: { input: () => { l.adding[key] = input.value; changed(); }, change: () => { input.value = TIDY.time(input.value); l.adding[key] = input.value; changed(); }, keydown: (e) => { if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); put(); } } } }); input.value = l.adding[key]; return input; };
      const put = () => {
        for (const key of ['start', 'end']) l.adding[key] = TIDY.time(l.adding[key]);
        const problem = slotError(l.adding, p.places.flatMap((x) => x.times)); if (problem) { field.querySelector('.ui-field__error').textContent = problem; return; }
        l.times.push(l.adding); l.adding = null; changed(); drawTimes('add');
      };
      times.replaceChildren(...chips, el('span', { class: 'ed-time' }, day, time('start', '시작 시간', '18:00'), '~', time('end', '끝나는 시간', '21:00'), button('추가', { grade: 'tertiary', onClick: put }), button('취소', { grade: 'tertiary', onClick: () => { l.adding = null; changed(); drawTimes('add'); } })));
      if (focus) day.focus();
    };
    drawTimes();
    return el('div', { class: 'ed-block' }, p.places.length > 1 && el('div', { class: 'ui-row' }, el('h4', {}, `장소와 시간 ${n + 1}`), el('span', { class: 'ui-push' }), remove(`장소와 시간 ${n + 1} 삭제`, () => { dropRow(`/lesson/packages/${form.packages.indexOf(p)}/schedule`, n); p.places.splice(n, 1); redraw(1, 'packages.'); })),
      fields.choice(o('mode', '수업 방식', 'mode', { options: MODES, onPick: () => redraw(1, 'packages.', `${at}.mode`) })),
      online ? fields.text(o('online', '진행 서비스', 'online', { placeholder: '예: Zoom', note: '공개해도 되는 서비스 이름만 적어 주세요. 개인 접속 링크는 적지 않습니다.' }))
        : grid(3, fields.select(o('venue', '장소', 'venue', { options: VENUES })), fields.text(o('region', '지역', 'region', { placeholder: '예: 서울 마포구' })), fields.select(o('visibility', '주소 공개', 'visibility', { options: VISIBILITIES }))), field);
  }
  function curriculum(p, at) {
    const group = (kind, name) => block(`커리큘럼 ${name}`, ...lines({ list: p[kind], at: `/lesson/packages/${form.packages.indexOf(p)}/curriculum/${kind}`, name, prefix: `${at}.${kind}.`, section: 1, blank: () => ({ title: '', items: [] }), first: 'title', keep: 0,
      read: (g, i, here) => [fields.text({ path: `${here}.title`, label: `${name} ${i + 1} 이름`, of: g, key: 'title', hideLabel: true, placeholder: `예: ${name === '단계' ? '기초' : '1회차'}` }),
        el('div', { class: 'ui-row', role: 'group', 'aria-label': `${name} ${i + 1}에 넣을 항목` }, p.items.map((item, n) => { const box = el('input', { type: 'checkbox', on: { change: () => { g.items = box.checked ? [...g.items, n].sort((a, b) => a - b) : g.items.filter((x) => x !== n); changed(); } } }); box.checked = g.items.includes(n); return el('label', { class: 'ui-check' }, box, el('span', {}, item.title || `항목 ${n + 1}`)); }))] }));
    const base = `/lesson/packages/${form.packages.indexOf(p)}/curriculum/items`;
    return [block('커리큘럼 항목', ...p.items.map((item, i) => el('div', { class: 'ed-line' }, fields.text({ path: `${at}.items.${i}.title`, label: `항목 ${i + 1} 이름`, of: item, key: 'title', hideLabel: true, placeholder: '배울 내용' }), fields.text({ path: `${at}.items.${i}.description`, label: `항목 ${i + 1} 설명`, of: item, key: 'description', hideLabel: true, placeholder: '설명(선택)' }), remove(`항목 ${i + 1} 삭제`, () => { removeItem(p, i); dropRow(base, i); redraw(1, 'packages.'); }))),
      fields.register(`${at}.items`, el('div', {}, add('항목', () => { p.items.push({ title: '', description: '' }); redraw(1, 'packages.', `${at}.items.${p.items.length - 1}.title`); })), [])), p.items.length > 0 && group('stages', '단계'), p.items.length > 0 && group('classes', '회차')];
  }
  function pack(p, i) {
    const at = `packages.${i}`; const f = (key, label, more) => ({ path: `${at}.${key}`, label, of: p, key, ...more });
    const undecided = fields.check({ label: '미정', of: p, key: 'undecided', onPick: () => redraw(1, 'packages.', p.undecided ? `${at}.title` : `${at}.count`) }); const noMax = fields.check({ label: '제한 없음', of: p, key: 'noMax', onPick: () => redraw(1, 'packages.', p.noMax ? `${at}.min` : `${at}.max`) });
    const isNew = JSON.stringify(p) === JSON.stringify(blankPackage());
    return el('section', { class: 'ui-card ed-pack', 'aria-label': `상품 ${i + 1}` }, el('div', { class: 'ui-row' }, el('h3', {}, `상품 ${i + 1}`), el('span', { class: 'ui-push' }), (form.packages.length > 1 || !isNew) && remove(`상품 ${i + 1} 삭제`, () => askRemove(p, i), '상품 삭제')), ...fold(p, i, [
      grid(2, fields.text(f('title', '상품 이름', { placeholder: '예: 1:1 기초반' })), fields.text(f('count', '총 횟수', { tidy: 'number', unit: '회', disabled: p.undecided, placeholder: p.undecided ? '미정' : null, after: undecided }))),
      grid(3, fields.text(f('amount', '금액', { tidy: 'number', unit: '원' })), fields.choice(f('unit', '금액 기준', { options: UNITS })), fields.text(f('minutes', '회당 시간', { tidy: 'number', unit: '분' }))),
      block('수강 인원', el('div', { class: 'ed-people' }, fields.text(f('min', '최소 인원', { tidy: 'number', unit: '명', hideLabel: true })), el('span', { 'aria-hidden': 'true' }, '~'), fields.text(f('max', '최대 인원', { tidy: 'number', unit: '명', hideLabel: true, disabled: p.noMax, placeholder: p.noMax ? '제한 없음' : null })), noMax)),
      p.places.map((l, n) => place(p, l, `${at}.places.${n}`, n)),
      el('details', { class: 'ed-more', open: more.has(p), on: { toggle: (e) => { if (e.target.open) more.add(p); else more.delete(p); } } }, el('summary', {}, '더 적기(선택, 막대에 포함하지 않음)', el('span', { class: 'ui-sub' }, ' 상품 설명 · 커리큘럼 · 수강 대상 · 준비물 · 1인/그룹 가격 · 세금 · 가격 설명 · 주소')),
        el('div', { class: 'ed-section__body' }, fields.text(f('description', '상품 설명', { lines: 3 })), ...curriculum(p, at), fields.text(f('audience', '수강 대상', { placeholder: '예: 처음 배우는 분' })), fields.chips({ path: `${at}.preparations`, label: '준비물', of: p, list: 'preparations', name: '준비물', max: 100 }),
          grid(3, fields.choice(f('scope', '가격 단위', { options: SCOPES })), fields.choice(f('tax', '세금', { options: [[true, '포함'], [false, '별도']], empty: undefined })), fields.text(f('note', '가격 설명', { placeholder: '예: 재료비 별도' }))),
          p.places.map((l, n) => l.mode !== 'ONLINE' && grid(2, fields.text({ path: `${at}.places.${n}.address`, label: p.places.length > 1 ? `주소 ${n + 1}` : '주소', of: l, key: 'address', note: '공개 범위는 주소 공개에서 고릅니다.' }), fields.choice({ path: `${at}.places.${n}.negotiable`, label: '장소 협의', of: l, key: 'negotiable', options: [[true, '협의 가능'], [false, '협의 안 함']], empty: undefined })))))]));
  }
  /** 상품이 여럿이면 첫 상품만 펴 화면이 길어지지 않게 한다(RULE-ZON-07). 접힌 상품도 오류나 새로 더한 칸으로 옮길 때는 fields.focus가 편다. */
  const folds = new WeakMap();
  function fold(p, i, children) {
    const parts = children.flat(); if (form.packages.length < 2) return parts;
    return [el('details', { class: 'ed-more', open: folds.get(p) ?? i === 0, on: { toggle: (e) => { if (e.target === e.currentTarget) folds.set(p, e.target.open); } } }, el('summary', {}, `상품 ${i + 1} 입력 내용`, el('span', { class: 'ui-sub' }, ` ${p.title || '이름 없음'}`)), el('div', { class: 'ed-section__body' }, ...parts))];
  }
  const more = new Set();
  function askRemove(p, i) {
    const go = () => { const moved = dropRow('/lesson/packages', i); form.packages.splice(i, 1); if (form.packages.length === 0) form.packages.push(blankPackage()); redraw(1, 'packages.'); materials.draw(); fields.focus(`packages.${Math.max(0, i - 1)}.title`); if (moved > 0) toast.show(`이 상품에 연결한 자료 ${moved}개를 레슨 전체로 옮겼습니다.`); };
    if (JSON.stringify(p) === JSON.stringify(blankPackage())) { go(); return; }
    openModal({ title: `상품 ${i + 1}을 지울까요?`, focusCancel: true, body: [el('p', {}, `${p.title || '이름 없는 상품'}에 적은 내용을 편집 화면에서 지웁니다. 저장하기 전에는 저장본이 그대로 있습니다.`)], actions: [{ label: '취소', grade: 'secondary', cancel: true }, { label: '상품 삭제', grade: 'danger', onClick: (m) => { m.close('done'); go(); } }] });
  }
  /** 지운 줄에 연결한 자료는 레슨 전체로 옮긴다. 파일을 잃지 않게 하려는 것이며 옮긴 수를 돌려준다. */
  function dropRow(list, i) {
    let moved = 0;
    for (const m of links) { const next = moveOffRow(m.targets, list, i); if (next.lost.length > 0) moved += 1; m.targets.splice(0, Infinity, ...new Set([...next.targets, ...(next.lost.length > 0 ? ['/lesson'] : [])])); }
    return moved;
  }

  const build = [
    () => [grid(2, fields.text({ path: 'lesson.title', label: '레슨 제목', of: form.lesson, key: 'title', counted: true, note: TITLE_NOTE }), fields.text({ path: 'lesson.summary', label: '한 줄 요약', of: form.lesson, key: 'summary', counted: true })), fields.text({ path: 'lesson.description', label: '상세 소개', of: form.lesson, key: 'description', counted: true, lines: 4 }), fields.chips({ path: 'lesson.keywords', label: '검색 키워드', of: form.lesson, list: 'keywords', name: '키워드', max: 50 })],
    () => [...form.packages.map(pack), el('div', {}, add('상품', () => { form.packages.push(blankPackage()); redraw(1, 'packages.', `packages.${form.packages.length - 1}.title`); materials.draw(); }))],
    () => [grid(2, fields.text({ path: 'profile.activity_name', label: '활동명', of: form.profile, key: 'activity_name' }), fields.text({ path: 'profile.headline', label: '한 줄 소개', of: form.profile, key: 'headline' })),
      block('경력', el('datalist', { id: 'career-types' }, CAREERS.map((c) => el('option', { value: c }))), ...lines({ section: 2, list: form.credentials, name: '경력', prefix: 'credentials.', at: '/profile/credentials', blank: blankCredential, first: 'type', read: (c, i, at) => {
        const o = (key, label, more) => ({ path: `${at}.${key}`, label: `경력 ${i + 1} ${label}`, of: c, key, hideLabel: true, ...more }); const type = fields.text(o('type', '유형', { placeholder: '유형' })); type.querySelector('input').setAttribute('list', 'career-types');
        return [type, fields.text(o('description', '내용', { placeholder: '내용' })), el('div', { class: 'ed-period' }, fields.text(o('start', '시작 월', { tidy: 'month', placeholder: '2020-03' })), el('span', { 'aria-hidden': 'true' }, '~'), fields.text(o('end', '끝난 월', { tidy: 'month', placeholder: c.ongoing ? '진행 중' : '2021-02', disabled: c.ongoing === true })), fields.check({ label: '진행 중', of: c, key: 'ongoing', onPick: () => redraw(2, 'credentials.', `${at}.${c.ongoing ? 'start' : 'end'}`) }))]; } })),
      block('연락처', ...lines({ section: 2, list: form.contacts, name: '연락처', prefix: 'contacts.', at: '/profile/contacts', blank: blankContact, first: 'value', read: (c, i, at) => [fields.select({ path: `${at}.type`, label: `연락처 ${i + 1} 종류`, of: c, key: 'type', options: CONTACTS, hideLabel: true, none: null }), fields.text({ path: `${at}.value`, label: `연락처 ${i + 1} 번호`, of: c, key: 'value', hideLabel: true, placeholder: '번호 입력' }), fields.check({ label: '공개', of: c, key: 'public' })] })),
      block('자주 묻는 질문', ...lines({ section: 2, list: form.faq, name: 'FAQ', prefix: 'faq.', at: '/lesson/faq', blank: blankFaq, first: 'question', read: (q, i, at) => [fields.text({ path: `${at}.question`, label: `질문 ${i + 1}`, of: q, key: 'question', hideLabel: true, placeholder: '질문' }), fields.text({ path: `${at}.answer`, label: `답변 ${i + 1}`, of: q, key: 'answer', hideLabel: true, placeholder: '답변' })] })),
      fields.text({ path: 'lesson.notice', label: '공지', of: form.lesson, key: 'notice', placeholder: '예: 당일 취소는 어렵습니다' }),
      el('details', { class: 'ed-more', open: more.has('profile'), on: { toggle: (e) => { if (e.target.open) more.add('profile'); else more.delete('profile'); } } }, el('summary', {}, '더 적기(선택, 막대에 포함하지 않음)', el('span', { class: 'ui-sub' }, ' 강사 요약 · 강사 설명')), el('div', { class: 'ed-section__body' }, fields.text({ path: 'profile.summary', label: '강사 요약', of: form.profile, key: 'summary' }), fields.text({ path: 'profile.description', label: '강사 설명', of: form.profile, key: 'description', lines: 3 })))],
    () => [materials.element],
  ];

  parts.forEach((p, i) => p.body.append(...build[i]())); count(); fields.update(readForm(form).errors);
  return {
    elements: [card, ...parts.map((p) => p.element)], materials,
    read: () => readForm(form, links), progress: () => countProgress(form, links.length), focusField: fields.focus,
    openFiles() { const { element } = parts[3]; element.open = true; const head = element.querySelector('summary'); head.focus(); head.scrollIntoView({ block: 'center' }); },
    /** 모든 오류를 보이고 화면에서 가장 위에 있는 칸으로 옮긴다. */
    showErrors(errors) { fields.showAll(errors); const first = parts.flatMap((p) => [...p.element.querySelectorAll('[data-field]')]).find((n) => errors.has(n.dataset.field)); if (first) fields.focus(first.dataset.field); },
  };
}

import { CONTACTS, DAYS, MODES, SCOPES, UNITS, VENUES, VISIBILITIES, stripSnapshot } from './lesson-schema.js';

/** 저장본 하나의 내용과 그 저장본에만 속한 자료 연결. 없으면 null. applied는 index로 고른다. */
export function viewOf(lesson, kind, index = null) {
  const content = kind === 'applied' ? lesson.applied?.[index]?.content : lesson[kind];
  if (!content) return null;
  const name = kind === 'applied' ? `applied/${index}/content` : kind;
  const links = lesson.materials.map(({ url, targets }) => ({ url, targets: targets.map((t) => stripSnapshot(t, name)).filter((t) => t !== null) })).filter((m) => m.targets.length > 0);
  return { content, links };
}
// 서버는 JSON을 저장하면서 키 순서를 바꿀 수 있다. 배열 순서는 뜻이 있으므로 그대로 비교한다.
export const stable = (v) => (Array.isArray(v) ? v.map(stable) : v !== null && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, stable(v[k])])) : v);
const print = ({ content, links }) => JSON.stringify([stable(content), links.map(({ url, targets }) => [url, [...targets].sort()]).sort(([a], [b]) => (a < b ? -1 : 1))]);
export const sameView = (a, b) => (a === null || b === null ? a === b : print(a) === print(b));

/**
 * 저장 직전에 다시 읽은 서버 저장본(now)으로 다음 행동을 정한다.
 * saved: 이미 같은 내용, conflict: 편집하는 동안 바뀜, overwrite: 불러오지 않은 임시저장본을 덮어씀, write: 보내도 됨
 */
export function saveDecision({ kind, base, now, mine, draftKnown }) {
  const theirs = viewOf(now, kind);
  if (theirs === null) return 'write';
  if (sameView(theirs, mine)) return 'saved';
  if (!sameView(theirs, viewOf(base, kind))) return 'conflict';
  return kind === 'draft' && !draftKnown ? 'overwrite' : 'write';
}
export const linksFor = (links, kind) => links.map(({ url, targets }) => ({ url, targets: targets.map((t) => `/${kind}${t}`) }));
/** 저장 뒤 서버에 있을 모습. 서버와 같은 규칙으로 이 저장본의 연결만 바꾼다. */
export function withSaved(lesson, kind, { content, links }) {
  const materials = lesson.materials.map(({ url, targets }) => ({ url, targets: targets.filter((t) => !t.startsWith(`/${kind}/`)) }));
  for (const { url, targets } of linksFor(links, kind)) { const had = materials.find((m) => m.url === url); if (had) had.targets.push(...targets); else materials.push({ url, targets }); }
  return { ...lesson, [kind]: content, materials };
}

const label = (pairs, value) => pairs.find(([v]) => v === value)?.[1] ?? value;
const count = (v, unit) => (v === undefined ? undefined : `${v.toLocaleString('ko-KR')}${unit}`);
const yesNo = (v, yes, no) => (v === undefined ? undefined : v ? yes : no);
/** 내용을 [이름, 값] 목록으로 편다. 계약의 모든 항목이 들어가야 충돌 비교에서 빠지는 차이가 없다. */
export function describe({ content: { lesson = {}, profile = {} }, links }) {
  const rows = []; const add = (name, value) => { if (value !== undefined && value !== '') rows.push([name, value]); };
  const list = (values, read = (x) => x) => values?.map(read).join(', ');
  add('레슨 제목', lesson.title); add('한 줄 요약', lesson.summary); add('상세 소개', lesson.description); add('검색 키워드', list(lesson.keywords));
  (lesson.packages ?? []).forEach((p, i) => {
    const put = (name, value) => add(`상품 ${i + 1} · ${name}`, value); const { pricing = {}, participants: people = {}, curriculum = {} } = p;
    put('이름', p.title); put('총 횟수', pricing.class_count === null ? '미정' : count(pricing.class_count, '회')); put('금액', pricing.amount === undefined ? undefined : `${count(pricing.amount, '원')} (${label(UNITS, pricing.price_time_unit)})`); put('회당 시간', count(pricing.minutes_per_class, '분'));
    put('최소 인원', count(people.min, '명')); put('최대 인원', people.max === null ? '제한 없음' : count(people.max, '명'));
    (p.schedule ?? []).forEach(({ location: l = {}, available_times: times }, n) => {
      const here = (name, value) => put(p.schedule.length > 1 ? `${name} ${n + 1}` : name, value);
      here('수업 방식', l.mode && label(MODES, l.mode)); here('장소', l.venue_type && label(VENUES, l.venue_type)); here('지역', l.region); here('주소', l.address); here('주소 공개', l.address_visibility && label(VISIBILITIES, l.address_visibility)); here('장소 협의', yesNo(l.negotiable, '협의 가능', '협의 안 함')); here('진행 서비스', l.online_meeting_place); here('가능 시간', list(times, slotText));
    });
    put('설명', p.description); put('수강 대상', people.description); put('준비물', list(p.preparations)); put('가격 단위', pricing.price_group_scope && label(SCOPES, pricing.price_group_scope)); put('세금', yesNo(pricing.tax_included, '포함', '별도')); put('가격 설명', pricing.note);
    const name = (n) => curriculum.items?.[n]?.title ?? `항목 ${n + 1}`; const group = (g) => `${g.title ?? '(이름 없음)'}: ${list(g.item_indices, name)}`;
    put('커리큘럼 항목', curriculum.items?.map((x) => [x.title, x.description].filter(Boolean).join(' - ')).join('\n')); put('커리큘럼 단계', curriculum.stages?.map(group).join('\n')); put('커리큘럼 회차', curriculum.classes?.map(group).join('\n'));
  });
  add('활동명', profile.activity_name); add('한 줄 소개', profile.headline); add('강사 요약', profile.summary); add('강사 설명', profile.description);
  add('경력', profile.credentials?.map((c) => [c.type, c.description, [c.start_month, c.ongoing ? '진행 중' : c.end_month].filter(Boolean).join(' ~ ')].filter(Boolean).join(' · ')).join('\n'));
  add('연락처', profile.contacts?.map((c) => `${label(CONTACTS, c.type)} ${c.value} (${c.public ? '공개' : '비공개'})`).join('\n')); add('자주 묻는 질문', lesson.faq?.map((f) => `${f.question} → ${f.answer}`).join('\n')); add('공지', lesson.notice);
  add('사진·자료', links.map((m) => `…${m.url.slice(-6)} (${m.targets.map(placeName).join(', ')})`).sort().join('\n'));
  return rows;
}
export const slotText = (t) => `${label(DAYS, t.day)} ${t.start}~${t.end}`;
export function placeName(target) {
  const [, part, list, index] = target.split('/');
  if (part === 'profile') return '강사 소개';
  return list === 'packages' && index !== undefined ? `상품 ${Number(index) + 1}` : '레슨 전체';
}
export function compareRows(mine, theirs) {
  const a = mine ? describe(mine) : []; const b = theirs ? describe(theirs) : []; const other = new Map(b); const own = new Set(a.map(([name]) => name));
  return [...a.map(([name, value]) => ({ label: name, mine: value, theirs: other.get(name) ?? null })), ...b.filter(([name]) => !own.has(name)).map(([name, value]) => ({ label: name, mine: null, theirs: value }))].map((r) => ({ ...r, differs: r.mine !== r.theirs }));
}

const KEY = 'cju.edit';
/** 저장하지 않은 입력을 이 탭에만 둔다. 미리보기 주소처럼 다시 열면 쓸 수 없는 값은 넣지 않는다. */
export const keepEdit = (store, edit) => store.remember(KEY, JSON.stringify({ v: 1, ...edit, links: edit.links.map(({ url, targets, name, size, type }) => ({ url, targets, name, size, type })) }));
export const forgetEdit = (store) => store.forget(KEY);
export function readEdit(store) {
  try { const edit = JSON.parse(store.getItem(KEY)); return edit?.v === 1 && edit.form && Array.isArray(edit.links) && edit.source ? edit : null; } catch { return null; }
}

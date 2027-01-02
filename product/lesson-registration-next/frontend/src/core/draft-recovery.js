import { CONTACTS, DAYS, MODES, SCOPES, UNITS, VENUES, VISIBILITIES, PUBLIC_LINKS, stripSnapshot } from './lesson-schema.js';

/** 저장본 하나의 내용과 그 저장본에만 속한 자료 연결. 없으면 null. applied는 index로 고른다. */
export function viewOf(lesson, kind, index = null) {
  const content = kind === 'applied' ? lesson.applied?.[index]?.content : lesson[kind];
  if (!content) return null;
  const name = kind === 'applied' ? `applied/${index}/content` : kind;
  const links = lesson.materials.map(({ url, targets, purpose, original_filename }) => ({ url, targets: targets.map((t) => stripSnapshot(t, name)).filter((t) => t !== null), ...(purpose ? { purpose } : {}), ...(original_filename ? { original_filename } : {}) })).filter((m) => m.targets.length > 0);
  return { content, links };
}
// 서버는 JSON을 저장하면서 키 순서를 바꿀 수 있다. 배열 순서는 뜻이 있으므로 그대로 비교한다.
export const stable = (v) => (Array.isArray(v) ? v.map(stable) : v !== null && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, stable(v[k])])) : v);
const print = ({ content, links }) => JSON.stringify([stable(content), links.map(({ url, targets, purpose, original_filename }) => [url, [...targets].sort(), purpose ?? null, original_filename ?? null]).sort(([a], [b]) => (a < b ? -1 : 1))]);
export const sameView = (a, b) => (a === null || b === null ? a === b : print(a) === print(b));
/** I01로 만든 편집본과 반영본이 내용·자료까지 같으면 선택할 이유가 없다. */
export function identicalImportedDraft(lesson) {
  if (!lesson?.draft || lesson.latest || lesson.applied?.length !== 1) return false;
  return sameView(viewOf(lesson, 'draft'), viewOf(lesson, 'applied', 0));
}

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
export const linksFor = (links, kind) => links.map(({ url, targets, purpose, original_filename }) => ({ url, targets: targets.map((t) => `/${kind}${t}`), ...(purpose ? { purpose } : {}), ...(original_filename ? { original_filename } : {}) }));
/** 저장 뒤 서버에 있을 모습. 서버와 같은 규칙으로 이 저장본의 연결만 바꾼다. */
export function withSaved(lesson, kind, { content, links }) {
  const materials = lesson.materials.map(({ url, targets, purpose, original_filename }) => ({ url, targets: targets.filter((t) => !t.startsWith(`/${kind}/`)), ...(purpose ? { purpose } : {}), ...(original_filename ? { original_filename } : {}) }));
  for (const { url, targets, purpose, original_filename } of linksFor(links, kind)) { const had = materials.find((m) => m.url === url); if (had) { had.targets.push(...targets); if (original_filename) had.original_filename = original_filename; } else materials.push({ url, targets, ...(purpose ? { purpose } : {}), ...(original_filename ? { original_filename } : {}) }); }
  return { ...lesson, [kind]: content, materials };
}

const label = (pairs, value) => pairs.find(([v]) => v === value)?.[1] ?? value;
const count = (v, unit) => (v === undefined ? undefined : `${v.toLocaleString('ko-KR')}${unit}`);
const yesNo = (v, yes, no) => (v === undefined ? undefined : v ? yes : no);
/** 내용을 [이름, 값] 목록으로 편다. 계약의 모든 항목이 들어가야 충돌 비교에서 빠지는 차이가 없다. */
export function describe({ content: { lesson = {}, profile = {} }, links }) {
  const rows = []; const add = (name, value) => { if (value !== undefined && value !== '') rows.push([name, value]); };
  const list = (values, read = (x) => x) => values?.map(read).join(', ');
  add('레슨 제목', lesson.title); add('레슨 주제',lesson.subject); add('한 줄 요약', lesson.summary); add('상세 소개', lesson.description); add('검색 키워드', list(lesson.keywords));
  (lesson.packages ?? []).forEach((p, i) => {
    const put = (name, value) => add(`상품 ${i + 1} · ${name}`, value); const { pricing = {}, participants: people = {}, curriculum = {} } = p;
    put('이름', p.title); put('총 횟수', pricing.class_count === null ? '미정' : count(pricing.class_count, '회')); put('금액', pricing.amount === undefined ? undefined : `${count(pricing.amount, '원')} (${label(UNITS, pricing.price_time_unit)})`); put('회당 시간', count(pricing.minutes_per_class, '분'));
    put('최소 인원', count(people.min, '명')); put('최대 인원', people.max === null ? '제한 없음' : count(people.max, '명'));
    (p.schedule ?? []).forEach(({ location: l = {}, available_times: times }, n) => {
      const here = (name, value) => put(p.schedule.length > 1 ? `${name} ${n + 1}` : name, value);
      here('수업 방식', l.mode && label(MODES, l.mode)); here('장소', l.venue_type && label(VENUES, l.venue_type)); here('지역', l.region); here('주소', l.address); here('주소 공개', l.address_visibility && label(VISIBILITIES, l.address_visibility)); here('장소 협의', yesNo(l.negotiable, '협의 가능', '협의 안 함')); here('진행 서비스', l.online_meeting_place); here('가능 시간', list(times, slotText));
    });
    put('설명', p.description); put('수강 대상', people.description); put('수강 목적',list(people.purposes)); put('수강 수준',list(people.levels)); put('준비물', list(p.preparations)); put('가격 단위', pricing.price_group_scope && label(SCOPES, pricing.price_group_scope)); put('세금', yesNo(pricing.tax_included, '포함', '별도')); put('수업 장소 비용',yesNo(pricing.classroom_included,'포함','별도')); put('재료 및 교재 비용',yesNo(pricing.materials_included,'포함','별도')); put('크몽 작업 기간',count(p.platform_options?.kmong?.work_days,'일'));put('크몽 수정 횟수',count(p.platform_options?.kmong?.revision_count,'회')); put('금액에 포함된 서비스 및 조건', pricing.note);
    const name = (n) => curriculum.items?.[n]?.title ?? `항목 ${n + 1}`; const group = (g) => `${g.title ?? '(이름 없음)'}: ${list(g.item_indices, name)}`;
    if(curriculum.classes?.some(c=>Array.isArray(c.stages)))put('회차별 커리큘럼',curriculum.classes.map((c,i)=>[i+1+'회차',c.title,...c.stages.map(x=>[x.title,x.description].filter(Boolean).join(' - '))].filter(Boolean).join(' · ')).join('\n'));else {put('커리큘럼 항목', curriculum.items?.map((x) => [x.title, x.description].filter(Boolean).join(' - ')).join('\n')); put('커리큘럼 단계', curriculum.stages?.map(group).join('\n')); put('커리큘럼 회차', curriculum.classes?.map(group).join('\n'));}
  });
  add('활동명', profile.activity_name); add('강사 한 줄 소개', profile.summary ?? profile.headline); if (profile.summary && profile.headline && profile.summary !== profile.headline) add('기존 별도 한 줄 소개', profile.headline); add('강사 설명', profile.description);
  add('경력', profile.credentials?.map((c) => [c.type, c.description, [c.start_month, c.ongoing ? '진행 중' : c.end_month].filter(Boolean).join(' ~ ')].filter(Boolean).join(' · ')).join('\n'));
  add('공개 링크',profile.public_links?.length===0 ? '공개 링크 없음 (명시)' : profile.public_links?.map(x=>`${label(PUBLIC_LINKS,x.kind)}: ${x.url}`).join('\n')); add('연락처', profile.contacts?.map((c) => `${label(CONTACTS, c.type)} ${c.value} (${c.public ? '공개' : '비공개'})`).join('\n')); add('자주 묻는 질문', lesson.faq?.map((f) => `${f.question} → ${f.answer}`).join('\n')); add('공지', lesson.notice);
  add('사진·자료', links.map((m) => `${m.original_filename ? m.original_filename + " · " : ""}…${m.url.slice(-6)} (${m.targets.map(placeName).join(', ')}${m.purpose ? ` · ${m.purpose}` : ' · 용도 미확인'})`).sort().join('\n'));
  return rows;
}
export const slotText = (t) => `${label(DAYS, t.day)} ${t.start}~${t.end}`;
export function placeName(target) {
  const [, part, list, index, key, sub, nth, leaf] = target.split('/');
  const num = (n) => Number(n) + 1;
  if (part === 'profile') return list === 'credentials' ? `경력 ${num(index)}` : list === 'contacts' ? `연락처 ${num(index)}` : list === 'public_links' ? `공개 링크 ${num(index)}` : '강사 소개';
  if (list === 'faq') return `FAQ ${num(index)}`;
  if (list !== 'packages' || index === undefined) return '레슨 전체';
  const pack = `상품 ${num(index)}`;
  if (key === 'curriculum') return [pack, '커리큘럼', sub && `${({ items: '항목', stages: '단계', classes: '회차' })[sub] ?? sub} ${num(nth)}`].filter(Boolean).join(' · ');
  if (key === 'schedule') return [pack, `장소/시간 항목 ${num(sub)}`, nth === 'location' ? '장소' : nth === 'available_times' ? `시간 ${num(leaf)}` : null].filter(Boolean).join(' · ');
  return [pack, ({ pricing: '가격', participants: '수강 대상 및 인원', platform_options:'플랫폼 추가 조건' })[key]].filter(Boolean).join(' · ');
}
export function compareRows(mine, theirs) {
  const a = mine ? describe(mine) : []; const b = theirs ? describe(theirs) : []; const other = new Map(b); const own = new Set(a.map(([name]) => name));
  return [...a.map(([name, value]) => ({ label: name, mine: value, theirs: other.get(name) ?? null })), ...b.filter(([name]) => !own.has(name)).map(([name, value]) => ({ label: name, mine: null, theirs: value }))].map((r) => ({ ...r, differs: r.mine !== r.theirs }));
}

// 화면 입력값(form)과 계약의 레슨 내용(content)을 서로 바꾼다. 화면 값은 적은 글자 그대로라서 틀린 값도 잃지 않는다.
export const UNITS = [['TOTAL', '전체'], ['PER_CLASS', '1회'], ['PER_HOUR', '1시간']];
export const MODES = [['IN_PERSON', '대면'], ['ONLINE', '온라인']];
export const VENUES = [['INSTRUCTOR_SITE', '강사 공간'], ['PARTICIPANT_SITE', '수강생 방문'], ['OTHER_SITE', '기타 장소']];
export const VISIBILITIES = [['HIDDEN', '숨김'], ['REGION_ONLY', '지역까지만'], ['FULL_ADDRESS', '전체 주소']];
export const DAYS = [['MON', '월'], ['TUE', '화'], ['WED', '수'], ['THU', '목'], ['FRI', '금'], ['SAT', '토'], ['SUN', '일']];
export const SCOPES = [['PER_PERSON', '1인'], ['PER_GROUP', '그룹']];
export const CONTACTS = [['PHONE', '전화'], ['FAX', '팩스']];
export const PURPOSES = ['취미','입시','자격증','취업','이직','실력 향상','대회','공연','오디션','음반 준비'];
export const LEVELS = ['초급','중급','고급'];
export const PUBLIC_LINKS = [['HOMEPAGE','홈페이지'],['FACEBOOK','Facebook'],['X','X'],['INSTAGRAM','Instagram'],['BLOG','블로그'],['KAKAOSTORY','카카오스토리'],['SOUNDCLOUD','SoundCloud']];
export const blankPublicLink = () => ({ kind:'', url:'' });

export const isFilled = (v) => typeof v === 'string' && /\S/.test(v);
export const blankPlace = (showLocation = true, showTimes = true) => ({ showLocation, showTimes, mode: '', venue: '', region: '', address: '', visibility: '', negotiable: undefined, online: '', times: [], adding: null });
export const blankPackage = () => ({ title: '', description: '', count: '', undecided: false, amount: '', unit: '', minutes: '', min: '', max: '', noMax: false, audience: '', purposes: [], levels: [], classroomIncluded: undefined, materialsIncluded: undefined, workDays: '', revisionCount: '', preparations: [], adding: '', tax: undefined, scope: '', note: '', items: [], stages: [], classes: [], rounds: [], hasStoredRounds:false, legacyCurriculum: false, places: [blankPlace(true,false), blankPlace(false,true)] });
export const blankRound=()=>({title:'',stages:[]});
export function roundCount(p) {
  if(p.undecided||!/^\s*[0-9][0-9,]*\s*$/.test(p.count??''))return null;
  const n=Number(p.count.replaceAll(',',''));
  return Number.isSafeInteger(n)&&n>=1&&n<=1000?n:null;
}
/** Empty trailing placeholders may disappear; written content or attached media never may. */
export function syncRounds(p,links=[],packageIndex=0) {
  if(p.legacyCurriculum||p.items.length||p.stages.length||p.classes.length)return false;
  const n=roundCount(p);if(n===null)return false;
  const base=`/lesson/packages/${packageIndex}/curriculum/classes/`;
  const before=p.rounds.length;
  while(p.rounds.length<n)p.rounds.push(blankRound());
  while(p.rounds.length>n){
    const i=p.rounds.length-1,c=p.rounds[i];
    const used=isFilled(c.title)||c.stages.some(s=>isFilled(s.title)||isFilled(s.description))||links.some(m=>m.targets.some(t=>t===base+i||t.startsWith(base+i+'/')));
    if(used)break;
    p.rounds.pop();
  }
  return before!==p.rounds.length;
}
export const blankCredential = () => ({ type: '', description: '', start: '', end: '', ongoing: undefined });
export const blankContact = () => ({ type: 'PHONE', value: '', public: false });
export const blankFaq = () => ({ question: '', answer: '' });
export const blankForm = () => toForm({});

const orBlank = (list, blank) => (list.length > 0 ? list : [blank()]);
const number = (v) => (Number.isInteger(v) ? v.toLocaleString('ko-KR') : '');
const texts = (source, keys) => Object.fromEntries(keys.map((k) => [k, source[k] ?? '']));

export function toForm({ lesson = {}, profile = {} }) {
  const pack = (p) => {
    const { pricing = {}, participants = {}, curriculum = {}, platform_options: {kmong = {}} = {} } = p; const group = (g) => ({ title: g.title ?? '', items: [...g.item_indices] }); const nested=Array.isArray(curriculum.classes)&&curriculum.classes.length>0&&curriculum.classes.every(c=>Array.isArray(c.stages));
    return { ...blankPackage(), ...texts(p, ['title', 'description']), count: number(pricing.class_count), undecided: pricing.class_count === null, amount: number(pricing.amount), unit: pricing.price_time_unit ?? '', minutes: number(pricing.minutes_per_class),
      tax: pricing.tax_included, scope: pricing.price_group_scope ?? '', note: pricing.note ?? '', min: number(participants.min), max: number(participants.max), noMax: participants.max === null, audience: participants.description ?? '', purposes: [...participants.purposes ?? []], levels: [...participants.levels ?? []], classroomIncluded: pricing.classroom_included, materialsIncluded: pricing.materials_included, workDays: number(kmong.work_days), revisionCount: number(kmong.revision_count), preparations: [...p.preparations ?? []],
      items: (curriculum.items ?? []).map((i) => texts(i, ['title', 'description'])), stages: (curriculum.stages ?? []).map(group), classes: nested?[]:(curriculum.classes ?? []).map(group), rounds:nested?curriculum.classes.map(c=>({title:c.title??'',stages:c.stages.map(i=>texts(i,['title','description']))})):[], legacyCurriculum:!nested&&Object.keys(curriculum).length>0, hasStoredRounds:nested,
      places: (p.schedule?.length ? p.schedule.map(({ location: l = {}, available_times: t = [] }) => ({ ...blankPlace(Object.keys(l).length > 0, t.length > 0), ...texts(l, ['mode', 'region', 'address']), venue: l.venue_type ?? '', visibility: l.address_visibility ?? '', negotiable: l.negotiable, online: l.online_meeting_place ?? '', times: t.map((x) => ({ ...x })) })) : [blankPlace(true,false), blankPlace(false,true)]) };
  };
  return {
    lesson: { ...texts(lesson, ['title', 'subject', 'summary', 'description', 'notice']), keywords: [...lesson.keywords ?? []], adding: '', platformSource: lesson.platform_source === undefined ? undefined : structuredClone(lesson.platform_source) },
    packages: orBlank((lesson.packages ?? []).map(pack), blankPackage), faq: orBlank((lesson.faq ?? []).map((x) => ({ ...x })), blankFaq),
    profile: { ...texts(profile, ['activity_name', 'headline', 'summary', 'description']), summary: profile.summary ?? profile.headline ?? '', originalSummary: profile.summary ?? '', originalHeadline: profile.headline ?? '', introInitial: profile.summary ?? profile.headline ?? '' },
    credentials: orBlank((profile.credentials ?? []).map((c) => ({ type: c.type, description: c.description, start: c.start_month ?? '', end: c.end_month ?? '', ongoing: c.ongoing })), blankCredential),
    publicLinksPresent: Object.hasOwn(profile,'public_links'),
    publicLinks: (profile.public_links ?? []).map((x)=>({...x})),
    contacts: orBlank((profile.contacts ?? []).map((c) => ({ type: c.type, value: c.value, public: c.public })), blankContact),
  };
}

/** 빈 값은 빼고, 남는 것이 없으면 자신도 없앤다. null은 '미정'이나 '제한 없음'이라는 뜻이므로 남긴다. */
const pack = (o) => { const kept = Object.entries(o).filter(([, v]) => v !== undefined && v !== '' && !(Array.isArray(v) && v.length === 0)); return kept.length > 0 ? Object.fromEntries(kept) : undefined; };
const TIME = /^([01][0-9]|2[0-3]):[0-5][0-9]$/;
const MONTH = /^(?!0000)[0-9]{4}-(0[1-9]|1[0-2])$/;

export function slotError({ day, start, end }, others) {
  if (!TIME.test(start) || !(TIME.test(end) || end === '24:00')) return '시간은 18:00처럼 적어 주세요. 끝나는 시간은 24:00까지 적을 수 있습니다.';
  if (end <= start) return '끝나는 시간이 시작보다 늦어야 합니다.';
  return others.some((o) => o.day === day && start < o.end && o.start < end) ? '이미 넣은 시간과 겹칩니다.' : null;
}

/**
 * links: [{ url, targets }] 연결 위치는 저장본 이름을 뺀 JSON Pointer이고 번호는 화면의 줄 순서다.
 * 빈 줄은 저장하지 않으므로 그만큼 연결 위치의 번호도 당긴다.
 */
export function readForm(form, links = []) {
  const errors = new Map(); const pending = new Set(); const dropped = [];
  const fail = (path, text) => { if (!errors.has(path)) errors.set(path, text); };
  const text = (value, path) => { if (value !== '' && !isFilled(value)) fail(path, '공백만 적을 수는 없습니다. 내용을 적거나 비워 주세요.'); return value; };
  const whole = (value, path, least, example) => {
    if (value === '') return undefined;
    const n = /^\s*[0-9][0-9,]*\s*$/.test(value) ? Number(value.replaceAll(',', '')) : NaN;
    if (Number.isSafeInteger(n) && n >= least) return n;
    fail(path, Number.isSafeInteger(n) ? `${least} 이상으로 적어 주세요.` : `숫자만 적어 주세요. 예: ${example}`); return undefined;
  };
  /** 빈 줄을 뺀 목록과, 화면의 줄 번호 → 저장되는 번호 */
  const rows = (list, at, read) => { const kept = []; const places = new Map(); list.forEach((row, i) => { const value = read(row, i); if (value === undefined) dropped.push([at, i]); else { places.set(i, kept.length); kept.push(value); } }); return { kept, places }; };

  const bounded = (value, path, least, max) => {
    const n = whole(value, path, least, String(least));
    if (n !== undefined && n > max) { fail(path, `${least}~${max} 사이의 정수를 입력해 주세요.`); return undefined; }
    return n;
  };
  const stringArray = (values, path) => {
    if (values.some(v => !isFilled(v))) fail(path,'내용이 있는 문자열만 선택해 주세요.');
    if (new Set(values).size !== values.length) fail(path,'중복된 항목이 있습니다.');
    return [...values];
  };
  const publicLinks = rows(form.publicLinks, '/profile/public_links', (link,i)=>{
    const at = `publicLinks.${i}`;
    if (!link.kind && !link.url) return undefined;
    if (!PUBLIC_LINKS.some(([kind])=>kind===link.kind)) fail(at+'.kind','공개 링크 유형을 선택해 주세요.');
    if (form.publicLinks.slice(0,i).some(l=>l.kind===link.kind && link.kind)) fail(at+'.kind','이미 추가한 링크 유형입니다.');
    let safe = false;
    try {
      const url = new URL(link.url);
      // Keep the frontend precheck consistent with the server's is_safe_business_url guard.
      const authority = /^https:\/\/([^/?#\s\\]+)/.exec(link.url)?.[1];
      const secretNames = new Set(['signature','sig','token','access_token','id_token','refresh_token','auth','authorization','password','passwd','secret','client_secret','credential','credentials','key','api_key','apikey','session','sessionid','jwt','code']);
      const secretQuery = [...url.searchParams.keys()].some(key=>{const n=key.toLowerCase().replaceAll('-','_');return secretNames.has(n)||['x_amz_','x_goog_','x_ms_'].some(p=>n.startsWith(p));});
      safe = Boolean(authority) && !authority.includes('@') && !/[\s\\#]/.test(link.url) && url.protocol==='https:' && Boolean(url.hostname) && !url.username && !url.password && !secretQuery;
    } catch { /* invalid URL */ }
    if (!safe) fail(at+'.url','인증 정보 없는 https:// 공개 주소를 입력해 주세요.');
    return { kind:link.kind, url:link.url };
  });

  const credentials = rows(form.credentials, '/profile/credentials', (c, i) => {
    const at = `credentials.${i}`; if (!c.type && !c.description && !c.start && !c.end && !c.ongoing) return undefined;
    if (!isFilled(c.type)) fail(`${at}.type`, '경력 유형을 적어 주세요. 예: 공연'); if (!isFilled(c.description)) fail(`${at}.description`, '경력 내용을 적어 주세요.');
    const end = c.ongoing ? '' : c.end; for (const [key, v] of [['start', c.start], ['end', end]]) if (v && !MONTH.test(v)) fail(`${at}.${key}`, '연도와 월을 2020-03처럼 적어 주세요.');
    if (c.start && end && end < c.start) fail(`${at}.end`, '끝난 달이 시작한 달보다 빠릅니다.');
    return pack({ type: c.type, description: c.description, start_month: c.start, end_month: end, ongoing: c.ongoing });
  });
  const contacts = rows(form.contacts, '/profile/contacts', (c, i) => {
    if (c.value === '') return undefined; text(c.value, `contacts.${i}.value`); if (form.contacts.slice(0, i).some((o) => o.type === c.type && o.value === c.value)) fail(`contacts.${i}.value`, '위에 같은 연락처가 있습니다.');
    return pack({ type: c.type, value: c.value, public: c.public });
  });
  const faq = rows(form.faq, '/lesson/faq', (f, i) => {
    if (!f.question && !f.answer) return undefined; if (!isFilled(f.question)) fail(`faq.${i}.question`, '질문을 함께 적어 주세요.'); if (!isFilled(f.answer)) fail(`faq.${i}.answer`, '답변을 함께 적어 주세요.'); return { ...f };
  });

  const packages = rows(form.packages, '/lesson/packages', (p, i) => {
    const at = `packages.${i}`; const pointer = `/lesson/packages/${i}`;
    const amount = whole(p.amount, `${at}.amount`, 0, '50000'); if (p.amount !== '' && !p.unit) fail(`${at}.unit`, '금액 기준을 함께 골라 주세요.'); if (p.unit && p.amount === '') fail(`${at}.amount`, '금액을 함께 적어 주세요.');
    const min = whole(p.min, `${at}.min`, 1, '1'); const max = p.noMax ? null : whole(p.max, `${at}.max`, 1, '4'); if (min && max && min > max) fail(`${at}.max`, '최대 인원이 최소 인원보다 적습니다.');
    if (p.adding !== '') {
      const path=`${at}.preparations`;
      if(!isFilled(p.adding))fail(path,'공백만 적을 수는 없습니다.');
      else if(p.preparations.includes(p.adding.trim()))fail(path,'이미 넣은 준비 내용입니다.');
      else {pending.add(path);fail(path,'적은 준비물을 추가하거나 지워 주세요.');}
    }
    const items = rows(p.items, `${pointer}/curriculum/items`, (x, n) => pack({ title: text(x.title, `${at}.items.${n}.title`), description: text(x.description, `${at}.items.${n}.description`) }));
    const groups = (kind) => rows(p[kind], `${pointer}/curriculum/${kind}`, (g, n) => { const indices = g.items.filter((x) => items.places.has(x)).map((x) => items.places.get(x)); return g.title === '' && indices.length === 0 ? undefined : { ...pack({ title: text(g.title, `${at}.${kind}.${n}.title`) }), item_indices: indices }; }).kept;
    const rounds=rows(p.rounds??[], `${pointer}/curriculum/classes`, (c,n)=>{
      const here=`${at}.rounds.${n}`;
      const stages=rows(c.stages??[],`${pointer}/curriculum/classes/${n}/stages`,(stage,j)=>pack({
        title:text(stage.title,`${here}.stages.${j}.title`), description:text(stage.description,`${here}.stages.${j}.description`)
      })).kept;
      if(!c.title&&!stages.length&&roundCount(p)===null)return undefined;
      return {...pack({title:text(c.title,here+'.title')}),stages};
    }).kept;
    if(!p.legacyCurriculum&&p.rounds.length&&roundCount(p)!==null&&p.rounds.length>roundCount(p))fail(at+'.count','작성된 회차 또는 연결 자료가 남아 있습니다. 내용을 확인한 뒤 초과 회차를 삭제해 주세요.');
    const legacyCurriculum=pack({items:items.kept,stages:groups('stages'),classes:groups('classes')});
    if(rounds.length&&legacyCurriculum)fail(at+'.rounds','기존 커리큘럼과 새 회차 구조를 함께 저장할 수 없습니다.');
    const hasRoundContent=rounds.some(c=>isFilled(c.title)||c.stages.length>0);
    const curriculum=rounds.length&&(p.hasStoredRounds||hasRoundContent)?{classes:rounds}:legacyCurriculum;
    const schedule = rows(p.places, `${pointer}/schedule`, (l, n) => {
      const here = `${at}.places.${n}`; if (l.adding && (l.adding.start || l.adding.end)) {pending.add(`${here}.times`);fail(`${here}.times`, '적은 시간을 추가하거나 취소해 주세요.');}
      if (l.venue && !l.mode) fail(`${here}.mode`, '수업 방식을 골라 주세요.');
      const place = l.mode === 'ONLINE' ? { mode: l.mode, online_meeting_place: text(l.online, `${here}.online`) }
        : { mode: l.mode, venue_type: l.venue, region: text(l.region, `${here}.region`), address: text(l.address, `${here}.address`), address_visibility: l.visibility, negotiable: l.negotiable };
      return pack({ location: pack(place), available_times: l.times.map((t) => ({ ...t })) });
    });
    return pack({ title: text(p.title, `${at}.title`), description: text(p.description, `${at}.description`), curriculum, participants: pack({ description: text(p.audience, `${at}.audience`), min, max, purposes: stringArray(p.purposes, `${at}.purposes`), levels: stringArray(p.levels, `${at}.levels`) }),
      platform_options: pack({kmong:pack({work_days:bounded(p.workDays,`${at}.workDays`,1,90),revision_count:bounded(p.revisionCount,`${at}.revisionCount`,0,15)})}), schedule: schedule.kept, preparations: [...p.preparations], pricing: pack({ minutes_per_class: whole(p.minutes, `${at}.minutes`, 1, '60'), class_count: p.undecided ? null : whole(p.count, `${at}.count`, 1, '4'), amount, tax_included: p.tax, classroom_included: p.classroomIncluded, materials_included: p.materialsIncluded, price_time_unit: p.unit, price_group_scope: p.scope, note: text(p.note, `${at}.note`) }) });
  });
  if (form.lesson.adding !== '') fail('lesson.keywords', '적은 키워드를 추가하거나 지워 주세요.');
  const line = (part, key) => text(form[part][key], `${part}.${key}`);
  const platformSource = form.lesson.platformSource === undefined ? undefined : structuredClone(form.lesson.platformSource);
  const kmong = platformSource?.kmong;
  if (kmong) {
    for (const key of ['service_process','common_preparation']) {
      if (kmong[key] !== undefined) {
        text(kmong[key], `lesson.platformSource.kmong.${key}`);
        if (kmong[key] === '') delete kmong[key];
      }
    }
    if (Array.isArray(kmong.common_curriculum)) {
      const entries = kmong.common_curriculum.map((value,i) => text(value, `lesson.platformSource.kmong.common_curriculum.${i}`)).filter(value => value !== '');
      if (entries.length) kmong.common_curriculum = entries;
      else delete kmong.common_curriculum;
    }
    if (!Object.keys(kmong).length) delete platformSource.kmong;
  }
  const content = pack({
    profile: pack({ description: line('profile', 'description'),
      summary: form.profile.summary === form.profile.introInitial ? form.profile.originalSummary : line('profile', 'summary'),
      credentials: credentials.kept, contacts: contacts.kept, public_links: publicLinks.kept, activity_name: line('profile', 'activity_name'),
      headline: form.profile.summary === form.profile.introInitial ? form.profile.originalHeadline :
        (form.profile.originalSummary && form.profile.originalHeadline !== form.profile.originalSummary ? form.profile.originalHeadline : '') }),
    lesson: pack({ title: line('lesson', 'title'), subject: line('lesson','subject'), platform_source: platformSource && Object.keys(platformSource).length ? platformSource : undefined, description: line('lesson', 'description'), summary: line('lesson', 'summary'), keywords: [...form.lesson.keywords], packages: packages.kept, faq: faq.kept, notice: line('lesson', 'notice') }),
  }) ?? {};

  // Unlike the other optional arrays, explicit [] suppresses legacy public-link fallback.
  if (form.publicLinksPresent && !publicLinks.kept.length) (content.profile ??= {}).public_links = [];

  // 안쪽 줄부터, 같은 목록에서는 뒤에서부터 빼야 남은 번호가 어긋나지 않는다.
  dropped.sort(([a, i], [b, j]) => b.split('/').length - a.split('/').length || j - i);
  const settle = (target) => {
    let at = target;
    for (const [list, i] of dropped) { const moved = moveOffRow([at], list, i); if (moved.lost.length) { fail(fieldForPointer(target) ?? 'lesson.title', '자료를 연결한 항목의 내용을 적거나 자료 연결을 해제해 주세요.'); return target; } at = moved.targets[0]; }
    if (!resolves(content, at) && ['/lesson', '/profile'].includes(at)) content[at.slice(1)] = {};
    if (!resolves(content, at)) fail(fieldForPointer(target) ?? 'lesson.title', '자료를 연결한 항목의 내용을 적거나 자료 연결을 해제해 주세요.');
    return at;
  };
  return { content, errors, pending, links: links.map(({ url, targets, purpose, original_filename }) => ({ url, targets: [...new Set(targets.map(settle))], ...(purpose ? { purpose } : {}), ...(original_filename ? { original_filename } : {}) })) };
}

function resolves(content, pointer) {
  let node = content;
  for (const token of pointer.slice(1).split('/')) { if (node === null || typeof node !== 'object' || !Object.hasOwn(node, token)) return false; node = node[token]; }
  return node !== null && typeof node === 'object' && !Array.isArray(node);
}
/** 목록에서 한 줄이 빠질 때의 연결 위치. lost는 빠진 줄을 가리키던 것이다. */
export function moveOffRow(targets, list, index) {
  const kept = []; const lost = [];
  for (const t of targets) {
    const [head, ...rest] = t.startsWith(`${list}/`) ? t.slice(list.length + 1).split('/') : [null]; const i = Number(head);
    if (head === null || i < index) kept.push(t); else if (i === index) lost.push(t); else kept.push([list, i - 1, ...rest].join('/'));
  }
  return { targets: kept, lost };
}
/** Translate an unambiguous legacy graph to containment without losing source titles or material links.
 * More complex shared or multi-item stage groupings stay in the legacy editor until explicitly reorganized.
 */
export function migrateLegacyCurriculum(p,links,packageIndex) {
  const items=p.items??[],stages=p.stages??[],classes=p.classes??[];
  if(!items.length)return false;
  const valid=g=>g.items.length>0&&new Set(g.items).size===g.items.length&&g.items.every(i=>Number.isInteger(i)&&i>=0&&i<items.length);
  if(![...stages,...classes].every(valid)||stages.some(g=>g.items.length!==1))return false;
  if(items.some((_,i)=>stages.filter(g=>g.items.includes(i)).length>1||classes.filter(g=>g.items.includes(i)).length>1))return false;
  const ordered=classes.length?[...classes]:[...items.map((_,i)=>({title:'',items:[i]}))];
  if(classes.length)for(let i=0;i<items.length;i++)if(!classes.some(g=>g.items.includes(i)))ordered.push({title:'',items:[i]});
  const base=`/lesson/packages/${packageIndex}/curriculum`;
  const map=new Map();
  const rounds=ordered.map((g,ci)=>({title:g.title??'',stages:g.items.map((i,si)=>{
    map.set(`${base}/items/${i}`,`${base}/classes/${ci}/stages/${si}`);
    const group=stages.find(g=>g.items.includes(i));
    const names=[group?.title,items[i].title].filter(isFilled);
    return {title:[...new Set(names)].join(' · '),description:items[i].description??''};
  })}));
  if(rounds.some(c=>c.stages.some(s=>!isFilled(s.title)&&!isFilled(s.description))))return false;
  const related=links.flatMap(m=>m.targets.filter(t=>t===base||t.startsWith(base+'/')));
  if(related.some(t=>!map.has(t)&&!(t===base&&map.size===1)))return false;
  if(map.size===1)map.set(base,[...map.values()][0]);
  for(const material of links)material.targets=material.targets.map(t=>map.get(t)??t);
  Object.assign(p,{rounds,items:[],stages:[],classes:[],legacyCurriculum:false});
  return true;
}
/** 커리큘럼 항목이 빠지면 단계와 회차가 가리키는 번호도 당긴다. */
export function removeItem(p, index) {
  p.items.splice(index, 1);
  for (const g of [...p.stages, ...p.classes]) g.items = g.items.filter((i) => i !== index).map((i) => (i > index ? i - 1 : i));
}
/** 서버가 최신본에 요구하는 조건. 글자, 숫자, 예/아니요가 하나라도 있어야 한다. */
export const hasLatestValue = (v) => (typeof v === 'string' ? isFilled(v) : typeof v === 'number' || typeof v === 'boolean' || (v !== null && typeof v === 'object' && Object.values(v).some(hasLatestValue)));

export const stripSnapshot = (pointer, snapshot) => (pointer.startsWith(`/${snapshot}/`) ? pointer.slice(snapshot.length + 1) : null);

const PACKAGE_FIELDS = { '': 'title', title: 'title', description: 'description', preparations: 'preparations', participants: 'min', 'participants/min': 'min', 'participants/max': 'max', 'participants/description': 'audience', 'participants/purposes':'purposes','participants/levels':'levels', 'platform_options':'workDays','platform_options/kmong':'workDays','platform_options/kmong/work_days':'workDays','platform_options/kmong/revision_count':'revisionCount', pricing: 'amount', 'pricing/amount': 'amount', 'pricing/price_time_unit': 'unit',
  'pricing/minutes_per_class': 'minutes', 'pricing/class_count': 'count', 'pricing/tax_included': 'tax', 'pricing/classroom_included':'classroomIncluded','pricing/materials_included':'materialsIncluded', 'pricing/price_group_scope': 'scope', 'pricing/note': 'note', curriculum: 'items', schedule: 'places.0.mode' };
const PLACE_FIELDS = { '': 'mode', mode: 'mode', venue_type: 'venue', region: 'region', address: 'address', address_visibility: 'visibility', negotiable: 'negotiable', online_meeting_place: 'online' };
const ROWS = [
  [/^\/lesson\/platform_source\/kmong\/(service_process|common_preparation)$/, (m) => `lesson.platformSource.kmong.${m[1]}`],
  [/^\/lesson\/platform_source\/kmong\/common_curriculum(?:\/(\d+))?$/, (m) => `lesson.platformSource.kmong.common_curriculum.${m[1] ?? 0}`],
  [/^\/lesson(?:\/(title|subject|summary|description|notice|keywords)(?:\/\d+)?)?$/, (m) => `lesson.${m[1] ?? 'title'}`],
  [/^\/profile(?:\/(activity_name|headline|summary|description))?$/, (m) => `profile.${m[1] === 'headline' ? 'summary' : m[1] ?? 'activity_name'}`],
  [/^\/lesson\/faq(?:\/(\d+)(?:\/(question|answer))?)?$/, (m) => `faq.${m[1] ?? 0}.${m[2] ?? 'question'}`],
  [/^\/profile\/public_links(?:\/(\d+)(?:\/(kind|url))?)?$/, (m) => m[1]===undefined ? 'publicLinks' : `publicLinks.${m[1]}.${m[2] ?? 'url'}`],
  [/^\/profile\/contacts(?:\/(\d+)(?:\/(value|public))?)?$/, (m) => `contacts.${m[1] ?? 0}.${m[2]??'value'}`],
  [/^\/profile\/credentials(?:\/(\d+)(?:\/(type|description|start_month|end_month|ongoing))?)?$/, (m) => `credentials.${m[1] ?? 0}.${(m[2] ?? 'type').replace('_month', '')}`],
  [/^\/lesson\/packages\/(\d+)\/curriculum\/classes\/(\d+)\/stages\/(\d+)(?:\/(title|description))?$/, (m)=>`packages.${m[1]}.rounds.${m[2]}.stages.${m[3]}.${m[4]??'title'}`],
  [/^\/lesson\/packages\/(\d+)\/curriculum\/(items|stages|classes)(?:\/(\d+)(?:\/(title|description|item_indices)(?:\/\d+)?)?)?$/, (m) => (m[3] ? `packages.${m[1]}.${m[2]}.${m[3]}.${m[4] === 'description' ? 'description' : m[4] === 'item_indices' ? 'items' : 'title'}` : `packages.${m[1]}.items`)],
  [/^\/lesson\/packages\/(\d+)\/schedule\/(\d+)\/available_times(?:\/.*)?$/, (m) => `packages.${m[1]}.places.${m[2]}.times`],
  [/^\/lesson\/packages\/(\d+)\/schedule\/(\d+)(?:\/location(?:\/(\w+))?)?$/, (m) => join(`packages.${m[1]}.places.${m[2]}`, PLACE_FIELDS, m[3])],
  [/^\/lesson\/packages(?:\/(\d+)(?:\/(.+?))?)?$/, (m) => join(`packages.${m[1] ?? 0}`, PACKAGE_FIELDS, m[2]?.replace(/^(preparations|participants\/(?:purposes|levels))\/\d+$/, '$1'))],
];
const join = (at, fields, key = '') => (Object.hasOwn(fields, key) ? `${at}.${fields[key]}` : null);
/** 준비 검사(W01)의 lesson_path나 자료의 연결 위치를 입력칸 이름으로 바꾼다. 모르는 경로는 null. */
export function fieldForPointer(pointer, content=null) {
  const path = pointer.replace(/^\/(draft|latest|applied\/\d+\/content)(?=\/)/, '').replace(/\[\]/g, '/0');
  const curriculum=path.match(/^\/lesson\/packages\/(\d+)\/curriculum(?:\/classes(?:\/(\d+)(?:\/(title|stages))?)?)?$/);
  if(curriculum&&content){const [,p,r,field]=curriculum,c=content.lesson?.packages?.[Number(p)]?.curriculum;const nested=!c||(!c.items?.length&&!c.stages?.length&&(!c.classes?.length||c.classes.every(x=>Array.isArray(x.stages))));if(nested)return `packages.${p}.rounds`+(r===undefined?'':`.${r}.${field??'title'}`);}
  for (const [pattern, name] of ROWS) { const m = pattern.exec(path); if (m) return name(m); }
  return null;
}

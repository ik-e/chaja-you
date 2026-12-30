// 시험과 모의 서버가 함께 쓰는 예시 레슨. 모두 지어낸 값이다.
export const uuid = (n) => `00000000-0000-4000-8000-${String(n).padStart(12, '0')}`;
export const FILE_ORIGIN = 'https://files.mock.example';
export const materialAt = (n) => `${FILE_ORIGIN}/materials/${uuid(n)}`;

/** sampleLessons()의 첫 레슨에 연결된 1픽셀 그림 */
export const SAMPLE_FILE = [uuid(901), { media_type: 'image/png', bytes: Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64') }];

/** 계약의 모든 입력 항목이 들어 있는 내용. 왕복 변환에서 빠지는 값이 없는지 본다. */
export const FULL = {
  profile: { activity_name: '김하늘', headline: '10년 차 힙합 보컬 트레이너', summary: '무대 경험이 많습니다', description: '기초부터 가르칩니다',
    credentials: [{ type: '공연', description: '정기 공연 출연', start_month: '2020-03', ongoing: true }, { type: '수상', description: '경연 입상', start_month: '2018-01', end_month: '2018-02', ongoing: false }],
    contacts: [{ type: 'PHONE', value: '000-0000-0000', public: false }, { type: 'FAX', value: '000-0000-0001' }] },
  lesson: { title: '힙합 기초 1:1 레슨', summary: '처음 배우는 분을 위한 1:1 힙합', description: '리듬과 발성을 기초부터 익히고 한 곡을 완성합니다.', keywords: ['힙합', '랩', '입문'],
    faq: [{ question: '준비물이 있나요?', answer: '편한 복장이면 충분합니다.' }], notice: '당일 취소는 어렵습니다.',
    packages: [
      { title: '1:1 기초반', description: '개인 맞춤', preparations: ['필기구', '물'], participants: { description: '처음 배우는 분', min: 1, max: 1 },
        curriculum: { items: [{ title: '리듬' }, { title: '발성', description: '호흡' }, { description: '한 곡 완성' }], stages: [{ title: '기초', item_indices: [0, 1] }, { item_indices: [2] }], classes: [{ title: '1회차', item_indices: [0] }] },
        pricing: { amount: 50000, price_time_unit: 'PER_CLASS', minutes_per_class: 60, class_count: null, tax_included: true, price_group_scope: 'PER_PERSON', note: '재료비 별도' },
        schedule: [{ location: { mode: 'IN_PERSON', venue_type: 'INSTRUCTOR_SITE', region: '서울 마포구', address: '예시로 1', address_visibility: 'REGION_ONLY', negotiable: true }, available_times: [{ day: 'MON', start: '18:00', end: '21:00' }, { day: 'SAT', start: '10:00', end: '24:00' }] }, { available_times: [{ day: 'SUN', start: '09:00', end: '10:00' }] }] },
      { title: '온라인반', participants: { min: 2, max: null }, pricing: { class_count: 4 }, schedule: [{ location: { mode: 'ONLINE', online_meeting_place: 'Zoom' } }] },
    ] },
};
export const short = (title, more = {}) => ({ lesson: { title, ...more } });
const none = { state: 'unknown' };
const seen = (value, changed) => ({ state: 'present', value, observed_at: '2026-12-22T01:20:00Z', ...(changed ? { changed } : {}) });
export const urlAt = (platform_id, n) => `https://platform${platform_id}.mock.example/items/${n}`;
export const watch = (platform_id, more) => ({ platform_id, url: urlAt(platform_id, 1), registration_status: none, exposure_status: none, review: none, student_requests: none, ...more });
export const applied = (platform_id, content, n = 1) => ({ platform_id, url: urlAt(platform_id, n), content });
/** 네 상태가 모두 확인된 관측 */
export const observed = (at = '2026-12-22T01:20:00Z', more) => ({ registration_status: { state: 'present', value: '등록됨', observed_at: at }, exposure_status: { state: 'present', value: '공개', observed_at: at }, review: { state: 'present', value: '승인', observed_at: at }, student_requests: { state: 'unsupported', observed_at: at }, ...more });

export const lesson = (n, more) => ({ lesson_id: uuid(n), draft: null, latest: null, applied: null, materials: [], observations: [], ...more });
export const PLATFORM_NAMES = ['크몽', '탈잉', '숨고'];
/** 화면 설계 W08의 조회 결과와 같은 크몽 등록물 네 개. 세 번째는 레슨 1에 연결되어 있다. */
export const sampleListings = () => ({ 1: [
  { url: urlAt(1, 11), title: '재즈 화성학 1:1', observation: observed() }, { url: urlAt(1, 12), title: '힙합 입문 4주', observation: observed() },
  { url: urlAt(1, 1), title: '힙합 기초 크몽판', observation: observed('2026-12-22T06:02:00Z', { exposure_status: { state: 'present', value: '비공개', observed_at: '2026-12-22T06:02:00Z' } }) },
  { url: urlAt(1, 13), title: null, observation: observed(), unsure: true },
], 2: [] });
export const SUPPORTED = { CREATE: 'supported', READ: 'supported', UPDATE: 'supported', DELETE: 'supported', IMPORT: 'supported' };
/** 화면 설계 W04의 목록과 같은 다섯 가지 상태 */
export const sampleLessons = () => structuredClone([
  lesson(1, { latest: FULL, draft: { ...FULL, lesson: { ...FULL.lesson, title: '힙합 기초 (고치는 중)' } }, applied: [applied(1, short('힙합 기초 크몽판')), applied(2, short('힙합 기초 탈잉판'))],
    materials: [{ url: materialAt(901), targets: ['/latest/lesson', '/draft/lesson'] }], observations: [watch(1, { review: seen('심사중') }), watch(2, { student_requests: seen(2, true) })] }),
  lesson(2, { latest: short('재즈 피아노 입문', { summary: '재즈가 처음인 분' }), observations: [watch(3, { error: { code: 'TIMEOUT', message: '응답이 없습니다.' }, attempted_at: '2026-12-22T05:10:00Z' })] }),
  lesson(3, { draft: short('랩 메이킹 클래스') }),
  lesson(4, { draft: { lesson: { summary: '제목을 정하는 중' } } }),
  lesson(5, { applied: [applied(1, short('보컬 코칭'), 5)], observations: [{ ...watch(1), url: urlAt(1, 5) }] }),
]);
export function summaryOf(l) {
  const title = [l.latest, l.draft, ...(l.applied ?? []).map((a) => a.content)].map((c) => c?.lesson?.title).find((t) => typeof t === 'string') ?? null;
  return { lesson_id: l.lesson_id, title, snapshots: ['draft', 'latest', 'applied'].filter((k) => l[k]), observations: l.observations.map(({ registration_status, exposure_status, ...rest }) => rest) };
}
/** 약관 주소의 대역. 실제 주소는 R01이 전달한다. */
export const SAMPLE_POLICY = { terms: 'https://policy.example/terms', privacy: 'https://policy.example/privacy' };
/** 약관 주소는 배포할 때 두 문서에 넣는 값이다. policy: null(받기 전) | { terms, privacy } */
export const dressPolicy = (html, policy) => (policy ? html.replace('name="terms-url" content=""', `name="terms-url" content="${policy.terms}"`).replace('name="privacy-url" content=""', `name="privacy-url" content="${policy.privacy}"`) : html);

export function confirmedWorkListings(lessons){
 const lists=sampleListings();for(const id of Object.keys(lists))lists[id]=lists[id].filter(i=>!i.unsure&&i.title);
 for(const l of lessons)for(const a of l.applied??[]){
  const list=lists[a.platform_id]??=[];if(!list.some(x=>x.url===a.url))list.push({url:a.url,title:a.content?.lesson?.title??'확인된 등록물',observation:observed()});
 }
 return lists;
}

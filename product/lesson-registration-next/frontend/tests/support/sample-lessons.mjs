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
const short = (title, more = {}) => ({ lesson: { title, ...more } });
const none = { state: 'unknown' };
const seen = (value, changed) => ({ state: 'present', value, observed_at: '2026-12-22T01:20:00Z', ...(changed ? { changed } : {}) });
const watch = (platform_id, more) => ({ platform_id, url: `https://platform${platform_id}.mock.example/items/1`, registration_status: none, exposure_status: none, review: none, student_requests: none, ...more });
const applied = (platform_id, content) => ({ platform_id, url: `https://platform${platform_id}.mock.example/items/1`, content });

export const lesson = (n, more) => ({ lesson_id: uuid(n), draft: null, latest: null, applied: null, materials: [], observations: [], ...more });
export const PLATFORM_NAMES = ['크몽', '탈잉', '숨고'];
/** 화면 설계 W04의 목록과 같은 다섯 가지 상태 */
export const sampleLessons = () => structuredClone([
  lesson(1, { latest: FULL, draft: { ...FULL, lesson: { ...FULL.lesson, title: '힙합 기초 (고치는 중)' } }, applied: [applied(1, short('힙합 기초 크몽판')), applied(2, short('힙합 기초 탈잉판'))],
    materials: [{ url: materialAt(901), targets: ['/latest/lesson', '/draft/lesson'] }], observations: [watch(1, { review: seen('심사중') }), watch(2, { student_requests: seen(2, true) })] }),
  lesson(2, { latest: short('재즈 피아노 입문', { summary: '재즈가 처음인 분' }), observations: [watch(3, { error: { code: 'TIMEOUT', message: '응답이 없습니다.' }, attempted_at: '2026-12-22T05:10:00Z' })] }),
  lesson(3, { draft: short('랩 메이킹 클래스') }),
  lesson(4, { draft: { lesson: { summary: '제목을 정하는 중' } } }),
  lesson(5, { applied: [applied(1, short('보컬 코칭'))], observations: [watch(1, {})] }),
]);
export function summaryOf(l) {
  const title = [l.latest, l.draft, ...(l.applied ?? []).map((a) => a.content)].map((c) => c?.lesson?.title).find((t) => typeof t === 'string') ?? null;
  return { lesson_id: l.lesson_id, title, snapshots: ['draft', 'latest', 'applied'].filter((k) => l[k]), observations: l.observations.map(({ registration_status, exposure_status, ...rest }) => rest) };
}

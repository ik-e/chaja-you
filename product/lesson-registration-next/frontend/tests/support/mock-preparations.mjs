// 준비(W01). 대상을 고르고 막는 조건과 문구는 서버(services/preparation)와 같다.
// 장면은 state.works.prep으로 정한다. missing·errors: { [플랫폼]: 계약 모양의 목록 }, values: 등록할 값을 바꿀 함수
// files: { [플랫폼]: 승인 화면에 보일 값 }. 지금 서버는 사진·자료가 연결된 레슨을 모두 거절하므로 기본은 비어 있다. 차단이 풀린 뒤를 볼 때만 넣는다.
import { describe } from '../../src/core/draft-recovery.js';

const MESSAGES = { LESSON_NOT_FOUND: '레슨을 찾을 수 없습니다.', PLATFORM_NOT_FOUND: '플랫폼을 찾을 수 없습니다.', ALREADY_LINKED: '이 플랫폼에 이미 연결된 등록물이 있습니다. 수정을 이용해 주세요.', TARGET_NOT_LINKED: '이 플랫폼에 연결된 등록물이 없습니다.', APPLIED_INTEGRITY_VIOLATION: '같은 플랫폼에 연결된 등록물이 여러 개라 진행할 수 없습니다.', SUPPORT_UNVERIFIED: '이 플랫폼에서 해당 작업 지원이 아직 확인되지 않았습니다.', SUPPORT_UNSUPPORTED: '이 플랫폼에서 지원하지 않는 작업입니다.', CONV_NO_LATEST: '최신본을 먼저 확정해 주세요.',
  MATERIALS_NOT_SUPPORTED: '사진·자료가 연결된 레슨은 아직 플랫폼에 등록할 수 없습니다. 직접 등록용 작성안을 이용해 주세요.' };
const SENT = ['레슨 제목', '한 줄 요약', '상세 소개', '상품 1 · 금액', '상품 1 · 수업 방식', '공지'];

export function mockPrepare(state, { operation, targets }, MockError) {
  if (new Set(targets.map((t) => `${t.lesson_id} ${t.platform_id}`)).size !== targets.length) throw new MockError('UNPROCESSABLE', '준비 대상이 중복됩니다.');
  const { prep } = state.works;
  const rows = targets.map(({ observation_work_id: _observedWork, ...base }) => {
    const l = state.lessons.find((x) => x.lesson_id === base.lesson_id); const p = state.platforms.find((x) => x.platform_id === base.platform_id);
    const blocked = (code, more, extra) => ({ ...base, executable: false, inputs: [], missing: [], errors: [{ code, message: MESSAGES[code], ...more }], effects: [], changes: [], ...extra });
    if (!l) return blocked('LESSON_NOT_FOUND'); if (!p) return blocked('PLATFORM_NOT_FOUND');
    const links = (l.applied ?? []).filter((a) => a.platform_id === base.platform_id);
    if (operation === 'CREATE' && links.length > 0) return blocked('ALREADY_LINKED'); if (operation !== 'CREATE' && links.length !== 1) return blocked(links.length > 1 ? 'APPLIED_INTEGRITY_VIOLATION' : 'TARGET_NOT_LINKED');
    const url = operation === 'CREATE' ? {} : { target_url: links[0].url }; const support = p.operations[operation]; if (support !== 'supported') return blocked(support === 'unsupported' ? 'SUPPORT_UNSUPPORTED' : 'SUPPORT_UNVERIFIED', {}, url);
    if (operation === 'DELETE') return { ...base, executable: true, ...url, inputs: [], missing: [], errors: [], changes: [], effects: ['EXTERNAL_DELETE', ...(!l.draft && !l.latest && l.applied.length === 1 ? ['LESSON_RETIRE'] : [])] };
    if (!l.latest) return blocked('CONV_NO_LATEST', { lesson_path: '/latest' }, url); const files = l.materials.filter((m) => m.targets.some((t) => t.startsWith('/latest/'))); const supportedFiles = Boolean(prep.materialsSupported?.[base.platform_id]); if (files.length && !supportedFiles && !base.omit_materials) return blocked('MATERIALS_NOT_SUPPORTED', {}, { ...url, ...(operation === 'CREATE' ? { material_exclusion_available: true } : {}) });
    const read = (content) => describe({ content, links: [] }).filter(([label]) => SENT.includes(label)).map(([label, value]) => ({ field_id: `f${SENT.indexOf(label) + 1}`, label, value }));
    const inputs = prep.values ? prep.values(read(l.latest)) : read(l.latest); if (files.length && !base.omit_materials) inputs.push({ field_id: 'f9', label: '사진·자료', value: prep.files?.[base.platform_id] ?? (String(files.length) + '개 자료') }); const missing = prep.missing[base.platform_id] ?? []; const errors = prep.errors[base.platform_id] ?? []; const executable = errors.length === 0 && !missing.some((m) => m.required);
    const old = operation === 'UPDATE' ? new Map(read(links[0].content).map((x) => [x.field_id, x.value])) : null; const changes = old ? inputs.filter((x) => old.get(x.field_id) !== x.value).map((x) => ({ field_id: x.field_id, label: x.label, ...(old.has(x.field_id) ? { before: old.get(x.field_id) } : {}), after: x.value })) : [];
    return { ...base, executable, ...url, inputs, missing, errors, changes, effects: executable ? ['EXTERNAL_' + operation] : [], ...(files.length && supportedFiles ? { material_routes: files.map((m) => ({ field_id: 'f9', label: prep.files?.[base.platform_id] ?? '사진·자료', urls: [m.url] })) } : {}), ...(files.length && base.omit_materials ? { omitted_material_count: files.length } : {}) };
  });
  const outputRows = rows.map((row) => {
    const { supplement, omit_materials, ...publicRow } = row;
    const { omit_update_fields = false, ...forced } = prep.forced?.[row.platform_id] ?? {};
    const result = { ...publicRow, ...forced };
    if (omit_update_fields) delete result.update_fields;
    return result;
  });
  const data = { targets: outputRows };
  if (outputRows.some((r) => r.executable)) {
    const id = state.works.next; state.works.next += 1; data.preparation_id = id; const mark = (l) => JSON.stringify(l ?? null, (k, v) => (['draft', 'observations'].includes(k) ? undefined : v));
    state.works.preparations.set(id, { operation, targets: structuredClone(outputRows), expires: Date.now() + 30 * 60_000, marks: new Map(rows.map((r) => [r.lesson_id, mark(state.lessons.find((l) => l.lesson_id === r.lesson_id))])) });
  }
  return { message: '준비했습니다.', data: structuredClone(data) };
}

import { mockPrepare } from './mock-preparations.mjs';

// 조회(W02), 승인 실행(W03), 업무 상태(W04), 불러오기(I01). 받아들이는 조건은 서버(services/read_work, change_work, import_work)와 같다. 준비(W01)는 mock-preparations.mjs에 있다.
// 장면은 state.works로 정한다. hold: 'accepted' | 'running' | 'login' | null(곧바로 끝냄), readErrors: { [플랫폼]: 오류 코드 }, missing: 없어진 등록물 주소, importErrors: 가져오지 못할 주소
// 쓰기 업무: loginAt(로그인을 기다리는 플랫폼, 없으면 첫 대상), outcomes: { [플랫폼]: OUTCOMES의 이름 }, prep: 준비 장면(mock-preparations.mjs)
const FIELDS = ['registration_status', 'exposure_status', 'review', 'student_requests'];
const TEXT = { OBSERVATION_UNKNOWN: '외부 조회 결과를 확인할 수 없습니다.', OBSERVATION_PARTIAL: '요청 범위의 일부를 확인하지 못했습니다.', OBSERVATION_BLOCKED: '현재 조건에서는 외부 대상을 조회할 수 없습니다.', EXTERNAL_AUTH_REQUIRED: '외부 플랫폼 로그인이 필요합니다.', TARGET_NOT_FOUND: '외부 등록물이 존재하지 않습니다.', IMPORT_EVIDENCE_UNAVAILABLE: '불러오기 자료나 대상 기준을 확인하지 못했습니다.' };
const error = (code) => (typeof code === 'object' ? structuredClone(code) : { code, message: TEXT[code] });
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const sorted = (targets) => [...targets].sort((a, b) => (`${a.platform_id} ${a.url}` < `${b.platform_id} ${b.url}` ? -1 : 1));
export const freshWorks = () => ({ rows: new Map(), next: 100, hold: null, readErrors: {}, detailErrors: {}, listOmitted:new Set(), missing: new Set(), reconciledAbsence:new Set(), importErrors: new Set(), listings: {}, platformFields: {}, loginAt: null, outcomes: {}, prep: { missing: {}, errors: {}, values: null, files: {} }, preparations: new Map() });
const LATE = { EXTERNAL_AUTH_REQUIRED: '외부 플랫폼 로그인이 완료되지 않았습니다.', EXTERNAL_EFFECT_FAILED: '외부 작업 효과를 확인하지 못했습니다.', EXTERNAL_EFFECT_UNKNOWN: '외부 작업 효과를 확인하지 못했습니다.', APPLIED_UPDATE_FAILED: '외부 효과는 확인했지만 서비스 저장본에 반영하지 못했습니다.', APPLIED_VALUE_MISMATCH: '외부 효과는 확인했지만 적용된 값이 승인한 값과 다릅니다.', APPLIED_VALUE_UNCONFIRMED: '외부 효과는 확인했지만 승인한 값의 적용 여부를 확인하지 못했습니다.' };
/** 서버가 만들 수 있는 결과 조합 */
const OUTCOMES = { done: ['confirmed', 'confirmed'], unrecorded: ['confirmed', 'failed', 'APPLIED_UPDATE_FAILED'], mismatch: ['confirmed', 'failed', 'APPLIED_VALUE_MISMATCH'], unsure: ['confirmed', 'unknown', 'APPLIED_VALUE_UNCONFIRMED'], unknown: ['unknown', 'not_required', 'EXTERNAL_EFFECT_UNKNOWN'], late: ['not_reached', 'not_required', 'EXTERNAL_AUTH_REQUIRED'], failed: ['failed', 'not_required', 'EXTERNAL_EFFECT_FAILED'] };

export function workHandlers(state, MockError) {
  const linksOf = (l, platform) => (l.applied ?? []).filter((a) => a.platform_id === platform);
  const ownerOf = (platform, url) => state.lessons.find((l) => linksOf(l, platform).some((a) => a.url === url))?.lesson_id ?? null;
  const accept = (row) => { const id = state.works.next; state.works.next += 1; state.works.rows.set(id, row); return { message: '접수되었습니다.', data: { work_id: id }, headers: { Location: `/works/${id}` } }; };
  const itemOf = (platform, { url, title, observation, unsure }) => {
    const item = { url, title, observation, lesson_id: ownerOf(platform, url) };
    if (unsure) { delete item.lesson_id; item.error = error('OBSERVATION_UNKNOWN'); }
    return item;
  };
  const isPartial = (item) => item.error || FIELDS.some((f) => item.observation[f].state === 'unknown');
  function record(platform, item, code) {
    const l = state.lessons.find((x) => x.lesson_id === item.lesson_id); if (!l) return;
    let row = l.observations.find((o) => o.platform_id === platform && o.url === item.url); const now = new Date().toISOString();
    if (!row) { row = { platform_id: platform, url: item.url, ...Object.fromEntries(FIELDS.map((f) => [f, { state: 'unknown' }])) }; l.observations.push(row); }
    if (code) { Object.assign(row, { error: error(code), attempted_at: now }); return; }
    for (const f of FIELDS) { const next = item.observation[f]; if (next.state !== 'unknown') { const had = row[f]; row[f] = { ...next, ...(['review', 'student_requests'].includes(f) && had.state === 'present' && next.state === 'present' ? { changed: had.value !== next.value } : {}) }; } }
  }
  function read({ platform_id, lesson_id, url }) {
    const code = state.works.readErrors[platform_id] ?? (lesson_id===undefined?null:state.works.detailErrors[url]); const all = state.works.listings[platform_id] ?? []; const now = new Date().toISOString();
    const readStatus = (errorCode) => ({ EXTERNAL_AUTH_REQUIRED:'auth_required', OBSERVATION_PARTIAL:'partial', OBSERVATION_BLOCKED:'blocked', TARGET_NOT_FOUND:'not_found' }[typeof errorCode === 'object' ? errorCode.code : errorCode] ?? 'unknown');
    if (lesson_id === undefined) {
      if (code) return { platform_id, read_status: readStatus(code), items: [], error: error(code) };
      const items = all.filter((x) => !state.works.missing.has(x.url)&&!state.works.listOmitted.has(x.url)).map((x) => itemOf(platform_id, x)); items.forEach((i) => record(platform_id, i));
      return { platform_id, read_status: items.some(isPartial) ? 'partial' : 'confirmed', items, ...(items.some(isPartial) ? { error: error('OBSERVATION_PARTIAL') } : {}) };
    }
    if (!url) return { platform_id, lesson_id, read_status: 'blocked', items: [], error: error('OBSERVATION_BLOCKED') };
    if (state.works.missing.has(url)) {
      // Explicit test fixture of the backend's independent verified absence;
      // a missing list alone never applies this simulated local reconciliation.
      const l=state.lessons.find(row=>row.lesson_id===lesson_id);
      if(!code&&state.works.reconciledAbsence.has(url)&&l&&(l.latest||l.draft)){
        l.applied=(l.applied??[]).filter(a=>a.platform_id!==platform_id||a.url!==url);
        if(!l.applied.length)l.applied=null;
      }
      return { platform_id, lesson_id, read_status: 'not_found', items: [{ url, title: null, lesson_id, observation: Object.fromEntries(FIELDS.map((f) => [f, { state: 'not_applicable', observed_at: now }])) }], error: error('TARGET_NOT_FOUND') };
    }
    const found = all.find((x) => x.url === url);
    if (code || !found) { const why = code ?? 'OBSERVATION_UNKNOWN'; record(platform_id, { url, lesson_id }, why); return { platform_id, lesson_id, read_status: readStatus(why), items: [], error: error(why) }; }
    const item = { ...itemOf(platform_id, found), lesson_id, ...(state.works.platformFields[url] ? { platform_fields: structuredClone(state.works.platformFields[url]) } : {}) }; record(platform_id, item); return { platform_id, lesson_id, read_status: 'confirmed', items: [item] };
  }
  function bring({ platform_id, url, lesson_id }) {
    if (state.works.importErrors.has(url)) return { platform_id, url, lesson_id, result: 'not_reached', error: error('IMPORT_EVIDENCE_UNAVAILABLE') };
    const { title } = state.works.listings[platform_id].find((x) => x.url === url); const row = { platform_id, url, content: { lesson: { title } } };
    let l = state.lessons.find((x) => x.lesson_id === lesson_id);
    if (!l) { l = { lesson_id: crypto.randomUUID(), draft: structuredClone(row.content), latest: null, applied: null, materials: [], observations: [] }; state.lessons.push(l); }
    l.applied = [...(l.applied ?? []), row]; return { platform_id, url, lesson_id: l.lesson_id, result: 'confirmed' };
  }
  /** 승인한 대상 하나를 실행한 것으로 친다. 반영됐으면 레슨의 연결과 플랫폼 목록이 함께 바뀐다. */
  function write(operation, { lesson_id, platform_id, url }, prepared) {
    const [external_effect, applied_update, code] = OUTCOMES[state.works.outcomes[platform_id] ?? 'done']; const l = state.lessons.find((x) => x.lesson_id === lesson_id); const all = state.works.listings[platform_id] ??= []; const effects = external_effect === 'confirmed' ? [...prepared.effects] : [];
    const at = operation === 'CREATE' ? `https://platform${platform_id}.mock.example/items/new-${state.works.next}-${lesson_id.slice(-3)}` : url; const title = l.latest?.lesson?.title ?? null; const now = new Date().toISOString(); const seen = Object.fromEntries(FIELDS.map((f) => [f, { state: 'present', value: f === 'student_requests' ? 0 : '확인됨', observed_at: now }]));
    // 반영 여부를 모르는 등록도 실제로는 올라갔을 수 있다. 조회로 찾아 연결하는 흐름을 보려고 목록에는 넣는다.
    if (operation === 'CREATE' && ['confirmed', 'unknown'].includes(external_effect)) all.push({ url: at, title, observation: seen }); if (operation === 'DELETE' && external_effect === 'confirmed') state.works.listings[platform_id] = all.filter((x) => x.url !== url);
    if (applied_update === 'confirmed') {
      if (operation === 'CREATE') l.applied = [...(l.applied ?? []), { platform_id, url: at, content: { lesson: { title } } }]; if (operation === 'UPDATE') l.applied.find((a) => a.url === url).content = structuredClone(l.latest);
      if (operation === 'DELETE') { l.applied = l.applied.filter((a) => a.url !== url); if (l.applied.length === 0) l.applied = null; if (effects.includes('LESSON_RETIRE')) state.lessons = state.lessons.filter((x) => x !== l); }
    } else if (effects.includes('LESSON_RETIRE')) effects.splice(effects.indexOf('LESSON_RETIRE'), 1);
    const known = operation !== 'CREATE' || external_effect === 'confirmed'; return { lesson_id, platform_id, ...(known ? { url: at } : {}), external_effect, applied_update, effects, ...(code ? { error: { code, message: LATE[code] } } : {}) };
  }
  return {
    W01: ({ body }) => mockPrepare(state, body, MockError),
    W03({ body }) {
      const { preparation_id: id, targets } = body; if (new Set(targets.map((t) => `${t.lesson_id} ${t.platform_id}`)).size !== targets.length) throw new MockError('UNPROCESSABLE', '실행 대상이 중복됩니다.');
      const p = state.works.preparations.get(id); if (!p) throw new MockError('NOT_FOUND'); const bare = (list) => sorted(list.map((t) => ({ lesson_id: t.lesson_id, platform_id: t.platform_id, url: t.lesson_id })));
      for (const [workId, w] of state.works.rows) if (w.preparation === id) { if (!same(bare(w.targets), bare(targets))) throw new MockError('CONFLICT', '이미 다른 대상으로 실행을 승인했습니다. 다시 준비해 주세요.'); return { message: '접수되었습니다.', data: { work_id: workId }, headers: { Location: `/works/${workId}` } }; }
      if (Date.now() >= p.expires) throw new MockError('CONFLICT', '준비가 만료되었습니다. 다시 준비해 주세요.');
      const chosen = targets.map((t) => { const found = p.targets.find((x) => x.lesson_id === t.lesson_id && x.platform_id === t.platform_id); if (!found?.executable) throw new MockError('UNPROCESSABLE', '필수 입력 또는 동의가 필요합니다. 다시 확인해 보시기 바랍니다.'); return found; });
      if (chosen.some((t) => p.marks.get(t.lesson_id) !== JSON.stringify(state.lessons.find((l) => l.lesson_id === t.lesson_id) ?? null, (k, v) => (['draft', 'observations'].includes(k) ? undefined : v)))) throw new MockError('CONFLICT', '준비 이후 레슨 또는 플랫폼 기준이 변경되었습니다. 다시 준비해 주세요.');
      if (chosen.some((t) => state.working.has(t.lesson_id))) throw new MockError('CONFLICT', '같은 외부 대상 또는 레슨 연결의 작업이 진행 중입니다.');
      chosen.forEach((t) => state.working.add(t.lesson_id)); return accept({ operation: p.operation, preparation: id, prepared: chosen, targets: chosen.map((t) => ({ lesson_id: t.lesson_id, platform_id: t.platform_id, ...(t.target_url ? { url: t.target_url } : {}) })) });
    },
    W02({ body }) {
      if (new Set(body.targets.map((t) => `${t.platform_id} ${t.lesson_id}`)).size !== body.targets.length) throw new MockError('UNPROCESSABLE', '조회 대상이 중복됩니다.');
      const targets = body.targets.map((t) => {
        if (!state.platforms.some((p) => p.platform_id === t.platform_id)) throw new MockError('UNPROCESSABLE', '알 수 없는 플랫폼입니다.');
        if (t.lesson_id === undefined) return t;
        const l = state.lessons.find((x) => x.lesson_id === t.lesson_id); if (!l) throw new MockError('UNPROCESSABLE', '조회할 레슨 연결을 찾을 수 없습니다.');
        const links = linksOf(l, t.platform_id); if (links.length > 1) throw new MockError('UNPROCESSABLE', '정확한 외부 연결을 확인할 수 없습니다.');
        return { ...t, url: links[0]?.url };
      });
      return accept({ operation: 'READ', targets, allowLogin:body.allow_login!==false });
    },
    W02_CANCEL({params}) {
      const w=state.works.rows.get(Number(params.work_id));
      if(!w) throw new MockError('NOT_FOUND');
      if(w.operation!=='READ'||w.results||state.works.hold!=='login') throw new MockError('CONFLICT');
      w.results=w.targets.map(({platform_id,lesson_id})=>({platform_id,...(lesson_id?{lesson_id}:{}),items:[],error:{code:'EXTERNAL_AUTH_REQUIRED',message:'사용자가 로그인을 취소했습니다. 다시 조회하려면 로그인해 주세요.'}}));
      state.works.hold=null;
      return {message:'로그인 취소가 요청되었습니다.',data:{cancel_requested:true}};
    },
    W03_CANCEL_TARGET_LOGIN({params}) {
      const w=state.works.rows.get(Number(params.work_id)); const index=Number(params.goal_index);
      if(!w) throw new MockError('NOT_FOUND');
      if(!['CREATE','UPDATE','DELETE'].includes(w.operation)||!Number.isSafeInteger(index)||index<0||index>=w.targets.length||state.works.hold!=='login') throw new MockError('CONFLICT');
      (w.cancelRequests ??= []).push(index);
      return {message:'목표 로그인 취소 요청이 접수되었습니다.',data:{goal_index:index,cancel_requested:true}};
    },
    W04({ params, req }) {
      const w = state.works.rows.get(Number(params.work_id)); if (!w) throw new MockError('NOT_FOUND'); const { operation } = w; const hold = operation==='READ'&&w.targets.every(t=>t.lesson_id)&&Object.hasOwn(state.works,'readDetailHold')?state.works.readDetailHold:operation==='READ'&&Object.hasOwn(state.works,'readHold')?state.works.readHold:state.works.hold; const message = '조회되었습니다.';
      if (!w.results && hold === 'login' && operation==='READ' && w.allowLogin===false) w.results=w.targets.map(({platform_id,lesson_id})=>({platform_id,...(lesson_id?{lesson_id}:{}),read_status:'auth_required',items:[],error:error('EXTERNAL_AUTH_REQUIRED')}));
        if (!w.results && hold === 'login') return { message, data: { operation, status: 'interaction_required', interaction: { platform_id: state.works.loginAt ?? w.targets[0].platform_id, url: `http://${req.headers.host}/viewer/mock-grant`, expires_at: (w.expires ??= {})[state.works.loginAt] ??= new Date(Date.now() + 80_000).toISOString() }, ...(operation === 'CREATE' || operation === 'UPDATE' || operation === 'DELETE' ? { target_progress: w.targets.map((target, goal_index) => ({ lesson_id:target.lesson_id, platform_id:target.platform_id, goal_index, state: target.platform_id === (state.works.loginAt ?? w.targets[0].platform_id) ? 'login_required' : 'pending' })) } : {}) } };
      if (!w.results && hold) return { message, data: { operation, status: hold, ...(operation==='READ'&&state.works.readProgress?{target_progress:structuredClone(state.works.readProgress)}:{}) } };
      if (!w.results && w.prepared) { w.results = w.targets.map((t, i) => write(operation, t, w.prepared[i])); w.targets.forEach((t) => state.working.delete(t.lesson_id)); }
      w.results ??= w.targets.map(operation === 'READ' ? read : bring);
      return { message, data: { operation, status: 'ended', results: structuredClone(w.results) } };
    },
    I01({ body }) {
      const source = state.works.rows.get(body.work_id); if (source?.operation !== 'READ') throw new MockError('NOT_FOUND');
      const { targets } = body; const chosen = targets.filter((t) => t.lesson_id); const keys = (list, key) => new Set(list.map((t) => `${t.platform_id} ${t[key]}`)).size;
      if (keys(targets, 'url') !== targets.length || keys(chosen, 'lesson_id') !== chosen.length) throw new MockError('UNPROCESSABLE', '불러오기 대상이 중복되거나 주소가 안전하지 않습니다.');
      for (const [id, w] of state.works.rows) if (w.source === body.work_id && same(sorted(w.targets), sorted(targets))) return { message: '접수되었습니다.', data: { work_id: id }, headers: { Location: `/works/${id}` } };
      if (!source.results) throw new MockError('CONFLICT', '외부 조회가 끝난 다음 불러올 수 있습니다.');
      const free = new Set(source.results.flatMap((r) => r.items.filter((i) => i.lesson_id === null && !i.error && !i.observation.error && !isPartial(i)).map((i) => `${r.platform_id} ${i.url}`)));
      if (targets.some((t) => !free.has(`${t.platform_id} ${t.url}`))) throw new MockError('UNPROCESSABLE', '확인된 미연결 외부 등록물만 선택할 수 있습니다.');
      if (targets.some((t) => ownerOf(t.platform_id, t.url))) throw new MockError('CONFLICT', '이미 연결된 외부 등록물입니다.');
      for (const t of chosen) { const l = state.lessons.find((x) => x.lesson_id === t.lesson_id); if (!l) throw new MockError('NOT_FOUND'); if (linksOf(l, t.platform_id).length > 0) throw new MockError('CONFLICT', '이 레슨에 같은 플랫폼 연결이 이미 있습니다.'); }
      return accept({ operation: 'IMPORT', source: body.work_id, targets });
    },
  };
}

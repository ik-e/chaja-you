// 조회(W02), 업무 상태(W04), 불러오기(I01). 받아들이는 조건은 서버(services/read_work, change_work, import_work)와 같다.
// 장면은 state.works로 정한다. hold: 'accepted' | 'running' | 'login' | null(곧바로 끝냄), readErrors: { [플랫폼]: 오류 코드 }, missing: 없어진 등록물 주소, importErrors: 가져오지 못할 주소
const FIELDS = ['registration_status', 'exposure_status', 'review', 'student_requests'];
const TEXT = { OBSERVATION_UNKNOWN: '외부 조회 결과를 확인할 수 없습니다.', OBSERVATION_PARTIAL: '요청 범위의 일부를 확인하지 못했습니다.', OBSERVATION_BLOCKED: '현재 조건에서는 외부 대상을 조회할 수 없습니다.', EXTERNAL_AUTH_REQUIRED: '외부 플랫폼 로그인이 필요합니다.', TARGET_NOT_FOUND: '외부 등록물이 존재하지 않습니다.', IMPORT_EVIDENCE_UNAVAILABLE: '불러오기 자료나 대상 기준을 확인하지 못했습니다.' };
const error = (code) => ({ code, message: TEXT[code] });
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const sorted = (targets) => [...targets].sort((a, b) => (`${a.platform_id} ${a.url}` < `${b.platform_id} ${b.url}` ? -1 : 1));
export const freshWorks = () => ({ rows: new Map(), next: 100, hold: null, readErrors: {}, missing: new Set(), importErrors: new Set(), listings: {} });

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
    const code = state.works.readErrors[platform_id]; const all = state.works.listings[platform_id] ?? []; const now = new Date().toISOString();
    if (lesson_id === undefined) {
      if (code) return { platform_id, items: [], error: error(code) };
      const items = all.filter((x) => !state.works.missing.has(x.url)).map((x) => itemOf(platform_id, x)); items.forEach((i) => record(platform_id, i));
      return { platform_id, items, ...(items.some(isPartial) ? { error: error('OBSERVATION_PARTIAL') } : {}) };
    }
    if (!url) return { platform_id, lesson_id, items: [], error: error('OBSERVATION_BLOCKED') };
    if (state.works.missing.has(url)) return { platform_id, lesson_id, items: [{ url, title: null, lesson_id, observation: Object.fromEntries(FIELDS.map((f) => [f, { state: 'not_applicable', observed_at: now }])) }], error: error('TARGET_NOT_FOUND') };
    const found = all.find((x) => x.url === url);
    if (code || !found) { record(platform_id, { url, lesson_id }, code ?? 'OBSERVATION_UNKNOWN'); return { platform_id, lesson_id, items: [], error: error(code ?? 'OBSERVATION_UNKNOWN') }; }
    const item = { ...itemOf(platform_id, found), lesson_id }; record(platform_id, item); return { platform_id, lesson_id, items: [item] };
  }
  function bring({ platform_id, url, lesson_id }) {
    if (state.works.importErrors.has(url)) return { platform_id, url, lesson_id, result: 'not_reached', error: error('IMPORT_EVIDENCE_UNAVAILABLE') };
    const { title } = state.works.listings[platform_id].find((x) => x.url === url); const row = { platform_id, url, content: { lesson: { title } } };
    let l = state.lessons.find((x) => x.lesson_id === lesson_id);
    if (!l) { l = { lesson_id: crypto.randomUUID(), draft: null, latest: null, applied: null, materials: [], observations: [] }; state.lessons.push(l); }
    l.applied = [...(l.applied ?? []), row]; return { platform_id, url, lesson_id: l.lesson_id, result: 'confirmed' };
  }
  return {
    W02({ body }) {
      if (new Set(body.targets.map((t) => `${t.platform_id} ${t.lesson_id}`)).size !== body.targets.length) throw new MockError('UNPROCESSABLE', '조회 대상이 중복됩니다.');
      const targets = body.targets.map((t) => {
        if (!state.platforms.some((p) => p.platform_id === t.platform_id)) throw new MockError('UNPROCESSABLE', '알 수 없는 플랫폼입니다.');
        if (t.lesson_id === undefined) return t;
        const l = state.lessons.find((x) => x.lesson_id === t.lesson_id); if (!l) throw new MockError('UNPROCESSABLE', '조회할 레슨 연결을 찾을 수 없습니다.');
        const links = linksOf(l, t.platform_id); if (links.length > 1) throw new MockError('UNPROCESSABLE', '정확한 외부 연결을 확인할 수 없습니다.');
        return { ...t, url: links[0]?.url };
      });
      return accept({ operation: 'READ', targets });
    },
    W04({ params, req }) {
      const w = state.works.rows.get(Number(params.work_id)); if (!w) throw new MockError('NOT_FOUND'); const { operation } = w; const { hold } = state.works; const message = '조회되었습니다.';
      if (!w.results && hold === 'login') return { message, data: { operation, status: 'interaction_required', interaction: { platform_id: w.targets[0].platform_id, url: `http://${req.headers.host}/viewer/mock-grant`, expires_at: w.expires ??= new Date(Date.now() + 80_000).toISOString() } } };
      if (!w.results && hold) return { message, data: { operation, status: hold } };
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

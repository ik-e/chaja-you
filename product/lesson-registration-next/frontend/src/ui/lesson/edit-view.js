import { identicalImportedDraft, linksFor, sameView, stable, saveDecision, viewOf, withSaved } from '../../core/draft-recovery.js';
import { platformName } from '../../core/lesson-list.js';
import { idsOf, targetState } from '../../core/work-targets.js';
import { readPrepared } from '../../core/preparation.js';
import { blankForm, fieldForPointer, hasLatestValue, readForm, toForm } from '../../core/lesson-schema.js';
import { button, linkButton, setButtonBusy } from '../button.js';
import { el } from '../dom.js';
import { optionList } from '../option-list.js';
import { openModal } from '../modal.js';
import { askConflict, askDeleteDraft, askDeleteLesson, askLeave, askOverwrite, askSource, askWhichLesson } from '../overlays/lesson.js';
import { askUnknown } from '../overlays/unknown.js';
import { createEditor } from './editor.js';

const EMPTY = { content: {}, links: [] };
const KINDS = { latest: '마지막으로 저장한 레슨', draft: '작성 중이던 레슨' };
const tidy = (view) => { const { content, links } = readForm(toForm(view.content), view.links); return { content, links }; };
const refused = (r) => (['CONFLICT', 'UNPROCESSABLE', 'NOT_FOUND', 'FILE_INTEGRITY_FAILED', 'PAYLOAD_TOO_LARGE', 'UNSUPPORTED_MEDIA_TYPE'].includes(r.code) ? `${r.message} 입력한 내용은 그대로 있습니다.` : r.code === 'CSRF_INVALID' ? '요청을 확인할 수 없어 저장하지 않았습니다. 새로고침하면 입력한 내용이 사라지니 필요한 내용을 복사해 둔 뒤 다시 로그인해 주세요.' : null);

/**
 * fix: 준비 검사에서 보완하러 왔을 때의 { path }(입력칸) 또는 { files: true }(사진 구역)
 * 레슨 하나의 편집과 저장. base는 마지막으로 읽은 서버의 모습이고 저장 직전에 다시 읽어 비교한다(D-4: 화면 비교).
 * 다시 읽기와 저장 사이의 짧은 틈은 화면만으로 막을 수 없다.
 */
export function createEditView({ api, toast, names, lesson, side, pending = [], lastWork = () => null, fix = null, onProgress, onTitle, onSaved, onDeleted, onNext }) {
  let base = lesson; let source = { kind: lesson ? 'latest' : 'new' }; let draftKnown = false;
  let form; let links; let editor = null; let start = EMPTY; let busy = false; let unknownCreate = null; let released = false;
  const title = el('h1'); const chips = el('div', { class: 'ui-row' }); const alertBox = el('div', { class: 'ui-slot' }); const banner = el('div', { class: 'ui-slot' }); const body = el('div', { class: 'ui-slot' }); const why = el('span', { class: 'ui-sub foot-note', id: 'save-why' });
  const loadButton = button('저장된 내용 가져오기', { grade: 'tertiary', onClick: chooseSource });
  const remove = button('레슨 삭제', { grade: 'danger-entry', onClick: () => deleteLesson() }); const draftButton = button('임시저장', { grade: 'tertiary', onClick: () => save('draft', draftButton) }); const saveButton = button('저장', { grade: 'secondary', onClick: () => save('latest', saveButton) }); const nextButton = button('저장하고 등록할 플랫폼 고르기', { grade: 'primary', onClick: next });
  const saves = [draftButton, saveButton, nextButton]; saves.forEach((b) => b.setAttribute('aria-describedby', why.id)); const footEnd = el('div', { class: 'ui-slot' });

  // ---------- 화면 ----------
  function say(tone, text, action) {
    if (!text) { alertBox.replaceChildren(); return; }
    const node = el('div', { class: `ui-alert ui-alert--${tone}`, role: 'alert', tabindex: -1 }, el('span', {}, text), action); alertBox.replaceChildren(node); node.focus({ preventScroll: true }); node.scrollIntoView({ block: 'center' });
  }
  const sourceName = (s) => (s.kind === 'applied' ? `${appliedName(s.index)}에 올린 레슨` : KINDS[s.kind] ?? '새 내용');
  /** 같은 플랫폼에 등록물이 여러 개면 주소까지 보여 정확히 고르게 한다. */
  function appliedName(i) { const a = base.applied[i]; const name = platformName(names, a.platform_id); return base.applied.filter((x) => x.platform_id === a.platform_id).length > 1 ? `${name}(${a.url})` : name; }
  const platforms = () => [...new Set((base?.applied ?? []).map((a) => platformName(names, a.platform_id)))].join(' · ');
  const current = () => editor.read();
  const needsSave = (now) => { const latest = base && viewOf(base, 'latest'); return !latest || !sameView(now, tidy(latest)); };
  const unsaved = () => { if (!editor || released) return false; const now = current(); return now.errors.size > 0 || !sameView(now, start); };
  const nameNow = () => (editor ? form.lesson.title : '') || [base?.latest, base?.draft, ...(base?.applied ?? []).map((a) => a.content)].map((c) => c?.lesson?.title).find(Boolean) || (base ? '(제목 없는 레슨)' : '새 레슨');

  function refresh() {
    title.textContent = nameNow(); onTitle(title.textContent); loadButton.hidden = !editor || !base; remove.hidden = !base;
    chips.replaceChildren(...[editor && ['accent', `편집 중: ${sourceName(source)}`], base?.draft && ['outline', '작성 중이던 레슨 있음'], base?.applied && ['outline', `올린 곳: ${platforms()}`]].filter(Boolean).map(([tone, text]) => el('span', { class: `ui-badge ui-badge--${tone}` }, text)));
    if (editor && why.parentElement !== footEnd) footEnd.append(why, ...saves);
    else if (!editor && footEnd.childNodes.length) footEnd.replaceChildren();
    if (!editor) { banner.replaceChildren(); return; }
    const now = current(); const blocked = editor.materials.blocked(); why.textContent = blocked ?? '';
    for (const b of saves) b.disabled = busy || Boolean(blocked);
    nextButton.textContent = `${needsSave(now) || now.errors.size > 0 ? '저장하고 ' : ''}${fix && !fix.beforeSelection ? '다시 준비' : '등록할 플랫폼 고르기'}`; side.syncAction(nextButton);
    const other = base?.draft && source.kind !== 'draft'; if (!other) banner.replaceChildren(); else if (!banner.firstChild) banner.append(el('div', { class: 'ui-alert ui-alert--warn' }, el('span', {}, '작성 중이던 레슨이 따로 있습니다. 임시저장하면 그 내용이 바뀝니다.'), el('div', { class: 'ui-row' }, button('이어서 작성하기', { grade: 'secondary', onClick: () => load({ kind: 'draft' }) }), button('작성 중이던 레슨 삭제', { grade: 'danger-entry', onClick: () => askDeleteDraft(deleteDraft) }))));
    onProgress(editor.progress());
  }
  const changed = () => { if (editor) refresh(); };
  function open(view) {
    editor?.materials.dispose(); start = view === EMPTY ? EMPTY : tidy(view); form = view === EMPTY ? blankForm() : toForm(view.content); links = structuredClone(view.links); editor = null;
    editor = createEditor({ form, links, api, toast, onChange: changed, onPreview: side.preview, onUnlink: () => side.clear() }); side.clear(); body.replaceChildren(...editor.elements); refresh();
  }
  function applyExternal(packet) {
    if (!base || base.lesson_id !== packet.lesson_id || !editor) return false;
    const exactLink = (base.applied ?? []).filter((a) => a.platform_id === packet.platform_id && a.url === packet.url);
    if (exactLink.length !== 1 || JSON.stringify(stable(base.latest)) !== JSON.stringify(stable(packet.latest_snapshot))) { say('warn', '상세 비교 뒤 저장 내용이나 외부 연결이 달라졌습니다. 외부값을 반영하지 않았습니다. 다시 상세 조회해 주세요.'); return false; }
    const changes = (packet.values ?? []).flatMap((choice) => choice.values ?? []);
    const allowed = new Set(['lesson.title', 'lesson.description', 'profile.activity_name', 'profile.summary', 'packages.0.title', 'packages.0.amount', 'packages.0.minutes', 'packages.0.purposes', 'packages.0.levels', 'packages.0.group_kind', 'packages.0.items', 'packages.0.stages']);
    if (changes.length === 0 || changes.some((change) => !allowed.has(change.path))) return false;
    // A package index cannot identify a different draft package safely.
    if (changes.some((change) => change.path.startsWith('packages.')) && base.draft && JSON.stringify(stable(base.draft.lesson?.packages)) !== JSON.stringify(stable(base.latest?.lesson?.packages))) { say('warn', '임시저장 상품과 저장된 상품이 달라 외부 상품값을 반영하지 않았습니다. 임시저장을 먼저 확인해 주세요.'); return false; }
    // Keep an existing draft as the base and change only the explicitly selected fields.
    if (base.draft && source.kind !== 'draft') load({ kind: 'draft' });
    for (const { path, value } of changes) {
      if (path === 'lesson.title' || path === 'lesson.description' || path === 'profile.activity_name' || path === 'profile.summary') {
        const [section, key] = path.split('.'); form[section][key] = value;
      } else if (path === 'packages.0.group_kind') {
        const pkg = form.packages[0];
        if (value === 'private') Object.assign(pkg, { min: '1', max: '1', noMax: false });
        else if (value === 'small_group') Object.assign(pkg, { min: '2', max: '4', noMax: false });
        else if (value === 'big_group') Object.assign(pkg, { min: '5', max: '', noMax: true });
        else return false;
      } else {
        const [, , key] = path.split('.'); const pkg = form.packages[0];
        if (key === 'amount' || key === 'minutes') pkg[key] = Number(value).toLocaleString('ko-KR');
        else if (key === 'title') pkg.title = value;
        else if (key === 'purposes' || key === 'levels') pkg[key] = Array.isArray(value) ? [...value] : [value];
        else if (key === 'items' || key === 'stages') pkg[key] = structuredClone(value);
      }
    }
    editor.materials.dispose();
    editor = createEditor({ form, links, api, toast, onChange: changed, onPreview: side.preview, onUnlink: () => side.clear() });
    body.replaceChildren(...editor.elements); refresh();
    say('warn', `선택한 ${changes.length}개 외부값을 편집본에 반영했습니다. 아직 저장하지 않았습니다. 내용을 확인한 뒤 저장을 눌러 주세요.`);
    return true;
  }
  const viewFor = (s) => (s.kind === 'new' ? EMPTY : viewOf(base, s.kind, s.index) ?? EMPTY);
  /** 저장한 레슨이 없으면 다른 저장본을 대신 열지 않고 고르게 한다. */
  function openChoice() {
    editor?.materials.dispose(); editor = null; const groups = sources(); const [first] = groups[0].options; const name = (v) => JSON.parse(v).kind === 'draft' ? '이어서 작성하기' : `${sourceName(JSON.parse(v))} 가져오기`;
    const pick = button(name(first.value), { grade: 'primary', onClick: () => load(JSON.parse(list.value)) }); const list = optionList({ label: '가져올 내용', groups, value: first.value, onPick: (v) => { pick.textContent = name(v); } });
    body.replaceChildren(el('div', { class: 'ui-alert ui-alert--warn' }, el('span', {}, base.draft ? '작성 중인 레슨이 있습니다. 이어서 작성하기를 눌러 임시저장한 내용을 불러오세요.' : '아직 저장한 레슨이 없습니다. 아래 내용을 가져와 이어서 작성하세요.')), list.element, el('div', { class: 'choice-actions' }, pick, button('빈 칸에 새로 작성', { grade: 'secondary', onClick: () => { source = { kind: 'new' }; open(EMPTY); editor.focusField('lesson.title'); } })), el('p', { class: 'ui-sub' }, '다른 내용을 자동으로 보여 주지 않습니다.')); refresh();
  }
  /** pending: 등록을 요청했지만 올라갔는지 아직 모르는 플랫폼 번호. 확인 전에는 가져올 수 없다. */
  function sources() {
    const here = (s) => Boolean(editor) && s.kind === source.kind && s.index === source.index; const row = (s, note) => ({ value: JSON.stringify(s), title: sourceName(s), note: here(s) ? '지금 편집 중인 내용이에요.' : note, here: here(s) });
    const mine = [base.latest && row({ kind: 'latest' }, '‘저장’을 눌렀을 때의 내용이에요. 플랫폼에 올릴 때 씁니다.'), base.draft && row({ kind: 'draft' }, '‘임시저장’을 눌렀을 때의 내용이에요.')].filter(Boolean);
    const sent = (base.applied ?? []).map((a, index) => row({ kind: 'applied', index }, `${platformName(names, a.platform_id)}에 올라간 것으로 확인된 내용이에요. 제목만 있을 수 있어요.`));
    const waiting = pending.filter((id) => !base.applied?.some((a) => a.platform_id === id)).map((id) => ({ value: `pending-${id}`, title: `${platformName(names, id)} 등록 확인 중`, note: '올라갔는지 확인되면 가져올 수 있어요.', disabled: true }));
    return [{ title: '내가 작성한 내용', note: '내가 차자유에서 쓰거나 저장한 레슨을 가져옵니다.', options: mine }, { title: '플랫폼에 올린 내용', note: '플랫폼에 실제로 올라간 것으로 확인된 레슨을 가져옵니다.', options: [...sent, ...waiting] }].filter((g) => g.options.length > 0);
  }
  function chooseSource() { const groups = sources(); const open = groups.flatMap((g) => g.options).filter((o) => !o.disabled); askSource({ groups, value: (open.find((o) => !o.here) ?? open[0]).value, onPick: (v) => load(JSON.parse(v)) }); }
  function load(next, { sure = false } = {}) {
    if (!sure && (unsaved() || editor?.materials.blocked())) { askLeave({ verb: '가져오기', onDiscard: () => load(next, { sure: true }), onSave: next.kind === 'draft' || editor.materials.blocked() ? null : async () => { if (await save('draft', draftButton)) load(next, { sure: true }); } }); return; }
    source = next; draftKnown = next.kind === 'draft'; say(); banner.replaceChildren(); open(viewFor(next)); toast.show(`${sourceName(next)}을 가져왔습니다. 아직 저장하지 않았습니다.`); title.focus({ preventScroll: true });
  }

  // ---------- 저장 ----------
  function lock(on, by) { busy = on; if (by) setButtonBusy(by, on); for (const b of [loadButton, remove]) b.disabled = on; if (editor) refresh(); }
  function done(kind, sent, { quiet = false } = {}) {
    base = withSaved(base, kind, sent); source = { kind }; if (kind === 'draft') draftKnown = true; start = tidy(sent); editor.materials.markSaved(sent.links); say(); banner.replaceChildren(); changed(); side.clear(); onSaved(base);
    if (!quiet) toast.show(kind === 'draft' ? '임시저장했습니다.' : '차자유에 저장했습니다. 플랫폼에는 아직 반영되지 않았습니다.', 'ok'); return true;
  }
  /** 저장이 확인된 때만 true. ack: 비교나 덮어쓰기를 이미 확인함 */
  async function save(kind, by, { ack = false } = {}) {
    if (busy || editor.materials.blocked()) return false; say();
    const { content, links: sentLinks, errors } = current(); const sent = { content, links: sentLinks };
    if (errors.size > 0) { say('error', `고칠 칸이 ${errors.size}개 있어 저장하지 않았습니다.`); editor.showErrors(errors); return false; }
    // 서버는 완전히 빈 내용을 저장본이 없는 것으로 본다.
    if (kind === 'latest' ? !hasLatestValue(content) : Object.keys(content).length === 0) { say('error', '적은 내용이 없습니다. 한 칸 이상 적으면 저장할 수 있습니다.'); return false; }
    if (unknownCreate) { askCreated(); return false; }
    lock(true, by);
    try { return await (base ? update(kind, by, sent, ack) : create(kind, by, sent)); } finally { lock(false, by); }
  }
  function failed(r, retry) { const text = refused(r); say('error', text ?? '저장하지 못했습니다. 입력한 내용은 그대로 있습니다.', !text && button('다시 시도', { grade: 'tertiary', onClick: retry })); return false; }
  async function update(kind, by, sent, ack) {
    const read = await api.call('L03', { params: { lesson_id: base.lesson_id } });
    if (!read.ok) { if (read.code === 'NOT_FOUND') say('error', '이 레슨은 다른 곳에서 삭제되어 저장할 수 없습니다. 입력한 내용은 화면에 그대로 있습니다.'); else say('error', '서버에 저장된 내용을 확인하지 못해 저장하지 않았습니다. 입력한 내용은 그대로 있습니다.', button('다시 시도', { grade: 'tertiary', onClick: () => save(kind, by, { ack }) })); return false; }
    const now = read.data; const again = () => save(kind, by, { ack: true });
    const step = saveDecision({ kind, base, now, mine: sent, draftKnown: draftKnown || ack });
    if (step === 'saved') { base = now; return done(kind, sent); }
    if (step === 'conflict') return ask((settle) => askConflict({ mine: sent, theirs: viewOf(now, kind), onMine: () => { base = now; draftKnown ||= kind === 'draft'; settle(again); }, onTheirs: () => { base = now; settle(() => { load({ kind }, { sure: true }); return false; }); } }));
    if (step === 'overwrite') return ask((settle) => askOverwrite(() => settle(again)));
    base = now; const r = await api.call(kind === 'draft' ? 'L04' : 'L05', { params: { lesson_id: base.lesson_id }, body: { content: sent.content, materials: linksFor(sent.links, kind) } });
    if (r.ok) return done(kind, sent); if (r.effect === 'none') return failed(r, again);
    sayUnknown(() => checkSaved(kind, sent, r)); checkSaved(kind, sent, r); return false;
  }
  /** 창에서 고른 뒤 이어 간다. 고르지 않고 닫으면 저장하지 않은 것이다. */
  function ask(openWith) { return new Promise((resolve) => { let go = () => false; const modal = openWith((f) => { go = f; }); modal.element.addEventListener('close', () => { setTimeout(async () => { lock(false); resolve(await go()); }); }); }); }
  const sayUnknown = (onClick) => say('error', '저장됐는지 확인하지 못했습니다. 입력한 내용은 그대로 있습니다. 현재 상태를 확인해 주세요.', button('현재 상태 확인', { grade: 'tertiary', onClick }));
  const checkFailed = (modal) => modal.setBusy(false, '현재 상태도 확인하지 못했습니다. 잠시 후 다시 확인해 주세요.', { error: true });
  function checkSaved(kind, sent, response) {
    askUnknown({ response, onCheck: async (modal) => {
      modal.setBusy(true, '서버에 저장된 내용을 확인하고 있습니다.'); const read = await api.call('L03', { params: { lesson_id: base.lesson_id } });
      if (!read.ok) { checkFailed(modal); return; } modal.setBusy(false); modal.close('done'); const theirs = viewOf(read.data, kind);
      if (sameView(theirs, sent)) { base = read.data; done(kind, sent); } else if (sameView(theirs, viewOf(base, kind))) say('error', '저장되지 않은 것을 확인했습니다. 입력한 내용은 그대로 있습니다. 다시 저장해 주세요.');
      else say('error', '서버의 내용이 다른 내용으로 바뀌어 있습니다. 다시 저장하면 두 내용을 비교해 고를 수 있습니다.');
    } });
  }
  async function create(kind, by, sent) {
    // 응답을 못 받으면 이 목록과 비교해 새로 생긴 레슨을 찾는다. 그래서 목록을 못 읽으면 보내지 않는다.
    const list = await api.call('L02'); if (!list.ok) return failed(list, () => save(kind, by));
    const r = await api.call('L01', { body: { snapshot_type: kind, content: sent.content, materials: linksFor(sent.links, kind) } });
    if (r.ok) return adopt(blank(r.data.lesson_id), kind, sent); if (r.effect === 'none') return failed(r, () => save(kind, by));
    unknownCreate = { before: new Set(list.data.map((l) => l.lesson_id)), kind, sent, response: r }; sayUnknown(askCreated); askCreated(); return false;
  }
  const blank = (id) => ({ lesson_id: id, draft: null, latest: null, applied: null, materials: [], observations: [] });
  function adopt(lessonNow, kind, sent) { unknownCreate = null; base = lessonNow; return done(kind, sent); }
  function askCreated() {
    const { before, kind, sent, response } = unknownCreate;
    askUnknown({ response, onCheck: async (modal) => {
      modal.setBusy(true, '새로 생긴 레슨이 있는지 확인하고 있습니다.'); const list = await api.call('L02'); const fresh = list.ok ? list.data.filter((l) => !before.has(l.lesson_id)) : []; const reads = await Promise.all(fresh.map((l) => api.call('L03', { params: { lesson_id: l.lesson_id } })));
      if (!list.ok || reads.some((x) => !x.ok)) { checkFailed(modal); return; } modal.setBusy(false); modal.close('done');
      if (reads.length === 0) { unknownCreate = null; say('error', '새로 생긴 레슨이 없습니다. 저장되지 않은 것으로 보입니다. 입력한 내용은 그대로 있습니다. 다시 저장해 주세요.'); return; }
      if (reads.length === 1 && sameView(viewOf(reads[0].data, kind), sent)) { adopt(reads[0].data, kind, sent); return; }
      askWhichLesson({ options: fresh.map((l) => ({ value: l.lesson_id, title: l.title ?? '(제목 없는 레슨)', note: `…${l.lesson_id.slice(-6)}` })), onNone: () => { unknownCreate = null; say('error', '저장되지 않은 것으로 보고 입력한 내용을 그대로 두었습니다. 다시 저장해 주세요.'); },
        onPick: (id) => { const got = reads.find((x) => x.data.lesson_id === id).data; if (sameView(viewOf(got, kind), sent)) { adopt(got, kind, sent); return; } unknownCreate = null; base = got; source = { kind: 'new' }; draftKnown = false; say('warn', '고른 레슨에 이어서 편집합니다. 저장하면 서버의 내용과 비교합니다.'); start = EMPTY; changed(); onSaved(base); } });
    } });
  }
  const enterPlatforms = () => { released = true; onNext(base.lesson_id); };
  // Advisory only: W01 reuses the actual stored latest + platform reference; its preparation_id is
  // deliberately discarded. The selected targets must be prepared again before approval.
  async function precheck() {
    const id = base.lesson_id;
    const fetched = await api.call('L03', { params: { lesson_id: id } });
    if (!fetched.ok) return { unavailable: true, rows: [] };
    const actual = fetched.data;
    if (!actual.latest || !sameView(viewOf(actual, 'latest'), viewOf(base, 'latest'))) return { changed: true, rows: [] };
    const list = await api.call('P01');
    if (!list.ok) return { unavailable: true, rows: [] };
    const groups = new Map();
    for (const platform of list.data) {
      const operation = (actual.applied ?? []).some((a) => a.platform_id === platform.platform_id) ? 'UPDATE' : 'CREATE';
      if (!targetState(operation, platform, actual).can) continue;
      if (!groups.has(operation)) groups.set(operation, []);
      groups.get(operation).push({ lesson_id: id, platform_id: platform.platform_id, name: platform.name });
    }
    const rows = [];
    for (const [operation, targets] of groups) {
      const r = await api.call('W01', { body: { operation, targets: targets.map(idsOf) } });
      for (const t of targets) {
        const result = r.ok && r.data.targets?.find((x) => x.lesson_id === id && x.platform_id === t.platform_id);
        rows.push({ name: t.name, operation, result: result || null });
      }
    }
    return { rows, unavailable: rows.length > 0 && rows.every(({result}) => !result) };
  }
  function displayPrecheck({ rows, unavailable }) {
    const problems = rows.filter(({ result }) => !result?.executable || readPrepared(result, 'CREATE').state !== 'ready');
    if (!unavailable && problems.length === 0) { enterPlatforms(); return; }
    // W01 lesson_path is a provenance path, not necessarily the specific editor control.
    // The Kmong curriculum rule names the parent packages pointer; resolve it by the rule/label.
    function focusFor(path, label, fieldId) {
      if (/대표 이미지|썸네일|메인 이미지/.test(label ?? '')) return ['material:cover_image'];
      if (/상세 이미지/.test(label ?? '')) return ['material:detail_image'];
      if (!path) return [];
      const curriculum = fieldId === 'KMONG-P08.5-F04' || /커리큘럼/.test(label ?? '');
      if (fieldId === 'PROMPIE-P18-F06') return form.packages.flatMap((_, i) => [`packages.${i}.min`, `packages.${i}.max`]);
      const packagePath = /\/lesson\/packages(?:\[\]|\/\d+)?(?:\/|$)/.test(path);
      if (curriculum && packagePath && !/\/curriculum\//.test(path)) {
        const index = path.match(/\/packages\/(\d+)/);
        return index ? [`packages.${index[1]}.items`] : form.packages.map((_, i) => `packages.${i}.items`);
      }
      if (path.includes('/packages[]') && form.packages.length > 1) {
        return form.packages.map((_, i) => fieldForPointer(path.replace('/packages[]', '/packages/' + i).replace(/\[\]$/, ''))).filter(Boolean);
      }
      const exact = path.replace('/packages[]', '/packages/0').replace(/\[\]$/, '');
      const field = fieldForPointer(exact);
      return field ? [field] : [];
    }
    const hints = {
      'KMONG-P08.5-F03': '/latest/lesson/packages[]/preparations',
      'KMONG-P08.2-F01': '/latest/lesson/description',
      'KMONG-P08.2-F07': '/latest/lesson/packages[]/preparations[]',
      'PROMPIE-P18-F02': '/latest/lesson/packages[]/participants/purposes',
      'PROMPIE-P18-F03': '/latest/lesson/packages[]/participants/levels',
      'PROMPIE-P18-F06': '/latest/lesson/packages[]/participants',
      'PROMPIE-P18-F08': '/latest/lesson/packages[]/pricing/amount',
    };
    const fieldGuidance = {
      'PROMPIE-P18-F06': '모집 형태는 저장된 수강 인원으로 확인합니다. 현재 확인된 범위는 1:1 또는 2~4명입니다.',
      'PROMPIE-P18-F08': '회당 레슨비용은 저장된 금액을 사용합니다. 1:1 수강 인원과 회당 금액을 각각 확인해 주세요.',
    };
    const common = new Map();
    const specific = new Map();
    function add(name, row, path, fieldId, detail = '') {
      const fields = focusFor(path, row.label, fieldId);
      const label = row.label;
      if (fields.length) {
        const key = JSON.stringify(fields);
        const entry = common.get(key) ?? { label, fields, names: new Set(), details: new Set() };
        entry.names.add(name); if (detail) entry.details.add(detail);
        common.set(key, entry);
      } else {
        const group = specific.get(name) ?? new Map();
        group.set(label, detail || group.get(label) || '');
        specific.set(name, group);
      }
    }
    for (const { name, result } of problems) {
      const missing = (result?.missing ?? []).filter((m) => m.required);
      const supplements = result?.supplement_fields ?? [];
      for (const m of missing) add(name, m, m.lesson_path ?? hints[m.field_id], m.field_id, fieldGuidance[m.field_id] ?? '');
      for (const f of supplements) {
        if (!missing.some((m) => (m.field_id && m.field_id === f.field_id) || m.label === f.label))
          add(name, f, hints[f.field_id], f.field_id);
      }
      const reported = [...missing, ...supplements];
      for (const error of result?.errors ?? []) {
        const row = reported.find((x) => x.field_id && x.field_id === error.field_id);
        if (row) {
          // Keep specific constraint messages on their corresponding row; duplicate missing labels are not a second task.
          const detail = fieldGuidance[error.field_id]
            ? fieldGuidance[error.field_id]
              : [row.label, row.label + ' 입력이 필요합니다.'].includes(error.message) ? '' : error.message;
          add(name, row, row.lesson_path ?? error.lesson_path ?? hints[row.field_id], row.field_id, detail);
        } else if (!reported.some(({label}) => error.message === label || error.message === label + ' 입력이 필요합니다.')) {
          add(name, { label: error.message }, error.lesson_path, error.field_id);
        }
      }
      if (!result || (!missing.length && !supplements.length && !result.errors.length))
        add(name, { label: result ? '선택 후 이 플랫폼에서 준비 완료할 수 없습니다.' : '준비 검사를 마치지 못했습니다.' }, null, null);
    }
    let modal;
    const actionLabel = (label, field) => field === 'lesson.keywords' || /키워드/.test(label) ? '키워드 입력' : /커리큘럼/.test(label) ? '커리큘럼 추가' : /이미지/.test(label) ? '이미지 추가' : label + ' 입력';
    const item = (row) => el('li', {}, el('strong', {}, row.label), el('span', { class: 'ui-sub' }, ' · ' + [...row.names].join(' · ')),
      row.details.size > 0 && el('ul', {class:'ui-sub'}, [...row.details].map((detail) => el('li', {}, detail))),
      ...row.fields.map((field) => {
        const index = field.match(/^packages\.(\d+)\./)?.[1];
        const suffix = row.fields.length > 1 && index !== undefined ? ` (${form.packages[Number(index)]?.title || '상품 ' + (Number(index) + 1)})` : '';
        return button(actionLabel(row.label, field) + suffix, { grade: 'tertiary', onClick: () => { modal.close('done'); if (field.startsWith('material:')) { const p = body.querySelector('[data-material-purpose="' + field.slice(9) + '"]'); if (p) { for (let n=p;n;n=n.parentElement) if (n.tagName==='DETAILS') n.open=true; const control=p.querySelector('button'); control?.focus(); control?.scrollIntoView({block:'center'}); } } else editor.focusField(field); } });
      }));
    const extra = [...specific].map(([name, group]) => el('details', {}, el('summary', {}, `${name}을 고른 뒤 입력·확인하기 (${group.size}개)`),
      el('ul', { class: 'ui-list' }, [...group].map(([label, detail]) => el('li', {}, label, detail && el('span', { class: 'ui-sub' }, detail))))));
    modal = openModal({ title: '등록 전 입력 확인', size: 'lg', focusCancel: true,
      body: [el('p', {}, '저장된 최신본의 사전 점검 결과입니다. 입력을 보완하거나 그대로 플랫폼을 고를 수 있습니다.'),
        unavailable && el('p', { class: 'ui-alert ui-alert--warn' }, '사전 점검 결과를 받지 못했습니다. 플랫폼 선택 후 다시 준비 검사할 수 있습니다.'),
        common.size > 0 && el('div', {}, el('h3', {}, '지금 레슨에서 보완하기'), el('ul', { class: 'ui-list' }, [...common.values()].map(item))),
        extra.length > 0 && el('div', {}, extra),
        rows.some((r) => r.result?.executable) && el('p', { class:'ui-sub' }, '현재 준비 가능: ' + rows.filter((r) => r.result?.executable).map((r) => r.name).join(' · ')),
        el('p', { class: 'ui-sub' }, '이 점검은 외부 플랫폼에 접속하거나 변경하지 않습니다. 선택 후 최신 기준으로 준비 검사를 다시 수행합니다.')],
      actions: [{ label: '레슨 보완하기', grade: 'secondary', cancel: true }, { label: '플랫폼 고르기', grade: 'primary', onClick: (m) => { m.close('done'); enterPlatforms(); } }] });
  }
  async function next() {
    if (busy) return;
    if ((needsSave(current()) || current().errors.size > 0) && !await save('latest', nextButton)) return;
    if (fix) { enterPlatforms(); return; }
    lock(true, nextButton);
    let result;
    try { result = await precheck(); }
    catch { result = { unavailable: true, rows: [] }; }
    finally { lock(false, nextButton); }
    if (!body.isConnected) return;
    if (result.changed || needsSave(current()) || current().errors.size > 0) {
      say('warn', '점검 중 레슨 내용이 변경되었습니다. 최신 내용을 다시 저장하거나 가져온 뒤 플랫폼을 골라 주세요.'); return;
    }
    displayPrecheck(result);
  }

  // ---------- 삭제 ----------
  /** 진행 중인 업무 때문에 거절됐을 수 있다. 이 탭이 아는 업무가 있으면 그 화면으로 가는 길을 함께 보인다. */
  function refusedByWork(modal, r) { const id = lastWork(base.lesson_id); modal.setBusy(false, r.message, { error: true, action: id === null ? null : linkButton('업무 진행 상태 보기', { grade: 'link', href: `#/works/${id}` }) }); }
  function deleteLesson(reason) {
    askDeleteLesson({ title: nameNow(), platforms: platforms(), reason, kinds: [base.latest && '저장한 레슨', base.draft && '작성 중이던 레슨', base.applied && '플랫폼에 올린 내용'].filter(Boolean), onConfirm: async (modal) => {
      modal.setBusy(true, '삭제하고 있습니다.'); const r = await api.call('L06', { params: { lesson_id: base.lesson_id } });
      if (!r.ok && r.effect === 'none' && r.code !== 'NOT_FOUND') { if (r.code === 'CONFLICT') refusedByWork(modal, r); else modal.setBusy(false, '삭제하지 못했습니다. 잠시 후 다시 시도해 주세요.', { error: true }); return; }
      modal.setBusy(false); modal.close('done'); if (r.ok || r.code === 'NOT_FOUND') { finishDelete(); return; }
      askUnknown({ response: r, onCheck: async (m) => { m.setBusy(true, '레슨이 남아 있는지 확인하고 있습니다.'); const read = await api.call('L03', { params: { lesson_id: base.lesson_id } }); if (!read.ok && read.code !== 'NOT_FOUND') { checkFailed(m); return; } m.setBusy(false); m.close('done'); if (read.ok) say('error', '삭제되지 않은 것을 확인했습니다. 필요하면 다시 삭제해 주세요.'); else finishDelete(); } });
    } });
  }
  function finishDelete() { released = true; toast.show('레슨을 삭제했습니다.', 'ok'); onDeleted(); }
  async function deleteDraft(modal) {
    modal.setBusy(true, '삭제하고 있습니다.'); const r = await api.call('L07', { params: { lesson_id: base.lesson_id } });
    if (!r.ok && r.effect === 'none') { const only = r.code === 'CONFLICT' && !base.latest && !base.applied; if (r.code === 'CONFLICT' && !only) refusedByWork(modal, r); else modal.setBusy(false, only ? '' : '삭제하지 못했습니다. 잠시 후 다시 시도해 주세요.', { error: true }); if (only) { modal.close('done'); deleteLesson('작성 중이던 내용만 있는 레슨입니다. 이 내용을 지우려면 레슨 전체를 삭제해야 합니다.'); } return; }
    modal.setBusy(false); modal.close('done'); if (r.ok) { draftGone(); return; }
    askUnknown({ response: r, onCheck: async (m) => { m.setBusy(true, '작성 중이던 레슨이 남아 있는지 확인하고 있습니다.'); const read = await api.call('L03', { params: { lesson_id: base.lesson_id } }); if (!read.ok) { checkFailed(m); return; } m.setBusy(false); m.close('done'); if (read.data.draft) say('error', '삭제되지 않은 것을 확인했습니다. 필요하면 다시 삭제해 주세요.'); else draftGone(); } });
  }
  function draftGone() { base = { ...base, draft: null, materials: base.materials.map((m) => ({ ...m, targets: m.targets.filter((t) => !t.startsWith('/draft/')) })) }; draftKnown = false; toast.show('작성 중이던 레슨을 삭제했습니다.', 'ok'); changed(); onSaved(base); }

  title.tabIndex = -1;
  if (identicalImportedDraft(lesson)) { source = { kind: 'draft' }; draftKnown = true; open(viewFor(source)); }
  else if (lesson && !lesson.latest) openChoice(); else open(viewFor(source));
  return {
    main: [el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true' }, 'write'), el('div', { class: 'ui-row page-head__line' }, title, el('span', { class: 'ui-push' }), loadButton), el('p', {}, '플랫폼에 올린 내용은 여기서 저장해도 바뀌지 않습니다. 플랫폼 반영은 준비 검사와 승인을 거칩니다.')), chips, alertBox, banner, body],
    footStart: [remove], footEnd: [footEnd], next: () => nextButton.click(),
    /** 화면이 붙은 뒤 보완할 곳을 연다. 가리키는 칸이 없으면 레슨만 보인다. */
    showFix() { if (!fix || !editor) return; const field = fix.path && fieldForPointer(fix.path); if (fix.files) editor.openFiles(); else if (field) editor.focusField(field); },
    applyExternal,
    goTo: (m) => editor.focusField(fieldForPointer(m.targets[0])), unlink: (m) => { editor.materials.unlink(m); side.clear(m); },
    /** null: 떠나도 됨, busy: 저장 중, unsaved: 먼저 물어야 함 */
    guard: () => (busy ? 'busy' : unsaved() || editor?.materials.blocked() && !released ? 'unsaved' : null),
    leave(go) { const out = () => { released = true; go(); }; askLeave({ onDiscard: out, onSave: editor.materials.blocked() ? null : async () => { if (await save('draft', draftButton)) out(); } }); },
    dispose: () => editor?.materials.dispose(),
  };
}

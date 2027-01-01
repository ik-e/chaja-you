import { identicalImportedDraft, linksFor, sameView, stable, saveDecision, viewOf, withSaved } from '../../core/draft-recovery.js';
import { platformName } from '../../core/lesson-list.js';
import { blankForm, fieldForPointer, hasLatestValue, readForm, toForm } from '../../core/lesson-schema.js';
import { button, linkButton, setButtonBusy } from '../button.js';
import { el } from '../dom.js';
import { askConflict, askDeleteLesson, askLeave, askOverwrite, askRestore, askSource, askWhichLesson } from '../overlays/lesson.js';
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
export function createEditView({ api, toast, names, lesson, side, lastWork = () => null, fix = null, initialOperation = null, onProgress, onTitle, onSaved, onDeleted, onNext }) {
  // Only controls specifically presented as profile fields express profile
  // update intent. Quote title, price or lesson description alone do not.
  const profileValues = content => [content?.profile?.activity_name??'',content?.profile?.summary??content?.profile?.headline??'',content?.profile?.description??''];
  const initialProfile = JSON.stringify(profileValues(lesson?.latest));
  let base = lesson; let source = { kind: lesson ? 'latest' : 'new' }; let draftKnown = false;
  let form; let links; let editor = null; let start = EMPTY; let busy = false; let unknownCreate = null; let released = false;
  const title = el('h1'); const alertBox = el('div', { class: 'ui-slot' }); const body = el('div', { class: 'ui-slot' }); const why = el('span', { class: 'ui-sub foot-note', id: 'save-why' });
  const draftLoad=button('임시저장본 불러오기',{grade:'tertiary',onClick:()=>load({kind:'draft'})});
  const appliedLoad=button('반영본 불러오기',{grade:'tertiary',onClick:()=>chooseSource('applied')});
  const remove = button('내부 레슨 삭제', { grade: 'danger-entry', onClick: () => deleteLesson() }); const draftButton = button('임시저장', { grade: 'tertiary', onClick: () => save('draft', draftButton) }); const saveButton = button('저장', { grade: 'secondary', onClick: () => save('latest', saveButton) }); const nextButton = button('플랫폼 선택', { grade: 'primary', onClick: () => next() });
  const externalRemove = button('외부 등록물 삭제', { grade: 'danger-entry', onClick: () => { if (busy || !base) return; const leave = () => { released=true; onNext(base.lesson_id,'DELETE'); }; if (unsaved() || editor?.materials.blocked()) askLeave({onDiscard:leave,onSave:editor?.materials.blocked()?null:async()=>{if(await save('draft',draftButton))leave();}}); else leave(); } });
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
    title.textContent = nameNow(); onTitle(title.textContent); draftLoad.hidden=!base?.draft;appliedLoad.hidden=!(base?.applied?.length); remove.hidden = !base; externalRemove.hidden = !(base?.applied?.length); externalRemove.disabled = busy;
    if (editor && why.parentElement !== footEnd) footEnd.append(why, ...saves);
    else if (!editor && footEnd.childNodes.length) footEnd.replaceChildren();
    if (!editor) return;
    const blocked = editor.materials.blocked(); why.textContent = blocked ?? '';
    for (const b of saves) b.disabled = busy || Boolean(blocked);
    nextButton.textContent=fix&&!fix.beforeSelection?'다시 준비':'플랫폼 선택';
    side.syncAction(nextButton);
    onProgress(editor.progress());
  }
  const changed = () => { if (editor) refresh(); };
  function open(view) {
    editor?.materials.dispose(); start = view === EMPTY ? EMPTY : tidy(view); form = view === EMPTY ? blankForm() : toForm(view.content); links = structuredClone(view.links); editor = null;
    editor = createEditor({ form, links, api, toast, onChange: changed, onPreview: side.preview, onUnlink: () => side.clear(), foldEmptyPackage: view === EMPTY && Boolean(base?.draft && !base?.latest) }); side.clear(); body.replaceChildren(...editor.elements); refresh();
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
  function chooseSource(kind) {
    const options=(base?.applied??[]).map((a,index)=>({value:JSON.stringify({kind,index}),title:appliedName(index),note:'플랫폼 반영이 확인된 내용'}));
    if(options.length===1){load(JSON.parse(options[0].value));return;}
    if(options.length>1)askSource({groups:[{title:'반영본 선택',options}],value:options[0].value,onPick:v=>load(JSON.parse(v))});
  }
  function load(next,{sure=false}={}) {
    if(!sure&&(unsaved()||editor?.materials.blocked())){askRestore(()=>load(next,{sure:true}));return;}
    source=next;draftKnown=next.kind==='draft';say();open(viewFor(next));toast.show(`${sourceName(next)}을 불러왔습니다. 아직 저장하지 않았습니다.`);title.focus({preventScroll:true});
  }

  // ---------- 저장 ----------
  function lock(on, by) { busy = on; if (by) setButtonBusy(by, on); for (const b of [draftLoad,appliedLoad,remove,externalRemove]) b.disabled = on; if (editor) refresh(); }
  function done(kind, sent, { quiet = false } = {}) {
    base = withSaved(base, kind, sent); source = { kind }; if (kind === 'draft') draftKnown = true; start = tidy(sent); editor.materials.markSaved(sent.links); say(); changed(); side.clear(); onSaved(base);
    if (!quiet) toast.show(kind === 'draft' ? '임시저장했습니다.' : '올리오에 저장했습니다. 플랫폼에는 아직 반영되지 않았습니다.', 'ok'); return true;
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
  let nextOperation = initialOperation;
  const enterPlatforms = () => { released = true; onNext(base.lesson_id, nextOperation, {profileChanged:JSON.stringify(profileValues(base.latest))!==initialProfile}); };
  async function next(operation = initialOperation, by = nextButton) {
    if (busy) return;
    nextOperation = ['CREATE','UPDATE'].includes(operation) ? operation : initialOperation;
    if ((needsSave(current()) || current().errors.size > 0) && !await save('latest', by)) return;
    if (body.isConnected) enterPlatforms();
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
  title.tabIndex = -1;
  if (identicalImportedDraft(lesson)) { source = { kind: 'draft' }; draftKnown = true; open(viewFor(source)); }
  else if(lesson&&!lesson.latest){source={kind:'new'};open(EMPTY);}else open(viewFor(source));
  return {
    main: [el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true', hidden:true }, 'write'), el('div', { class: 'ui-row page-head__line' }, title, el('span', { class: 'ui-push' }), draftLoad, appliedLoad), el('p', {}, '저장은 올리오에만 반영됩니다.')), alertBox, body],
    footStart: [remove, externalRemove], footEnd: [footEnd], next: () => nextButton.click(),
    /** 화면이 붙은 뒤 보완할 곳을 연다. 가리키는 칸이 없으면 레슨만 보인다. */
    showFix() {
      if (!fix || !editor) return;
      const field=fix.field??(/커리큘럼/.test(fix.label??'')?`packages.${fix.path?.match(/\/packages\/(\d+)/)?.[1]??0}.items`:fix.path&&fieldForPointer(fix.path));
      const material=field?.startsWith('material:')?field.slice(9):/대표 이미지|썸네일|메인 이미지/.test(fix.label??'')?'cover_image':/상세 이미지/.test(fix.label??'')?'detail_image':null;
      if(material){const panel=body.querySelector(`[data-material-purpose="${material}"]`);if(panel){for(let n=panel;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;const control=panel.querySelector('button');control?.focus();control?.scrollIntoView({block:'center'});return;}}
      if(fix.files)editor.openFiles();else if(field){
        const node=[...body.querySelectorAll('[data-field]')].find(n=>n.dataset.field===field);
        if(node&&fix.label&&!node.querySelector('.platform-field-hint')){
          const hint=el('p',{class:'ui-sub platform-field-hint',role:'status'},fix.label);
          node.append(hint);
          node.addEventListener('input',()=>hint.remove(),{once:true});
          node.addEventListener('change',()=>hint.remove(),{once:true});
        }
        editor.focusField(field);
      }
    },
    applyExternal,
    goTo: (m) => editor.focusField(fieldForPointer(m.targets[0])), unlink: (m) => { editor.materials.unlink(m); side.clear(m); },
    /** null: 떠나도 됨, busy: 저장 중, unsaved: 먼저 물어야 함 */
    guard: () => (busy ? 'busy' : unsaved() || editor?.materials.blocked() && !released ? 'unsaved' : null),
    leave(go) { const out = () => { released = true; go(); }; askLeave({ onDiscard: out, onSave: editor.materials.blocked() ? null : async () => { if (await save('draft', draftButton)) out(); } }); },
    dispose: () => editor?.materials.dispose(),
  };
}

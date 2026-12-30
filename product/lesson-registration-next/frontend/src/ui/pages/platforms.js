import { canPriceOnly, KMONG_PRICE_FIELD } from '../../core/work-targets.js';
import { readView } from '../../core/import-validator.js';
import { accessFailure, accessFailureView, readSupportLock } from '../../core/lookup-failure.js';
import { titleOf } from '../../core/lesson-list.js';
import { forgetLookup, keepLookup, readLookups } from '../../core/lookups.js';
import { clock } from '../../core/observation.js';
import { groupListings, lastChecked, lookupTargets, omittedListings, platformState } from '../../core/platform-list.js';
import { watchWork } from '../../core/work-state.js';
import { button, linkButton, setButtonBusy } from '../button.js';
import { el } from '../dom.js';
import { guideContent } from '../guide.js';
import { createLogin } from '../overlays/login.js';
import { comparePlatformDetail } from '../../core/platform-detail.js';
import { detailComparison } from '../platform/detail-comparison.js';
import { askUnknown } from '../overlays/unknown.js';
import { askRegistrationLessons } from '../overlays/work.js';
import { createPanel } from '../panels.js';
import { listingCard } from '../platform/listings.js';
import { createResults, importReport } from '../platform/results.js';
import { createWaiting } from '../platform/waiting.js';
import { createShell } from '../shell.js';
import { skeletonCards } from '../skeleton.js';

const LIVE = { accepted: true, running: true };
const readLocked = readSupportLock;
const TARGET_KIND = {'크몽':'서비스', '숨고':'고수 공개 프로필', '프람피':'커리큘럼', '힙합플레이야':'홍보 게시글', '힙합LE':'레슨 게시글', '뮬':'레슨 게시글'};
const targetKind = (platform) => TARGET_KIND[platform.name] ?? '등록물';
/** 여러 번 눌러도 다시 받아도 답이 바뀌지 않는 거절. 이때만 앞의 요청이 접수되지 않았다고 말할 수 있다. */
const REFUSED = ['CONFLICT', 'UNPROCESSABLE', 'NOT_FOUND'];
const startingLookups = new WeakMap();
const pageTitle = (name) => `${name} · 차자유 레슨`;
const header = (name) => el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true' }, 'platform'), name);

/** SCR-030. platformId가 없으면 목록 주소다. 넓은 화면에서는 첫 플랫폼을 함께 보이고, 좁은 화면에서는 목록만 보인다. 플랫폼 선택은 탐색만 한다. 명시적 조회 요청도 인증 상태가 미확인이면 본문에서 먼저 요청한다. */
export async function platformsPage({ api, store, platformId, lessons, failed = false, lookNow = false, detailTarget = null, onRetry, startWork, lookAt, onDetailObserved, onApplyExternal }) {
  const trouble = (text, more = {}) => ({ ...createShell({ current: 'platforms', main: [header(el('h1', {}, '플랫폼')), el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, text), more.retry !== false && button('다시 조회', { grade: 'tertiary', onClick: onRetry }))], ...more }), title: pageTitle('플랫폼') });
  if (failed) return trouble('레슨 목록을 불러오지 못했습니다. 저장한 레슨과 연결은 그대로 있습니다.');
  /** 연결은 L03에만 있으므로 플랫폼에 올린 내용이 있는 레슨만 읽는다. */
  async function readLinks(rows) {
    const reads = await Promise.all(rows.filter((l) => l.snapshots.includes('applied')).map(async (l) => ({ id: l.lesson_id, r: await api.call('L03', { params: { lesson_id: l.lesson_id } }) })));
    return { lessons: rows, groups: groupListings(reads.filter((x) => x.r.ok).map((x) => x.r.data)), unread: new Set(reads.filter((x) => !x.r.ok && x.r.code !== 'NOT_FOUND').map((x) => x.id)) };
  }
  const [known, links] = await Promise.all([api.call('P01'), readLinks(lessons)]); let data = links;
  if (!known.ok) return trouble('플랫폼 목록을 불러오지 못했습니다. 연결한 등록물은 그대로 있습니다.');
  const platforms = known.data; const lookups = readLookups(store);
  const platform = platformId === null ? platforms.find((p) => lookups.has(p.platform_id)) ?? platforms[0] : platforms.find((p) => p.platform_id === platformId);

  let looked = null; const rows = el('div', { class: 'platform-list' });
  const listingsOf = (id) => data.groups.get(id) ?? [];
  // Lookup history is tab-scoped and cleared with the account session. Unlike
  // a linked lesson's cached observation, this records complete W02 outcomes.
  const historyKey = (pid) => 'cju.lookup-history.' + pid;
  const historyOf = (pid) => {
    try { return JSON.parse(store.getItem(historyKey(pid)) ?? 'null') ?? {}; }
    catch { return {}; }
  };
  function rememberHistory(pid, state) {
    const history = historyOf(pid);
    store.remember(historyKey(pid), JSON.stringify({ ...history, ...state }));
  }
  function stateOf(p) {
    const history = historyOf(p.platform_id);
    const authRequired = store.getItem('cju.lookup-auth.'+p.platform_id)==='required';
    const recent = history.status === 'success' || history.status === 'partial' ? history.last : null;
    const base = platformState(listingsOf(p.platform_id), { looked: p === platform && looked ? looked : recent, failedAt: history.status === 'failed' ? history.at : null });
    const last = history.last?.at ?? lastChecked(listingsOf(p.platform_id));
    const timestamp = last ? '마지막 확인 ' + clock(last) : '';
    if (readLocked(p)) return {kind:'before', label:p.operations.READ==='unsupported' ? '조회 미지원' : '조회 지원 미확인', line:timestamp};
    const access = accessFailureView(history.accessFailure);
    if (access) return {kind:'check',label:access.label,line:timestamp};
    if (authRequired) return {kind:'check', label:'로그인 필요', line:timestamp};
    if (history.status === 'failed') return {kind:'check', label:'조회 실패', line:timestamp};
    if (history.status === 'partial') return {kind:'check', label:history.last?.omitted ? '일부 등록물 미확인' : '일부 조회 실패', line:timestamp};
    if (base.kind === 'check') return {kind:'check',label:base.label ?? '확인 필요',line:base.line};
    if (base.kind === 'ok') return {kind:'ok',label:'등록 확인됨',line:timestamp || base.line};
    if (base.kind === 'empty') return {kind:'empty',label:'조회 결과 등록물 없음',line:timestamp || base.line};
    return {kind:'before',label:'아직 조회하지 않음',line:base.line};
  }
  function drawList() {
    const states = platforms.map((p) => ({ p, ...stateOf(p) }));
    rows.replaceChildren(...states.map(({ p, kind, label, line }) => {
      const mine = p === platform; const needsLogin = label === '로그인 필요';
      const activate = (event) => {
        if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || readLocked(p)) return;
        event.preventDefault();
        if (!mine || platformId === null) { lookAt(p.platform_id); return; }
        // 같은 플랫폼을 선택해도 원격 브라우저를 자동으로 시작하지 않는다.
        if (watch) watch.check();
      };
      return el('div', { class: 'list-item platform-item', 'data-kind': kind, 'data-auth-required': needsLogin ? 'true' : null },
        el('a', { href: `#/platforms/${p.platform_id}`, 'aria-current': mine ? 'page' : null, on: { click: activate } }, p.name),
        el('b', { class: 'platform-item__state', title: line }, label), line && el('small', { class: 'ui-sub platform-item__history' }, line));
    }));
  }
  const left = createPanel({ side: 'left', title: '플랫폼 목록', count: platforms.length, content: rows }); const back = { href: '#/platforms', label: '플랫폼 목록으로' };
  if (!platform) { drawList(); return trouble(platforms.length > 0 ? '이 플랫폼을 찾을 수 없습니다. 목록에서 다른 플랫폼을 골라 주세요.' : '아직 쓸 수 있는 플랫폼이 없습니다.', { left, back, retry: false }); }

  const id = platform.platform_id; const { name } = platform;
  const authKey = (pid) => 'cju.lookup-auth.'+pid;
  const authNeeded = (pid) => store.getItem(authKey(pid)) === 'required';
  const authConfirmed = (pid) => store.getItem(authKey(pid)) === 'confirmed';
  const markAuth = (pid, needed) => store.remember(authKey(pid), needed ? 'required' : 'confirmed');
  const clearAccessFailure = () => rememberHistory(id, {accessFailure:null});
  function rememberAccessFailure(error, scope) {
    const failure = accessFailure(error, scope);
    if (!failure) return null;
    // A failed access check proves neither login-required nor an authenticated session.
    store.forget(authKey(id));
    rememberHistory(id,{accessFailure:failure});
    return accessFailureView(failure);
  }
  const currentAccessFailure = () => accessFailureView(historyOf(id).accessFailure);
  const retryWaiting = () => (currentAccessFailure()?.wait ?? 0) > 0;
  let watch = null; let gone = false; let titles = new Map(); let footer = null; let retryTimer = null;
  const heading = el('h1', { tabindex: -1 }, name); const lead = el('p', { role: 'status' }); const stage = el('div', { class: 'platform-stage' }); const cards = el('div', { class: 'platform-stage' });
  const footNote = el('span', { class: 'ui-sub foot-note' }); const footEnd = el('div', { class: 'ui-slot' }); const guide = el('div', { class: 'ui-slot' });
  const sheetButton = button('', { grade: 'primary', onClick: () => footEnd.querySelector('.ui-btn--primary')?.click() });
  const right = createPanel({ side: 'right', title: '이 화면 가이드', content: guide, sheetAction: () => sheetButton });

  /** 화면의 한 상태를 그린다. 누른 버튼이 잠기거나 사라져 초점이 갈 곳을 잃으면 제목으로 옮긴다. */
  function draw({ text, note = '', content = [], buttons, guideId = 'platforms', withCards = true }) {
    lead.textContent = text; const actions=buttons.filter(Boolean); const sticky=authConfirmed(id) && actions.length>0;
    footNote.textContent = sticky ? note : ''; stage.replaceChildren(...content, ...(!sticky && note ? [el('p',{class:'ui-sub'},note)] : []), ...(!sticky && actions.length ? [el('div',{class:'platform-login-actions',role:'group','aria-label':'플랫폼 요청'},actions)] : []));
    footEnd.replaceChildren(...(sticky ? actions : [])); if (footer) footer.hidden=!sticky; cards.hidden = !withCards; guide.replaceChildren(...guideContent(guideId)); syncRetryButtons(); syncSheet();
    if (document.activeElement === document.body) heading.focus({ preventScroll: true });
  }
  function syncSheet() { const main = footEnd.querySelector('.ui-btn--primary'); sheetButton.hidden = !main; if (main) { sheetButton.textContent = main.textContent; sheetButton.disabled = main.disabled || main.tagName === 'A'; sheetButton.hidden = main.tagName === 'A'; } }
  function exactDetail(row) {
    return typeof row.lessonId === "string" && Boolean(lookupTargets(id, listingsOf(id), row.lessonId));
  }
  function syncRetryButtons() {
    if (retryTimer !== null) clearTimeout(retryTimer);
    retryTimer = null;
    const wait = currentAccessFailure()?.wait ?? 0;
    for (const root of [stage, footEnd]) for (const b of root.querySelectorAll('[data-lookup-action]')) {
      if (b.getAttribute('aria-busy') !== 'true') b.disabled = Boolean(locked) || wait > 0;
    }
    if (wait > 0) retryTimer = setTimeout(() => {
      if (!gone) { syncRetryButtons(); syncSheet(); }
    }, wait + 10);
  }
  function readActionButton(label, grade, lessonId = null) {
    const b = button(label, { grade, disabled:Boolean(locked) || retryWaiting(), onClick:() => look(b,lessonId) });
    b.setAttribute('data-lookup-action','');
    return b;
  }
  const detailButton = (label, lessonId) => readActionButton(label, 'primary', lessonId);
  function drawCards() {
    const mine = listingsOf(id); const start = (operation, x) => () => startWork({ operation, platform_id: id, lesson_id: x.lessonId });
    const startPrice=(x)=>()=>startWork({operation:'UPDATE',platform_id:id,lesson_id:x.lessonId,update_fields:[KMONG_PRICE_FIELD]});
    cards.replaceChildren(...[data.unread.size > 0 && el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, `레슨 ${data.unread.size}개의 연결 정보를 읽지 못했습니다. 아래 목록에 빠진 등록물이 있을 수 있습니다.`), button('다시 불러오기', { grade: 'tertiary', onClick: onRetry })), ...mine.map((x) => listingCard(x, { platformName: name, ...(authConfirmed(id) ? { onUpdate: start('UPDATE', x), onPriceUpdate:exactDetail(x)&&canPriceOnly(platform,x.url,x.observation)?startPrice(x):null, onDelete: start('DELETE', x), onDetail: exactDetail(x) ? (event) => look(event.currentTarget, x.lessonId) : null } : {}) }))].filter(Boolean)); drawList();
  }
  /** 업무가 끝나면 서버에 기록된 상태로 카드를 바꾼다. 읽지 못하면 보던 값을 그대로 둔다. */
  async function refresh() { const next = await api.call('L02'); if (!next.ok) return; const fresh = await readLinks(next.data); if (gone) return; data = fresh; drawCards(); }

  const alertBox = (text, more, tone = 'error') => el('div', { class: `ui-alert ui-alert--${tone}`, role: tone === 'error' ? 'alert' : null }, el('span', {}, text, more && el('span', { class: 'ui-sub alert-more' }, more)));
  const register = (grade) => (platform.operations.CREATE === 'supported' || platform.qa_enabled) && button('레슨 등록', { grade, onClick: () => askRegistrationLessons({ options: data.lessons.map((l) => ({ value: l.lesson_id, title: titleOf(l), disabled: !l.snapshots.includes('latest'), note: l.snapshots.includes('latest') ? '저장됨' : '먼저 레슨을 저장해 주세요' })), onPick: (lesson_ids) => startWork({ operation: 'CREATE', platform_id: id, lesson_ids }) }) });
  const locked = readLocked(platform);
  const lookButton = (label, grade = 'primary') => readActionButton(label, grade);

  // ---------- 저장된 정보 ----------
  function showSaved() {
    looked = null; const mine = listingsOf(id); const at = lastChecked(mine);
    const authenticated=authConfirmed(id); const history=historyOf(id); const access=currentAccessFailure();
    if (locked || access) {
      draw({text:locked ?? name+' '+access.label, note:mine.length > 0 ? '이전에 확인한 정보와 연결을 그대로 둡니다.' : '',
        content:access ? [alertBox(access.message,access.note,'warn')] : [],
        buttons:[lookButton(locked ? '등록물 조회' : '다시 조회')]});
      drawCards();
      return;
    }
    draw({ text: authNeeded(id) ? name+' 마지막 조회에서 로그인이 필요했습니다.' : history.status==='failed' ? '마지막 조회에 실패했습니다. 이전에 확인한 정보는 그대로 둡니다.' : history.status==='partial' ? '마지막 조회에서 일부를 확인하지 못했습니다.' : history.last ? '마지막 조회 결과는 저장된 정보입니다. 현재 상태는 다시 조회해 확인할 수 있습니다.' : mine.length > 0 ? '목록 조회와 개별 등록물 상세 확인은 별도로 진행합니다.' : '아직 이 플랫폼을 조회하지 않았습니다.', note: locked ?? (mine.length > 0 ? `저장된 정보입니다. ${at ? `마지막 확인 ${clock(at)}` : '아직 상태를 조회하지 않았습니다.'}` : ''),
      content: [...(mine.length>0 ? [] : [el('p', { class: 'ui-card' }, '등록물을 조회하면 이 플랫폼에 올린 레슨을 확인하고 차자유로 가져올 수 있습니다.')]), ...(!authenticated&&!locked ? [el('p',{class:'ui-sub platform-login-hint'},authNeeded(id)?'로그인 화면은 발급되지 않았습니다. 다시 조회를 눌러 인증 상태를 확인해 주세요.':'로그인 상태가 확인되지 않았습니다. 로그인 요청을 누르면 현재 인증 여부를 확인합니다.')] : [])],
      buttons: authenticated ? [register('secondary'),lookButton('등록물 조회')] : [lookButton(['failed', 'login'].includes(history.status) ? '다시 조회' : '로그인 요청')] });
    drawCards();
  }
  async function closeLookup() { forgetLookup(store, id); titles = new Map(); showSaved(); await refresh(); if (!gone) showSaved(); }

  // ---------- 조회 ----------
  /** 목록 조회와 상세 조회는 별개 업무다. 목록 누락은 삭제의 증거가 아니다. */
  async function look(by, lessonId = null) {
    if (!by || by.disabled || gone || locked || retryWaiting()) return;
    const starting = startingLookups.get(store);
    if (starting !== undefined) { if (starting !== id) showBusy(starting,'접수 확인 중인 조회'); return; }
    startingLookups.set(store, id); setButtonBusy(by, true);
    try {
      // One account browser can service one interactive work at a time. W04
      // is a status read only. Never issue another W02 while a known work is live.
      for (const [other, kept] of readLookups(store)) {
        if (kept.op === 'IMPORT' && kept.id === null) {
          if (other !== id) { if (!gone) showBusy(other, '접수 여부를 확인해야 하는 불러오기'); }
          else if (!gone) showUnknown(kept, { ask: false });
          return;
        }
        const got = await api.call('W04', { params: { work_id: kept.id } });
        if (gone) return;
        if (got.ok && ['accepted','running','interaction_required'].includes(got.data.status)) {
          if (other === id) follow(kept);
          else showBusy(other, got.data.status === 'interaction_required' ? '로그인 대기 중인 조회' : '진행 중인 조회');
          return;
        }
        if (!got.ok && got.code !== 'NOT_FOUND' && other !== id) {
          showBusy(other,'상태 확인이 필요한 조회'); return;
        }
      }
      const targets = lookupTargets(id, listingsOf(id), lessonId);
      if (!targets) {
        if (!gone) showFailure('정확한 외부 연결을 찾지 못했습니다. 연결된 등록물을 먼저 확인해 주세요.', null, lessonId);
        return;
      }
      if (gone || locked || retryWaiting()) return;
      const r = await api.call('W02', { body: { targets } });
      if (r.ok) { const lookup = { op: 'READ', id: r.data.work_id, ...(lessonId ? { detailTarget: lessonId, detailUrl:listingsOf(id).find(x=>x.lessonId===lessonId)?.url } : {}) }; keepLookup(store, id, lookup); if (!gone) follow(lookup); return; }
      if (REFUSED.includes(r.code)) await refresh(); // 다른 곳에서 지운 레슨이 섞여 있으면 새로 읽어야 다음 조회가 받아들여진다.
      if (!gone) showFailure(r.effect === 'unknown' ? '조회가 시작됐는지 확인하지 못했습니다. 이전에 확인한 내용은 그대로 둡니다.' : '조회를 시작하지 못했습니다. 이전에 확인한 내용은 그대로 둡니다.', REFUSED.includes(r.code) || r.code === 'CSRF_INVALID' ? r.message : null, lessonId);
    } finally { startingLookups.delete(store); if (!gone && by.isConnected) { setButtonBusy(by, false); syncRetryButtons(); } }
  }
  function showBusy(other, reason) {
    const otherName = platforms.find((p) => p.platform_id === other)?.name ?? '다른 플랫폼';
    looked = null;
    draw({ text: '이전 조회를 먼저 확인해 주세요.', content:[alertBox(`${otherName}의 ${reason}가 있습니다. 사용자당 브라우저 하나를 사용하므로 완료 후 이 플랫폼을 조회할 수 있습니다.`,null,'warn')],
      buttons:[linkButton(`${otherName} 조회 보기`,{grade:'secondary',href:`#/platforms/${other}`}),lookButton(authConfirmed(id)?'다시 조회':'로그인 요청')] });
    drawList();
  }
  function showAccessFailure(error, scope) {
    const access = rememberAccessFailure(error,scope);
    if (!access) return false;
    if (scope === 'list') rememberHistory(id,{status:'failed',at:new Date().toISOString()});
    return true;
  }
  function showFailure(text, more, lessonId = null) {
    if (lessonId) { forgetLookup(store,id); draw({text:'상세 확인을 끝내지 못했습니다.',content:[alertBox(text,more)],buttons:[button('연결된 등록물 보기',{grade:'secondary',onClick:closeLookup}),detailButton('상세 다시 확인',lessonId)]}); return; }
    forgetLookup(store, id); looked = null; rememberHistory(id, {status:'failed',at:new Date().toISOString()});
    draw({ text: '조회를 끝내지 못했습니다.', content: [alertBox(text, more)], buttons: [listingsOf(id).length > 0 ? button('이전 확인 내용 보기', { grade: 'secondary', onClick: closeLookup }) : authConfirmed(id) && register('secondary'), lookButton('다시 조회')] }); drawList();
  }
  /** 접수된 업무를 끝까지 지켜본다. 화면을 떠나면 확인만 멈추고 업무는 서버에서 계속된다. */
  function follow(lookup, message = null) {
    watch?.stop(); const reading = lookup.op === 'READ'; const what = reading ? '조회' : '불러오기'; const waiting = createWaiting(what); let shown = null;
    const doing = reading ? (lookup.detailTarget ? '등록물 상세 정보를 확인하고 있습니다.' : '등록물을 조회하고 있습니다.') : '선택한 등록물을 가져오고 있습니다.';
    const check = button('지금 상태 확인', { grade: 'secondary', onClick: async () => { setButtonBusy(check, true); await watch?.check(); setButtonBusy(check, false); } });
    const requestCancel = async () => {
      const r = await api.call('W02_CANCEL',{params:{work_id:lookup.id}});
      if (!gone) await watch?.check();
      return r;
    };
    const cancel = button('로그인 취소',{grade:'secondary',onClick:async()=>{setButtonBusy(cancel,true); const r=await requestCancel(); if(!r.ok && !gone) waiting.element.append(alertBox('취소 여부를 확인하지 못했습니다. 지금 상태를 확인해 주세요.')); setButtonBusy(cancel,false);}});
    const login = createLogin({ note: '로그인해도 등록이나 수정이 승인되지는 않습니다.', onCheck: () => watch?.check(), onCancel: reading ? requestCancel : undefined });
    /** 새 결과가 들어올 자리. 이전에 확인한 카드는 그 아래에 그대로 둔다. */
    const place = () => [el('p', { class: 'ui-sub' }, `조회가 끝나면 새 결과가 여기에 표시됩니다.${listingsOf(id).length > 0 ? ' 그 아래는 이전에 확인한 내용입니다.' : ''}`), skeletonCards(2)];
    const show = (key, text, buttons, bar, coming = false, center = false) => { waiting.show(...bar); if (shown === key) return; shown = key; draw({ text, content: [waiting.element, ...(center ? [el('div', {class:'platform-login-actions',role:'group','aria-label':'로그인 요청'}, buttons)] : []), ...(coming && reading ? place() : [])], buttons: center ? [] : buttons, guideId: reading ? 'platforms' : 'results' }); };
    show('running', doing, [check], [null], true); drawList();
    const job = watchWork({ call: api.call, workId: lookup.id, onChange({ phase, paused, interaction, work }) {
      // A transient 503 or lost response is not proof that a granted login is finished.
      if (!['lost', 'settling'].includes(phase)) login.sync(phase === 'login' ? interaction : null, name);
      if (phase === 'ended' || phase === 'gone') { waiting.stop(); watch = null; }
      if (phase === 'ended') { if (reading) { if (lookup.detailTarget) showDetailResults(lookup, work.results); else showResults(lookup.id, work.results, message); } else showImported(lookup, work.results); return; }
      if (phase === 'gone') { showFailure(`${what} 기록을 찾을 수 없습니다. 다시 조회해 주세요.`, null, lookup.detailTarget); return; }
      const stopped = paused ? ' 자동 확인을 멈췄습니다. 지금 상태 확인을 눌러 주세요.' : '';
      if (['lost', 'settling'].includes(phase) && login.active()) {
        show(`login-wait${paused}`, `${name} 로그인 상태를 확인하고 있습니다.${stopped}`, [login.button(name), reading && cancel, check].filter(Boolean), [login.expiresAt(), { moving: !paused }], false, true);
      }
      else if (LIVE[phase]) show('running', doing, [check], [null], true);
      else if (phase === 'login') { clearAccessFailure(); markAuth(id,true); rememberHistory(id,{status:'login',at:new Date().toISOString()}); drawCards(); show('login', `${name} 로그인이 필요합니다.`, [login.button(name), reading && cancel, check].filter(Boolean), [interaction.expires_at], false, true); drawList(); }
      else if (phase === 'settling') show(`settling${paused}`, `결과를 정리하고 있습니다.${stopped}`, [check], [null, { moving: !paused }], !paused);
      else show(`lost${paused}`, `지금 상태를 확인하지 못했습니다. ${what}는 계속되고 있을 수 있습니다.${stopped}`, [check], [null, { moving: !paused }], !paused);
    } });
    watch = { check: job.check, stop() { job.stop(); waiting.stop(); login.close(); } };
  }

  // ---------- 조회 결과와 불러오기 ----------
  async function showDetailResults(lookup, results) {
    const lessonId = lookup.detailTarget;
    const row = listingsOf(id).find((x) => x.lessonId === lessonId && (!lookup.detailUrl || x.url === lookup.detailUrl));
    const result = results.find((r) => r.platform_id === id && r.lesson_id === lessonId);
    const expectedUrl = lookup.detailUrl ?? row?.url;
    const item = expectedUrl && result?.items.find((i) => i.url === expectedUrl);
    const auth = result?.error?.code === 'EXTERNAL_AUTH_REQUIRED';
    const missing = result?.error?.code === 'TARGET_NOT_FOUND' && Boolean(item);
    if (auth) { clearAccessFailure(); markAuth(id, true); }
    else if (item && !result.error) { clearAccessFailure(); markAuth(id, false); }
    else if (!showAccessFailure(result?.error,'detail')) clearAccessFailure();
    const confirmed = Boolean(item && !result.error && result.read_status === 'confirmed');
    const content = [el('p', {class:'ui-sub'}, '선택한 등록물의 상세 조회 결과입니다. 플랫폼 전체 목록을 확인한 것은 아닙니다. 상세 조회 성공은 저장 레슨의 모든 값이 같거나 달라졌다는 뜻이 아닙니다.')];
    onDetailObserved?.({ lesson_id: lessonId, platform_id: id, url: expectedUrl, work_id: confirmed ? lookup.id : null });
    if (confirmed && result && row) {
      const latest = await api.call('L03', { params: { lesson_id: lessonId } });
      if (!gone && latest.ok) {
        const comparisons = comparePlatformDetail({ platformName: name, platformFields: item?.platform_fields ?? [], latest: latest.data, readStatus: result.read_status ?? 'unknown' });
        if (comparisons.length) content.push(detailComparison({ platformName: name, rows: comparisons, onApply: (values) => onApplyExternal?.({ lesson_id: lessonId, platform_id: id, url: expectedUrl, work_id: lookup.id, platform_name: name, latest_snapshot: latest.data.latest, values }) }));
      } else if (!gone) content.push(alertBox('차자유 저장값을 읽지 못해 상세 비교를 표시할 수 없습니다. 외부 조회 결과는 저장값에 반영되지 않았습니다.', null, 'warn'));
    }
    if (gone) return;
    if (row || item) content.push(listingCard(confirmed || missing ? {...row, url:expectedUrl, title: item.title ?? row?.title, observation:item.observation, missing} : row ?? {url:expectedUrl,title:item.title,observation:null}, {platformName:name, issue: missing ? '외부 플랫폼에서 이 등록물이 없음을 확인했습니다.' : confirmed ? null : '상세 확인에 실패했습니다. 이전 확인 내용입니다.'}));
    const access = accessFailure(result?.error,'detail') ? currentAccessFailure() : null;
    if (result?.error && !missing) content.push(alertBox(access?.message ?? result.error.message, access?.note ?? null, 'warn'));
    draw({text: access ? name+' '+access.label : auth ? name+' 로그인이 필요합니다.' : missing ? '선택한 등록물을 찾지 못했습니다.' : confirmed ? '상세 확인을 마쳤습니다.' : '상세 정보를 확인하지 못했습니다.', content, buttons:[button('연결된 등록물 보기',{grade:'secondary',onClick:closeLookup}), row && detailButton(auth ? '로그인 요청' : '상세 다시 확인', lessonId)], withCards:false});
    drawList(); refresh();
  }

  function showResults(source, results, message = null) {
    const { items, failure, partial } = readView(results, id);
    const needsAuth = results.some(r=>r.platform_id===id && r.error?.code==='EXTERNAL_AUTH_REQUIRED');
    if (failure && showAccessFailure(failure,'list')) {
      forgetLookup(store,id); looked=null; showSaved(); refresh(); return;
    }
    if(needsAuth){ clearAccessFailure(); markAuth(id,true); rememberHistory(id,{status:'login',at:new Date().toISOString()}); if(failure){ forgetLookup(store,id); looked=null; draw({text:name+' 로그인이 필요합니다.',content:[alertBox(failure.message,'이전에 확인한 내용은 그대로 둡니다. 로그인 화면이 발급된 상태는 아닙니다.','warn')],buttons:[listingsOf(id).length > 0 ? button('이전 확인 내용 보기',{grade:'secondary',onClick:closeLookup}) : false,lookButton('다시 조회')]}); drawList(); refresh(); return; } }
    else if(!failure) { clearAccessFailure(); markAuth(id,false); }
    if (failure) { clearAccessFailure(); showFailure('등록물을 확인하지 못했습니다. 이전에 확인한 내용은 그대로 둡니다.', failure.message); refresh(); return; }
    const mine = new Map(listingsOf(id).map((x) => [x.url, x]));
    const omitted = omittedListings(listingsOf(id), items);
    const omittedCards = omitted.length ? [el('h2', {}, '이번 목록에서 확인하지 못한 연결된 등록물'), el('p', {class:'ui-sub'}, '목록에 나오지 않은 것만으로 외부 등록물의 삭제를 판단하지 않습니다. 이전 확인 시각과 연결은 유지됩니다.'), ...omitted.map((x) => listingCard(x, {platformName:name, issue:'이전 확인 내용입니다. '+(lastChecked([x]) ? '마지막 확인 '+clock(lastChecked([x])) : '확인 기록 없음'), onDetail: authConfirmed(id) && exactDetail(x) ? (event) => look(event.currentTarget, x.lessonId) : null}))] : [];
    looked = { count: items.filter((i) => !i.missing).length, partial: partial || omitted.length > 0, omitted: omitted.length, at: lastChecked(items) ?? new Date().toISOString() };
    rememberHistory(id, {status:looked.partial ? 'partial' : 'success',at:looked.at,last:looked}); const nameOf = (i) => i.title ?? mine.get(i.url)?.title ?? null; titles = new Map(items.map((i) => [i.url, nameOf(i)]));
    const saved = button('연결된 등록물 보기', { grade: 'tertiary', onClick: closeLookup });
    const partly = partial && alertBox(needsAuth ? name+' 로그인이 필요한 대상이 있습니다. 다시 조회해 주세요.' : '등록물의 일부를 확인하지 못했습니다. 목록에 없는 등록물이 있을 수 있습니다.', null, 'warn');
    if (items.length === 0) { draw({ text: '방금 조회한 결과입니다.', content: [el('p', { class: 'ui-card' }, '이 플랫폼에서 등록물을 찾지 못했습니다. 방금 올린 등록물은 아직 표시되지 않았을 수 있습니다.'), ...omittedCards], withCards:false, buttons: authConfirmed(id) ? [register('secondary'),lookButton('다시 조회')] : [lookButton('다시 조회')] }); drawList(); refresh(); return; }

    let targets = null; const slot = el('div', { class: 'ui-slot' });
    const go = button('', { grade: 'primary', onClick: () => { if (targets) send(null); } });
    const lessonNames = new Map(data.lessons.map((l) => [l.lesson_id, titleOf(l)]));
    const again = lookButton('다시 조회', 'secondary');
    const table = createResults({ items, platformName:name, platformId: id, availability: platform.qa_enabled && platform.operations.IMPORT !== 'unsupported' ? 'supported' : platform.operations.IMPORT, nameOf, lessonName: (lessonId) => lessonNames.get(lessonId), savedFor: (url) => mine.get(url), onDetail: authConfirmed(id) ? (event, row) => { if (exactDetail(row)) look(event.currentTarget, row.lessonId); } : null, canDetail: exactDetail, onPriceUpdate:authConfirmed(id)?{can:(x)=>exactDetail(x)&&canPriceOnly(platform,x.url,x.observation),start:(lesson_id)=>startWork({operation:'UPDATE',platform_id:id,lesson_id,update_fields:[KMONG_PRICE_FIELD]})}:null, onUpdate: authConfirmed(id) ? (lesson_id) => startWork({ operation: 'UPDATE', platform_id:id, lesson_id }) : null, onDelete: authConfirmed(id) ? (lesson_id) => startWork({ operation: 'DELETE', platform_id:id, lesson_id }) : null, onChange(next) { targets = next.targets; go.textContent = next.count > 0 ? `선택한 ${next.count}건 불러오기` : '선택한 항목 불러오기'; go.disabled = !targets; syncSheet(); } });
    /** 기존 업무를 되찾을 수 있도록 보내기 전에 무엇을 보내는지 적어 둔다. */
    async function send(modal) {
      const lookup = { op: 'IMPORT', source, targets, id: null }; keepLookup(store, id, lookup); modal?.setBusy(true, '불러오기를 요청하고 있습니다.'); table.lock(true); again.disabled = true; setButtonBusy(go, true);
      const r = await api.call('I01', { body: { work_id: source, targets } }); if (r.ok) keepLookup(store, id, { ...lookup, id: r.data.work_id }); else if (r.effect === 'none') keepLookup(store, id, { op: 'READ', id: source });
      modal?.setBusy(false); modal?.close('done'); if (gone) return;
      if (r.ok) { follow({ ...lookup, id: r.data.work_id }); return; } if (r.effect === 'unknown') { showUnknown(lookup, { response: r, onRefused: (text) => { paint(); pickAgain(text); } }); return; }
      pickAgain(refusal(r));
    }
    function pickAgain(text) { table.lock(false); again.disabled = Boolean(locked) || retryWaiting(); setButtonBusy(go, false); go.focus(); slot.replaceChildren(alertBox(text)); }
    const at = lastChecked(items); const paint = () => draw({ text: `방금 조회한 결과입니다.${at ? ` ${clock(at)}` : ''}`, note: '제목과 플랫폼에서 확인할 수 있는 상세 정보를 불러옵니다. 원본 레슨에 없는 정보는 임의로 채우지 않습니다.', content: [slot, partly, el('div', { class: 'ui-row' }, saved), table.element, ...omittedCards].filter(Boolean), buttons: authConfirmed(id) ? [register('tertiary'), again, go] : [lookButton('로그인 요청')], guideId: 'results', withCards: false });
    if (message) slot.append(alertBox(message));
    if(!authConfirmed(id)) table.lock(true);
    paint(); drawList(); refresh();
  }
  const refusal = (r) => (REFUSED.includes(r.code) ? `${r.code === 'NOT_FOUND' ? '조회 기록이나 가져올 레슨을 찾을 수 없습니다.' : r.message} 다시 조회한 뒤 골라 주세요.` : r.code === 'CSRF_INVALID' ? r.message : '불러오지 못했습니다. 잠시 후 다시 시도해 주세요. 고른 내용은 그대로 있습니다.');

  /** 접수됐는지 모를 때. 새로 보내지 않고, 사용자가 누르면 같은 요청으로 기존 업무 번호를 찾는다. */
  function showUnknown(lookup, { response = { requestId: null }, onRefused = null, ask = true } = {}) {
    const open = () => askUnknown({ response, onCheck: async (modal) => {
      modal.setBusy(true, '접수된 불러오기가 있는지 확인하고 있습니다.'); const r = await api.call('I01', { body: { work_id: lookup.source, targets: lookup.targets } });
      if (!r.ok && !REFUSED.includes(r.code)) { modal.setBusy(false, r.code === 'CSRF_INVALID' ? r.message : '현재 상태도 확인하지 못했습니다. 잠시 후 다시 확인해 주세요.', { error: true }); return; }
      keepLookup(store, id, r.ok ? { ...lookup, id: r.data.work_id } : { op: 'READ', id: lookup.source }); modal.setBusy(false); modal.close('done'); if (gone) return;
      if (r.ok) { follow({ ...lookup, id: r.data.work_id }); return; }
      const text = `불러오기가 접수되지 않은 것을 확인했습니다. ${refusal(r)}`; if (onRefused) onRefused(text); else follow({ op: 'READ', id: lookup.source }, text);
    } });
    draw({ text: '불러오기 결과를 확인해야 합니다.', content: [alertBox('불러오기가 접수됐는지 확인하지 못했습니다. 두 번 처리되지 않도록 다시 보내지 않았습니다.')], buttons: [button('현재 상태 확인', { grade: 'primary', onClick: open })], guideId: 'results' }); if (ask) open();
  }
  async function showImported(lookup, results) {
    // 새로고침했으면 제목을 모르므로 바탕이 된 조회에서 다시 읽는다.
    if (lookup.targets.some((x) => !titles.has(x.url))) { const r = await api.call('W04', { params: { work_id: lookup.source } }); if (r.ok && r.data.status === 'ended') titles = new Map(r.data.results.flatMap((x) => x.items).map((i) => [i.url, i.title])); }
    if (gone) return; forgetLookup(store, id); looked = null; const done = results.filter((r) => r.result === 'confirmed'); if (results.some(r=>r.error?.code==='EXTERNAL_AUTH_REQUIRED')) markAuth(id,true); const all = done.length === results.length;
    const open = done.length === 1 ? linkButton('레슨 열기', { grade: 'primary', href: `#/lessons/${done[0].lesson_id}` }) : linkButton('레슨 목록 보기', { grade: 'primary', href: '#/lessons' });
    draw({ text: `${results.length}건 가운데 ${done.length}건을 가져왔습니다.`, note: done.length > 0 ? '불러온 레슨의 편집본을 열어 내용을 확인하고 부족한 값을 채워 주세요.' : '', guideId: 'results', withCards: false,
      content: [importReport(results.map((r) => ({ title: titles.get(r.url), target: lookup.targets.find((x) => x.url === r.url), result: r }))), !all && el('p', { class: 'ui-sub' }, '가져오지 못한 등록물은 다시 조회한 뒤 가져올 수 있습니다.'), el('div', { class: 'ui-row' }, button('연결된 등록물 보기', { grade: 'tertiary', onClick: closeLookup }))].filter(Boolean),
      buttons: done.length > 0 ? [lookButton('다시 조회', 'secondary'), open] : [register('secondary'), lookButton('다시 조회')] });
    await refresh();
  }

  const shell = createShell({ current: 'platforms', left, right, main: [header([heading, el('p',{class:'ui-sub'}, '조회 대상: '+targetKind(platform)), lead]), stage, cards], footStart: [footNote], footEnd: [footEnd], view: platformId === null ? 'list' : 'main', back: platformId === null ? null : back });
  footer=shell.element.querySelector('.app-foot'); drawCards(); const kept = lookups.get(id);
  if (kept?.op === 'IMPORT' && kept.id === null) showUnknown(kept, { ask: false });
  else if (kept?.op === 'IMPORT') follow(kept);
  else if (detailTarget && !locked) {
    showSaved(); const access=currentAccessFailure();
    const b = detailButton(access ? '상세 다시 확인' : authConfirmed(id) ? '상세 확인' : '로그인 요청', detailTarget);
    draw({text:access ? name+' '+access.label : '선택한 등록물의 상세 정보를 확인합니다.', content:access ? [alertBox(access.message,access.note,'warn')] : [], buttons:[b], withCards:true});
    if (lookNow && authConfirmed(id) && !access) look(b, detailTarget);
  }
  else if (lookNow && !locked && authConfirmed(id) && !currentAccessFailure()) { showSaved(); look(footEnd.querySelector('.ui-btn--primary')); }
  else if (kept) follow(kept);
  else showSaved();
  return { element: shell.element, title: pageTitle(name), dispose() { gone = true; watch?.stop(); if (retryTimer !== null) clearTimeout(retryTimer); } };
}

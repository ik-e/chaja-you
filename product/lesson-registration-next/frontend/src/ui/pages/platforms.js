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
import { openModal } from '../modal.js';
import { askUnknown } from '../overlays/unknown.js';
import { createPanel } from '../panels.js';
import { listingCard } from '../platform/listings.js';
import { createResults, importReport } from '../platform/results.js';
import { createWaiting } from '../platform/waiting.js';
import { createShell } from '../shell.js';
import { skeletonCards } from '../skeleton.js';

const LIVE = { accepted: true, running: true };
const readLocked = readSupportLock;
const TARGET_KIND = {'크몽':'서비스', '숨고':'고수 공개 프로필 및 자주 쓰는 견적', '프람피':'서비스 및 커리큘럼', '힙합플레이야':'홍보 게시글', '힙합LE':'레슨 게시글', '뮬':'레슨 게시글'};
const targetKind = (platform) => TARGET_KIND[platform.name] ?? '등록물';
/** 여러 번 눌러도 다시 받아도 답이 바뀌지 않는 거절. 이때만 앞의 요청이 접수되지 않았다고 말할 수 있다. */
const REFUSED = ['CONFLICT', 'UNPROCESSABLE', 'NOT_FOUND'];
const startingLookups = new WeakMap();
const pageTitle = (name) => `${name} · 올리오`;
const header = (name) => el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true', hidden:true }, 'platform'), name);

/** SCR-030. platformId가 없으면 목록 주소다. 넓은 화면에서는 첫 플랫폼을 함께 보이고, 좁은 화면에서는 목록만 보인다. 플랫폼 선택은 탐색만 한다. 명시적 조회 요청도 인증 상태가 미확인이면 본문에서 먼저 요청한다. */
export async function platformsPage({ api, store, platformId, lessons, failed = false, lookNow = false, detailTarget = null, onRetry, startWork, onMembershipPrepared, resumeMembershipWork, lookAt, onDetailObserved }) {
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
    if (readLocked(p)) return {kind:'before', label:Object.values(p.operations).every(x=>x==='unsupported')?'미지원':p.operations.READ==='unsupported'?'조회 미지원':'조회 지원 미확인', line:timestamp};
    const access = accessFailureView(history.accessFailure);
    if (access) return {kind:'check',label:access.label,line:timestamp};
    if (authRequired) return {kind:'check', label:'로그인 필요', line:timestamp};
    if (history.status === 'failed') return {kind:'check', label:'조회 실패', line:timestamp};
    if (history.status === 'partial') return {kind:'check', label:history.last?.omitted ? '일부 등록물 미확인' : history.last?.retainedAbsent ? '연결 상태 확인 필요' : '일부 조회 실패', line:timestamp};
    if (base.kind === 'check') return {kind:'check',label:base.label ?? '확인 필요',line:base.line};
    if (base.kind === 'ok') return {kind:'ok',label:'등록 확인됨',line:timestamp || base.line};
    if (base.kind === 'empty') return {kind:'empty',label:'조회 결과 등록물 없음',line:timestamp || base.line};
    return {kind:'before',label:'아직 조회하지 않음',line:base.line};
  }
  function drawList() {
    const focusedHref = rows.contains(document.activeElement) ? document.activeElement.closest('a')?.getAttribute('href') : null;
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
    if (focusedHref && document.activeElement === document.body) [...rows.querySelectorAll('a')].find(a=>a.getAttribute('href')===focusedHref)?.focus({preventScroll:true});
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
  let membershipWatch = null, membershipLogin = null, membershipBusy = false;
  const membershipKey='cju.prompie-membership.'+id;
  let watch = null; let gone = false; let titles = new Map(); let retryTimer = null; let activeResults = null;
  let drawVersion=0, showCached=false, cachedRead=null;
  const heading = el('h1', { tabindex: -1 }, name); const lead = el('p', { role: 'status' }); const stage = el('div', { class: 'platform-stage' }); const cards = el('div', { class: 'platform-stage' });
  const guide = el('div', { class: 'ui-slot' }); const footActions=el('div',{class:'ui-row'});
  const right = createPanel({ side: 'right', title: '이 화면 가이드', content: guide });

  /** 화면의 한 상태를 그린다. 누른 버튼이 잠기거나 사라져 초점이 갈 곳을 잃으면 제목으로 옮긴다. */
  function draw({ text, note = '', content = [], buttons, guideId = 'platforms', withCards = true, cached = false }) {
    drawVersion++; showCached=cached;
    lead.textContent = text; const allActions=buttons.filter(Boolean);
    const sticky=allActions.filter(b=>authConfirmed(id)&&b.hasAttribute('data-lookup-action')&&b.textContent==='다시 조회');
    const actions=allActions.filter(b=>!sticky.includes(b));
    footActions.replaceChildren(...sticky);
    const foot=footActions.closest('.app-foot');if(foot)foot.hidden=sticky.length===0;
    stage.replaceChildren(...(actions.length ? [el('div',{class:authConfirmed(id)?'platform-page-actions':'platform-login-actions',role:'group','aria-label':'플랫폼 요청'},actions)] : []),...content,...(note?[el('p',{class:'ui-sub'},note)]:[]));
    cards.hidden = !withCards; guide.replaceChildren(...guideContent(guideId)); syncRetryButtons();
    if (document.activeElement === document.body) heading.focus({ preventScroll: true });
  }
  function exactDetail(row) {
    return typeof row.lessonId === "string" && Boolean(lookupTargets(id, listingsOf(id), row.lessonId));
  }
  function syncRetryButtons() {
    if (retryTimer !== null) clearTimeout(retryTimer);
    retryTimer = null;
    const wait = currentAccessFailure()?.wait ?? 0;
    for (const root of [stage,footActions]) for (const b of root.querySelectorAll('[data-lookup-action]')) {
      if (b.getAttribute('aria-busy') !== 'true') b.disabled = Boolean(locked) || wait > 0 || Boolean(activeResults?.busy() && footActions.contains(b));
    }
    if (wait > 0) retryTimer = setTimeout(() => {
      if (!gone) { syncRetryButtons(); }
    }, wait + 10);
  }
  function readActionButton(label, grade, lessonId = null, allowLogin = false) {
    const b = button(label, { grade, disabled:Boolean(locked) || retryWaiting(), onClick:() => look(b,lessonId,null,allowLogin) });
    b.setAttribute('data-lookup-action','');
    return b;
  }
  const updateSupported = platform.operations.UPDATE==='supported' || (platform.qa_enabled && platform.operations.UPDATE!=='unsupported');
  const deleteSupported = platform.operations.DELETE==='supported' || (platform.qa_enabled && platform.operations.DELETE!=='unsupported');
  const beginUpdate = (event,row) => {if(exactDetail(row)) look(event.currentTarget,row.lessonId,'UPDATE');};
  const recheckMissing = (event,row) => {if(exactDetail(row)) look(event.currentTarget,row.lessonId,null);};
  const beginDelete = (row) => startWork({operation:'DELETE',platform_id:id,lesson_id:row.lessonId,target_url:row.url});
  function drawCards() {
    const mine = listingsOf(id);
    cards.replaceChildren(...[data.unread.size > 0 && el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, `레슨 ${data.unread.size}개의 연결 정보를 읽지 못했습니다. 아래 목록에 빠진 등록물이 있을 수 있습니다.`), button('다시 불러오기', { grade: 'tertiary', onClick: onRetry })),
      ...mine.map(x=>listingCard(x,{platformName:name,showActions:true,onUpdate:authConfirmed(id)&&updateSupported&&exactDetail(x)?(event)=>beginUpdate(event,x):null,onDelete:authConfirmed(id)&&deleteSupported&&exactDetail(x)?()=>beginDelete(x):null,onRecheck:authConfirmed(id)&&x.observation?.registration_status?.state==='absent'&&exactDetail(x)?event=>recheckMissing(event,x):null}))].filter(Boolean));
    drawList();
    if(showCached&&!cards.hidden) restoreCachedCards();
  }
  // W04 restores the last external inventory, not just linked lessons.
  // Only the work ID is kept in the account-scoped tab store.
  async function restoreCachedCards(){
    const source=historyOf(id).lastRead;
    if(!Number.isSafeInteger(source)||source<=0||locked||authNeeded(id))return;
    const version=drawVersion;
    if(cachedRead?.source!==source)cachedRead={source,promise:api.call('W04',{params:{work_id:source}})};
    const r=await cachedRead.promise;
    if(gone||version!==drawVersion||!showCached||cards.hidden)return;
    if(!r.ok||r.data.status!=='ended'){cachedRead=null;return;}
    const view=readView(r.data.results,id);
    if(view.failure||!r.data.results.some(x=>x.platform_id===id&&x.lesson_id===undefined&&x.read_status==='confirmed'&&!x.error))return;
    const links=listingsOf(id);
    const savedFor=url=>{const matches=links.filter(x=>x.url===url);return matches.length===1?matches[0]:undefined;};
    const items=view.items.map(x=>({...x,lesson_id:savedFor(x.url)?.lessonId??null}));
    const table=createResults({items,serviceGroups:view.serviceGroups,platformName:name,platformId:id,
      availability:platform.operations.IMPORT,nameOf:x=>x.title??savedFor(x.url)?.title,
      lessonName:lessonId=>{const row=data.lessons.find(l=>l.lesson_id===lessonId);return row?titleOf(row):null;},
      savedFor,canDetail:()=>false,cached:true,connectionUnknown:url=>data.unread.size>0||links.filter(x=>x.url===url).length>1});
    const previous=lastChecked(items)??historyOf(id).last?.at;
    cards.replaceChildren(el('p',{class:'ui-sub'},previous?'이전 외부 조회 결과 · '+clock(previous):'이전 외부 조회 결과'),
      items.length===0&&view.serviceGroups.length===0?el('p',{class:'ui-card'},'이전 조회에서 등록물을 찾지 못했습니다.'):table.element,
      ...omittedListings(links,items).map(x=>listingCard(x,{platformName:name,showActions:true,issue:'이전 연결 기록 · 현재 외부 상태 미확인'})));
  }
  /** 업무가 끝나면 서버에 기록된 상태로 카드를 바꾼다. 읽지 못하면 보던 값을 그대로 둔다. */
  async function refresh() { const next = await api.call('L02'); if (!next.ok) return false; const fresh = await readLinks(next.data); if (gone) return false; data = fresh; drawCards(); return true; }

  const alertBox = (text, more, tone = 'error') => el('div', { class: `ui-alert ui-alert--${tone}`, role: tone === 'error' ? 'alert' : null }, el('span', {}, text, more && el('span', { class: 'ui-sub alert-more' }, more)));
  const locked = readLocked(platform);
  const lookButton = (label, grade = 'primary') => readActionButton(label, grade);
  const loginButton = () => readActionButton('로그인 하기','primary',null,true);
  // Previously blocked platforms must not receive unsolicited background requests.
  const autoCheckAllowed = name!=='힙합LE' && !locked && !currentAccessFailure();

  // ---------- 저장된 정보 ----------
  function showSaved() {
    looked = null; const mine = listingsOf(id); const at = lastChecked(mine);
    const authenticated=authConfirmed(id); const history=historyOf(id); const access=currentAccessFailure();
    if (locked || access) {
      draw({text:locked ?? name+' '+access.label, note:mine.length > 0 ? '이전에 확인한 정보와 연결을 그대로 둡니다.' : '',
        content:access ? [alertBox(access.message,access.note,'warn')] : [],
        buttons:[lookButton(locked ? '등록물 조회' : '다시 조회')],cached:!locked});
      drawCards();
      return;
    }
    if(authNeeded(id)) {
      draw({text:name+' 로그인이 필요합니다.',buttons:[loginButton()],withCards:false});drawList();return;
    }
    draw({text:history.status==='failed'?'마지막 조회에 실패했습니다. 이전 확인값은 유지됩니다.':authenticated&&history.lastRead?'마지막 외부 조회 결과입니다.':!authenticated?'등록물 조회로 현재 로그인 상태를 확인할 수 있습니다.':'등록물을 조회할 수 있습니다.',
      note:mine.length>0?`저장된 정보입니다. ${at?`마지막 확인 ${clock(at)}`:''}`:'',
      buttons:[lookButton(authenticated?'다시 조회':'등록물 조회')],withCards:authenticated||history.status==='failed',cached:true});

    drawCards();
  }


  // ---------- 조회 ----------
  /** 목록 조회와 상세 조회는 별개 업무다. 목록 누락은 삭제의 증거가 아니다. */
  async function look(by, lessonId = null, intent = null, allowLogin = false) {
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
      const r = await api.call('W02', { body: { targets, ...(allowLogin?{}:{allow_login:false}) } });
      if (r.ok) { const lookup = { op: 'READ', id: r.data.work_id, probe:!allowLogin, ...(lessonId ? { detailTarget: lessonId, detailUrl:listingsOf(id).find(x=>x.lessonId===lessonId)?.url, intent } : {}) }; keepLookup(store, id, lookup); if (!gone) follow(lookup,null,allowLogin&&!lessonId); return; }
      if (REFUSED.includes(r.code)) await refresh(); // 다른 곳에서 지운 레슨이 섞여 있으면 새로 읽어야 다음 조회가 받아들여진다.
      if (!gone) showFailure(r.effect === 'unknown' ? '조회가 시작됐는지 확인하지 못했습니다. 이전에 확인한 내용은 그대로 둡니다.' : '조회를 시작하지 못했습니다. 이전에 확인한 내용은 그대로 둡니다.', REFUSED.includes(r.code) || r.code === 'CSRF_INVALID' ? r.message : null, lessonId);
    } finally { startingLookups.delete(store); if (!gone && by.isConnected && !(intent==='IMPORT'&&activeResults&&watch)) { setButtonBusy(by, false); syncRetryButtons(); } }
  }
  function showBusy(other, reason) {
    const otherName = platforms.find((p) => p.platform_id === other)?.name ?? '다른 플랫폼';
    looked = null;
    draw({ text: '이전 조회를 먼저 확인해 주세요.', content:[alertBox(`${otherName}의 ${reason}가 있습니다. 사용자당 브라우저 하나를 사용하므로 완료 후 이 플랫폼을 조회할 수 있습니다.`,null,'warn')],
      buttons:[linkButton(`${otherName} 조회 보기`,{grade:'secondary',href:`#/platforms/${other}`}),lookButton('다시 조회')] });
    drawList();
  }
  function showAccessFailure(error, scope) {
    const access = rememberAccessFailure(error,scope);
    if (!access) return false;
    if (scope === 'list') rememberHistory(id,{status:'failed',at:new Date().toISOString()});
    return true;
  }
  function showFailure(text, more, lessonId = null) {
    if (lessonId) { forgetLookup(store,id); draw({text:'요청한 등록물 정보를 확인하지 못했습니다.',content:[alertBox(text,more)],buttons:[lookButton('다시 조회')]}); drawCards(); return; }
    forgetLookup(store, id); looked = null; rememberHistory(id, {status:'failed',at:new Date().toISOString()});
    draw({ text: '조회를 끝내지 못했습니다.', content: [alertBox(text, more)], buttons: [lookButton('다시 조회')],cached:true }); drawCards();
  }
  /** 접수된 업무를 끝까지 지켜본다. 화면을 떠나면 확인만 멈추고 업무는 서버에서 계속된다. */
  function follow(lookup, message = null, openLoginOnGrant = false) {
    watch?.stop(); const reading = lookup.op === 'READ'; const what = reading ? '조회' : '불러오기'; const waiting = createWaiting(what); let shown = null;
    const doing = reading ? (lookup.reconcileSource ? '목록에서 누락된 연결 등록물의 존재 여부를 확인하고 있습니다.' : lookup.probe&&!lookup.detailTarget?'로그인 상태와 등록물을 확인하고 있습니다.':lookup.detailTarget ? (lookup.intent==='UPDATE' ? '수정할 등록물의 현재 정보를 확인하고 있습니다.' : '등록물의 존재 여부를 확인하고 있습니다.') : '등록물을 조회하고 있습니다.') : '선택한 등록물을 가져오고 있습니다.';
    const check = button('지금 상태 확인', { grade: 'secondary', onClick: async () => { setButtonBusy(check, true); await watch?.check(); setButtonBusy(check, false); } });
    const requestCancel = async () => {
      const r = await api.call('W02_CANCEL',{params:{work_id:lookup.id}});
      if (!gone) await watch?.check();
      return r;
    };
    const cancel = button('로그인 취소',{grade:'secondary',onClick:async()=>{setButtonBusy(cancel,true); const r=await requestCancel(); if(!r.ok && !gone) waiting.element.append(alertBox('취소 여부를 확인하지 못했습니다. 지금 상태를 확인해 주세요.')); setButtonBusy(cancel,false);}});
    const login = createLogin({ note: '로그인해도 등록이나 수정이 승인되지는 않습니다.', onCheck: () => watch?.check(), onCancel: reading ? requestCancel : undefined });
    /** 새 결과가 들어올 자리. 이전에 확인한 카드는 그 아래에 그대로 둔다. */
    const place = () => [el('p', { class: 'ui-sub' }, `조회가 끝나면 새 결과가 여기에 표시됩니다.${!lookup.probe&&listingsOf(id).length > 0 ? ' 그 아래는 이전에 확인한 내용입니다.' : ''}`), skeletonCards(2)];
    const inline = !reading && activeResults?.source===lookup.source ? activeResults : null;
    const targetUrl = lookup.targets?.[0]?.url ?? lookup.detailUrl;
    if(inline)inline.begin(targetUrl);
    const show = (key, text, buttons, bar, coming = false, center = false) => { waiting.show(...bar); if (shown === key) return; shown = key;
      if(inline){inline.table.status(targetUrl,...(center || key.startsWith('lost') || key.startsWith('settling') ? [el('p',{class:'ui-sub'},text),el('div',{class:'ui-row'},buttons)] : []));return;}
      draw({ text, content: [waiting.element, ...(center ? [el('div', {class:'platform-login-actions',role:'group','aria-label':'로그인 요청'}, buttons)] : []), ...(coming && reading ? place() : [])], buttons: center ? [] : buttons, guideId: reading ? 'platforms' : 'results',withCards:!lookup.probe&&!center&&!authNeeded(id) }); };
    show('running', doing, [check], [null], true); drawList();
    const job = watchWork({ call: api.call, workId: lookup.id, onChange({ phase, paused, interaction, work }) {
      // A transient 503 or lost response is not proof that a granted login is finished.
      if (!['lost', 'settling'].includes(phase)) login.sync(phase === 'login' ? interaction : null, name);
      if (phase === 'ended' || phase === 'gone') { waiting.stop(); watch = null; }
      if (phase === 'ended') { if (reading) { if (lookup.reconcileSource) showReconciledResults(lookup, work.results); else if (lookup.detailTarget) showDetailResults(lookup, work.results); else showResults(lookup.id, work.results, message,lookup.probe===true); } else showImported(lookup, work.results); return; }
      if (phase === 'gone' && inline) { inline.finish(targetUrl,alertBox('불러오기 기록을 찾을 수 없습니다. 다시 조회해 주세요.'));forgetLookup(store,id);return; }
      if (phase === 'gone' && lookup.reconcileSource) { showReconciledResults(lookup, []); return; }
      if (phase === 'gone') { showFailure(`${what} 기록을 찾을 수 없습니다. 다시 조회해 주세요.`, null, lookup.detailTarget); return; }
      const stopped = paused ? ' 자동 확인을 멈췄습니다. 지금 상태 확인을 눌러 주세요.' : '';
      if (['lost', 'settling'].includes(phase) && login.active()) {
        show(`login-wait${paused}`, `${name} 로그인 상태를 확인하고 있습니다.${stopped}`, [login.button(name), reading && cancel, check].filter(Boolean), [login.expiresAt(), { moving: !paused }], false, true);
      }
      else if (LIVE[phase]) show('running', doing, [check], [null], true);
      else if (phase === 'login') { clearAccessFailure(); markAuth(id,true); rememberHistory(id,{status:'login',at:new Date().toISOString()}); drawCards(); const openButton=login.button(name);openButton.textContent='로그인 하기';show('login', `${name} 로그인이 필요합니다.`, [openButton, reading && cancel, check].filter(Boolean), [interaction.expires_at], false, true); if(openLoginOnGrant){openLoginOnGrant=false;login.prompt();}drawList(); }
      else if (phase === 'settling') show(`settling${paused}`, `결과를 정리하고 있습니다.${stopped}`, [check], [null, { moving: !paused }], !paused);
      else show(`lost${paused}`, `지금 상태를 확인하지 못했습니다. ${what}는 계속되고 있을 수 있습니다.${stopped}`, [check], [null, { moving: !paused }], !paused);
    } });
    watch = { check: job.check, stop() { job.stop(); waiting.stop(); login.close(); } };
  }

  // ---------- 조회 결과와 불러오기 ----------
  function resolveCachedOmission(url, present, retained = false) {
    const h = historyOf(id); const last = h.last;
    if (!last?.omitted) return;
    if (!Array.isArray(last.omittedUrls)) { store.forget(historyKey(id)); looked = null; return; }
    if (!last.omittedUrls.includes(url)) return;
    const omittedUrls = last.omittedUrls.filter(x => x !== url);
    const next = { ...last, omittedUrls, omitted: omittedUrls.length, count: last.count + (present ? 1 : 0), retainedAbsent:(last.retainedAbsent??0)+(retained?1:0), partial: Boolean(last.sourcePartial || omittedUrls.length || last.retainedAbsent || retained || last.unread) };
    looked = next; rememberHistory(id,{status:next.partial?'partial':'success',at:next.at,last:next});
  }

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
    onDetailObserved?.({lesson_id:lessonId,platform_id:id,url:expectedUrl,work_id:confirmed?lookup.id:null,priceEligible:confirmed && !item?.conflict && !item?.missing && canPriceOnly(platform,expectedUrl,item?.observation) && (item?.platform_fields??[]).some(field=>field.field_id===KMONG_PRICE_FIELD&&field.state==='present')});
    forgetLookup(store,id);
    if(missing){
      const latest=await api.call('L03',{params:{lesson_id:lessonId}});
      if(gone)return;
      const links=latest.ok?latest.data.applied?.filter(a=>a.platform_id===id)??[]:null;
      await refresh();if(gone)return;
      if(links&&links.length===0&&(latest.data.latest||latest.data.draft)){
        resolveCachedOmission(expectedUrl,false);
        draw({text:'외부 등록물이 삭제되어 연결을 정리했습니다.',content:[alertBox('올리오 레슨 내용은 그대로 보관했습니다. 다시 등록하려면 레슨에서 플랫폼을 선택하고 승인해 주세요.',null,'success')],buttons:[linkButton('레슨으로 이동',{grade:'primary',href:`#/lessons/${lessonId}`}),lookButton('다시 조회','secondary')]});
      }else{
        if(links&&links.some(a=>a.url===expectedUrl))resolveCachedOmission(expectedUrl,false,true);
        draw({text:'선택한 등록물을 찾지 못했습니다.',content:[alertBox('기존 레슨과 연결 정보는 유지됩니다. 연결을 정리하지 못했으므로 자동 등록하지 않습니다.',null,'warn')],buttons:[linkButton('레슨으로 이동',{grade:'secondary',href:`#/lessons/${lessonId}`}),readActionButton('다시 조회','primary',lessonId)]});
      }
      drawCards();drawList();return;
    }
    if(confirmed && lookup.intent!=='UPDATE'){await refresh();if(gone)return;resolveCachedOmission(expectedUrl,true);showSaved();return;}
    if (confirmed && row && !gone) {
      const latest=await api.call('L03',{params:{lesson_id:lessonId}});
      if(gone)return;
      const links=latest.ok ? latest.data.applied?.filter(a=>a.platform_id===id)??[] : [];
      if(latest.ok && latest.data.latest && links.length===1 && links[0].url===expectedUrl && !item.conflict && !item.missing) {
        startWork({operation:'UPDATE',platform_id:id,lesson_id:lessonId,target_url:expectedUrl});
        return;
      }
      draw({text:'등록물의 연결을 확인하지 못했습니다.',content:[alertBox('레슨 저장값 또는 연결 상태가 바뀌었습니다. 다시 조회해 주세요.')],buttons:[lookButton('다시 조회')]}); drawCards(); return;
    }
    const access=accessFailure(result?.error,'detail')?currentAccessFailure():null;
    draw({text:access?name+' '+access.label:auth?name+' 로그인이 필요합니다.':missing?'선택한 등록물을 찾지 못했습니다.':'요청한 등록물 정보를 확인하지 못했습니다.',content:[alertBox(access?.message??result?.error?.message??'이전에 확인한 내용과 연결은 유지됩니다.',access?.note??null,'warn')],buttons:[auth?loginButton():lookButton('다시 조회')],withCards:!auth});
    drawCards(); drawList();
  }

  function followMembership(workId){
    membershipWatch?.stop();
    membershipLogin=createLogin({note:'승인한 프람피 서비스 변경만 수행합니다.',onCheck:()=>membershipWatch?.check(),
      onCancel:()=>api.call('W03_CANCEL_TARGET_LOGIN',{params:{work_id:workId,goal_index:0}})});
    const show=(text,content=[],buttons=[])=>draw({text,content,buttons,withCards:false,guideId:'results'});
    const check=button('결과 다시 확인',{grade:'secondary',onClick:()=>membershipWatch?.check()});
    show('서비스 변경 진행 중',[],[check]);
    membershipWatch=watchWork({call:api.call,workId,onChange:({phase,interaction,work,paused})=>{
      if(gone)return;
      if(phase==='login'){
        membershipLogin.sync(interaction,name);
        show('프람피 로그인이 필요합니다.',[],[membershipLogin.button(name),check]);return;
      }
      membershipLogin.sync(null,name);
      if(phase==='ended'){
        membershipBusy=false;store.forget(membershipKey);
        const r=work.results.find(x=>x.platform_id===id&&x.prompie_membership);
        if(!r||r.external_effect!=='confirmed'){
          show('서비스 변경 결과를 확인하지 못했습니다.',[alertBox(r?.error?.message??'자동으로 재시도하지 않습니다.')],[lookButton('다시 조회')]);return;
        }
        show(r.prompie_membership.label+' '+(r.prompie_membership.action==='ADD'?'추가':r.prompie_membership.action==='INTRO'?'소개 수정':r.prompie_membership.action==='CLEANUP'?'등록 준비':'삭제')+' 완료',
          [],
          [lookButton('다시 조회')]);return;
      }
      if(phase==='gone'){membershipBusy=false;show('업무 결과를 확인할 수 없습니다.',[],[check]);return;}
      show(paused?'결과 확인을 일시 중단했습니다.':'서비스 변경 진행 중',[],[check]);
    }});
  }
  async function submitMembership(preparationId,modal){
    membershipBusy=true;
    modal?.setBusy(true,'승인한 서비스 변경을 요청하고 있습니다.');
    store.remember(membershipKey,JSON.stringify({preparationId,id:null}));
    const r=await api.call('W03',{body:{preparation_id:preparationId,targets:[{lesson_id:null,platform_id:id}]}});
    modal?.setBusy(false);modal?.close('done');
    if(r.ok){store.remember(membershipKey,JSON.stringify({preparationId,id:r.data.work_id}));if(!gone)followMembership(r.data.work_id);}
    else if(r.effect==='none'){membershipBusy=false;store.forget(membershipKey);if(!gone)draw({text:'서비스 변경을 요청하지 못했습니다.',content:[alertBox(r.message)],buttons:[lookButton('다시 조회')],withCards:false});}
    else if(!gone)resumeMembership({preparationId,id:null});
  }
  function resumeMembership(kept){
    if(Number.isSafeInteger(kept.id)){membershipBusy=true;followMembership(kept.id);return;}
    if(!Number.isSafeInteger(kept.preparationId))return;
    membershipBusy=true;
    draw({text:'서비스 변경 접수 여부를 확인하지 못했습니다.',content:[alertBox('자동 재요청하지 않습니다. 동일 승인 업무의 접수 여부를 확인할 수 있습니다.',null,'warn')],
          buttons:[button('업무 접수 확인',{grade:'primary',onClick:()=>submitMembership(kept.preparationId)})],withCards:false});
  }
  async function prepareMembership(source,action,label,items,description){
    if(gone||membershipBusy||activeResults?.busy()||store.getItem(membershipKey))return;
    membershipBusy=true;
    const modal=openModal({title:'프람피 서비스 '+(action==='ADD'?'추가':action==='INTRO'?'소개 수정':'삭제'),body:[el('p',{},'서비스 변경 준비 중입니다.')],
       actions:[{label:'닫기',grade:'secondary',cancel:true}],focusCancel:true});
    modal.setBusy(true,'현재 서비스와 하위 커리큘럼을 확인하고 있습니다.');
    const r=await api.call('W01',{body:{operation:'UPDATE',targets:[{lesson_id:null,platform_id:id,observation_work_id:source,prompie_membership:{action,label,...(action==='INTRO'?{description}:{})}}]}});
    modal.setBusy(false);modal.close('done');membershipBusy=false;
    if(gone)return;
    const t=r.ok&&r.data.targets?.[0];
    if(!t?.executable||r.data.targets.length!==1||t.platform_id!==id||t.lesson_id!==null||t.prompie_membership?.action!==action||t.prompie_membership?.label!==label||!Number.isSafeInteger(r.data.preparation_id)){
      openModal({title:'서비스 변경 준비 실패',body:[el('p',{},r.message??t?.errors?.[0]?.message??'프람피를 다시 조회해 주세요.')],actions:[{label:'닫기',grade:'secondary',cancel:true}]});return;
    }
    const affected=t.affected_curricula??[];
    if(action==='REMOVE'){
      onMembershipPrepared({platformId:id,preparationId:r.data.preparation_id,label,action,affected:affected.map(url=>({url,title:items.find(i=>i.url===url)?.title??url}))});
      return;
    }
    openModal({title:'서비스 변경 승인',focusCancel:true,body:[el('h3',{},label),
      el('p',{},action==='ADD'?'프람피에서 서비스를 추가합니다. 기존 커리큘럼이 자동 복제될 수 있으며 복제본은 따로 표시합니다.':action==='INTRO'?'서비스 소개만 변경합니다. 하위 커리큘럼은 그대로 유지합니다.':'서비스와 아래에 표시된 모든 하위 커리큘럼이 삭제될 수 있습니다.'),
      ...(action==='REMOVE'?[el('ul',{},affected.map(url=>el('li',{},items.find(i=>i.url===url)?.title??url)))]:[]),
      ...(action==='INTRO'?[el('p',{},description)]:[]),
      el('p',{class:'ui-sub'},'기존의 다른 서비스에는 변경을 보내지 않습니다.')],
      actions:[{label:'취소',grade:'secondary',cancel:true},{label:'승인 및 '+(action==='ADD'?'추가':action==='INTRO'?'수정':'삭제'),grade:'primary',onClick:m=>submitMembership(r.data.preparation_id,m)}]});
  }
  // A successful owner-list read is the first observation, never proof of deletion.
  // Follow it once with a bounded, non-interactive exact READ of uniquely linked omissions.
  async function startOmissionCheck(source, targets) {
    if (gone || locked || retryWaiting() || startingLookups.has(store)) return false;
    startingLookups.set(store,id);
    try {
      for (const [other, kept] of readLookups(store)) {
        if (other===id && kept.id===source) continue;
        if (kept.id===null) return false;
        const r=await api.call('W04',{params:{work_id:kept.id}});
        if(gone || (!r.ok&&r.code!=='NOT_FOUND') || (r.ok&&r.data.status!=='ended'))return false;
      }
      if(gone)return false;
      const r=await api.call('W02',{body:{targets:targets.map(t=>({platform_id:id,lesson_id:t.lesson_id})),allow_login:false}});
      if(!r.ok)return false; // No automatic resend, including unknown acceptance.
      const lookup={op:'READ',id:r.data.work_id,probe:true,reconcileSource:source,reconcileTargets:targets};
      keepLookup(store,id,lookup);
      if(!gone)follow(lookup);
      return true;
    } finally {startingLookups.delete(store);}
  }
  async function showReconciledResults(lookup, details) {
    const original=await api.call('W04',{params:{work_id:lookup.reconcileSource}});
    if(gone)return;
    if(!original.ok||original.data.status!=='ended') {showFailure('원래 목록 조회 기록을 확인하지 못했습니다. 다시 조회해 주세요.');return;}
    keepLookup(store,id,{op:'READ',id:lookup.reconcileSource,probe:true});
    await showResults(lookup.reconcileSource,original.data.results,null,true,{targets:lookup.reconcileTargets??[],details});
  }
  async function showResults(source, results, message = null, probe = false, reconciliation = null) {
    const { items, serviceGroups, failure, partial } = readView(results, id);
    const needsAuth = results.some(r=>r.platform_id===id && r.error?.code==='EXTERNAL_AUTH_REQUIRED');
    if (failure && showAccessFailure(failure,'list')) {
      forgetLookup(store,id); looked=null; showSaved(); refresh(); return;
    }
    if(needsAuth){ clearAccessFailure(); markAuth(id,true); rememberHistory(id,{status:'login',at:new Date().toISOString()}); forgetLookup(store,id); looked=null;
      draw({text:name+' 로그인이 필요합니다.',content:!probe&&failure?[alertBox('로그인을 완료하지 못했습니다. 다시 로그인해 주세요.',null,'warn')]:[],buttons:[loginButton()],withCards:false}); drawList();refresh();return; }
    else if(!failure) { clearAccessFailure(); markAuth(id,false); }
    if (failure) { clearAccessFailure(); showFailure('등록물을 확인하지 못했습니다. 이전에 확인한 내용은 그대로 둡니다.', failure.message); refresh(); return; }
    const fresh=await refresh(); if(gone)return;
    const fullList=results.some(r=>r.platform_id===id&&r.lesson_id===undefined&&r.read_status==='confirmed'&&!r.error);
    const linked=listingsOf(id);
    const mine = new Map(linked.map((x) => [x.url, x]));
    const omittedBefore=omittedListings(linked,items);
    if(!reconciliation&&fresh&&fullList&&!partial&&authConfirmed(id)) {
      const targets=omittedBefore.filter(x=>exactDetail(x)&&linked.filter(l=>l.url===x.url).length===1).map(x=>({lesson_id:x.lessonId,url:x.url}));
      if(targets.length) {
        draw({text:'목록에서 누락된 연결 등록물을 확인하고 있습니다.',content:[skeletonCards(1)],buttons:[],withCards:false});
        if(await startOmissionCheck(source,targets)||gone)return;
      }
    }
    const exact=new Map();let removed=0,retainedAbsent=0,detailAuth=false,detailAccess=null;
    for(const t of reconciliation?.targets??[]) {
      const matching=(reconciliation.details??[]).filter(r=>r.platform_id===id&&r.lesson_id===t.lesson_id);
      const r=matching.length===1?matching[0]:null;
      const item=r?.items?.find(i=>i.url===t.url&&i.lesson_id===t.lesson_id);
      const saved=linked.find(x=>x.url===t.url&&x.lessonId===t.lesson_id);
      if(r?.error?.code==='EXTERNAL_AUTH_REQUIRED')detailAuth=true;
      if(accessFailure(r?.error,'detail'))detailAccess=r.error;
      if(r?.read_status==='confirmed'&&!r.error&&item&&!item.conflict&&!item.error&&saved&&!items.some(i=>i.url===t.url)) {
        items.push(item); continue;
      }
      if(r?.read_status==='not_found'&&r.error?.code==='TARGET_NOT_FOUND'&&item) {
        if(fresh&&!saved&&!data.unread.has(t.lesson_id)){removed++;continue;}
        if(saved){retainedAbsent++;exact.set(t.url,{missing:true,observation:item.observation,issue:'외부 등록물이 없는 것은 확인했지만 연결은 유지됩니다.'});continue;}
      }
      exact.set(t.url,{issue:r?.error?.message??'개별 조회 결과를 확인하지 못했습니다.'});
    }
    if(detailAuth)markAuth(id,true);
    if(detailAccess)rememberAccessFailure(detailAccess,'detail');
    const unmatched=omittedListings(linked,items);
    const omitted=unmatched.filter(x=>!exact.get(x.url)?.missing);
    const omittedCards = unmatched.length ? [el('h2',{},omitted.length?'이번 목록에서 확인하지 못한 연결된 등록물':'외부에서 삭제가 확인된 연결 등록물'),el('p',{class:'ui-sub'},'목록에서 빠진 등록물은 별도로 확인합니다. 확인하지 못한 경우 연결을 유지합니다.'),...unmatched.map(x=>{const checked=exact.get(x.url);return listingCard({...x,...(checked?.missing?{missing:true,observation:checked.observation}:{})},{platformName:name,issue:checked?.issue??'이전 확인 내용입니다. '+(lastChecked([x])?'마지막 확인 '+clock(lastChecked([x])):'확인 기록 없음'),showActions:true,onRecheck:authConfirmed(id)&&exactDetail(x)?event=>recheckMissing(event,x):null});})] : [];
    const finalPartial=partial||unmatched.length>0||data.unread.size>0||detailAuth||Boolean(detailAccess);
    looked={count:items.filter(i=>!i.missing).length,partial:finalPartial,sourcePartial:partial,omitted:omitted.length,omittedUrls:omitted.map(x=>x.url),retainedAbsent,unread:data.unread.size,at:lastChecked(items)??new Date().toISOString()};
    rememberHistory(id,{status:detailAuth?'login':looked.partial?'partial':'success',at:looked.at,last:looked,...(fullList?{lastRead:source}:{})});
    const nameOf = (i) => i.title ?? mine.get(i.url)?.title ?? null; titles = new Map(items.map((i) => [i.url, nameOf(i)]));
    const reconciliationNotice=removed?alertBox(`삭제가 확인된 외부 등록물 ${removed}건의 연결을 정리했습니다. 내부 레슨은 그대로 유지됩니다.`,null,'success'):null;
    const exactNotice=detailAuth?alertBox('개별 등록물 확인 중 로그인이 필요해졌습니다. 확인하지 못한 연결은 유지합니다.',null,'warn'):detailAccess?alertBox(currentAccessFailure()?.message??'개별 조회가 제한되었습니다.',null,'warn'):null;
    const unreadNotice=data.unread.size>0&&alertBox(`레슨 ${data.unread.size}개의 연결 정보를 읽지 못했습니다. 일부 등록물의 작업이 제한됩니다.`,null,'warn');
    const partly = partial && alertBox(needsAuth ? name+' 로그인이 필요한 대상이 있습니다. 다시 조회해 주세요.' : '등록물의 일부를 확인하지 못했습니다. 목록에 없는 등록물이 있을 수 있습니다.', null, 'warn');
    if (items.length === 0 && serviceGroups.length === 0) { draw({ text: '방금 조회한 결과입니다.', content: [el('p', { class: 'ui-card' }, '이 플랫폼에서 등록물을 찾지 못했습니다. 방금 올린 등록물은 아직 표시되지 않았을 수 있습니다.'), reconciliationNotice, exactNotice, unreadNotice, ...omittedCards].filter(Boolean), withCards:false, buttons: [detailAuth?loginButton():lookButton('다시 조회')] }); drawList(); return; }

    const slot=el('div',{class:'ui-slot'}); let importing=false;
    const lessonName = lessonId=>{const row=data.lessons.find(l=>l.lesson_id===lessonId);return row?titleOf(row):null;};
    const again=detailAuth?loginButton():lookButton('다시 조회','secondary');
    const serviceEnabled=Array.isArray(platform.prompie_service_labels)&&!finalPartial&&authConfirmed(id)&&serviceGroups.length>0;
    const table=createResults({items,serviceGroups,onServiceRemove:serviceEnabled?g=>prepareMembership(source,'REMOVE',g.label,items):null,platformName:name,platformId:id,availability:platform.operations.IMPORT,nameOf,lessonName,savedFor:url=>{const matches=listingsOf(id).filter(x=>x.url===url);return matches.length===1?matches[0]:undefined;},canDetail:exactDetail,connectionUnknown:url=>data.unread.size>0||listingsOf(id).filter(x=>x.url===url).length>1,
      onImport:authConfirmed(id)?send:null,
      onUpdate:authConfirmed(id)&&updateSupported?beginUpdate:null,
      onDelete:authConfirmed(id)&&deleteSupported?beginDelete:null});
    async function send(target,by) {
      if(importing||gone||!authConfirmed(id)||by.disabled)return;
      const targets=[target];
      const lookup={op:'IMPORT',source,targets,id:null};keepLookup(store,id,lookup);activeResults.begin(target.url);
      const r=await api.call('I01',{body:{work_id:source,targets}});
      if(r.ok) keepLookup(store,id,{...lookup,id:r.data.work_id});else if(r.effect==='none')keepLookup(store,id,{op:'READ',id:source});
      if(gone)return;
      if(r.ok){follow({...lookup,id:r.data.work_id});return;}
      if(r.effect==='unknown'){showUnknown(lookup,{response:r,onRefused:text=>pickAgain(text,target.url)});return;}
      pickAgain(refusal(r),target.url);
    }
    function pickAgain(text,url){activeResults.finish(url,alertBox(text));}
    activeResults={source,table,busy:()=>importing,
      begin(url){importing=true;table.lock(true);again.disabled=true;table.busy(url,true);},
      finish(url,...content){importing=false;table.busy(url,false);table.lock(false);again.disabled=Boolean(locked)||retryWaiting();table.refresh(url);table.status(url,...content);if(!authConfirmed(id))table.lock(true);}
    };
    const at=lastChecked(items);const paint=()=>draw({text:`방금 조회한 결과입니다.${at? ` ${clock(at)}`:''}`,content:[slot,reconciliationNotice,exactNotice,unreadNotice,partly,table.element,...omittedCards].filter(Boolean),buttons:[again],guideId:'results',withCards:false});
    if(message)slot.append(alertBox(message));if(!authConfirmed(id))table.lock(true);paint();drawList();
  }
  const refusal = (r) => (REFUSED.includes(r.code) ? `${r.code === 'NOT_FOUND' ? '조회 기록이나 가져올 레슨을 찾을 수 없습니다.' : r.message} 다시 조회한 뒤 골라 주세요.` : r.code === 'CSRF_INVALID' ? r.message : '불러오지 못했습니다. 잠시 후 다시 시도해 주세요. 고른 내용은 그대로 있습니다.');

  /** 접수됐는지 모를 때. 새로 보내지 않고, 사용자가 누르면 같은 요청으로 기존 업무 번호를 찾는다. */
  function showUnknown(lookup, { response = { requestId: null }, onRefused = null, ask = true } = {}) {
    const open = () => askUnknown({ response, onCheck: async (modal) => {
      modal.setBusy(true, '접수된 불러오기가 있는지 확인하고 있습니다.'); const r = await api.call('I01', { body: { work_id: lookup.source, targets: lookup.targets } });
      if (!r.ok && !REFUSED.includes(r.code)) { modal.setBusy(false, r.code === 'CSRF_INVALID' ? r.message : '현재 상태도 확인하지 못했습니다. 잠시 후 다시 확인해 주세요.', { error: true }); return; }
      keepLookup(store, id, r.ok ? { ...lookup, id: r.data.work_id } : { op: 'READ', id: lookup.source }); modal.setBusy(false); modal.close('done'); if (gone) return;
      if (r.ok) { follow({ ...lookup, id: r.data.work_id }); return; }
      const text = `불러오기가 접수되지 않은 것을 확인했습니다. ${refusal(r)}`; if (onRefused) onRefused(text); else if(activeResults?.source===lookup.source)activeResults.finish(lookup.targets[0].url,alertBox(text));else follow({ op: 'READ', id: lookup.source }, text);
    } });
    const notice=alertBox('불러오기가 접수됐는지 확인하지 못했습니다. 두 번 처리되지 않도록 다시 보내지 않았습니다.');
    const check=button('현재 상태 확인',{grade:'primary',onClick:open});
    if(activeResults?.source===lookup.source){activeResults.begin(lookup.targets[0].url);activeResults.table.status(lookup.targets[0].url,notice,check);}
    else draw({ text: '불러오기 결과를 확인해야 합니다.', content: [notice], buttons: [check], guideId: 'results' });
    if (ask) open();
  }
  async function showImported(lookup, results) {
    // 새로고침했으면 제목을 모르므로 바탕이 된 조회에서 다시 읽는다.
    if (lookup.targets.some((x) => !titles.has(x.url))) { const r = await api.call('W04', { params: { work_id: lookup.source } }); if (r.ok && r.data.status === 'ended') titles = new Map(r.data.results.flatMap((x) => x.items).map((i) => [i.url, i.title])); }
    if (gone) return; forgetLookup(store, id); looked = null; const done = results.filter((r) => r.result === 'confirmed'); if (results.some(r=>r.error?.code==='EXTERNAL_AUTH_REQUIRED')) markAuth(id,true); const all = done.length === results.length;
    const open = done.length === 1 ? linkButton('레슨 열기', { grade: 'primary', href: `#/lessons/${done[0].lesson_id}` }) : linkButton('레슨 목록 보기', { grade: 'primary', href: '#/lessons' });
    if(activeResults?.source===lookup.source){
      const inline=activeResults;
      await refresh();if(gone)return;
      for(const r of results){
        const ok=r.result==='confirmed';
        inline.finish(r.url,el('div',{class:`ui-alert ui-alert--${ok?'success':'warn'}`},el('span',{},ok?'새 레슨 편집본을 만들었습니다':r.result==='unknown'?'가져왔는지 확인하지 못했습니다':'가져오지 못했습니다',!ok&&r.error?.message&&el('span',{class:'ui-sub alert-more'},r.error.message)),ok&&linkButton('레슨 열기',{grade:'link',href:`#/lessons/${r.lesson_id}`})));
      }
      drawList();return;
    }
    draw({ text: `${results.length}건 가운데 ${done.length}건을 가져왔습니다.`, note: done.length > 0 ? '불러온 레슨의 편집본을 열어 내용을 확인하고 부족한 값을 채워 주세요.' : '', guideId: 'results', withCards: false,
      content: [importReport(results.map((r) => ({ title: titles.get(r.url), target: lookup.targets.find((x) => x.url === r.url), result: r }))), !all && el('p', { class: 'ui-sub' }, '가져오지 못한 등록물은 다시 조회한 뒤 가져올 수 있습니다.')].filter(Boolean),
      buttons: done.length > 0 ? [lookButton('다시 조회', 'secondary'), open] : [lookButton('다시 조회')] });
    await refresh();
  }

  const shell = createShell({ current: 'platforms', left, right, footEnd:[footActions], main: [header([heading, el('p',{class:'ui-sub'}, '조회 대상: '+targetKind(platform)), lead]), stage, cards], view: platformId === null ? 'list' : 'main', back: platformId === null ? null : back });
  drawCards(); const kept = lookups.get(id);
  async function resumeImport(lookup){
    showSaved();
    const source=await api.call('W04',{params:{work_id:lookup.source}});
    if(gone)return;
    if(source.ok&&source.data.status==='ended'){const required=authNeeded(id);await showResults(lookup.source,source.data.results,null,false,{targets:[],details:[]});if(required){markAuth(id,true);drawList();}}
    if(lookup.id===null)showUnknown(lookup,{ask:false});else follow(lookup);
  }
  let membershipKept=null;try{membershipKept=JSON.parse(store.getItem(membershipKey)??'null');}catch{/* invalid local state */}
  if(membershipKept && platform.prompie_service_labels && membershipKept.kind!=='platform-membership')resumeMembership(membershipKept);
  else if (kept?.op === 'IMPORT') resumeImport(kept);
  else if (detailTarget && !locked) {
    showSaved(); const access=currentAccessFailure();
    const row=listingsOf(id).find(x=>x.lessonId===detailTarget);
    const b=button(authConfirmed(id)?'수정 준비 다시 시도':'로그인 하기',{grade:'primary',disabled:!row||Boolean(locked)||retryWaiting(),onClick:()=>look(b,detailTarget,'UPDATE',!authConfirmed(id))});
    b.setAttribute('data-lookup-action','');
    draw({text:access?name+' '+access.label:'수정할 등록물의 현재 정보를 확인합니다.',content:access?[alertBox(access.message,access.note,'warn')]:[],buttons:[b],withCards:true});
    if(lookNow&&authConfirmed(id)&&!access&&row)look(b,detailTarget,'UPDATE');
  }
  else if (kept?.op==='READ' && (kept.detailTarget||kept.reconcileSource)) follow(kept);
  else if (platformId === null && kept) follow(kept);
  else showSaved();
  let entryChecked=false;
  return { element:shell.element,title:pageTitle(name),shown(){
    if(membershipKept?.kind==='platform-membership'&&platform.prompie_service_labels){resumeMembershipWork(id);return;}
    if(membershipKept||entryChecked||platformId===null||!autoCheckAllowed||detailTarget||kept?.op==='IMPORT'||kept?.detailTarget||kept?.reconcileSource)return;
    entryChecked=true;
    // A confirmed label is not proof that the remote session survived. Run the
    // existing list observation once, without permitting an interactive viewer.
    store.forget(authKey(id));
    draw({text:'로그인 상태와 등록물을 확인하고 있습니다.',content:[skeletonCards(2)],buttons:[],withCards:false});
    const checking=button('등록물 조회',{grade:'primary'});
    look(checking,null,null,false);
  },dispose(){gone=true;watch?.stop();membershipWatch?.stop();membershipLogin?.close();if(retryTimer!==null)clearTimeout(retryTimer);} };

}

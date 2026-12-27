import { destinationsFor, needsConfirm, readView } from '../../core/import-validator.js';
import { titleOf } from '../../core/lesson-list.js';
import { forgetLookup, keepLookup, readLookups } from '../../core/lookups.js';
import { clock } from '../../core/observation.js';
import { PLATFORM_KINDS, groupListings, lastChecked, platformState } from '../../core/platform-list.js';
import { watchWork } from '../../core/work-state.js';
import { button, linkButton, setButtonBusy } from '../button.js';
import { el } from '../dom.js';
import { guideContent } from '../guide.js';
import { askImport } from '../overlays/import.js';
import { createLogin } from '../overlays/login.js';
import { askUnknown } from '../overlays/unknown.js';
import { createPanel } from '../panels.js';
import { NO_TITLE, listingCard } from '../platform/listings.js';
import { createResults, importReport } from '../platform/results.js';
import { createWaiting } from '../platform/waiting.js';
import { createShell } from '../shell.js';
import { skeletonCards } from '../skeleton.js';

const LOCKED = { unsupported: '이 플랫폼은 조회를 지원하지 않습니다.', unverified: '이 플랫폼은 조회를 지원하는지 확인 전입니다.' };
const LIVE = { accepted: true, running: true };
const readLocked = (p) => LOCKED[p.operations.READ] ?? null;
const TARGET_KIND = {'크몽':'서비스', '숨고':'고수 공개 프로필', '프람피':'커리큘럼', '힙합플레이야':'홍보 게시글', '힙합LE':'레슨 게시글', '뮬':'레슨 게시글'};
const targetKind = (platform) => TARGET_KIND[platform.name] ?? '등록물';
/** 여러 번 눌러도 다시 받아도 답이 바뀌지 않는 거절. 이때만 앞의 요청이 접수되지 않았다고 말할 수 있다. */
const REFUSED = ['CONFLICT', 'UNPROCESSABLE', 'NOT_FOUND'];
/** 등록물이 연결되지 않은 플랫폼의 조회 실패. 서버가 기억하지 않아 이 문서에만 둔다(로그아웃하면 문서와 함께 사라진다). */
const failures = new Map();
const pageTitle = (name) => `${name} · 차자유 레슨`;
const header = (name) => el('header', { class: 'page-head' }, el('span', { class: 'page-head__script', 'aria-hidden': 'true' }, 'platform'), name);

/** SCR-030. platformId가 없으면 목록 주소다. 넓은 화면에서는 첫 플랫폼을 함께 보이고, 좁은 화면에서는 목록만 보인다. lookNow면 열자마자 조회한다. */
export async function platformsPage({ api, store, platformId, lessons, failed = false, lookNow = false, onRetry, startWork, lookAt }) {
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
  /** 상태마다 나눠 보인다. 등록물이 없는 것과 확인하지 못한 것을 섞지 않는다. */
  function drawList() {
    const busy = readLookups(store); const states = platforms.map((p) => ({ p, ...platformState(listingsOf(p.platform_id), { looked: p === platform ? looked : null, failedAt: failures.get(p.platform_id) }), ...(store.getItem('cju.lookup-auth.'+p.platform_id)==='required' ? {kind:'check'} : {}) }));
    const row = ({ p, kind, line }) => {
      const mine = p === platform; const waiting = busy.has(p.platform_id) && !(mine && looked); const label = kind === 'check' ? '다시 확인' : '확인하기';
      const lookNowButton = ['check', 'before'].includes(kind) && !busy.has(p.platform_id) && !readLocked(p) && button(label, { grade: 'secondary', onClick: () => (mine && platformId !== null ? look(lookNowButton) : lookAt(p.platform_id)) }); if (lookNowButton) lookNowButton.setAttribute('aria-label', `${p.name} ${label}`);
      return el('div', { class: 'list-item platform-item', 'data-kind': kind }, el('a', { href: `#/platforms/${p.platform_id}`, 'aria-current': mine ? 'page' : null }, p.name), el('b', { class: 'platform-item__state' }, PLATFORM_KINDS.find(([k]) => k === kind)[1]), el('span', { class: 'platform-item__line' }, waiting ? (store.getItem('cju.lookup-auth.'+p.platform_id)==='required' ? '로그인 필요 · 조회 대기 중' : '조회하고 있거나 볼 결과가 있어요.') : (store.getItem('cju.lookup-auth.'+p.platform_id)==='required' ? '마지막 조회: 로그인 필요' : line)), lookNowButton);
    };
    const groups = PLATFORM_KINDS.map(([kind, name]) => ({ kind, name, items: states.filter((x) => x.kind === kind) })).filter((g) => g.items.length > 0);
    rows.replaceChildren(el('p', { class: 'platform-sum' }, groups.map((g) => el('span', { 'data-kind': g.kind }, `${g.name} `, el('b', {}, `${g.items.length}곳`)))), ...groups.flatMap((g) => [el('h3', {}, g.name), ...g.items.map(row)]));
  }
  const left = createPanel({ side: 'left', title: '플랫폼 목록', count: platforms.length, content: rows }); const back = { href: '#/platforms', label: '플랫폼 목록으로' };
  if (!platform) { drawList(); return trouble(platforms.length > 0 ? '이 플랫폼을 찾을 수 없습니다. 목록에서 다른 플랫폼을 골라 주세요.' : '아직 쓸 수 있는 플랫폼이 없습니다.', { left, back, retry: false }); }

  const id = platform.platform_id; const { name } = platform;
  const authKey = (pid) => 'cju.lookup-auth.'+pid;
  const authNeeded = (pid) => store.getItem(authKey(pid)) === 'required';
  const markAuth = (pid, needed) => needed ? store.remember(authKey(pid),'required') : store.forget(authKey(pid)); let watch = null; let gone = false; let titles = new Map();
  const heading = el('h1', { tabindex: -1 }, name); const lead = el('p', { role: 'status' }); const stage = el('div', { class: 'platform-stage' }); const cards = el('div', { class: 'platform-stage' });
  const footNote = el('span', { class: 'ui-sub foot-note' }); const footEnd = el('div', { class: 'ui-slot' }); const guide = el('div', { class: 'ui-slot' });
  const sheetButton = button('', { grade: 'primary', onClick: () => footEnd.querySelector('.ui-btn--primary')?.click() });
  const right = createPanel({ side: 'right', title: '이 화면 가이드', content: guide, sheetAction: () => sheetButton });

  /** 화면의 한 상태를 그린다. 누른 버튼이 잠기거나 사라져 초점이 갈 곳을 잃으면 제목으로 옮긴다. */
  function draw({ text, note = '', content = [], buttons, guideId = 'platforms', withCards = true }) {
    lead.textContent = text; footNote.textContent = note; stage.replaceChildren(...content); footEnd.replaceChildren(...buttons.filter(Boolean)); cards.hidden = !withCards; guide.replaceChildren(...guideContent(guideId)); syncSheet();
    if (document.activeElement === document.body) heading.focus({ preventScroll: true });
  }
  function syncSheet() { const main = footEnd.querySelector('.ui-btn--primary'); sheetButton.hidden = !main; if (main) { sheetButton.textContent = main.textContent; sheetButton.disabled = main.disabled || main.tagName === 'A'; sheetButton.hidden = main.tagName === 'A'; } }
  function drawCards() {
    const mine = listingsOf(id); const start = (operation, x) => () => startWork({ operation, platform_id: id, lesson_id: x.lessonId });
    cards.replaceChildren(...[data.unread.size > 0 && el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, `레슨 ${data.unread.size}개의 연결 정보를 읽지 못했습니다. 아래 목록에 빠진 등록물이 있을 수 있습니다.`), button('다시 불러오기', { grade: 'tertiary', onClick: onRetry })), ...mine.map((x) => listingCard(x, { onUpdate: start('UPDATE', x), onDelete: start('DELETE', x) }))].filter(Boolean)); drawList();
  }
  /** 업무가 끝나면 서버에 기록된 상태로 카드를 바꾼다. 읽지 못하면 보던 값을 그대로 둔다. */
  async function refresh() { const next = await api.call('L02'); if (!next.ok) return; const fresh = await readLinks(next.data); if (gone) return; data = fresh; drawCards(); }

  const alertBox = (text, more, tone = 'error') => el('div', { class: `ui-alert ui-alert--${tone}`, role: tone === 'error' ? 'alert' : null }, el('span', {}, text, more && el('span', { class: 'ui-sub alert-more' }, more)));
  const register = (grade) => platform.operations.CREATE === 'supported' && button('레슨 등록', { grade, onClick: () => startWork({ operation: 'CREATE', platform_id: id, lesson_id: null }) });
  const locked = readLocked(platform);
  const lookButton = (label, grade = 'primary') => { const b = button(label, { grade, disabled: Boolean(locked), onClick: () => look(b) }); return b; };

  // ---------- 저장된 정보 ----------
  function showSaved() {
    looked = null; const mine = listingsOf(id); const at = lastChecked(mine);
    draw({ text: authNeeded(id) ? name+' 마지막 조회에서 로그인이 필요했습니다.' : mine.length > 0 ? '플랫폼에서 직접 고치거나 지운 내용은 조회할 때 확인된 상태로 맞춥니다.' : '아직 이 플랫폼을 조회하지 않았습니다.', note: locked ?? (mine.length > 0 ? `저장된 정보입니다. ${at ? `마지막 확인 ${clock(at)}` : '아직 상태를 조회하지 않았습니다.'}` : ''),
      content: mine.length > 0 ? [] : [el('p', { class: 'ui-card' }, '등록물을 조회하면 이 플랫폼에 올린 레슨을 확인하고 차자유로 가져올 수 있습니다.')], buttons: [register('secondary'), lookButton('등록물 조회')] });
    drawCards();
  }
  async function closeLookup() { forgetLookup(store, id); titles = new Map(); showSaved(); await refresh(); if (!gone) showSaved(); }

  // ---------- 조회 ----------
  /** 플랫폼 목록과 연결된 등록물을 한 업무로 묻는다. 목록만으로는 등록물이 없어진 것을 확인할 수 없다. */
  async function look(by) {
    if (!by || by.disabled || gone || locked) return;
    setButtonBusy(by, true);
    // One account browser can service one interactive work at a time. W04
    // is a status read only. Never issue another W02 while a known work is live.
    for (const [other, kept] of readLookups(store)) {
      if (kept.op === 'IMPORT' && kept.id === null) {
        if (other !== id) { if (!gone) showBusy(other, '접수 여부를 확인해야 하는 불러오기'); return; }
        continue;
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
    const count = new Map(); for (const x of listingsOf(id)) count.set(x.lessonId, (count.get(x.lessonId) ?? 0) + 1);
    const targets = [{ platform_id: id }, ...[...count].filter(([, n]) => n === 1).map(([lesson]) => ({ platform_id: id, lesson_id: lesson }))]; // 연결이 둘인 레슨이 섞이면 서버가 요청 전체를 거절한다.
    const r = await api.call('W02', { body: { targets } });
    if (r.ok) { keepLookup(store, id, { op: 'READ', id: r.data.work_id }); if (!gone) follow({ op: 'READ', id: r.data.work_id }); return; }
    if (REFUSED.includes(r.code)) await refresh(); // 다른 곳에서 지운 레슨이 섞여 있으면 새로 읽어야 다음 조회가 받아들여진다.
    if (!gone) showFailure(r.effect === 'unknown' ? '조회가 시작됐는지 확인하지 못했습니다. 이전에 확인한 내용은 그대로 둡니다.' : '조회를 시작하지 못했습니다. 이전에 확인한 내용은 그대로 둡니다.', REFUSED.includes(r.code) || r.code === 'CSRF_INVALID' ? r.message : null);
  }
  function showBusy(other, reason) {
    const otherName = platforms.find((p) => p.platform_id === other)?.name ?? '다른 플랫폼';
    looked = null;
    draw({ text: '이전 조회를 먼저 확인해 주세요.', content:[alertBox(`${otherName}의 ${reason}가 있습니다. 사용자당 브라우저 하나를 사용하므로 완료 후 이 플랫폼을 조회할 수 있습니다.`,null,'warn')],
      buttons:[linkButton(`${otherName} 조회 보기`,{grade:'secondary',href:`#/platforms/${other}`}),lookButton('다시 조회')] });
    drawList();
  }
  function showFailure(text, more) {
    forgetLookup(store, id); looked = null; failures.set(id, new Date().toISOString());
    draw({ text: '조회를 끝내지 못했습니다.', content: [alertBox(text, more)], buttons: [listingsOf(id).length > 0 ? button('이전 확인 내용 보기', { grade: 'secondary', onClick: closeLookup }) : register('secondary'), lookButton('다시 조회')] }); drawList();
  }
  /** 접수된 업무를 끝까지 지켜본다. 화면을 떠나면 확인만 멈추고 업무는 서버에서 계속된다. */
  function follow(lookup, message = null) {
    watch?.stop(); const reading = lookup.op === 'READ'; const what = reading ? '조회' : '불러오기'; const waiting = createWaiting(what); let shown = null;
    const doing = reading ? '등록물을 조회하고 있습니다.' : '선택한 등록물을 가져오고 있습니다.';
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
    const show = (key, text, buttons, bar, coming = false) => { waiting.show(...bar); if (shown === key) return; shown = key; draw({ text, content: [waiting.element, ...(coming && reading ? place() : [])], buttons, guideId: reading ? 'platforms' : 'results' }); };
    show('running', doing, [check], [null], true); drawList();
    const job = watchWork({ call: api.call, workId: lookup.id, onChange({ phase, paused, interaction, work }) {
      // A transient 503 or lost response is not proof that a granted login is finished.
      if (!['lost', 'settling'].includes(phase)) login.sync(phase === 'login' ? interaction : null, name);
      if (phase === 'ended' || phase === 'gone') { waiting.stop(); watch = null; }
      if (phase === 'ended') { if (reading) showResults(lookup.id, work.results, message); else showImported(lookup, work.results); return; }
      if (phase === 'gone') { showFailure(`${what} 기록을 찾을 수 없습니다. 다시 조회해 주세요.`); return; }
      const stopped = paused ? ' 자동 확인을 멈췄습니다. 지금 상태 확인을 눌러 주세요.' : '';
      if (['lost', 'settling'].includes(phase) && login.active()) {
        show(`login-wait${paused}`, `${name} 로그인 상태를 확인하고 있습니다.${stopped}`, [check, reading && cancel, login.button(name)].filter(Boolean), [login.expiresAt(), { moving: !paused }]);
      }
      else if (LIVE[phase]) show('running', doing, [check], [null], true);
      else if (phase === 'login') { if(reading) markAuth(id,true); show('login', `${name} 로그인이 필요합니다.`, [check, reading && cancel, login.button(name)].filter(Boolean), [interaction.expires_at]); drawList(); login.prompt(); }
      else if (phase === 'settling') show(`settling${paused}`, `결과를 정리하고 있습니다.${stopped}`, [check], [null, { moving: !paused }], !paused);
      else show(`lost${paused}`, `지금 상태를 확인하지 못했습니다. ${what}는 계속되고 있을 수 있습니다.${stopped}`, [check], [null, { moving: !paused }], !paused);
    } });
    watch = { check: job.check, stop() { job.stop(); waiting.stop(); login.close(); } };
  }

  // ---------- 조회 결과와 불러오기 ----------
  function showResults(source, results, message = null) {
    const { items, failure, partial } = readView(results, id);
    const needsAuth = results.some(r=>r.platform_id===id && r.error?.code==='EXTERNAL_AUTH_REQUIRED');
    if(needsAuth){ markAuth(id,true); if(failure){ forgetLookup(store,id); looked=null; draw({text:name+' 로그인이 필요합니다.',content:[alertBox(failure.message,'이전에 확인한 내용은 그대로 둡니다.','warn')],buttons:[listingsOf(id).length > 0 ? button('이전 확인 내용 보기',{grade:'secondary',onClick:closeLookup}) : register('secondary'),lookButton('다시 조회')]}); drawList(); refresh(); return; } }
    else if(!failure) markAuth(id,false);
    if (failure) { showFailure('등록물을 확인하지 못했습니다. 이전에 확인한 내용은 그대로 둡니다.', failure.message); refresh(); return; }
    looked = { count: items.filter((i) => !i.missing).length, partial }; failures.delete(id); const mine = new Map(listingsOf(id).map((x) => [x.url, x])); const nameOf = (i) => i.title ?? mine.get(i.url)?.title ?? null; titles = new Map(items.map((i) => [i.url, nameOf(i)]));
    const saved = button('연결된 등록물 보기', { grade: 'tertiary', onClick: closeLookup });
    const partly = partial && alertBox(needsAuth ? name+' 로그인이 필요한 대상이 있습니다. 다시 조회해 주세요.' : '등록물의 일부를 확인하지 못했습니다. 목록에 없는 등록물이 있을 수 있습니다.', null, 'warn');
    if (items.length === 0) { draw({ text: '방금 조회한 결과입니다.', content: [el('p', { class: 'ui-card' }, '이 플랫폼에서 등록물을 찾지 못했습니다. 방금 올린 등록물은 아직 표시되지 않았을 수 있습니다.')], buttons: [register('secondary'), lookButton('다시 조회')] }); drawList(); refresh(); return; }

    let targets = null; const slot = el('div', { class: 'ui-slot' });
    const go = button('', { grade: 'primary', onClick: () => { if (!needsConfirm(targets)) { send(null); return; } const lessonName = new Map(data.lessons.map((l) => [l.lesson_id, titleOf(l)])); askImport({ rows: targets.map((x) => ({ title: titles.get(x.url) ?? NO_TITLE, to: x.lesson_id && lessonName.get(x.lesson_id) })), onConfirm: send }); } });
    const again = lookButton('다시 조회', 'secondary');
    const table = createResults({ items, platformId: id, availability: platform.operations.IMPORT, nameOf, destinations: destinationsFor(data.lessons, { linked: new Set(listingsOf(id).map((x) => x.lessonId)), unread: data.unread }), onChange(next) { targets = next.targets; go.textContent = next.count > 0 ? `선택한 ${next.count}건 불러오기` : '선택한 항목 불러오기'; go.disabled = !targets; syncSheet(); } });
    /** 기존 업무를 되찾을 수 있도록 보내기 전에 무엇을 보내는지 적어 둔다. */
    async function send(modal) {
      const lookup = { op: 'IMPORT', source, targets, id: null }; keepLookup(store, id, lookup); modal?.setBusy(true, '불러오기를 요청하고 있습니다.'); table.lock(true); again.disabled = true; setButtonBusy(go, true);
      const r = await api.call('I01', { body: { work_id: source, targets } }); if (r.ok) keepLookup(store, id, { ...lookup, id: r.data.work_id }); else if (r.effect === 'none') keepLookup(store, id, { op: 'READ', id: source });
      modal?.setBusy(false); modal?.close('done'); if (gone) return;
      if (r.ok) { follow({ ...lookup, id: r.data.work_id }); return; } if (r.effect === 'unknown') { showUnknown(lookup, { response: r, onRefused: (text) => { paint(); pickAgain(text); } }); return; }
      pickAgain(refusal(r));
    }
    function pickAgain(text) { table.lock(false); again.disabled = Boolean(locked); setButtonBusy(go, false); go.focus(); slot.replaceChildren(alertBox(text)); }
    const at = lastChecked(items); const paint = () => draw({ text: `방금 조회한 결과입니다.${at ? ` ${clock(at)}` : ''}`, note: '제목과 플랫폼에서 확인할 수 있는 상세 정보를 불러옵니다. 원본 레슨에 없는 정보는 임의로 채우지 않습니다.', content: [slot, partly, el('div', { class: 'ui-row' }, saved), table.element].filter(Boolean), buttons: [register('tertiary'), again, go], guideId: 'results', withCards: false });
    if (message) slot.append(alertBox(message));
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
    if (gone) return; forgetLookup(store, id); looked = null; const done = results.filter((r) => r.result === 'confirmed'); const all = done.length === results.length;
    const open = done.length === 1 ? linkButton('레슨 열기', { grade: 'primary', href: `#/lessons/${done[0].lesson_id}` }) : linkButton('레슨 목록 보기', { grade: 'primary', href: '#/lessons' });
    draw({ text: `${results.length}건 가운데 ${done.length}건을 가져왔습니다.`, note: done.length > 0 ? '제목만 가져왔습니다. 나머지는 레슨에서 채워 주세요.' : '', guideId: 'results', withCards: false,
      content: [importReport(results.map((r) => ({ title: titles.get(r.url), target: lookup.targets.find((x) => x.url === r.url), result: r }))), !all && el('p', { class: 'ui-sub' }, '가져오지 못한 등록물은 다시 조회한 뒤 가져올 수 있습니다.'), el('div', { class: 'ui-row' }, button('연결된 등록물 보기', { grade: 'tertiary', onClick: closeLookup }))].filter(Boolean),
      buttons: done.length > 0 ? [lookButton('다시 조회', 'secondary'), open] : [register('secondary'), lookButton('다시 조회')] });
    await refresh();
  }

  const shell = createShell({ current: 'platforms', left, right, main: [header([heading, el('p',{class:'ui-sub'}, '조회 대상: '+targetKind(platform)), lead]), stage, cards], footStart: [footNote], footEnd: [footEnd], view: platformId === null ? 'list' : 'main', back: platformId === null ? null : back });
  drawCards(); const kept = lookups.get(id); if (!kept) { showSaved(); if (lookNow && !locked) look(footEnd.querySelector('.ui-btn--primary')); } else if (kept.op === 'IMPORT' && kept.id === null) showUnknown(kept, { ask: false }); else follow(kept);
  return { element: shell.element, title: pageTitle(name), dispose() { gone = true; watch?.stop(); } };
}

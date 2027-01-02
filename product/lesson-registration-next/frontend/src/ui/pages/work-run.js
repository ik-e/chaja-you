import { companionResult } from '../work/soomgo-profile.js';
import { platformName, titleOf } from '../../core/lesson-list.js';
import { readPrepared } from '../../core/preparation.js';
import { currentSummaryText } from '../../core/work-results.js';
import { estimateWork, estimateTotalWork } from '../../core/work-estimates.js';
import { watchWork } from '../../core/work-state.js';
import { stepStates } from '../../core/work-steps.js';
import { idsOf, operationName, priceOnly, retrySelection } from '../../core/work-targets.js';
import { button, linkButton, setButtonBusy } from '../button.js';
import { el } from '../dom.js';
import { createLogin } from '../overlays/login.js';
import { showDetails } from '../overlays/work.js';
import { createCountdown } from '../platform/waiting.js';
import { statusIndicatorLine } from '../progress.js';
import { createWorkStepCards } from '../step-cards.js';
import { createFrame } from '../work/frame.js';
import { resultCards } from '../work/results.js';
import { reviewCard } from '../work/review.js';

const DOING = '승인한 작업을 차례대로 처리하고 있습니다.';
const APPROVED = '이미 승인했습니다. 내용을 바꾸려면 이번 업무가 끝난 뒤 수정으로 다시 진행하세요.';

/**
 * SCR-020의 ③ 플랫폼 로그인과 ④ 제출 결과. 승인한 뒤의 ①②도 여기서 읽기 전용으로 보인다.
 * 단계는 업무 상태(stage)를 따르고, 사용자가 보는 단계(view)는 누른 때만 바뀐다. 이 화면은 승인을 보내지 않는다.
 */
export async function workRunPage({ api, desk, toast, workId, view = 'login', lessons, go }) {
  const listed = await api.call('P01'); const names = new Map((listed.data ?? []).map((p) => [p.platform_id, p.name])); const nameOf = (id) => platformName(names, id);
  const titles = new Map(lessons.map((l) => [l.lesson_id, titleOf(l)])); const lessonTitle = (id) => titles.get(id) ?? '(삭제된 레슨)';
  const approved = desk.approved(workId); const record = desk.workOf(workId); let operation = record?.operation ?? null; let targets = record?.targets ?? []; const from = record?.from ?? null;
  const steps = createWorkStepCards({ onOpen: open, onLocked: (_, note) => toast.show(`아직 열 수 없습니다. ${note}`, 'warn') }); const frame = createFrame({ steps }); const page = { element: frame.element, title: '' };
  let now = { phase: 'accepted', paused: false, interaction: null, work: null }; let drawn = null; let arrived = false; let watch = null; if (view === 'approve' && !approved) view = 'login';
  const badge = createCountdown(); const status = el('strong'); const detail = el('span', { class: 'ui-sub alert-more' });
  const banner = el('section', { class: 'ui-alert ui-alert--warn work-banner', 'aria-label': '지금 상태' }, el('div', { role: 'status' }, status, detail), badge.element);
  const cancelTargetLogin = async () => {
    const target = now.progress?.find((row) => row.state === 'login_required' && row.platform_id === now.interaction?.platform_id);
    if (!target || !Number.isSafeInteger(target.goal_index)) return { ok: false, message: '로그인 대기 목표를 확인하지 못했습니다. 지금 상태를 다시 확인해 주세요.' };
    return api.call('W03_CANCEL_TARGET_LOGIN', { params: { work_id: workId, goal_index: target.goal_index } });
  };
  const login = createLogin({ note: '로그인하면 이미 승인한 내용만 이어서 처리합니다.', onCheck: () => watch.check(), onCancel: cancelTargetLogin });
  const ended = () => now.phase === 'ended'; const waitingName = () => (now.phase === 'login' ? nameOf(now.interaction.platform_id) : null);

  function open(id) { if(id==='lesson'){const ids=[...new Set(targets.map(t=>t.lesson_id))].filter(id=>titles.has(id));go(ids.length===1?`#/lessons/${ids[0]}`:'#/lessons');return;} view = id; draw(); scrollTo({ top: 0 }); frame.title.focus({ preventScroll: true }); }
  const prev = (id) => button('‹ 이전 단계', { grade: 'secondary', onClick: () => open(id) });
  const checkButton = () => { const b = button('지금 상태 확인', { grade: 'tertiary', onClick: async () => { setButtonBusy(b, true); await watch.check(); setButtonBusy(b, false); } }); return b; };
  const details = (label, results = []) => button(label, { grade: 'tertiary', onClick: () => showDetails({ title: label.replace(' 보기', ''), workId, requestId: approved?.requestId, errors: results.filter((r) => r.error).map((r) => ({ title: `${nameOf(r.platform_id)} · ${lessonTitle(r.lesson_id)}`, error: r.error })) }) });

  /** 업무가 끝나기 전에는 어느 대상이 끝났는지 서버가 알려 주지 않는다. 로그인을 기다리는 곳만 표시한다. */
  function targetTable() {
    const many = new Set(targets.map((t) => t.lesson_id)).size > 1; const id = now.interaction?.platform_id;
    const endedText = (t) => {
      const result = now.work?.results?.find((x) => x.platform_id === t.platform_id && x.lesson_id === t.lesson_id);
      if (!result) return '업무 종료 · 플랫폼별 인증/반영 상태 미확인';
      if (result.external_effect === 'confirmed') return result.applied_update === 'confirmed' || result.applied_update === 'not_required' ? '플랫폼 반영 확인' : '외부 반영 확인 · 올리오 기록 확인 필요';
      if (result.external_effect === 'failed') return '플랫폼 반영 실패';
      if (result.external_effect === 'not_reached') return result.error?.code === 'EXTERNAL_AUTH_REQUIRED' ? '로그인 필요 · 외부 반영 전 중단' : '외부 반영 시작 전 중단';
      return '플랫폼 반영 여부 미확인';
    };
    const row = (t) => {
      const p = (now.progress ?? []).find((x) => x.platform_id === t.platform_id && x.lesson_id === t.lesson_id);
      const mine = p ? p.state === 'login_required' : now.phase === 'login' && t.platform_id === id;
      const effect = p?.external_effect;
      const done = effect === 'confirmed' ? (p.applied_update === 'confirmed' || p.applied_update === 'not_required' ? '반영 확인' : '외부 확인 · 기록 확인 필요') : effect === 'unknown' ? '결과 확인 필요' : '반영되지 않음';
      const text = ended() ? endedText(t) : p?.state === 'ended' ? done : mine ? '로그인 필요 · 로그인을 기다리고 있습니다' : p?.state === 'running' ? '처리 중' : p?.state === 'pending' ? '대기 중' : '차례대로 처리합니다';
      const final=ended()?now.work?.results?.find(x=>x.platform_id===t.platform_id&&x.lesson_id===t.lesson_id):p?.state==='ended'?p:null;
      const state=final?(final.external_effect==='confirmed'&&['confirmed','not_required'].includes(final.applied_update)?'done':final.external_effect==='unknown'||final.external_effect==='confirmed'?'unconfirmed':'failed'):mine?'login':p?.state==='running'&&!now.paused?'running':'waiting';
      const estimate = !ended() && p?.state !== 'ended' && estimateWork(nameOf(t.platform_id), operation);
      return el('tr', { class: mine ? null : 'is-waiting' }, el('th', { scope: 'row' }, many ? `${nameOf(t.platform_id)} · ${lessonTitle(t.lesson_id)}` : nameOf(t.platform_id)), el('td', {}, el('div',{class:'prep-indicator work-indicator','aria-live':'polite'},statusIndicatorLine('',state,text)), estimate && el('span',{class:'ui-sub work-estimate'},'예상 '+estimate)));
    };
    const hasEstimate=!ended()&&targets.some(t=>estimateWork(nameOf(t.platform_id),operation));
    return targets.length > 0 && el('section', { class: 'ui-card' }, el('h2', {}, `승인한 곳 ${targets.length}${many ? '건' : '곳'}`), el('table', { class: 'work-list' }, el('thead', {}, el('tr', {}, el('th', { scope: 'col' }, '플랫폼'), el('th', { scope: 'col' }, '지금 상태'))), el('tbody', {}, targets.map(row))), hasEstimate&&el('p',{class:'ui-sub'},'예상 시간은 플랫폼별 처리 기준이며 대기·로그인 시간은 제외됩니다.'));
  }
  function drawBanner() {
    const { phase, paused, interaction } = now; const stopped = paused ? ' 자동 확인을 멈췄습니다. 지금 상태 확인을 눌러 주세요.' : ''; const name = waitingName();
    const [text, more] = { login: [`${name} 로그인이 필요합니다.`, `로그인하면 이미 승인한 내용만 이어서 처리합니다.`], settling: ['결과를 정리하고 있습니다.', stopped], lost: ['지금 상태를 확인하지 못했습니다.', `업무는 계속되고 있을 수 있습니다.${stopped}`], ended: ['결과가 나왔습니다.', '결과 보기를 누르면 플랫폼마다 확인할 수 있습니다.'] }[phase] ?? [DOING, ''];
    if (status.textContent !== text) status.textContent = text; if (detail.textContent !== more) detail.textContent = more; badge.show(phase === 'login' ? interaction.expires_at : null);
  }
  function draw() {
    const stage = ended() ? 'result' : 'login'; const name = waitingName(); drawBanner();
    const progress = stepStates({ stage, view, readable: Boolean(approved), notes: { login: name ? `${name} 로그인 대기` : ended() ? '인증 상태는 플랫폼별 결과에서 확인' : { settling: '결과 정리 중', lost: '지금 상태 확인 못함' }[now.phase] ?? '차례대로 처리 중' }, percents: { write: 100, approve: 100, login: null, result: 100 } });
    if (ended()) progress[2] = { ...progress[2], state: view==='login'?'now':'open', note: '인증 상태는 플랫폼별 결과에서 확인', percent: null };
    steps.update(progress);
    // 확인할 때마다 다시 그리면 누르려던 버튼의 초점을 잃는다. 보이는 것이 바뀔 때만 그린다.
    const key = [view, stage, name, JSON.stringify(now.progress ?? [])].join('|'); if (key === drawn) return; drawn = key;
    const act = ended() ? button('결과 보기', { grade: 'primary', onClick: () => open('result') }) : name && login.button(name); const watching = !ended() && checkButton(); const toLogin = button('플랫폼 로그인으로 돌아가기', { grade: act ? 'secondary' : 'primary', onClick: () => open('login') });
    const total=estimateTotalWork(targets.map(t=>nameOf(t.platform_id)),operation);
    const put = (d) => { if(d.script==='login'||d.script==='result')d.meta=targets.length?el('div',{class:'work-total-estimate'},el('span',{},'총 예상 시간'),el('strong',{},total??'산정 불가'),el('small',{},'대기·로그인 시간 제외')):null; page.title = `${d.title} · 올리오`; if (frame.element.isConnected) document.title = page.title; frame.draw(d); };
    if (view === 'write') put({ script: 'write', title: operation === 'DELETE' ? '삭제 대상 확인' : operation === 'UPDATE' ? '수정 대상 확인' : '등록 대상 확인', lead: APPROVED, guide: 'work-login', content: [banner, el('section', { class: 'ui-card' }, el('h2', {}, `승인한 할 일: ${operation ? operationName(operation) : '확인 중'}`), el('ul', { class: 'ui-list' }, targets.map((t) => el('li', {}, `${lessonTitle(t.lesson_id)} → ${nameOf(t.platform_id)}${priceOnly(t)?' · 금액만 수정':''}`))))], end: [toLogin, act] });
    else if (view === 'approve') put({ script: 'approve', title: '승인한 내용', lead: APPROVED, guide: 'work-login', content: [banner, el('div', { class: 'review-grid' }, approved.targets.map((t) => reviewCard(readPrepared(t, operation), { name: nameOf(t.platform_id), title: lessonTitle(t.lesson_id), operation, approved: true }).element))], start: [button('레슨 작성 내용 보기', { grade: 'tertiary', onClick: () => open('write') })], end: [toLogin, act] });
    else if (view === 'login') put({ script: 'login', title: '업무 진행 · 필요 시 로그인', guide: 'work-login', content: [banner, targetTable(), !ended() && el('p', { class: 'ui-sub' }, '다른 화면에서도 [진행 중 업무]를 확인할 수 있습니다.')], start: [watching, details('요청 번호 보기')], end: [prev(approved ? 'approve' : 'write'), act] });
    else showResult(put);
  }
  function showResult(put) {
    const { results } = now.work; desk.seen(workId); const retry = (list) => { const selection=retrySelection(operation,list,results,record?.targets??approved?.targets,nameOf); if(desk.retry({workId,from:from??{lesson_id:results[0].lesson_id},operation,...selection}))go('#/work');else toast.show('접수 여부를 먼저 확인해 주세요.','warn'); };
    const alive = from?.lesson_id && !results.some((r) => r.lesson_id === from.lesson_id && r.effects.includes('LESSON_RETIRE')); const home = from?.platform_id ? ['플랫폼으로 돌아가기', `#/platforms/${from.platform_id}`] : alive ? ['레슨으로 돌아가기', `#/lessons/${from.lesson_id}`] : ['레슨 목록 보기', '#/lessons'];
    const batch=desk.session?.work===workId?desk.session.batch:null;
    const prior=batch?.completed?.length&&el('section',{class:'ui-card'},el('h2',{},'앞서 진행한 결과'),batch.completed.map(w=>linkButton(`${operationName(w.operation)} 결과 보기`,{grade:'secondary',href:`#/works/${w.id}`})));
    const next=batch?.remaining?.length&&button('남은 플랫폼 준비',{grade:'primary',onClick:()=>{if(desk.continueBatch(workId))go('#/work');}});
    const remaining=next&&el('section',{class:'ui-card'},el('h2',{},'남은 플랫폼'),batch.remaining.map(g=>el('p',{},`${operationName(g.operation)} · ${g.picks.map(t=>nameOf(t.platform_id)).join(', ')}`)),el('p',{class:'ui-sub'},'아직 승인하거나 실행하지 않았습니다.'));
    put({ script: 'result', title: '결과 확인', lead: currentSummaryText(results, operation, now.work.current_checks ?? []), guide: 'work-result', content: [prior,companionResult(record?.soomgoCompanion??(desk.session?.work===workId?desk.session.soomgoCompanion:null)),...resultCards({ results, currentChecks: now.work.current_checks ?? [], operation, nameOf, titleOf: lessonTitle, fresh: !arrived, onRetry: retry, onLook: (id, lessonId) => { desk.look = id; desk.detailLook = lessonId ? { platform_id: id, lesson_id: lessonId } : null; go(`#/platforms/${id}`); } }),remaining], start: [], end: [prev('login'), linkButton(home[0], { grade: next?'secondary':'primary', href: home[1] }),next] }); arrived = true;
  }
  function showGone() {
    desk.seen(workId); login.close(); badge.stop(); steps.update(stepStates({ stage: 'write', view: 'write' })); page.title = '업무 · 올리오';
    frame.draw({ script: 'login', title: '업무 진행 · 필요 시 로그인', guide: 'work-login', end: [linkButton('레슨 목록 보기', { grade: 'primary', href: '#/lessons' })], content: [el('div', { class: 'ui-alert ui-alert--error', role: 'alert' }, el('span', {}, '업무를 찾을 수 없습니다. 등록 결과는 플랫폼 화면에서 조회해 확인해 주세요.'))] });
  }

  draw();
  watch = watchWork({ call: api.call, workId, onChange(next) {
    // 조회나 불러오기의 업무 번호로 들어오면 여기서 보일 결과가 아니다.
    if (next.phase === 'gone' || (next.work && !['CREATE', 'UPDATE', 'DELETE'].includes(next.work.operation))) { watch?.stop(); showGone(); return; }
    now = next; if (next.phase !== 'lost') login.sync(next.interaction, waitingName());
    if (next.work) { operation = next.work.operation; targets = next.work.results.map((r)=>priceOnly(r)?r:record?.targets.find((t)=>t.lesson_id===r.lesson_id&&t.platform_id===r.platform_id)??idsOf(r)); if (view === 'login') view = 'result'; }
    draw();
  } });
  page.dispose = () => { watch.stop(); login.close(); badge.stop(); };
  return page;
}

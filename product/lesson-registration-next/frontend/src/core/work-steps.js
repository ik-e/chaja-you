const ORDER = ['write', 'approve', 'login', 'result'];
const LOST = '새로고침해서 내용을 다시 볼 수 없음';

/**
 * 네 단계 카드의 상태(계획안 8.5의 (7)). 카드를 누를 때와 이전 단계가 같은 규칙을 쓴다.
 * stage: 업무가 실제로 와 있는 단계, view: 지금 보는 단계, readable: 준비하거나 승인한 내용을 이 화면이 가지고 있는지, lost: 새로고침으로 준비 내용을 잃었는지
 */
export function stepStates({ stage, view, readable = false, lost = false, notes = {}, percents = {} }) {
  const at = ORDER.indexOf(stage); const approved = at >= 2;
  const state = (id, i) => {
    if (id === view) return 'now';
    if (id === 'approve' && (approved ? !readable : at === 0 && !readable)) return 'locked';
    if (id === 'approve' && at === 0) return 'open';
    if (i > at) return 'locked';
    return id === 'login' && at === 2 ? 'running' : 'done';
  };
  const why = { approve: approved || lost ? LOST : '플랫폼 로그인 및 등록물 확인 후 열림', login: '승인하면 열림', result: '처리가 끝나면 열림' };
  return ORDER.map((id, i) => { const s = state(id, i); return { state: s, note: s === 'locked' ? why[id] : notes[id] ?? { write: '플랫폼 선택 및 로그인', approve: approved ? '승인한 내용 보기' : '준비 결과 보기', login: at === 2 ? '차례대로 처리 중' : '처리 끝남', result: '결과 보기' }[id], percent: percents[id] ?? null }; });
}

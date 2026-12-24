/**
 * 화면을 열기 전에 로그인 여부와 레슨 수를 확인한다(계획안 8.2).
 * kind: guest | retired | failed | member(목록이 필요 없는 화면) | first(레슨 0개) | lessons | lessons-failed
 * 목록 조회 실패를 '레슨 없음'으로 다루지 않는다.
 */
export async function loadEntry(api, { lessons }) {
  const account = await api.call('A02');
  if (!account.ok) return { kind: refusal(account) ?? 'failed', failure: account };
  const { settings } = account.data;
  if (!lessons) return { kind: 'member', settings };
  const list = await api.call('L02');
  if (!list.ok) return { kind: refusal(list) ?? 'lessons-failed', settings, failure: list };
  return { kind: list.data.length > 0 ? 'lessons' : 'first', settings, lessons: list.data };
}
const refusal = (r) => ({ AUTH_REQUIRED: 'guest', ACCOUNT_RETIRED: 'retired' })[r.code];

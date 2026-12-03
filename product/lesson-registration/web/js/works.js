// 크몽 등록 업무(준비) 저장 로직(IF-03, W01/W02). DOM 없음.
// 규칙: 서버 응답으로만 상태를 갱신한다(API 연결표 3-2). 응답을 못 받은 수정은 같은 키·같은 내용으로만 다시 보낸다.
import { newKey } from "./api.js";

export const KMONG_GOAL = { platform_id: "PL01", goal_key: "kmong.product", operation: "REGISTER", target: { kind: "NEW", new_slot: "main", path: "/product" } };

export function createWorkSession(api) {
  const s = { workId: null, work: null, pending: null };

  const goal = () => s.work?.goals?.[0] || null;
  const take = (work) => { s.work = work; return goal(); };

  async function create(lessonId, externalAccountId) {
    const key = newKey();
    const body = { environment: "MOCK", lesson_id: lessonId, goals: [{ ...KMONG_GOAL, external_account_id: externalAccountId }], request_key: key };
    const res = await api.post("/v1/works", body);
    if (res.unknown) { s.pending = { kind: "create", key, body }; return { kind: "unknown", result: res }; }
    if (!res.ok) return { kind: "rejected", result: res };
    s.workId = res.data.receipt.work_id;
    take(res.data.current_work);
    return { kind: "created" };
  }

  /** 저장해 둔 업무를 다시 연다. 없어졌거나 접근할 수 없으면 notfound. */
  async function open(workId) {
    const res = await api.get(`/v1/works/${workId}`);
    if (res.unknown) return { kind: "unknown", result: res };
    if (res.status === 404) return { kind: "notfound" };
    if (!res.ok) return { kind: "rejected", result: res };
    s.workId = workId;
    take(res.data);
    return { kind: "opened" };
  }

  /** 강사가 입력한 값을 업무에 전달해 다시 준비한다. 서버가 돌려준 이슈·상태로 화면을 갱신한다. */
  async function prepare(answers) {
    if (s.pending) return { kind: "unknown", pending: true };
    const g = goal();
    const key = newKey();
    const body = {
      expected_selection_change_no: s.work.selection_change_no, request_key: key,
      edits: [{ action: "CHANGE", goal_id: g.item.goal_id, prep_token: g.prep_token, answers }],
    };
    return sendEdit(key, body);
  }

  async function sendEdit(key, body) {
    const res = await api.patch(`/v1/works/${s.workId}`, body);
    if (res.unknown) { s.pending = { kind: "edit", key, body }; return { kind: "unknown", result: res }; }
    s.pending = null;
    if (res.ok) { take(res.data.current_work); return { kind: "prepared" }; }
    if (res.problem?.code === "STALE_REVISION") return { kind: "stale", result: res };
    return { kind: "rejected", result: res };
  }

  async function retryPending() {
    if (!s.pending) return { kind: "none" };
    const { kind, key, body } = s.pending;
    if (kind === "edit") return sendEdit(key, body);
    const res = await api.post("/v1/works", body);
    if (res.unknown) return { kind: "unknown", result: res };
    s.pending = null;
    if (!res.ok) return { kind: "rejected", result: res };
    s.workId = res.data.receipt.work_id; take(res.data.current_work);
    return { kind: "created" };
  }

  /** 서버의 현재 업무 상태를 다시 읽는다(충돌·확인용, 쓰기 없음). */
  const reload = () => open(s.workId);

  return {
    create, open, prepare, retryPending, reload,
    get workId() { return s.workId; },
    get work() { return s.work; },
    get pending() { return s.pending; },
    goal,
    issues: () => goal()?.issues || [],
    ready: () => goal()?.review?.ready === true,
    reset() { s.workId = null; s.work = null; s.pending = null; },
  };
}

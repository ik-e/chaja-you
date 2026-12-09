// 크몽 로그인(W03) 저장 로직. DOM 없음.
// 규칙: ① viewer_grant는 메모리에만 두고 저장·로그·URL에 남기지 않는다(1회용). ② 로그인 완료 표시는 서버가 돌려준
// FINISH 결과(state=VERIFIED, availability=USABLE, 쓰기이면 permission=GRANTED, account_check=MATCHED)일 때만 한다.
// ③ 응답을 못 받은 요청은 같은 키·같은 내용으로만 다시 보낸다. 다시 보내 받은 응답에는 grant가 없으므로 REFRESH로 새로 받는다.
import { newKey } from "./api.js";

const PATH = "/v1/access-contexts/authentication";

/** FINISH/STATUS의 current를 화면 판정으로 바꾼다. 서버 값만 보고, 하나라도 부족하면 완료로 보지 않는다. */
export function judge(current, { write = true } = {}) {
  if (!current) return { code: "none", done: false };
  const a = current.access || {};
  if (current.state === "VERIFIED") {
    const ok = a.availability === "USABLE" && a.access_block === "UNBLOCKED" && a.account_check === "MATCHED"
      && (!write || a.permission === "GRANTED");
    if (ok) return { code: "verified", done: true };
    if (a.account_check === "MISMATCHED") return { code: "mismatch", done: false };
    if (a.permission === "DENIED") return { code: "denied", done: false };
    return { code: "unusable", done: false };
  }
  if (current.state === "HUMAN") return { code: "human", done: false };
  if (current.state === "BLOCKED" || a.access_block === "BLOCKED") return { code: "blocked", done: false };
  if (current.state === "CLOSED") return { code: "closed", done: false };
  return { code: "unknown", done: false };
}

export const JUDGE_TEXT = {
  verified: "로그인을 확인했습니다. 이 업무에 쓸 수 있는 상태입니다.",
  human: "아직 로그인을 마치지 않았습니다. 로그인 화면에서 로그인한 뒤 '로그인 완료'를 눌러 주세요.",
  mismatch: "연결한 크몽 계정과 다른 계정으로 로그인했습니다. 이 접근은 쓸 수 없으니 다시 시도해 주세요.",
  denied: "이 계정에는 등록 권한이 없습니다.",
  blocked: "로그인이 차단되었습니다. 새로 시작해 주세요.",
  closed: "로그인이 닫혔습니다. 새로 시작해 주세요.",
  unusable: "로그인은 확인됐지만 지금은 쓸 수 없는 상태입니다.",
  unknown: "로그인 결과를 확인하지 못했습니다. 이 접근은 쓸 수 없으니 새로 시작해 주세요.",
  none: "",
};

/** 보존 상태 한 줄. 서버가 확인해 준 값만 말하고, 확인하지 못했으면 '미확인'이다. 비밀값은 다루지 않는다. */
export function retentionText({ access, retained, retainedUntil, retentionUnknown } = {}, now = Date.now()) {
  if (access?.reused) return { state: "reused", text: "보존한 합성 로그인 상태를 새 실행 문맥에서 다시 확인했습니다 · 로그인 생략." };
  if (retentionUnknown) return { state: "unknown", text: "로그인 보존 여부를 확인하지 못했습니다." };
  if (!retained) return { state: "none", text: "로그인 상태를 보존하지 않았습니다. 새로 시작하면 다시 로그인합니다." };
  const until = Date.parse(retainedUntil || "");
  if (Number.isFinite(until) && until <= now) return { state: "expired", text: "보존 시간이 지났습니다. 다시 로그인해야 합니다." };
  const at = Number.isFinite(until) ? new Date(until).toLocaleTimeString("ko-KR", { hour: "2-digit", minute: "2-digit" }) : null;
  return { state: "retained", text: `합성 로그인 상태를 보존했습니다${at ? ` · ${at}까지` : ""} · 이 시간 안의 새 등록은 로그인 없이 다시 확인합니다.` };
}

export function createAuthSession(api) {
  const s = { access: null, current: null, grant: null, pending: null, scopeNo: null, retained: false, retainedUntil: null, retentionUnknown: false };

  const scopeOf = (work) => {
    const g = work.goals[0];
    return { purpose: "WORK_GOAL", work_id: work.work_id, goal_id: g.item.goal_id, expected_selection_change_no: work.selection_change_no };
  };

  function adopt(data) {
    const r = data.receipt || {};
    if (r.access_id) s.access = { accessId: r.access_id, generation: r.generation };
    if (data.current) s.current = data.current;
    if (data.grant) s.grant = data.grant;
  }

  const humanLogin = new Set(); // 사람이 직접 로그인 창을 연 접근. 재시도로 grant가 안 와도 재사용이 아니다.
  /** 재사용 표시: 서버가 current.reused를 주면 그 값만 따른다(R03 제안). 아직 없는 서버에서는 'OPEN이 grant 없이 확인됨'으로 추정하되 사람이 연 접근은 제외한다. */
  function markReused(kind, data) {
    if (!s.access) return;
    if (data.grant) humanLogin.add(s.access.accessId);
    const verified = data.current?.state === "VERIFIED";
    if (typeof data.current?.reused === "boolean") s.access.reused = data.current.reused && verified;
    else if (kind === "OPEN" && !data.grant && verified && !humanLogin.has(s.access.accessId)) s.access.reused = true;
  }

  async function send(kind, key, body) {
    const res = await api.post(PATH, body);
    if (res.unknown) { s.pending = { kind, key, body }; return { kind: "unknown", result: res }; }
    s.pending = null;
    if (!res.ok) return { kind: "rejected", result: res };
    if (res.status === 202) return { kind: "reserved", result: res };
    adopt(res.data);
    markReused(kind, res.data);
    return { kind: "ok", replayedWithoutGrant: kind !== "STATUS" && !res.data.grant && (kind === "OPEN" || kind === "REFRESH") };
  }

  /** 새 로그인 시작. grant는 처음 한 번만 응답에 들어 있다. */
  function open(work) {
    if (s.pending) return Promise.resolve({ kind: "unknown", pending: true });
    const key = newKey();
    s.scopeNo = work.selection_change_no;
    return send("OPEN", key, { action: "OPEN", request_key: key, scope: scopeOf(work) });
  }
  function refresh() {
    if (!s.access) return Promise.resolve({ kind: "none" });
    if (s.pending) return Promise.resolve({ kind: "unknown", pending: true });
    const key = newKey(); s.grant = null;
    return send("REFRESH", key, { action: "REFRESH", request_key: key, access_id: s.access.accessId, generation: s.access.generation });
  }
  function finish() {
    if (!s.access) return Promise.resolve({ kind: "none" });
    if (s.pending) return Promise.resolve({ kind: "unknown", pending: true });
    const key = newKey(); s.grant = null;
    return send("FINISH", key, { action: "FINISH", request_key: key, access_id: s.access.accessId, generation: s.access.generation });
  }
  function close() {
    if (!s.access) return Promise.resolve({ kind: "none" });
    if (s.pending) return Promise.resolve({ kind: "unknown", pending: true });
    const key = newKey(); s.grant = null;
    return send("CLOSE", key, { action: "CLOSE", request_key: key, access_id: s.access.accessId, generation: s.access.generation });
  }
  /** 저장된 값만 읽는다(쓰기 없음). 새로고침 뒤 상태 복원에 쓴다. */
  async function status(access = s.access, scopeNo = s.scopeNo) {
    if (!access) return { kind: "none" };
    const res = await api.post(PATH, { action: "STATUS", access_id: access.accessId, generation: access.generation });
    if (res.unknown) return { kind: "unknown", result: res };
    if (res.status === 404) return { kind: "notfound" };
    if (!res.ok) return { kind: "rejected", result: res };
    s.access = access; s.current = res.data.current; s.scopeNo = scopeNo;
    if (typeof s.current?.reused === "boolean") s.access.reused = s.current.reused && s.current.state === "VERIFIED";
    return { kind: "ok" };
  }
  async function retryPending() {
    if (!s.pending) return { kind: "none" };
    const { kind, key, body } = s.pending;
    const r = await send(kind, key, body);
    // 다시 보낸 OPEN/REFRESH 응답에는 grant가 없다 → 호출 쪽이 REFRESH로 새 grant를 받는다.
    return r;
  }

  /** 별도 동의 뒤에만 현재 합성 로그인 상태의 보존을 요청한다. locator는 화면 상태로 가져오지 않는다. */
  const adoptRetention = (data) => {
    s.retained = data?.retained === true;
    s.retainedUntil = s.retained ? data.expires_at || null : null;
    s.retentionUnknown = false;
  };

  async function retainSynthetic() {
    if (!s.access || !judge(s.current, { write: true }).done) return { kind: "unusable" };
    const res = await api.post(`/v2/access-contexts/${s.access.accessId}/retentions`, {
      generation: s.access.generation, consent: "RETAIN_SYNTHETIC_AUTH",
    });
    if (res.unknown) { s.retentionUnknown = true; return { kind: "unknown", result: res }; }
    if (!res.ok) return { kind: "rejected", result: res };
    adoptRetention(res.data);
    return { kind: "ok", retained: s.retained };
  }

  async function retentionStatus() {
    if (!s.access) return { kind: "none" };
    const res = await api.get(`/v2/access-contexts/${s.access.accessId}/retentions`, {
      query: { generation: s.access.generation },
    });
    if (res.unknown) { s.retentionUnknown = true; return { kind: "unknown", result: res }; }
    if (!res.ok) { s.retentionUnknown = true; return { kind: "rejected", result: res }; }
    adoptRetention(res.data);
    return { kind: "ok", retained: s.retained };
  }

  async function revokeRetained() {
    if (!s.access || !s.retained) return { kind: "none" };
    const res = await api.del(`/v2/access-contexts/${s.access.accessId}/retentions`, {
      query: { generation: s.access.generation },
    });
    if (res.unknown) return { kind: "unknown", result: res };
    if (!res.ok) return { kind: "rejected", result: res };
    s.retained = false; s.retainedUntil = null;
    const checked = await status(s.access, s.scopeNo);
    if (checked.kind !== "ok") return checked;
    return { kind: "ok", revoked: res.data?.revoked === true };
  }

  return {
    open, refresh, finish, close, status, retryPending, retainSynthetic, retentionStatus, revokeRetained,
    takeGrant() { const g = s.grant; s.grant = null; return g; },
    get hasGrant() { return !!s.grant; },
    get access() { return s.access; },
    /** 이 접근을 연 시점의 업무 선택 번호. 준비를 다시 하면 번호가 바뀌어 이 접근은 낡은 것이 된다. */
    get scopeNo() { return s.scopeNo; },
    get current() { return s.current; },
    get retained() { return s.retained; },
    get retainedUntil() { return s.retainedUntil; },
    get retentionUnknown() { return s.retentionUnknown; },
    get pending() { return s.pending; },
    reset() { s.access = null; s.current = null; s.grant = null; s.pending = null; s.scopeNo = null; s.retained = false; s.retainedUntil = null; s.retentionUnknown = false; },
  };
}

// 레슨 편집본·최신본 저장 로직(IF-01/07, ADR-004). 화면과 분리해 시험할 수 있게 DOM을 쓰지 않는다.
//
// 서버에서 확인한 규칙(R03 v03, 2026-12-03 실제 호출):
//  - 저장 기준(base_revision, draft_generation, edit_id)은 서버 편집본 조회 값을 그대로 쓴다. 화면이 추정하지 않는다.
//  - 최신본을 확정해도 편집본은 닫히지 않고, 편집본의 base_revision은 확정 전 값에 머문다.
//    그 뒤 첫 저장은 rebase=true + base_revision=현재 최신본이어야 한다. 이는 편집본 내용이 최신본과 같을 때만
//    자동으로 한다(잃을 내용이 없음). 다르면 다른 창의 변경일 수 있으므로 충돌로 보고 사용자가 고른다.
//  - request_key/save_token은 사용자 단위로 유일해야 한다(같은 키에 다른 내용이면 409). 행동마다 새로 만든다.
//  - 응답을 받지 못하면 같은 키·같은 내용으로만 다시 보낸다. 영수증이 없다는 것(404)은 "반영되지 않음"이 아니다.
import { newKey } from "./api.js";

export const SCHEMA = "v2";

/** 키 순서와 무관한 JSON 동등 비교(서버 jsonb는 키 순서를 바꿔 돌려준다). */
export const sameJson = (a, b) => JSON.stringify(sortKeys(a)) === JSON.stringify(sortKeys(b));
function sortKeys(v) {
  if (Array.isArray(v)) return v.map(sortKeys);
  if (v && typeof v === "object") return Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortKeys(v[k])]));
  return v;
}

/** 화면 값 {key: value|null} → 서버 content. 비어 있는 칸은 보내지 않는다. */
export function toContent(values) {
  const common = {};
  for (const [key, value] of Object.entries(values)) {
    if (value !== null && value !== undefined && value !== "") common[key] = { presence: "VALUE", value };
  }
  return { schema_version: SCHEMA, overrides: {}, common };
}

/** 서버 content → 화면 값. */
export function fromContent(content) {
  const out = {};
  for (const [key, field] of Object.entries(content?.common || {})) {
    if (field?.presence === "VALUE") out[key] = field.value;
  }
  return out;
}

export function createLessonSession(api) {
  const s = {
    lessonId: null,
    draft: null, // 서버 편집본 조회 값: {base_revision, draft_generation, edit_id, content?, current_latest_revision}
    latest: null, // {revision, content} | null
    applied: false,
    pending: null, // 응답을 받지 못한 저장: {token, body}
    pendingCommit: null, // 응답을 받지 못한 확정: {key, body}
  };

  const view = () => ({ lessonId: s.lessonId, draft: s.draft, latest: s.latest, applied: s.applied, pending: s.pending, pendingCommit: s.pendingCommit });

  async function refresh(lessonId = s.lessonId) {
    const [d, l] = await Promise.all([
      api.get(`/v1/lessons/${lessonId}/draft`),
      api.get(`/v1/lessons/${lessonId}`, { query: { include_latest: "true" } }),
    ]);
    return { d, l };
  }

  /** 레슨 불러오기. 없으면 {exists:false}(새 레슨으로 시작), 서버 오류·무응답은 그대로 돌려준다. */
  async function load(lessonId) {
    const { d, l } = await refresh(lessonId);
    const missing = d.status === 404 && l.status === 404;
    if (!missing && (!d.ok || !l.ok)) return { ok: false, result: d.ok ? l : d };
    if (s.lessonId !== lessonId) {
      s.pending = null;
      s.pendingCommit = null;
    }
    s.lessonId = lessonId;
    if (missing) {
      s.draft = null; s.latest = null; s.applied = false;
      return { ok: true, exists: false };
    }
    s.draft = d.data;
    s.latest = l.data.latest || null;
    s.applied = !!l.data.copies?.applied;
    return { ok: true, exists: true };
  }

  const hasOpenDraft = () => !!s.draft?.edit_id;
  const latestRev = () => s.draft?.current_latest_revision ?? s.latest?.revision ?? 0;
  const lagsLatest = () => hasOpenDraft() && s.draft.base_revision < latestRev();

  /** 지금 편집본으로 저장할 수 있는 요청 본문. 기준값은 서버 조회 값만 쓴다. */
  function buildSave(content, trigger, rebase) {
    const token = newKey();
    if (!s.draft) {
      return { token, body: { mode: "CREATE", base_revision: 0, draft_generation: 0, edit_id: null, save_token: token, trigger, content } };
    }
    const open = hasOpenDraft();
    const body = {
      mode: "UPDATE",
      base_revision: open && !rebase ? s.draft.base_revision : latestRev(),
      draft_generation: s.draft.draft_generation,
      edit_id: open ? s.draft.edit_id : null,
      save_token: token,
      trigger,
      content,
    };
    if (rebase) body.rebase = true;
    return { token, body };
  }

  /** 편집본 저장. 결과 종류: saved | conflict | rejected | unknown. */
  async function save(content, trigger = "EXPLICIT", { rebase = false } = {}) {
    if (s.pending) return { kind: "unknown", pending: true, reason: "확인되지 않은 이전 저장이 있습니다." };
    // 확정 뒤 편집본이 최신본보다 뒤처졌고 내용이 같으면 잃을 것이 없으므로 기준을 최신본으로 올린다.
    const autoRebase = rebase || (lagsLatest() && s.latest && sameJson(s.draft.content, s.latest.content));
    const { token, body } = buildSave(content, trigger, autoRebase && hasOpenDraft());
    return send(token, body);
  }

  async function send(token, body) {
    const res = await api.put(`/v1/lessons/${s.lessonId}/draft`, body);
    if (res.unknown) {
      s.pending = { token, body };
      return { kind: "unknown", result: res };
    }
    if (res.ok) {
      s.pending = null;
      s.draft = res.data.current_draft;
      return { kind: "saved", receipt: res.data.receipt, changed: res.data.receipt?.changed };
    }
    if (res.problem?.code === "DRAFT_BASIS_CONFLICT") {
      return { kind: "conflict", server: res.problem };
    }
    return { kind: "rejected", result: res };
  }

  /** 무응답이었던 저장을 같은 키로 확인한다. 영수증이 정확히 있을 때만 "저장됨"으로 본다. */
  async function resolvePending() {
    if (!s.pending) return { kind: "none" };
    const { token } = s.pending;
    const res = await api.get("/v1/commands/DRAFT_SAVE", { query: { request_key: token } });
    if (res.unknown) return { kind: "unreachable" };
    if (res.ok && res.data?.state === "COMMITTED") {
      s.pending = null;
      const d = await api.get(`/v1/lessons/${s.lessonId}/draft`);
      if (d.ok) s.draft = d.data;
      return { kind: "confirmed", receipt: res.data };
    }
    // 기록 없음(404)은 반영되지 않았다는 뜻이 아니다. 같은 키로 다시 보내는 것만 안전하다.
    return { kind: "no_receipt", result: res };
  }

  /** 확인되지 않은 저장을 같은 키·같은 내용으로 다시 보낸다(같은 영수증이 돌아오거나 처음 반영됨). */
  async function retryPending() {
    if (!s.pending) return { kind: "none" };
    const { token, body } = s.pending;
    return send(token, body);
  }

  /** 충돌 뒤 서버의 현재 편집본을 읽어 온다(쓰기 없음). */
  async function readServerDraft() {
    const d = await api.get(`/v1/lessons/${s.lessonId}/draft`);
    if (d.ok) s.draft = d.data;
    return d;
  }

  /** 사용자가 "내 입력으로 덮어쓰기"를 명시적으로 고른 경우에만 호출. 서버의 현재 기준을 다시 읽어 그 위에 쓴다. */
  async function overwriteWithMine(content) {
    const d = await readServerDraft();
    if (!d.ok) return { kind: d.unknown ? "unknown" : "rejected", result: d };
    return save(content, "EXPLICIT", { rebase: hasOpenDraft() });
  }

  /** 최신본 확정. 반드시 방금 저장된 편집본 기준으로만 보낸다. */
  async function commit() {
    if (s.pendingCommit) return { kind: "unknown", pending: true };
    if (!hasOpenDraft()) return { kind: "rejected", result: { problem: { message: "저장된 편집본이 없습니다." } } };
    const key = newKey();
    return sendCommit(key, {
      mode: "FROM_DRAFT",
      request_key: key,
      base_revision: s.draft.base_revision,
      draft_generation: s.draft.draft_generation,
      edit_id: s.draft.edit_id,
    });
  }

  async function sendCommit(key, body) {
    const res = await api.post(`/v1/lessons/${s.lessonId}/latest`, body);
    if (res.unknown || res.status === 202) {
      s.pendingCommit = { key, body };
      return { kind: "unknown", key, result: res };
    }
    s.pendingCommit = null;
    if (res.problem?.code === "DRAFT_BASIS_CONFLICT") return { kind: "conflict", server: res.problem };
    if (!res.ok) return { kind: "rejected", result: res };
    // 확정은 편집본을 닫지 않는다. 서버 값을 다시 읽어 세 값을 갱신한다.
    const { d, l } = await refresh();
    if (!d.ok || !l.ok || !l.data?.latest || !Number.isInteger(res.data?.latest_change_no)
        || l.data.latest.revision < res.data.latest_change_no) {
      s.pendingCommit = { key, body };
      return { kind: "unknown", key, result: d.ok ? l : d };
    }
    s.draft = d.data;
    s.latest = l.data.latest;
    s.applied = !!l.data.copies?.applied;
    if (s.latest.revision !== res.data.latest_change_no
        || s.draft.current_latest_revision !== s.latest.revision) return { kind: "conflict" };
    return { kind: "committed", receipt: res.data };
  }

  /** 무응답이었던 확정을 같은 키·같은 내용으로 다시 보낸다(이미 반영됐으면 같은 영수증). */
  async function retryCommit() {
    if (!s.pendingCommit) return { kind: "none" };
    return sendCommit(s.pendingCommit.key, s.pendingCommit.body);
  }

  return { view, load, save, resolvePending, retryPending, readServerDraft, overwriteWithMine, commit, retryCommit, hasOpenDraft, lagsLatest,
           get lessonId() { return s.lessonId; }, setLesson(id) { s.lessonId = id; s.draft = null; s.latest = null; s.applied = false; s.pending = null; s.pendingCommit = null; } };
}

// 1단계 작성 화면(P1): 입력·임시저장·확정 저장·초안 복원·충돌/응답 유실 처리. UI-01~06, 21, 23.
// 원칙: 서버 응답이 정확히 확인되기 전에는 "저장됨"을 표시하지 않고, 어떤 경우에도 내 입력을 지우지 않는다.
import { FIELDS, validate, won } from "./lesson-fields.js";
import { fromContent, sameJson, toContent } from "./lessons.js";
import { esc, problemHTML } from "./ui.js";

const LESSON_KEY = "lr.lesson";
const AUTOSAVE_MS = 2500;

export function createWriteStage() {
  let ctx, root, lesson, timer, alive = false;
  let raw = {}; // 화면 입력(문자열)
  let status = "idle"; // idle | dirty | saving | saved
  let fieldErrors = {};
  let alertHTML = "";
  let note = ""; // 복원 안내
  let conflict = null; // {mine: values, server: draftView}
  let busy = false;
  let list = [];

  const q = (sel) => root.querySelector(sel);
  const content = () => toContent(validate(raw).values);
  const serverContent = () => lesson.view().draft?.content;
  const isDirty = () => !sameJson(content().common, (serverContent() || toContent({})).common);

  // ---------- 그리기 ----------
  function formHTML() {
    return FIELDS.map((f) => {
      const v = raw[f.key] ?? "";
      const err = fieldErrors[f.key];
      const control = f.type === "textarea"
        ? `<textarea id="f-${esc(f.key)}" data-key="${esc(f.key)}" rows="4" maxlength="${f.max}">${esc(v)}</textarea>`
        : `<input id="f-${esc(f.key)}" data-key="${esc(f.key)}" type="text" ${f.type === "int" ? 'inputmode="numeric"' : ""} value="${esc(v)}" autocomplete="off">`;
      return `<div class="field${err ? " is-err" : ""}">
        <label for="f-${esc(f.key)}">${esc(f.label)}${f.required ? ' <i class="req" title="필수">*</i>' : ' <span class="opt">선택</span>'}${f.unit ? `<span class="unit">${esc(f.unit)}</span>` : ""}</label>
        ${control}
        <p class="hint">${esc(f.hint || "")}</p>
        <p class="err" data-err="${esc(f.key)}">${esc(err || "")}</p></div>`;
    }).join("");
  }

  function summaryOf(c) {
    const v = fromContent(c);
    return v["lesson.title"] ? `${esc(v["lesson.title"])} · ${won(v["lesson.price"])}` : "—";
  }

  function threeValuesHTML() {
    const { draft, latest, applied } = lesson.view();
    const open = lesson.hasOpenDraft();
    return `<ul class="three">
      <li><b>편집본</b><span>${open ? summaryOf(draft.content) : "저장된 편집본 없음"}</span><small>${open ? `서버에 ${draft.draft_generation}번째 저장 · 확정 전 작업본` : "임시저장하면 생깁니다"}</small></li>
      <li><b>최신본</b><span>${latest ? summaryOf(latest.content) : "아직 확정 안 함"}</span><small>${latest ? `v${latest.revision} · 크몽 준비에 쓰이는 값` : "확정 저장하면 생깁니다"}</small></li>
      <li><b>반영 확인값</b><span>${applied ? "있음(결과 단계에서 확인)" : "아직 없음"}</span><small>크몽 접수가 독립 확인된 값만 표시됩니다</small></li></ul>
      <p class="fine">임시저장과 확정 저장은 크몽에 올라간 값을 바꾸지 않습니다.</p>`;
  }

  function statusText() {
    if (status === "saving") return "저장 중…";
    if (lesson.view().pending) return "서버 응답을 못 받음 — 저장 여부 미확인";
    if (status === "saved" && !isDirty()) return "서버에 저장됨";
    if (isDirty()) return "아직 저장되지 않은 입력이 있습니다";
    return lesson.hasOpenDraft() ? "서버 편집본과 같음" : "입력 전";
  }

  function conflictHTML() {
    if (!conflict) return "";
    const mine = conflict.mine, server = fromContent(conflict.server?.content);
    const rows = FIELDS.map((f) => {
      const a = mine[f.key] ?? "—", b = server[f.key] ?? "—";
      const diff = String(a) !== String(b);
      return `<tr class="${diff ? "diff" : ""}"><th>${esc(f.label)}</th><td>${esc(a)}</td><td>${esc(b)}</td></tr>`;
    }).join("");
    return `<div class="alert is-err" role="alert" data-conflict><p><b>다른 창에서 이미 저장되어 있습니다.</b> 내 입력은 그대로 남아 있고, 고르기 전에는 아무것도 덮어쓰지 않습니다.</p>
      <table class="cmp"><thead><tr><th></th><th>내 입력</th><th>서버 편집본</th></tr></thead><tbody>${rows}</tbody></table>
      <div class="btn-row"><button class="btn is-primary" data-act="overwrite">내 입력으로 덮어쓰기</button>
      <button class="btn" data-act="adopt">서버 값 불러오기(내 입력은 버림)</button></div></div>`;
  }

  function pendingHTML() {
    const { pending, pendingCommit } = lesson.view();
    if (!pending && !pendingCommit) return "";
    return `<div class="alert is-warn" role="alert" data-pending><p><b>서버 응답을 받지 못했습니다.</b> ${pendingCommit ? "확정" : "저장"}이 됐는지 아직 알 수 없습니다. 내 입력은 그대로입니다.</p>
      <div class="btn-row"><button class="btn" data-act="${pendingCommit ? "retry-commit" : "check"}">${pendingCommit ? "같은 내용으로 확정 다시 시도" : "저장 여부 확인"}</button>
      ${pending ? '<button class="btn" data-act="retry">같은 내용으로 다시 저장</button>' : ""}</div>
      <p class="fine">같은 요청으로 다시 보내므로 두 번 반영되지 않습니다.</p></div>`;
  }

  function pickerHTML() {
    const cur = lesson.lessonId;
    const opts = list.map((l) => `<option value="${esc(l.lesson_id)}" ${l.lesson_id === cur ? "selected" : ""}>${esc(l.latest?.title || l.draft?.title || "(제목 없음)")}${l.copies?.latest ? " · 확정됨" : " · 초안"}</option>`).join("");
    const isNew = !list.some((l) => l.lesson_id === cur);
    return `<div class="picker"><label for="pick">작업할 레슨</label>
      <select id="pick"><option value="" ${isNew ? "selected" : ""}>새 레슨</option>${opts}</select>
      <button class="btn" data-act="new">새 레슨 시작</button></div>`;
  }

  function sideHTML() {
    const v = lesson.view();
    const committed = !!v.latest;
    return `<h3>저장 상태</h3>
      <p class="status" data-status>${esc(statusText())}</p>
      ${note ? `<p class="fine" data-note>${esc(note)}</p>` : ""}
      ${threeValuesHTML()}
      <div class="btn-row">
        <button class="btn" data-act="save" ${busy ? "disabled" : ""}>임시저장</button>
        <button class="btn is-primary" data-act="commit" ${busy || conflict ? "disabled" : ""}>확정 저장</button></div>
      ${committed ? `<div class="btn-row"><button class="btn is-primary" data-act="next" ${busy ? "disabled" : ""}>크몽 준비로 →</button></div>` : ""}`;
  }

  function renderSide() {
    q("[data-side]").innerHTML = sideHTML();
    q("[data-alerts]").innerHTML = alertHTML + conflictHTML() + pendingHTML();
  }

  function renderAll() {
    root.innerHTML = `<div data-alerts></div>${pickerHTML()}
      <div class="grid"><div class="card"><h3>레슨 작성</h3><div data-form>${formHTML()}</div></div>
      <div class="card pink" data-side></div></div>`;
    renderSide();
  }

  // ---------- 동작 ----------
  function showFieldErrors(errors) {
    fieldErrors = errors;
    for (const f of FIELDS) {
      const p = q(`[data-err="${f.key}"]`);
      if (p) { p.textContent = errors[f.key] || ""; p.closest(".field")?.classList.toggle("is-err", !!errors[f.key]); }
    }
  }

  function setBusy(v) { busy = v; renderSide(); }

  function handleSaved(r) {
    alertHTML = "";
    status = "saved";
    conflict = null;
    note = r.changed === false ? "내용이 서버 편집본과 같아 새로 저장하지 않았습니다." : "";
  }

  async function onConflict(server) {
    // 서버의 현재 편집본을 읽어 비교만 한다(쓰기 없음). 못 읽으면 값 없이 충돌만 알린다.
    await lesson.readServerDraft();
    conflict = { mine: validate(raw).values, server: lesson.view().draft };
    alertHTML = "";
    status = "dirty";
    void server;
  }

  async function doSave(trigger) {
    if (busy || conflict) return { kind: "skipped" };
    const v = validate(raw);
    showFieldErrors(trigger === "EXPLICIT" ? v.errors : {});
    if (!v.ok) return { kind: "invalid" };
    if (Object.values(v.values).every((x) => x === null)) return { kind: "empty" };
    status = "saving"; setBusy(true);
    const r = await lesson.save(content(), trigger);
    busy = false;
    if (r.kind === "saved") handleSaved(r);
    else if (r.kind === "conflict") await onConflict(r.server);
    else if (r.kind === "unknown") { alertHTML = ""; status = "dirty"; }
    else { alertHTML = problemHTML(r.result); status = "dirty"; }
    renderSide();
    return r;
  }

  async function doCommit() {
    if (busy || conflict) return;
    const v = validate(raw, { forCommit: true });
    showFieldErrors(v.errors);
    if (!v.ok) { alertHTML = `<div class="alert is-err" role="alert"><p><b>필수 항목을 채우면 확정할 수 있습니다.</b> 임시저장은 지금도 됩니다.</p></div>`; renderSide(); return; }
    if (isDirty() || !lesson.hasOpenDraft()) {
      const s = await doSave("EXPLICIT");
      if (s.kind !== "saved") return; // 충돌·무응답·거절은 doSave가 이미 표시함
    }
    setBusy(true);
    const r = await lesson.commit();
    busy = false;
    if (r.kind === "committed") onCommitted();
    else if (r.kind === "conflict") await onConflict(r.server);
    else if (r.kind === "unknown") alertHTML = "";
    else alertHTML = problemHTML(r.result);
    renderSide();
  }

  function onCommitted() {
    alertHTML = `<div class="alert is-ok" role="status"><p><b>확정 저장했습니다.</b> 이 내용이 최신본이 되어 크몽 준비에 쓰입니다.</p></div>`;
    ctx.progress.mark("write");
    ctx.toast("확정 저장했습니다.");
  }

  async function onAct(act) {
    if (act === "save") return doSave("EXPLICIT");
    if (act === "commit") return doCommit();
    if (act === "next") return ctx.go("ready");
    if (act === "new") return startNew();
    if (act === "adopt") {
      raw = Object.fromEntries(Object.entries(fromContent(lesson.view().draft?.content)).map(([k, x]) => [k, String(x)]));
      conflict = null; status = "saved"; note = "서버에 저장된 값을 불러왔습니다."; alertHTML = "";
      q("[data-form]").innerHTML = formHTML(); renderSide(); return;
    }
    if (act === "overwrite") {
      setBusy(true);
      const r = await lesson.overwriteWithMine(content());
      busy = false;
      if (r.kind === "saved") { handleSaved(r); note = "내 입력으로 덮어썼습니다."; }
      else if (r.kind === "conflict") await onConflict(r.server);
      else if (r.kind !== "unknown") alertHTML = problemHTML(r.result);
      renderSide(); return;
    }
    if (act === "check") {
      setBusy(true);
      const r = await lesson.resolvePending();
      busy = false;
      if (r.kind === "confirmed") { handleSaved({ changed: true }); note = "서버에서 이 저장의 영수증을 확인했습니다."; }
      else if (r.kind === "no_receipt") alertHTML = `<div class="alert is-warn" role="alert"><p><b>이 저장의 기록이 서버에 없습니다.</b> 반영되지 않았다는 뜻은 아니니 '같은 내용으로 다시 저장'을 눌러 주세요.</p></div>`;
      else alertHTML = `<div class="alert is-warn" role="alert"><p>서버에 아직 연결되지 않습니다. 입력은 그대로 있으니 잠시 뒤 다시 확인해 주세요.</p></div>`;
      renderSide(); return;
    }
    if (act === "retry") {
      setBusy(true);
      const r = await lesson.retryPending();
      busy = false;
      if (r.kind === "saved") handleSaved(r);
      else if (r.kind === "conflict") await onConflict(r.server);
      else if (r.kind !== "unknown") alertHTML = problemHTML(r.result);
      renderSide(); return;
    }
    if (act === "retry-commit") {
      setBusy(true);
      const r = await lesson.retryCommit();
      busy = false;
      if (r.kind === "committed") onCommitted();
      else if (r.kind === "conflict") await onConflict(r.server);
      else if (r.kind !== "unknown") alertHTML = problemHTML(r.result);
      renderSide(); return;
    }
  }

  function schedule() {
    clearTimeout(timer);
    if (lesson.view().pending || conflict) return;
    timer = setTimeout(() => { if (alive && isDirty()) doSave("AUTO"); }, AUTOSAVE_MS);
  }

  function startNew() {
    const id = crypto.randomUUID();
    lesson.setLesson(id);
    sessionStorage.setItem(LESSON_KEY, id);
    raw = {}; conflict = null; alertHTML = ""; note = ""; status = "idle"; fieldErrors = {};
    renderAll();
  }

  async function openLesson(id) {
    const r = await lesson.load(id);
    if (!r.ok) { root.innerHTML = problemHTML(r.result); return false; }
    sessionStorage.setItem(LESSON_KEY, id);
    const v = lesson.view();
    const source = v.draft?.edit_id ? v.draft.content : v.latest?.content;
    raw = Object.fromEntries(Object.entries(fromContent(source)).map(([k, x]) => [k, String(x)]));
    note = v.draft?.edit_id ? `서버에 저장된 편집본(${v.draft.draft_generation}번째 저장)을 불러왔습니다.` : (v.latest ? "확정된 최신본을 불러왔습니다." : "");
    status = v.draft?.edit_id ? "saved" : "idle";
    conflict = null; alertHTML = ""; fieldErrors = {};
    if (v.latest) ctx.progress.mark("write");
    return true;
  }

  function onInput(e) {
    const key = e.target.dataset?.key;
    if (!key) return;
    raw[key] = e.target.value;
    if (fieldErrors[key]) { delete fieldErrors[key]; showFieldErrors(fieldErrors); }
    status = "dirty";
    q("[data-status]").textContent = statusText();
    schedule();
  }
  function onClick(e) {
    const b = e.target.closest("[data-act]");
    if (b) onAct(b.dataset.act);
  }
  async function onChange(e) {
    if (e.target.id !== "pick") return;
    if (!e.target.value) return startNew();
    if (await openLesson(e.target.value)) renderAll();
  }

  return {
    async mount(body, context) {
      ctx = context; root = body; lesson = ctx.lesson; alive = true;
      root.innerHTML = `<div class="card pink"><p class="desc">서버에서 레슨을 불러오는 중…</p></div>`;
      const listed = await ctx.api.get("/v1/lessons", { query: { view: "ALL", limit: 20 } });
      if (!alive) return;
      if (!listed.ok) { root.innerHTML = problemHTML(listed) + `<p class="desc">서버 주소: ${esc(ctx.config.apiBase)}</p>`; return; }
      list = listed.data.items || [];
      const stored = sessionStorage.getItem(LESSON_KEY);
      if (stored) {
        const ok = await openLesson(stored);
        if (!alive) return;
        if (!ok) return;
        if (!lesson.view().draft && !lesson.view().latest) { lesson.setLesson(stored); } // 서버에 아직 없는 새 레슨
      } else {
        lesson.setLesson(crypto.randomUUID());
        sessionStorage.setItem(LESSON_KEY, lesson.lessonId);
      }
      renderAll();
      root.addEventListener("input", onInput);
      root.addEventListener("click", onClick);
      root.addEventListener("change", onChange);
    },
    unmount() {
      alive = false; clearTimeout(timer);
      root?.removeEventListener("input", onInput);
      root?.removeEventListener("click", onClick);
      root?.removeEventListener("change", onChange);
    },
  };
}

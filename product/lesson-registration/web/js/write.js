// ① 기본 정보 · ② 진행·가격(레슨 작성). 크몽 등록 필수값을 두 화면에 나눠 받는다(같은 작성본 하나).
// ①의 '다음'은 편집본만 저장하고, ②의 '최신본 확정하고 다음'이 편집본 저장 → 최신본 확정 → 크몽 규격 확인(R02 준비)까지 이어서 한다.
// 규격 확인을 통과해야 로그인이 열린다.
// 원칙: 서버 응답이 확인되기 전에는 "저장됨"을 표시하지 않고, 어떤 경우에도 내 입력을 지우지 않는다.
import { FIELDS, PKG_FIELDS, REGION_EXAMPLES, TIERS, buildAnswers, checklist, checkRequired, emptyState, fromLessonValues, issueMessage, knownPath, labelOf, partOf, perSession, placeIssues, sampleState, summarize, toLessonValues } from "./kmong-form.js";
import { fromContent, sameJson, toContent } from "./lessons.js";
import { esc, problemHTML, won } from "./ui.js";

const LESSON_KEY = "lr.lesson";
const WORK_KEY = "lr.work";
const AUTOSAVE_MS = 2500;
const deviceKey = (id) => `lr.device.${id}`;
const readJson = (k) => { try { return JSON.parse(sessionStorage.getItem(k) || "null"); } catch { return null; } };

/** 오류 경로 → 이동할 입력칸 id. */
export function fieldIdOf(path) {
  const p = path.split("/").filter(Boolean);
  if (p[0] === "packages") return `f-pk-${p[1] ?? 0}-${p[2] ?? "title"}`;
  if (p[0] === "main_images") return "f-use_image";
  if (p[0] === "region") return "f-region_detail";
  return "f-" + p[0];
}

export function createWriteStage() {
  let ctx, root, lesson, works, timer, alive = false;
  let st = emptyState();
  let status = "idle"; // idle | dirty | saving | saved
  let local = {}; // 화면 검사 오류 {경로: 문구}
  let alertHTML = "", note = "", conflict = null, busy = false, list = [], restore = null, phase = "";
  let part = "basic", tierView = 0, mounted = false; // 지금 보이는 화면(basic|plan)과 요금제 탭

  const q = (s) => root.querySelector(s);
  const content = () => toContent(toLessonValues(st));
  const serverContent = () => lesson.view().draft?.content || lesson.view().latest?.content;
  const isDirty = () => !sameJson(content().common, (serverContent() || toContent({})).common);
  const draftIsLatest = () => { const v = lesson.view(); return !!v.latest && !!v.draft?.content && sameJson(v.draft.content.common, v.latest.content.common); };
  const serverIssues = () => (works.workId && !works.accepted() ? works.issues().filter((i) => i.blocking !== false) : []);
  const notify = () => ctx.onForm?.(); // 가이드 패널의 필수 입력 점검표를 다시 그리게 한다
  const cut = (x, n) => (x.length > n ? x.slice(0, n) + "…" : x);

  // ---------- 그리기 ----------
  function counter(f) {
    const n = String(st[f.key] ?? "").length;
    if (f.key === "title") return `${n}/30`;
    if (f.type === "textarea") return `${n}자`;
    return "";
  }
  /** 입력칸 아래 보조: 숫자는 세그먼트 버튼, 문장은 '예시 문장 고르기' 드롭다운. 고른 값은 입력칸에 들어가고 그대로 고칠 수 있다. */
  function assistHTML(id, f, v) {
    if (f.choices) return `<div class="p-assist" role="group" aria-label="${esc(f.label)} 빠른 선택">${f.choices.map((c) => `<button type="button" class="p-pick" data-fill="${id}" data-val="${esc(c.value)}" aria-pressed="${String(v ?? "").trim() === c.value}">${esc(c.label)}</button>`).join("")}</div>`;
    if (f.examples) return `<div class="p-assist"><select class="p-assist-sel" data-fill="${id}" aria-label="${esc(f.label)} 예시 고르기"><option value="">예시 문장 고르기</option>${f.examples.map((x) => `<option value="${esc(x)}">${esc(cut(x, 44))}</option>`).join("")}</select></div>`;
    return "";
  }

  function fieldHTML(f) {
    const id = "f-" + f.key, v = st[f.key] ?? "";
    const cnt = counter(f);
    const req = '<em class="p-req" aria-hidden="true">*</em>';
    if (f.control === "segment") {
      // 몇 개 안 되는 선택지는 고르는 버튼으로(드롭다운을 열 필요 없이 한 번에 고른다).
      return `<div class="p-field" data-wrap="/${f.key}"><span class="p-label" id="${id}-l">${esc(f.label)} ${req}</span>
        <div class="p-seg" role="radiogroup" aria-labelledby="${id}-l">${f.options.map((o, i) => `<label class="p-seg-opt"><input type="radio" name="${id}" ${i === 0 ? `id="${id}"` : ""} data-k="${f.key}" value="${esc(o.value)}" ${o.value === v ? "checked" : ""}><span>${esc(o.short || o.label)}</span></label>`).join("")}</div>
        ${f.key === "category_path" ? `<p class="p-hint">크몽 위치: ${esc(f.options.find((o) => o.value === v)?.label || "레슨·실무교육 > 음악 > …")}</p>` : ""}<p class="p-err" data-err="/${f.key}" role="alert"></p></div>`;
    }
    const ph = f.placeholder ? ` placeholder="${esc(f.placeholder)}"` : "";
    const control = f.type === "textarea"
      ? `<textarea id="${id}" data-k="${f.key}" rows="${f.rows || 3}"${ph}>${esc(v)}</textarea>`
      : `<input id="${id}" data-k="${f.key}" type="text" value="${esc(v)}"${ph} autocomplete="off">`;
    return `<div class="p-field" data-wrap="/${f.key}"><label for="${id}">${esc(f.label)} ${req}${cnt ? `<span class="p-count" data-count="${f.key}">${cnt}</span>` : ""}</label>
      ${control}${assistHTML(id, f, v)}${f.hint ? `<p class="p-hint">${esc(f.hint)}</p>` : ""}<p class="p-err" data-err="/${f.key}" role="alert"></p></div>`;
  }
  const F = (key) => fieldHTML(FIELDS.find((f) => f.key === key));

  function pkgFieldHTML(f, i) {
    const id = `f-pk-${i}-${f.key}`, path = `/packages/${i}/${f.key}`, v = st.packages[i][f.key];
    return `<div class="p-field" data-wrap="${path}"><label for="${id}">${esc(f.label)} <em class="p-req" aria-hidden="true">*</em></label>
      <div class="p-unit"><input id="${id}" data-pk="${i}" data-k="${f.key}" type="text" ${f.type === "int" ? 'inputmode="numeric"' : ""} value="${esc(v)}" placeholder="${esc(f.placeholder || "")}" aria-label="${esc(TIERS[i].label + " " + f.label)}" autocomplete="off">${f.unit ? `<span>${esc(f.unit)}</span>` : ""}</div>
      ${assistHTML(id, f, v)}${f.hint ? `<p class="p-hint">${esc(f.hint)}</p>` : ""}<p class="p-err" data-err="${path}" role="alert"></p></div>`;
  }
  const perText = () => `${TIERS.map((t, i) => { const n = perSession(st.packages[i].amount_vat_included_krw, st.packages[i].sessions); return `${t.label} ${n === null ? "—" : "1회 " + won(n)}`; }).join(" · ")} (안내용 환산, 크몽에는 월 총액으로 올라갑니다)`;

  function basicHTML() {
    return `<p class="p-group">기본 정보</p>${F("title")}${F("category_path")}${F("description")}
      <p class="p-group">대표 이미지</p>
      <div class="p-field" data-wrap="/main_images"><label class="p-check is-sm"><input id="f-use_image" type="checkbox" data-k="use_image" ${st.use_image ? "checked" : ""}><span>모의 대표 이미지 1장 사용</span></label>
        <p class="p-hint">실제 이미지 업로드는 이번 모의 범위 밖입니다. 합성 이미지 1장을 씁니다.</p><p class="p-err" data-err="/main_images" role="alert"></p></div>`;
  }

  function planHTML() {
    const tabs = `<div class="p-tiers" role="tablist" aria-label="요금제">${TIERS.map((t, i) => `<button type="button" role="tab" class="p-tier" data-tier="${i}" aria-selected="${i === tierView}">${esc(t.label)}<i class="p-dot" data-tier-dot="${i}" hidden></i></button>`).join("")}</div>`;
    const panels = TIERS.map((t, i) => `<div class="p-tier-panel" role="tabpanel" data-tier-panel="${i}" ${i === tierView ? "" : "hidden"}><div class="p-row2">${PKG_FIELDS.map((f) => pkgFieldHTML(f, i)).join("")}</div></div>`).join("");
    return `<p class="p-group">진행 방식</p>${F("recruitment")}${F("delivery")}
      <div class="p-field" data-wrap="/region" data-region ${st.delivery === "offline" ? "" : "hidden"}>
        <label for="f-region_detail">지역·상세주소 <em class="p-req" aria-hidden="true">*</em></label>
        <input id="f-region_detail" data-k="region_detail" type="text" value="${esc(st.region_detail)}" placeholder="예) 서울 강남구 (모의 지역)" autocomplete="off">
        ${assistHTML("f-region_detail", { label: "지역·상세주소", examples: REGION_EXAMPLES }, st.region_detail)}
        <label class="p-check is-sm"><input type="checkbox" data-k="region_confirmed" ${st.region_confirmed ? "checked" : ""}><span>상세주소가 크몽에 공개되는 범위를 확인했습니다.</span></label>
        <p class="p-hint">모의 지역(시·구)으로 고정됩니다. 실제 주소를 적지 마세요.</p><p class="p-err" data-err="/region" role="alert"></p></div>
      ${F("process")}${F("preparation")}
      <p class="p-group">가격 정보 <small>요금제 3개 · 월 단위 · 금액은 VAT 포함 월 총액</small></p>
      ${tabs}${panels}
      <p class="p-hint" data-per>${perText()}</p>
      <p class="p-err" data-err="/packages" role="alert"></p>`;
  }
  const formHTML = () => (part === "basic" ? basicHTML() : planHTML());

  function restoreHTML() {
    if (!restore) return "";
    const d = restore.device, s = restore.server;
    return `<div class="p-alert is-warn p-restore" data-restore-choice><strong>이어 쓸 작성본을 골라 주세요.</strong>
      <p>이 기기에 저장되지 않은 입력과 서버에 저장된 값이 다릅니다. 고르기 전에는 아무것도 덮어쓰지 않습니다.</p>
      <div class="p-restore-grid">
        <button class="p-choice" data-act="restore-device"><b>이 기기 작성분</b><span>아직 서버에 저장 안 됨 · 제목 "${esc(d.title || "(비어 있음)")}"</span></button>
        <button class="p-choice" data-act="restore-server"><b>서버 저장본</b><span>${esc(restore.info)} · 제목 "${esc(s.title || "(비어 있음)")}"</span></button></div></div>`;
  }

  function allErrors() {
    const out = { ...local };
    const { byPath, loose } = placeIssues(serverIssues(), knownPath);
    for (const [p, its] of Object.entries(byPath)) if (!out[p]) out[p] = its.map(issueMessage).join(" ");
    loose.forEach((it, i) => { out["~" + i] = issueMessage(it); });
    return out;
  }

  function paintErrors() {
    const errs = allErrors();
    for (const el of root.querySelectorAll("[data-err]")) {
      const msg = errs[el.dataset.err] || "";
      el.textContent = msg;
      el.closest("[data-wrap]")?.classList.toggle("is-err", !!msg);
    }
    const items = summarize(errs);
    const fromServer = serverIssues().length && !Object.keys(local).length;
    q("[data-errsum]").innerHTML = items.length
      ? `<div class="p-alert is-err" role="alert" data-error-summary><strong>${fromServer ? `크몽 규격에 맞지 않는 곳 ${items.length}곳을 고쳐 주세요.` : `최신본 확정 전에 ${items.length}곳을 고쳐 주세요.`}</strong>
        ${fromServer ? "<p>입력한 값은 그대로 두었습니다. 고친 뒤 다시 '최신본 확정하고 다음'을 눌러 주세요.</p>" : ""}
        <ul>${items.map((it) => `<li>${it.path.startsWith("~") ? esc(it.text) : `<a href="#${fieldIdOf(it.path)}" data-focus="${esc(it.path)}">${partOf(it.path) === part ? "" : `<span class="p-where">${partOf(it.path) === "basic" ? "① 기본 정보" : "② 진행·가격"}</span> `}${esc(it.text)}</a>`}</li>`).join("")}</ul></div>`
      : "";
    // 숨겨진 요금제 탭에도 고칠 곳이 있으면 탭에 점을 찍는다.
    root.querySelectorAll("[data-tier-dot]").forEach((d) => { d.hidden = !Object.keys(errs).some((p) => p.startsWith(`/packages/${d.dataset.tierDot}/`)); });
  }

  function statusText() {
    if (status === "saving") return "저장 중…";
    if (lesson.view().pending) return "서버 응답을 못 받음 — 저장 여부 미확인";
    if (isDirty()) return "아직 저장되지 않은 입력이 있습니다";
    if (status === "saved") return "서버에 저장됨";
    return lesson.hasOpenDraft() ? "서버 편집본과 같음" : "입력 전";
  }

  function specHTML() {
    if (phase) return `<p class="p-state" data-spec>${esc(phase)}</p>`;
    if (works.accepted()) return `<p class="p-state is-ok" data-spec>제출 요청까지 마친 내용입니다.</p>`;
    if (works.workId && works.ready() && ctx.progress.done("plan")) return `<p class="p-state is-ok" data-spec>크몽 규격 확인 완료 · 로그인 단계가 열렸습니다.</p>`;
    const n = serverIssues().length;
    if (works.workId && n) return `<p class="p-state is-warn" data-spec>크몽 규격 확인: 고칠 곳 ${n}곳</p>`;
    return `<p class="p-state" data-spec>크몽 규격 확인 전</p>`;
  }

  const ACCEPTED_NOTE = '<p class="p-state is-warn" data-resubmit-note>이미 제출 요청한 레슨입니다. 고치면 접수한 항목을 수정하는 것이 아니라 <b>새 등록</b>을 준비합니다.</p>';
  const draftBtns = () => `<button class="p-btn" data-act="save" ${busy ? "disabled" : ""}>임시저장</button>
        <button class="p-btn" data-act="load-draft" ${busy || conflict || !lesson.hasOpenDraft() ? "disabled" : ""}>편집본 불러오기</button>`;

  function sideHTML() {
    const v = lesson.view(); const open = lesson.hasOpenDraft();
    const unconfirmed = open && !draftIsLatest(); // 최신본 확정 표시는 서버에서 다시 읽은 최신본과 비교한다
    const cur = lesson.lessonId;
    const opts = list.map((l) => `<option value="${esc(l.lesson_id)}" ${l.lesson_id === cur ? "selected" : ""}>${esc(l.latest?.title || l.draft?.title || "(제목 없음)")}${l.copies?.latest ? " · 확정됨" : " · 초안"}</option>`).join("");
    return `<h3>저장 상태</h3><p class="desc">편집본·최신본·반영 확인값은 따로 관리합니다.</p>
      <div data-chips><span class="p-chip">편집본 ${open ? v.draft.draft_generation + "세대" : "없음"}</span><span class="p-chip ${v.latest && !unconfirmed ? "is-on" : ""}" data-latest>최신본 ${v.latest ? "v" + v.latest.revision : "없음"}</span>${v.latest && unconfirmed ? '<span class="p-chip is-warn" data-unconfirmed>편집본 변경 · 확정 전</span>' : ""}<span class="p-chip ${v.applied ? "is-on" : ""}">반영 확인값 ${v.applied ? "있음" : "없음"}</span>${status === "saving" ? '<span class="p-chip is-warn">저장 중…</span>' : ""}</div>
      <p class="p-state" data-status>${esc(statusText())}</p>${note ? `<p class="p-hint" data-note>${esc(note)}</p>` : ""}
      ${works.accepted() ? ACCEPTED_NOTE : ""}${part === "plan" ? specHTML() : ""}
      ${part === "basic" ? `<div class="btn-row" style="margin-top:14px">
        ${draftBtns()}
        <button class="p-btn is-primary" data-act="next-basic" ${busy || conflict ? "disabled" : ""}>다음: 진행·가격 →</button></div>
      <p class="p-hint" style="margin-top:14px">'임시저장'과 '다음'(자동 저장 포함)은 편집본만 저장합니다. '편집본 불러오기'는 서버에 저장된 편집본을 다시 읽습니다. 최신본 확정은 ②에서 하며, 크몽에는 아무것도 보내지 않습니다.</p>
      <p class="p-hint" style="margin-top:14px"><label for="pick">작업할 레슨</label></p>
      <div class="btn-row"><select id="pick" class="p-select"><option value="" ${list.some((l) => l.lesson_id === cur) ? "" : "selected"}>새 레슨</option>${opts}</select>
        <button class="p-btn" data-act="new" ${busy ? "disabled" : ""}>새 레슨 시작</button></div>`
    : `<div class="btn-row" style="margin-top:14px">
        ${draftBtns()}
        <button class="p-btn is-primary" data-act="confirm" ${busy || conflict ? "disabled" : ""} ${busy ? 'aria-busy="true"' : ""}>${busy && phase ? '<span class="p-spin"></span>' : ""}최신본 확정하고 다음</button></div>
      <p class="p-hint" style="margin-top:14px">'최신본 확정'은 저장한 편집본을 최신본으로 만들고 크몽 규격 확인까지 합니다. 크몽에 제출하지는 않습니다.</p>`}`;
  }

  function conflictHTML() {
    if (!conflict) return "";
    const mine = fromLessonValues(fromContent(content())), server = fromLessonValues(fromContent(conflict.server?.content));
    const rows = FIELDS.map((f) => { const a = mine[f.key] || "—", b = server[f.key] || "—"; return `<tr class="${a !== b ? "diff" : ""}"><th>${esc(f.label)}</th><td>${esc(a)}</td><td>${esc(b)}</td></tr>`; }).join("");
    return `<div class="p-alert is-err" role="alert" data-conflict><strong>다른 창에서 이미 저장되어 있습니다.</strong><p>내 입력은 그대로 남아 있고, 고르기 전에는 아무것도 덮어쓰지 않습니다.</p>
      <table class="p-pkgs-mini"><thead><tr><th></th><th>내 입력</th><th>서버 편집본</th></tr></thead><tbody>${rows}</tbody></table>
      <div class="btn-row" style="margin-top:10px"><button class="p-btn is-primary" data-act="overwrite">내 입력으로 덮어쓰기</button><button class="p-btn" data-act="adopt">서버 값 불러오기(내 입력은 버림)</button></div></div>`;
  }

  function pendingHTML() {
    const { pending, pendingCommit } = lesson.view();
    const wp = works.pending && works.pending.kind !== "accept";
    if (!pending && !pendingCommit && !wp) return "";
    const what = pendingCommit ? "확정" : wp ? "크몽 규격 확인" : "저장";
    const act = pendingCommit ? "retry-commit" : wp ? "retry-work" : "check";
    const label = pendingCommit ? "같은 내용으로 확정 다시 시도" : wp ? "같은 내용으로 다시 확인" : "저장 여부 확인";
    return `<div class="p-alert is-warn" role="alert" data-pending><strong>서버 응답을 받지 못했습니다.</strong><p>${what}이 됐는지 아직 알 수 없습니다. 내 입력은 그대로입니다.</p>
      <div class="btn-row"><button class="p-btn" data-act="${act}">${label}</button>${pending ? '<button class="p-btn" data-act="retry">같은 내용으로 다시 저장</button>' : ""}</div>
      <p class="p-fine">같은 요청으로 다시 보내므로 두 번 반영되지 않습니다.</p></div>`;
  }

  function renderSide() {
    q("[data-side]").innerHTML = sideHTML();
    q("[data-alerts]").innerHTML = alertHTML + conflictHTML() + pendingHTML();
    q("[data-restore]").innerHTML = restoreHTML();
    paintErrors();
  }

  function renderAll() {
    root.innerHTML = `<div class="grid"><div class="card"><div data-restore></div><div data-errsum></div><div data-alerts></div><div data-form data-part="${part}">${formHTML()}</div></div>
      <div class="card pink sticky" data-side></div></div>`;
    renderSide();
    notify();
  }
  function renderForm() { const el = q("[data-form]"); el.dataset.part = part; el.innerHTML = formHTML(); }

  function showTier(i) {
    tierView = i;
    root.querySelectorAll("[data-tier]").forEach((b) => b.setAttribute("aria-selected", String(Number(b.dataset.tier) === i)));
    root.querySelectorAll("[data-tier-panel]").forEach((p) => { p.hidden = Number(p.dataset.tierPanel) !== i; });
  }

  /** 오류 요약·가이드에서 칸으로 이동: 다른 화면·다른 요금제 탭에 있으면 그쪽을 먼저 연다. */
  function focusPath(path) {
    const target = partOf(path);
    const m = path.match(/^\/packages\/(\d+)/);
    if (m) tierView = Number(m[1]);
    if (target !== part) { setPart(target); ctx.go(target); } else if (m) showTier(tierView);
    setTimeout(() => { const el = root.querySelector("#" + fieldIdOf(path)); el?.focus(); el?.scrollIntoView({ block: "center", behavior: "smooth" }); }, 60);
  }

  function setPart(p) {
    if (p !== "basic" && p !== "plan") return;
    if (!mounted) { part = p; return; }
    if (p === part && q("[data-form]")?.dataset.part === p) return;
    part = p;
    if (mounted) renderAll();
  }

  function fill(id, val) {
    const el = root.querySelector("#" + id);
    if (!el) return;
    el.value = val;
    el.dispatchEvent(new Event("input", { bubbles: true }));
  }

  /** 가이드의 '필수값 자동 세팅': 합성 예시로 ①·② 필수값을 모두 채운다(사람이 눌렀을 때만, 저장은 하지 않음). */
  function autofill() {
    if (busy) return;
    st = sampleState(); local = {}; restore = null;
    afterEdit(); renderForm(); renderSide(); notify();
    ctx.log.add("필수값 자동 세팅(합성 예시값)");
    ctx.toast(part === "basic" ? "필수값을 모두 채웠습니다. '다음: 진행·가격'을 눌러 주세요." : "필수값을 모두 채웠습니다. '최신본 확정하고 다음'을 눌러 주세요.");
  }

  // ---------- 저장 ----------
  function setBusy(v, text = "") { busy = v; phase = v ? text : ""; renderSide(); }

  async function doSave(trigger) {
    if (busy || conflict) return { kind: "skipped" };
    if (!isDirty() && lesson.hasOpenDraft()) {
      // 자동 저장이 먼저 끝난 경우에도 누른 결과가 보이게 한다.
      note = "서버 편집본과 같아 새로 저장하지 않았습니다. 최신본은 바뀌지 않았습니다."; renderSide();
      return { kind: "saved", changed: false };
    }
    status = "saving"; busy = true; renderSide();
    const r = await lesson.save(content(), trigger);
    busy = false;
    if (r.kind === "saved") { alertHTML = ""; status = "saved"; conflict = null; note = r.changed === false ? "내용이 서버 편집본과 같아 새로 저장하지 않았습니다." : "편집본에 저장했습니다. 최신본은 바뀌지 않았습니다."; forgetDevice(); }
    else if (r.kind === "conflict") await onConflict();
    else if (r.kind === "unknown") { alertHTML = ""; status = "dirty"; }
    else { alertHTML = problemHTML(r.result); status = "dirty"; }
    renderSide();
    return r;
  }

  /** 서버 편집본을 다시 읽어 화면에 불러온다(쓰기 없음). 저장 안 된 입력이 있으면 덮지 않고 고르게 한다. */
  async function loadDraft() {
    if (busy || conflict) return;
    clearTimeout(timer);
    const unsaved = isDirty();
    busy = true; renderSide();
    const d = await lesson.readServerDraft();
    busy = false;
    if (!d.ok) { note = ""; alertHTML = d.unknown ? '<div class="p-alert is-warn" role="alert" data-load-failed><strong>편집본을 불러오지 못했습니다.</strong><p>서버 응답이 없어 화면의 입력은 그대로 두었습니다.</p></div>' : problemHTML(d); renderSide(); return; }
    if (!d.data.edit_id) { note = "서버에 저장된 편집본이 없습니다. 화면의 입력은 그대로입니다."; renderSide(); return; }
    alertHTML = "";
    const server = fromLessonValues(fromContent(d.data.content));
    const info = `편집본 ${d.data.draft_generation}세대`;
    if (unsaved && JSON.stringify(server) !== JSON.stringify(st)) { restore = { device: JSON.parse(JSON.stringify(st)), server, info }; note = ""; renderSide(); return; }
    st = server; local = {}; restore = null; status = "saved"; forgetDevice();
    note = `서버 ${info}를 불러왔습니다. 최신본은 바뀌지 않았습니다.`;
    if (ctx.progress.done("plan") && !works.accepted() && !draftIsLatest()) ctx.progress.unmark("plan");
    ctx.log.add(`서버 ${info} 불러오기`);
    renderForm(); renderSide(); notify();
  }

  async function onConflict() {
    // 서버의 현재 편집본을 읽어 비교만 한다(쓰기 없음).
    await lesson.readServerDraft();
    conflict = { server: lesson.view().draft };
    alertHTML = ""; status = "dirty";
  }

  // ---------- ① 다음 ----------
  async function nextBasic() {
    if (busy || conflict) return;
    local = checkRequired(st, "basic");
    if (Object.keys(local).length) { renderSide(); q("[data-errsum] a")?.focus(); return; }
    const s = await doSave("EXPLICIT");
    if (s.kind !== "saved") return;
    ctx.progress.mark("basic");
    ctx.log.add("기본 정보 저장 · 진행·가격으로", "ok");
    ctx.go("plan");
  }

  // ---------- ② 최신본 확정하고 다음 ----------
  async function confirm() {
    if (busy || conflict) return;
    local = checkRequired(st);
    if (Object.keys(local).length) { renderSide(); q("[data-errsum] a")?.focus(); return; }
    if (works.accepted()) { // 이미 제출 요청한 업무는 다시 준비할 수 없다: 새 등록으로 준비한다
      startOverWork();
      ctx.log.add("접수한 항목은 그대로 두고 새 등록을 준비합니다", "warn");
    }
    alertHTML = "";
    const s = await doSave("EXPLICIT");
    if (s.kind !== "saved") return;
    if (!draftIsLatest()) {
      setBusy(true, "최신본으로 확정하는 중…");
      const r = await lesson.commit();
      setBusy(false);
      if (r.kind === "conflict") { await onConflict(); renderSide(); return; }
      if (r.kind === "unknown") { renderSide(); return; }
      if (r.kind !== "committed") { alertHTML = problemHTML(r.result); renderSide(); return; }
      ctx.log.add(`최신본 v${lesson.view().latest?.revision} 확정`, "ok");
    }
    await prepareWork();
  }

  function startOverWork() {
    works.reset(); ctx.auth.reset();
    sessionStorage.removeItem(WORK_KEY); sessionStorage.removeItem("lr.access");
    ctx.progress.unmark("plan");
  }

  async function ensureWork() {
    const rev = lesson.view().latest?.revision;
    const saved = readJson(WORK_KEY);
    if (works.workId && !works.accepted() && saved?.workId === works.workId && saved?.lessonId === lesson.lessonId && saved?.rev === rev) return { kind: "ok" };
    // 최신본이 바뀌면 그 최신본으로 새 업무를 만든다(이전 준비 결과는 이전 최신본 기준).
    works.reset(); ctx.auth.reset(); sessionStorage.removeItem("lr.access");
    const r = await works.create(lesson.lessonId, ctx.config.account);
    if (r.kind === "created") sessionStorage.setItem(WORK_KEY, JSON.stringify({ workId: works.workId, lessonId: lesson.lessonId, rev }));
    return r;
  }

  async function prepareWork() {
    setBusy(true, "크몽 규격을 확인하는 중…");
    const w = await ensureWork();
    if (w.kind !== "ok" && w.kind !== "created") { setBusy(false); alertHTML = w.kind === "unknown" ? "" : problemHTML(w.result); renderSide(); return; }
    let r = await works.prepare(buildAnswers(st));
    if (r.kind === "stale") { await works.reload(); r = await works.prepare(buildAnswers(st)); }
    setBusy(false);
    afterPrepare(r);
  }

  function afterPrepare(r) {
    if (r.kind === "prepared") {
      alertHTML = "";
      sessionStorage.setItem(`lr.ans.${works.workId}`, JSON.stringify(st));
      if (works.ready()) {
        ctx.progress.mark("plan");
        ctx.log.add("크몽 규격 확인 완료 · 로그인 단계 열림", "ok");
        ctx.toast("최신본 확정과 크몽 규격 확인까지 마쳤습니다.");
      } else {
        ctx.log.add(`크몽 규격 확인: 고칠 곳 ${serverIssues().length}곳`, "warn");
      }
    } else if (r.kind === "rejected" || r.kind === "stale") alertHTML = problemHTML(r.result);
    renderSide();
    if (r.kind === "prepared" && !works.ready()) q("[data-errsum] a")?.focus();
  }

  // ---------- 동작 ----------
  async function onAct(act) {
    if (act === "save") { local = {}; return doSave("EXPLICIT"); }
    if (act === "load-draft") return loadDraft();
    if (act === "confirm") return confirm();
    if (act === "next-basic") return nextBasic();
    if (act === "new") return startNew();
    if (act === "restore-device") { st = restore.device; restore = null; note = "이 기기 작성분으로 이어 씁니다."; renderForm(); afterEdit(); renderSide(); notify(); return; }
    if (act === "restore-server") { st = restore.server; restore = null; forgetDevice(); status = "saved"; note = "서버 저장본으로 이어 씁니다."; renderForm(); renderSide(); notify(); return; }
    if (act === "adopt") {
      st = fromLessonValues(fromContent(lesson.view().draft?.content));
      conflict = null; status = "saved"; note = "서버에 저장된 값을 불러왔습니다."; alertHTML = ""; forgetDevice();
      renderForm(); renderSide(); notify(); return;
    }
    if (act === "overwrite") {
      busy = true; renderSide();
      const r = await lesson.overwriteWithMine(content());
      busy = false;
      if (r.kind === "saved") { conflict = null; status = "saved"; note = "내 입력으로 덮어썼습니다."; forgetDevice(); }
      else if (r.kind === "conflict") await onConflict();
      else if (r.kind !== "unknown") alertHTML = problemHTML(r.result);
      renderSide(); return;
    }
    if (act === "check") {
      busy = true; renderSide();
      const r = await lesson.resolvePending();
      busy = false;
      if (r.kind === "confirmed") { status = "saved"; note = "서버에서 이 저장의 영수증을 확인했습니다."; }
      else if (r.kind === "no_receipt") alertHTML = `<div class="p-alert is-warn" role="alert"><strong>이 저장의 기록이 서버에 없습니다.</strong><p>반영되지 않았다는 뜻은 아니니 '같은 내용으로 다시 저장'을 눌러 주세요.</p></div>`;
      else alertHTML = `<div class="p-alert is-warn" role="alert"><p>서버에 아직 연결되지 않습니다. 입력은 그대로 있으니 잠시 뒤 다시 확인해 주세요.</p></div>`;
      renderSide(); return;
    }
    if (act === "retry") {
      busy = true; renderSide();
      const r = await lesson.retryPending();
      busy = false;
      if (r.kind === "saved") { status = "saved"; alertHTML = ""; }
      else if (r.kind === "conflict") await onConflict();
      else if (r.kind !== "unknown") alertHTML = problemHTML(r.result);
      renderSide(); return;
    }
    if (act === "retry-commit") {
      busy = true; renderSide();
      const r = await lesson.retryCommit();
      busy = false;
      if (r.kind === "committed") { renderSide(); return prepareWork(); }
      if (r.kind === "conflict") await onConflict();
      else if (r.kind !== "unknown") alertHTML = problemHTML(r.result);
      renderSide(); return;
    }
    if (act === "retry-work") {
      setBusy(true, "크몽 규격을 다시 확인하는 중…");
      const r = await works.retryPending();
      setBusy(false);
      if (r.kind === "created") { sessionStorage.setItem(WORK_KEY, JSON.stringify({ workId: works.workId, lessonId: lesson.lessonId, rev: lesson.view().latest?.revision })); return prepareWork(); }
      afterPrepare(r);
    }
  }

  function schedule() {
    clearTimeout(timer);
    if (lesson.view().pending || conflict) return;
    timer = setTimeout(() => { if (alive && isDirty() && !busy) doSave("AUTO"); }, AUTOSAVE_MS);
  }

  const forgetDevice = () => lesson.lessonId && sessionStorage.removeItem(deviceKey(lesson.lessonId));
  function afterEdit() {
    status = "dirty";
    if (isDirty()) sessionStorage.setItem(deviceKey(lesson.lessonId), JSON.stringify(st));
    // 확정·규격 확인을 마친 뒤 내용을 고치면 다음 단계는 다시 확인해야 한다(이미 제출 요청한 업무는 그대로 둔다).
    if (ctx.progress.done("plan") && !works.accepted()) {
      ctx.progress.unmark("plan");
      ctx.toast("내용을 고쳐서 다음 단계가 잠겼습니다. 다시 '최신본 확정하고 다음'을 눌러 주세요.");
    }
    schedule();
  }

  function startNew() {
    const id = crypto.randomUUID();
    lesson.setLesson(id); sessionStorage.setItem(LESSON_KEY, id);
    startOverWork();
    st = emptyState(); conflict = null; alertHTML = ""; note = ""; status = "idle"; local = {}; restore = null;
    ctx.progress.unmark("basic");
    if (part !== "basic") { part = "basic"; ctx.go("basic"); }
    renderAll();
  }

  async function openLesson(id) {
    const r = await lesson.load(id);
    if (!r.ok) { root.innerHTML = `<div class="grid"><div class="card">${problemHTML(r.result)}</div></div>`; return false; }
    sessionStorage.setItem(LESSON_KEY, id);
    if (!r.exists) lesson.setLesson(id);
    const v = lesson.view();
    const server = fromLessonValues(fromContent(v.draft?.edit_id ? v.draft.content : v.latest?.content));
    st = server;
    note = v.draft?.edit_id ? `서버에 저장된 편집본(${v.draft.draft_generation}세대)을 불러왔습니다.` : (v.latest ? "확정된 최신본을 불러왔습니다." : "");
    status = v.draft?.edit_id ? "saved" : "idle";
    conflict = null; alertHTML = ""; local = {}; restore = null;
    // KM-T03: 이 기기에 저장되지 않은 입력이 서버 값과 다르면 사람이 고르게 한다.
    const device = readJson(deviceKey(id));
    if (device && (v.draft || v.latest) && JSON.stringify(device) !== JSON.stringify(server)) {
      restore = { device, server, info: v.draft?.edit_id ? `편집본 ${v.draft.draft_generation}세대` : `최신본 v${v.latest?.revision}` };
    } else if (device && !v.draft && !v.latest) st = device;
    // 서버에 저장된 작성본에 ① 필수값이 모두 있으면 ②로 넘어갈 수 있다(화면 이동 조건일 뿐, 규격 판정 아님).
    if ((v.draft || v.latest) && !Object.keys(checkRequired(st, "basic")).length) ctx.progress.mark("basic");
    await reopenWork(id);
    return true;
  }

  /** 새로고침 뒤: 이 레슨의 업무를 서버에서 다시 읽어 단계 상태를 판단한다. */
  async function reopenWork(lessonId) {
    const saved = readJson(WORK_KEY);
    if (!saved || saved.lessonId !== lessonId) { works.reset(); return; }
    if (works.workId !== saved.workId) {
      const r = await works.open(saved.workId);
      if (r.kind === "notfound") { sessionStorage.removeItem(WORK_KEY); works.reset(); return; }
      if (r.kind !== "opened") return;
    }
    if (works.ready() || works.accepted()) { ctx.progress.mark("basic"); ctx.progress.mark("plan"); }
  }

  function onInput(e) {
    const t = e.target; const k = t.dataset?.k;
    if (!k) return;
    const value = t.type === "checkbox" ? t.checked : t.value;
    let path;
    if (t.dataset.pk !== undefined) { st.packages[Number(t.dataset.pk)][k] = value; path = `/packages/${t.dataset.pk}/${k}`; }
    else { st[k] = value; path = k === "use_image" ? "/main_images" : k.startsWith("region") ? "/region" : "/" + k; }
    if (local[path]) { delete local[path]; }
    const cnt = q(`[data-count="${k}"]`); if (cnt) cnt.textContent = counter(FIELDS.find((f) => f.key === k));
    if (k === "delivery") { const r = q("[data-region]"); if (r) r.hidden = st.delivery !== "offline"; }
    if (k === "category_path") { const h = t.closest("[data-wrap]")?.querySelector(".p-hint"); if (h) h.textContent = `크몽 위치: ${FIELDS[1].options.find((o) => o.value === st.category_path)?.label || ""}`; }
    if (["amount_vat_included_krw", "sessions"].includes(k)) { const per = q("p[data-per]"); if (per) per.textContent = perText(); }
    if (t.id) root.querySelectorAll(`button[data-fill="${t.id}"]`).forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.val === String(t.value).trim())));
    afterEdit();
    notify();
    q("[data-status]").textContent = statusText();
    if (!t.matches("input[type=text], textarea")) renderSide(); else paintErrors();
  }
  function onClick(e) {
    const f = e.target.closest("[data-focus]");
    if (f) { e.preventDefault(); focusPath(f.dataset.focus); return; }
    const pick = e.target.closest("button[data-fill]");
    if (pick) { fill(pick.dataset.fill, pick.dataset.val); return; }
    const tab = e.target.closest("[data-tier]");
    if (tab) { showTier(Number(tab.dataset.tier)); return; }
    const b = e.target.closest("[data-act]");
    if (b) onAct(b.dataset.act);
  }
  async function onChange(e) {
    if (e.target.matches("select[data-fill]")) { const v = e.target.value; e.target.value = ""; if (v) fill(e.target.dataset.fill, v); return; }
    if (e.target.id !== "pick") return;
    if (!e.target.value) return startNew();
    startOverWork(); ctx.progress.unmark("basic");
    if (await openLesson(e.target.value)) {
      renderAll();
      // 필수값이 차 있으면 ②로 넘어가므로, 불러온 제목·설명을 어디서 보는지 알린다.
      ctx.toast("서버에 저장된 레슨을 불러왔습니다. 제목·설명은 ① 기본 정보에서 확인하세요.");
    }
  }

  return {
    async mount(body, context) {
      ctx = context; root = body; lesson = ctx.lesson; works = ctx.works; alive = true;
      root.innerHTML = `<div class="grid"><div class="card"><p class="desc">서버에서 레슨을 불러오는 중…</p></div><div class="card pink"></div></div>`;
      const listed = await ctx.api.get("/v1/lessons", { query: { view: "ALL", limit: 20 } });
      if (!alive) return;
      if (!listed.ok) { root.innerHTML = `<div class="grid"><div class="card">${problemHTML(listed)}<p class="desc">서버 주소: ${esc(ctx.config.apiBase)}</p></div></div>`; return; }
      list = listed.data.items || [];
      const stored = sessionStorage.getItem(LESSON_KEY);
      if (stored) { if (!(await openLesson(stored))) return; }
      else { lesson.setLesson(crypto.randomUUID()); sessionStorage.setItem(LESSON_KEY, lesson.lessonId); }
      if (!alive) return;
      mounted = true;
      renderAll();
      root.addEventListener("input", onInput);
      root.addEventListener("click", onClick);
      root.addEventListener("change", onChange);
    },
    /** 다른 단계 변화(제출 요청 등)를 저장 상태 카드에 반영한다. */
    refresh() { if (alive && q("[data-side]")) renderSide(); },
    setPart, autofill, focusPath,
    /** 가이드 패널용 필수 입력 점검표. */
    checklist: (p) => checklist(st, p),
    /** 홈 진행 절차 요약용 입력값 사본(읽기 전용). */
    snapshot: () => JSON.parse(JSON.stringify(st)),
    get part() { return part; },
    /** 시연 조건 KM-T03: 지금 입력(이 기기 작성분)과 서버 저장본을 나란히 놓고 고르게 한다. */
    demoRestore() {
      const v = lesson.view();
      const server = fromLessonValues(fromContent(v.draft?.edit_id ? v.draft.content : v.latest?.content));
      if (!v.draft && !v.latest) return ctx.toast("서버에 저장된 작성본이 아직 없습니다. 먼저 임시저장해 주세요.");
      if (JSON.stringify(server) === JSON.stringify(st)) return ctx.toast("이 기기 작성분과 서버 저장본이 같습니다. 입력을 고친 뒤 다시 골라 보세요.");
      clearTimeout(timer);
      restore = { device: JSON.parse(JSON.stringify(st)), server, info: v.draft?.edit_id ? `편집본 ${v.draft.draft_generation}세대` : `최신본 v${v.latest?.revision}` };
      if (part !== "basic") { setPart("basic"); ctx.go("basic"); } else renderSide();
    },
    unmount() {
      alive = false; clearTimeout(timer);
      root?.removeEventListener("input", onInput); root?.removeEventListener("click", onClick); root?.removeEventListener("change", onChange);
    },
  };
}

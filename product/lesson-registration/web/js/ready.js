// 2단계 크몽 준비 화면(P2): 크몽 등록 정보를 입력하고 R02 준비 결과(이슈)를 입력칸 옆에 보여 준다. UI-07.
// 원칙: 서버가 규격을 판정하고, 화면은 입력을 절대 바꾸거나 지우지 않는다. 준비가 멈추면 이번 입력이 저장되지 않았음을 알린다.
import { fromContent } from "./lessons.js";
import { PKG_FIELDS, TIERS, TOP_FIELDS, buildAnswers, issueMessage, perSession, placeIssues, prefillFromLesson } from "./kmong-form.js";
import { createWorkSession } from "./works.js";
import { esc, problemHTML } from "./ui.js";
import { won } from "./lesson-fields.js";

const WORK_KEY = "lr.work";
const ANS_KEY = (id) => `lr.ans.${id}`;

export function createReadyStage() {
  let ctx, root, works, alive = false;
  let st = null; // 입력 상태
  let busy = false, note = "", alertHTML = "", localErrors = {};

  const q = (s) => root.querySelector(s);
  const latestValues = () => fromContent(ctx.lesson.view().latest?.content);

  const saveLocal = () => { if (works.workId) sessionStorage.setItem(ANS_KEY(works.workId), JSON.stringify(st)); };

  // ---------- 그리기 ----------
  function control(path, f, value) {
    const id = `r-${path.replace(/\W+/g, "_")}`;
    const attrs = `id="${id}" data-path="${esc(path)}"`;
    if (f.type === "select") {
      const opts = [`<option value="">선택해 주세요</option>`, ...f.options.map((o) => `<option value="${esc(o.value)}" ${o.value === value ? "selected" : ""}>${esc(o.label)}</option>`)].join("");
      return `<select ${attrs}>${opts}</select>`;
    }
    if (f.type === "textarea") return `<textarea ${attrs} rows="${f.rows || 4}">${esc(value)}</textarea>`;
    return `<input ${attrs} type="text" ${f.type === "int" ? 'inputmode="numeric"' : ""} value="${esc(value)}" autocomplete="off">`;
  }

  function field(path, f, value, extra = "") {
    return `<div class="field" data-field="${esc(path)}"><label for="r-${esc(path.replace(/\W+/g, "_"))}">${esc(f.label)}${f.unit ? `<span class="unit">${esc(f.unit)}</span>` : ""}</label>
      ${control(path, f, value)}${extra}<p class="err" data-issue="${esc(path)}"></p></div>`;
  }

  function formHTML() {
    const top = TOP_FIELDS.map((f) => field("/" + f.key, f, st.top[f.key] ?? "")).join("");
    const offline = st.top.delivery === "offline";
    const region = offline ? `<div class="field" data-field="/region"><label>지역·상세주소 <span class="opt">오프라인일 때</span></label>
      <p class="hint">모의 지역(mock_region / mock_district)만 쓸 수 있습니다.</p>
      <input type="text" data-region="detail_address" placeholder="상세 주소" value="${esc(st.region.detail_address)}" autocomplete="off">
      <label class="check"><input type="checkbox" data-region="confirmed" ${st.region.confirmed ? "checked" : ""}> 이 주소가 크몽에 공개되는 것을 확인했습니다</label>
      <p class="err" data-issue="/region"></p></div>` : "";
    const image = `<div class="field" data-field="/main_images"><label>메인 이미지</label>
      <label class="check"><input type="checkbox" data-image ${st.useImage ? "checked" : ""}> 모의 대표 이미지 1장 사용 (합성 이미지, 652×488)</label>
      <p class="hint">실제 이미지 업로드는 이번 모의 범위에 없습니다.</p><p class="err" data-issue="/main_images"></p></div>`;
    const pk = st.packages.map((p, i) => {
      const fs = PKG_FIELDS.map((f) => {
        let extra = "";
        if (f.key === "amount_vat_included_krw") {
          const per = perSession(p.amount_vat_included_krw, p.sessions);
          extra = `<p class="hint" data-per="${i}">${per !== null ? `1회 환산 약 ${won(per)} · 입력한 금액은 월 총액입니다` : "월 총액입니다. 회당 금액이 아닙니다."}</p>`;
        }
        return field(`/packages/${i}/${f.key}`, f, p[f.key] ?? "", extra);
      }).join("");
      return `<fieldset class="pkg"><legend>${esc(TIERS[i].label)}</legend>${i === 0 ? '<p class="hint">값이 있는 항목은 확정한 레슨에서 가져왔습니다. 바꿔도 레슨 최신본은 변하지 않습니다.</p>' : ""}${fs}<p class="err" data-issue="/packages/${i}"></p></fieldset>`;
    }).join("");
    return `${top}${region}${image}<p class="err" data-issue="/packages"></p>${pk}`;
  }

  function sideHTML() {
    const g = works.goal();
    const issues = works.issues();
    const blocking = issues.filter((i) => i.blocking).length;
    let state = "아직 준비하지 않았습니다";
    if (g) state = works.ready() || works.accepted() ? "준비 완료 — 크몽에 올릴 값이 확정되었습니다" : blocking ? `확인할 항목 ${blocking}개` : "준비 결과를 확인하는 중입니다";
    return `<h3>준비 상태</h3><p class="status" data-status>${esc(state)}</p>
      ${note ? `<p class="fine" data-note>${esc(note)}</p>` : ""}
      ${works.accepted() ? '<p class="fine" data-locked>이미 승인된 업무라 더 바꿀 수 없습니다. 바꾸려면 새 업무로 시작해 주세요.</p>' : ""}
      <p class="fine">입력한 값은 바꾸지 않고 그대로 둡니다. 규격에 맞지 않는 칸 옆에 안내가 나옵니다.</p>
      ${blocking ? `<ul class="todo" data-todo>${issues.filter((i) => i.blocking).map((i) => `<li><button class="link" data-goto="${esc(i.field_path)}">${esc(issueMessage(i).split(":")[0])}</button></li>`).join("")}</ul>` : ""}
      <div class="btn-row"><button class="btn is-primary" data-act="prepare" ${busy || works.accepted() ? "disabled" : ""}>${g ? "다시 준비하기" : "준비하기"}</button></div>
      ${works.ready() || works.accepted() ? `<div class="btn-row"><button class="btn is-primary" data-act="next">크몽 로그인으로 →</button></div>` : ""}`;
  }

  function showIssues() {
    root.querySelectorAll("[data-issue]").forEach((p) => { p.textContent = ""; p.closest(".field,fieldset")?.classList.remove("is-err"); });
    const have = (p) => !!root.querySelector(`[data-issue="${CSS.escape(p)}"]`);
    const { byPath, loose } = placeIssues(works.issues(), have);
    for (const [path, list] of Object.entries(byPath)) {
      const p = root.querySelector(`[data-issue="${CSS.escape(path)}"]`);
      p.textContent = list.map(issueMessage).join(" ");
      p.closest(".field,fieldset")?.classList.add("is-err");
    }
    for (const [path, msg] of Object.entries(localErrors)) {
      const p = root.querySelector(`[data-issue="${CSS.escape(path)}"]`);
      if (p) { p.textContent = msg; p.closest(".field")?.classList.add("is-err"); }
    }
    const extra = loose.length ? `<div class="alert is-warn" role="alert"><p><b>입력칸을 찾지 못한 안내</b></p><ul>${loose.map((i) => `<li>${esc(issueMessage(i))}</li>`).join("")}</ul></div>` : "";
    q("[data-alerts]").innerHTML = alertHTML + extra + pendingHTML();
  }

  function pendingHTML() {
    if (!works.pending) return "";
    return `<div class="alert is-warn" role="alert" data-pending><p><b>서버 응답을 받지 못했습니다.</b> 이번 입력이 반영됐는지 아직 알 수 없습니다. 화면의 입력은 그대로입니다.</p>
      <div class="btn-row"><button class="btn" data-act="retry">같은 내용으로 다시 시도</button></div><p class="fine">같은 요청으로 보내므로 두 번 반영되지 않습니다.</p></div>`;
  }

  function renderSide() { q("[data-side]").innerHTML = sideHTML(); }
  function renderAll() {
    root.innerHTML = `<div data-alerts></div><div class="grid"><div class="card"><h3>크몽 등록 정보</h3><div data-form>${formHTML()}</div></div><div class="card pink" data-side></div></div>`;
    renderSide(); showIssues();
  }

  // ---------- 동작 ----------
  const setBusy = (v) => { busy = v; renderSide(); };

  function afterResult(r) {
    alertHTML = "";
    if (r.kind === "prepared") {
      note = works.ready() ? "" : "준비를 마쳤지만 아직 확인할 항목이 있습니다. 입력은 그대로 두었습니다.";
      if (works.ready()) { ctx.progress.mark("ready"); ctx.toast("크몽 준비를 마쳤습니다."); } else ctx.progress.unmark("ready");
    } else if (r.kind === "stale") {
      alertHTML = `<div class="alert is-err" role="alert"><p><b>다른 곳에서 이 업무가 바뀌었습니다.</b> 현재 상태를 다시 불러왔습니다. 입력은 그대로이니 다시 '준비하기'를 눌러 주세요.</p></div>`;
    } else if (r.kind === "unknown") {
      note = "이번 입력이 서버에 저장됐는지 확인되지 않았습니다.";
    } else if (r.kind === "rejected") {
      alertHTML = problemHTML(r.result) + `<p class="fine">이번 입력은 저장되지 않았습니다. 입력을 유지한 채 다시 시도해 주세요.</p>`;
    }
  }

  async function doPrepare() {
    if (busy) return;
    const { answers, errors } = buildAnswers(st);
    localErrors = errors;
    if (Object.keys(errors).length) { alertHTML = `<div class="alert is-err" role="alert"><p><b>숫자만 입력하는 칸을 확인해 주세요.</b></p></div>`; showIssues(); return; }
    saveLocal();
    setBusy(true);
    let r;
    if (!works.workId) {
      r = await works.create(ctx.lesson.lessonId, ctx.config.account);
      if (r.kind === "created") { sessionStorage.setItem(WORK_KEY, JSON.stringify({ workId: works.workId, lessonId: ctx.lesson.lessonId })); saveLocal(); }
      else { busy = false; afterResult(r); renderSide(); showIssues(); return; }
    }
    r = await works.prepare(answers);
    if (r.kind === "stale") await works.reload();
    busy = false;
    afterResult(r); renderSide(); showIssues();
  }

  async function doRetry() {
    setBusy(true);
    const r = await works.retryPending();
    busy = false;
    if (r.kind === "created") { sessionStorage.setItem(WORK_KEY, JSON.stringify({ workId: works.workId, lessonId: ctx.lesson.lessonId })); saveLocal(); }
    afterResult(r.kind === "created" ? { kind: "unknown" } : r);
    if (r.kind === "created") note = "업무를 만들었습니다. '다시 준비하기'를 눌러 입력을 전달해 주세요.";
    renderSide(); showIssues();
  }

  function onInput(e) {
    const t = e.target;
    if (t.dataset.path) {
      const parts = t.dataset.path.split("/").filter(Boolean);
      if (parts[0] === "packages") st.packages[Number(parts[1])][parts[2]] = t.value; else st.top[parts[0]] = t.value;
      if (parts[0] === "packages" && (parts[2] === "amount_vat_included_krw" || parts[2] === "sessions")) {
        const p = st.packages[Number(parts[1])]; const per = perSession(p.amount_vat_included_krw, p.sessions);
        const h = q(`[data-per="${parts[1]}"]`);
        if (h) h.textContent = per !== null ? `1회 환산 약 ${won(per)} · 입력한 금액은 월 총액입니다` : "월 총액입니다. 회당 금액이 아닙니다.";
      }
    } else if (t.dataset.region) {
      st.region[t.dataset.region] = t.type === "checkbox" ? t.checked : t.value;
    } else if (t.dataset.image !== undefined) st.useImage = t.checked;
    saveLocal();
  }
  function onChange(e) { if (e.target.dataset.path === "/delivery") { onInput(e); q("[data-form]").innerHTML = formHTML(); showIssues(); } else onInput(e); }
  function onClick(e) {
    const go = e.target.closest("[data-goto]");
    if (go) {
      let p = go.dataset.goto;
      while (p && !root.querySelector(`[data-path="${CSS.escape(p)}"]`)) p = p.slice(0, p.lastIndexOf("/"));
      const el = p && root.querySelector(`[data-path="${CSS.escape(p)}"]`);
      if (el) { el.scrollIntoView({ block: "center", behavior: "smooth" }); el.focus({ preventScroll: true }); }
      return;
    }
    const b = e.target.closest("[data-act]"); if (!b) return;
    if (b.dataset.act === "prepare") doPrepare();
    else if (b.dataset.act === "retry") doRetry();
    else if (b.dataset.act === "next") ctx.go("login");
  }

  return {
    async mount(body, context) {
      ctx = context; root = body; alive = true;
      works = ctx.works;
      root.innerHTML = `<div class="card pink"><p class="desc">불러오는 중…</p></div>`;
      if (!ctx.lesson.lessonId) { const id = sessionStorage.getItem("lr.lesson"); if (id) await ctx.lesson.load(id); }
      const latest = ctx.lesson.view().latest;
      if (!alive) return;
      if (!latest) { root.innerHTML = `<div class="alert is-warn" role="alert"><p><b>확정한 레슨이 없습니다.</b> 작성 단계에서 확정 저장을 먼저 해 주세요.</p></div>`; return; }
      // 레슨이 바뀌었으면 이전 업무와 입력을 버리고 새로 시작한다.
      const saved = JSON.parse(sessionStorage.getItem(WORK_KEY) || "null");
      if (saved && saved.lessonId === ctx.lesson.lessonId) {
        if (works.workId !== saved.workId) {
          const r = await works.open(saved.workId);
          if (!alive) return;
          if (r.kind === "unknown") { root.innerHTML = problemHTML(r.result); return; }
          if (r.kind !== "opened") { works.reset(); sessionStorage.removeItem(WORK_KEY); }
        }
      } else if (works.workId) { works.reset(); sessionStorage.removeItem(WORK_KEY); }
      const stored = works.workId ? JSON.parse(sessionStorage.getItem(ANS_KEY(works.workId)) || "null") : null;
      st = stored || prefillFromLesson(latestValues());
      note = works.workId ? "이전에 입력한 내용을 불러왔습니다." : "";
      alertHTML = ""; localErrors = {};
      renderAll();
      if (works.ready() || works.accepted()) ctx.progress.mark("ready"); // 승인된 업무는 준비를 마친 것으로 본다
      root.addEventListener("input", onInput); root.addEventListener("change", onChange); root.addEventListener("click", onClick);
    },
    unmount() {
      alive = false;
      root?.removeEventListener("input", onInput); root?.removeEventListener("change", onChange); root?.removeEventListener("click", onClick);
    },
  };
}

/*
 * 차자유 디자인 시안 공통 화면 부품 (R04, 2026-12-03, v0.1)
 * 부품의 의미(문구·상태·버튼)는 5개 시안이 같고, 모양은 각 시안 CSS가 정한다.
 * 클래스 접두사 p- 는 시안 CSS가 덮어쓰는 지점이다.
 */
(function () {
  "use strict";
  var M = window.ChajaMock;
  var esc = M.esc;

  function fieldHTML(f, s) {
    var v = s.draft[f.key] == null ? "" : s.draft[f.key];
    var id = "f-" + f.key;
    var req = f.required ? '<em class="p-req" aria-hidden="true">*</em>' : '<span class="p-opt">선택</span>';
    var control;
    if (f.type === "select") {
      control = '<select id="' + id + '" data-field="' + f.key + '">' + f.options.map(function (o) {
        return '<option value="' + esc(o) + '"' + (o === v ? " selected" : "") + ">" + (o ? esc(o) : "선택해 주세요") + "</option>";
      }).join("") + "</select>";
    } else if (f.type === "textarea") {
      control = '<textarea id="' + id + '" data-field="' + f.key + '" rows="4">' + esc(v) + "</textarea>";
    } else {
      control = '<input id="' + id + '" data-field="' + f.key + '" ' + (f.type === "number" ? 'inputmode="numeric" ' : "") + 'value="' + esc(v) + '">';
    }
    var counter = (f.max || f.type === "textarea") ? '<span class="p-count" data-count="' + f.key + '"></span>' : "";
    return '<div class="p-field" data-wrap="' + f.key + '"><label for="' + id + '">' + esc(f.label) + " " + req + counter + "</label>" + control +
      (f.hint ? '<p class="p-hint">' + esc(f.hint) + "</p>" : "") + '<p class="p-err" data-err="' + f.key + '" role="alert"></p></div>';
  }

  // 입력 중 포커스를 잃지 않도록 양식은 구조가 바뀔 때만 다시 그린다.
  function renderForm(container, s) {
    var sig = [s.scenario, s.restorePending, s.formEpoch].join("|");
    if (container.dataset.sig !== sig) {
      container.dataset.sig = sig;
      container.innerHTML = window.ChajaMockFields().map(function (f) { return fieldHTML(f, s); }).join("");
    }
    window.ChajaMockFields().forEach(function (f) {
      var err = container.querySelector('[data-err="' + f.key + '"]');
      var wrap = container.querySelector('[data-wrap="' + f.key + '"]');
      var msg = s.showErrors ? (s.errors[f.key] || "") : "";
      if (err) err.textContent = msg;
      if (wrap) wrap.classList.toggle("is-err", !!msg);
      var c = container.querySelector('[data-count="' + f.key + '"]');
      if (c) { var len = String(s.draft[f.key] || "").length; c.textContent = f.max ? len + "/" + f.max : len + "자"; }
    });
  }

  function saveStatusHTML(s) {
    var parts = [];
    parts.push('<span class="p-chip">편집본 ' + s.editVersion + "세대" + (s.autosaveAt ? " · 자동저장 " + s.autosaveAt : "") + "</span>");
    parts.push('<span class="p-chip ' + (s.latest ? "is-on" : "") + '">최신본 ' + (s.latest ? "v" + s.latest.v : "없음") + "</span>");
    parts.push('<span class="p-chip ' + (s.published ? "is-on" : "") + '">반영 확인값 ' + (s.published ? "v" + s.published.v : "없음") + "</span>");
    if (s.editedSinceSave) parts.push('<span class="p-chip is-warn">저장 중…</span>');
    return parts.join("");
  }

  function errorSummaryHTML(s) {
    var keys = Object.keys(s.showErrors ? s.errors : {});
    if (!keys.length) return "";
    return '<div class="p-alert is-err" role="alert"><strong>확정 저장 전에 ' + keys.length + "곳을 고쳐 주세요.</strong><ul>" +
      keys.map(function (k) { return '<li><a href="#f-' + k + '" data-action="focus" data-key="' + k + '">' + esc(s.errors[k]) + "</a></li>"; }).join("") +
      "</ul><small>차자유는 원본에 없는 값을 대신 채우지 않습니다.</small></div>";
  }

  function restoreHTML(s) {
    if (!s.restorePending) return "";
    return '<div class="p-alert is-warn p-restore"><strong>이어 쓸 작성본을 골라 주세요.</strong>' +
      "<p>이 기기와 서버 저장본이 모두 바뀌었습니다. 자동으로 합치지 않습니다.</p>" +
      '<div class="p-restore-grid">' +
      '<button class="p-choice" data-action="restore" data-which="device"><b>이 기기 작성분</b><span>오늘 15:42 · 제목 "' + esc(M.SAMPLE.title) + '"</span></button>' +
      '<button class="p-choice" data-action="restore" data-which="server"><b>서버 저장본</b><span>어제 22:10 · 제목 "통기타 입문 1:1 레슨 (8회 완주반)"</span></button>' +
      "</div></div>";
  }

  function loginHTML(s) {
    var st = s.login;
    var head = {
      idle: ["크몽 로그인이 필요합니다", "크몽 공식 로그인 창에서 강사님이 직접 로그인합니다. 차자유는 아이디·비밀번호를 받거나 저장하지 않습니다."],
      opening: ["크몽 로그인 창을 확인하고 있어요", "열린 창에서 로그인을 마치면 자동으로 다음 단계가 열립니다."],
      ok: ["크몽 로그인을 확인했습니다", "로그인 완료는 제출 승인이 아닙니다. 다음 단계에서 올라갈 내용을 직접 확인하고 승인해 주세요."],
      expired: ["로그인 세션이 만료되었습니다", "안전을 위해 실행을 멈추고 로그인 창을 정리했습니다. 제출된 내용은 없습니다."]
    }[st];
    var btn = st === "idle" ? '<button class="p-btn is-primary" data-action="login">크몽 로그인 창 열기</button>'
      : st === "opening" ? '<button class="p-btn is-primary" disabled aria-busy="true"><span class="p-spin"></span>로그인 확인 중</button>'
      : st === "ok" ? '<button class="p-btn is-primary" data-action="go" data-step="review">미리보기로 이동</button>'
      : '<button class="p-btn is-primary" data-action="relogin">다시 로그인</button>';
    return '<div class="p-login is-' + st + '"><div class="p-login-win" aria-hidden="true"><div class="p-win-bar"><i></i><i></i><i></i><span>kmong.com · 공식 로그인</span></div>' +
      '<div class="p-win-body">' + (st === "ok" ? "✓ 로그인됨" : st === "expired" ? "세션 만료" : st === "opening" ? "로그인 진행 중…" : "크몽 로그인 화면 자리") + "</div></div>" +
      '<div class="p-login-copy"><h3>' + head[0] + "</h3><p>" + head[1] + "</p>" + btn + "</div></div>";
  }

  function previewHTML(s) {
    var d = s.latest ? s.latest.data : s.draft;
    return '<article class="p-preview" aria-label="크몽 등록 미리보기"><div class="p-thumb" aria-hidden="true"><span>대표 이미지</span></div>' +
      '<div class="p-preview-body"><p class="p-cat">' + esc(d.category || "카테고리 미선택") + '</p><h4>' + esc(d.title) + "</h4>" +
      '<p class="p-desc">' + esc(d.intro) + "</p>" +
      '<dl class="p-meta"><div><dt>기본 가격</dt><dd>' + M.won(d.price) + "</dd></div><div><dt>진행 시간</dt><dd>" + esc(d.duration || "—") + "</dd></div><div><dt>진행 방식</dt><dd>" + esc(d.place || "—") + "</dd></div></dl>" +
      '<p class="p-ver">올라갈 내용: 최신본 ' + (s.latest ? "v" + s.latest.v + " (" + s.latest.at + " 확정)" : "없음") + "</p></div></article>";
  }

  function approveHTML(s) {
    var blocked = s.editedSinceSave ? '<p class="p-hint is-warn">저장되지 않은 수정이 있어 승인할 수 없습니다.</p>' : "";
    return '<div class="p-approve"><label class="p-check"><input type="checkbox" data-action="approve" ' + (s.approved ? "checked" : "") + ">" +
      "<span>위 미리보기 내용(최신본 " + (s.latest ? "v" + s.latest.v : "") + ")을 크몽 심사에 제출하는 데 동의합니다.</span></label>" + blocked +
      '<button class="p-btn is-primary is-lg" data-action="submit" ' + (s.approved ? "" : "disabled") + ">크몽 심사 제출 요청</button>" +
      '<p class="p-fine">승인한 내용만 제출합니다. 승인 뒤 내용을 고치면 승인이 해제됩니다.</p></div>';
  }

  var STATE_TEXT = { wait: "대기", doing: "진행 중", ok: "확인됨", err: "실패", unknown: "불명" };
  function linesHTML(s) {
    if (!s.run) return '<p class="p-empty">진행 기록이 없습니다.</p>';
    return '<ol class="p-lines">' + s.run.lines.map(function (l) {
      return '<li class="p-line is-' + l.state + '"><span class="p-line-label">' + esc(l.label) + '</span><span class="p-badge is-' + l.state + '">' + STATE_TEXT[l.state] + '</span><span class="p-line-text">' + esc(l.text) + "</span></li>";
    }).join("") + "</ol>";
  }

  function resultActionsHTML(s) {
    var r = s.run; if (!r) return '<button class="p-btn" data-action="go" data-step="write">레슨 작성으로</button>';
    var out = [];
    if (r.phase === "unknown") {
      out.push('<button class="p-btn is-primary" data-action="recheck" ' + (r.checking ? "disabled aria-busy=true" : "") + ">" + (r.checking ? '<span class="p-spin"></span>확인 중' : "접수 여부 다시 확인") + "</button>");
      if (r.lastFail) out.push('<p class="p-hint">마지막 확인 실패 ' + r.lastFail + " · 다시 제출 버튼은 제공하지 않습니다.</p>");
      else out.push('<p class="p-hint">다시 제출 버튼은 제공하지 않습니다. 확인만 합니다.</p>');
    }
    if (r.phase === "rejected") {
      out.push('<div class="p-alert is-err"><strong>크몽 제공 사유</strong><p>' + esc(r.reason) + "</p></div>");
      out.push('<button class="p-btn is-primary" data-action="restart">보완하러 가기</button>');
    }
    if (r.phase === "received") {
      if (r.duplicateNotice) out.push('<button class="p-btn" data-action="dup">같은 내용 다시 제출해 보기</button>');
      out.push('<button class="p-btn" data-action="go" data-step="write">레슨 수정하기</button>');
    }
    return out.join("");
  }

  function logHTML(s, max) {
    var items = s.log.slice(0, max || 8);
    if (!items.length) return '<p class="p-empty">아직 기록이 없습니다.</p>';
    return '<ul class="p-log">' + items.map(function (l) { return '<li class="is-' + l.kind + '"><time>' + l.at + "</time>" + esc(l.text) + "</li>"; }).join("") + "</ul>";
  }

  function toastHTML(s) { return s.toast ? '<div class="p-toast" role="status">' + esc(s.toast.text) + "</div>" : ""; }

  // data-action 위임. 시안마다 같은 동작을 보장한다.
  function bind(root, store) {
    root.addEventListener("input", function (e) {
      var k = e.target.getAttribute && e.target.getAttribute("data-field");
      if (k) store.edit(k, e.target.value);
    });
    root.addEventListener("change", function (e) {
      var k = e.target.getAttribute && e.target.getAttribute("data-field");
      if (k && e.target.tagName === "SELECT") store.edit(k, e.target.value);
      if (e.target.getAttribute && e.target.getAttribute("data-action") === "approve") store.setApproved(e.target.checked);
    });
    root.addEventListener("click", function (e) {
      var b = e.target.closest("[data-action]"); if (!b || b.disabled) return;
      var a = b.getAttribute("data-action");
      if (a === "approve") return;
      if (a !== "focus") e.preventDefault();
      if (a === "go") store.go(b.getAttribute("data-step"));
      else if (a === "temp") store.tempSave();
      else if (a === "confirm") { if (store.confirmSave()) { if (b.getAttribute("data-next")) store.go(b.getAttribute("data-next")); } }
      else if (a === "restore") store.chooseRestore(b.getAttribute("data-which"));
      else if (a === "login") store.openLogin();
      else if (a === "relogin") store.retryLogin();
      else if (a === "submit") store.submit();
      else if (a === "recheck") store.recheck();
      else if (a === "restart") store.restartAfterReject();
      else if (a === "dup") store.resubmitDuplicate();
      else if (a === "scenario") store.setScenario(b.getAttribute("data-sc"));
      else if (a === "focus") { e.preventDefault(); var el = document.getElementById("f-" + b.getAttribute("data-key")); if (el) el.focus(); }
    });
  }

  window.ChajaMockFields = function () { return window.__cjmFields || []; };
  window.ChajaUI = {
    renderForm: renderForm, saveStatusHTML: saveStatusHTML, errorSummaryHTML: errorSummaryHTML, restoreHTML: restoreHTML,
    loginHTML: loginHTML, previewHTML: previewHTML, approveHTML: approveHTML, linesHTML: linesHTML,
    resultActionsHTML: resultActionsHTML, logHTML: logHTML, toastHTML: toastHTML, bind: bind,
    start: function (opts) {
      var store = M.create();
      window.__cjmFields = store.FIELDS;
      M.mountScenarioPanel(store, opts || {});
      return store;
    }
  };
})();

/*
 * 차자유 레슨 등록 · 디자인 시안 공통 모의 흐름 엔진 (R04, 2026-12-03, v0.1)
 * 5개 시안이 같은 상태 전이·문구를 쓰도록 분리했다. 시안별로 다른 것은 화면 배치·시각 체계뿐이다.
 * 실제 로그인·저장·외부 호출은 하지 않는다. 모든 결과는 아래 시나리오 값으로 정해지는 모의 결과다.
 */
(function () {
  "use strict";

  var STEPS = [
    { id: "write", no: "01", label: "레슨 작성", en: "write" },
    { id: "login", no: "02", label: "크몽 로그인", en: "login" },
    { id: "review", no: "03", label: "미리보기·승인", en: "review" },
    { id: "result", no: "04", label: "진행·결과", en: "result" }
  ];

  // KM-T 시험 항목과 1:1로 맞춘 시연 조건. 기본은 정상 흐름(KM-T01).
  var SCENARIOS = [
    { id: "normal", label: "정상 접수", ref: "KM-T01" },
    { id: "restore", label: "초안 복원 선택", ref: "KM-T03" },
    { id: "authExpired", label: "로그인 만료", ref: "KM-T04" },
    { id: "rejected", label: "크몽 명시 거부", ref: "KM-T06" },
    { id: "lost", label: "응답 유실·접수 불명", ref: "KM-T07" },
    { id: "duplicate", label: "중복 요청", ref: "KM-T08" }
  ];

  var FIELDS = [
    { key: "title", label: "서비스 제목", required: true, max: 30, hint: "30자 이내, 핵심 대상과 결과가 드러나게" },
    { key: "category", label: "카테고리", required: true, type: "select",
      options: ["", "레슨·실무교육 > 음악", "레슨·실무교육 > 댄스", "레슨·실무교육 > 운동·헬스", "레슨·실무교육 > 외국어"] },
    { key: "intro", label: "서비스 설명", required: true, type: "textarea", min: 20, hint: "20자 이상, 진행 방식·준비물 포함" },
    { key: "price", label: "기본 가격(원)", required: true, type: "number", min: 5000 },
    { key: "duration", label: "1회 진행 시간", required: true, type: "select", options: ["", "30분", "60분", "90분"] },
    { key: "place", label: "진행 방식", required: false, type: "select", options: ["", "온라인(화상)", "오프라인(강사 작업실)", "오프라인(방문)"] }
  ];

  // 합성 원본 1건. 실제 강사·연락처 정보가 아니다.
  var SAMPLE = {
    title: "처음 시작하는 통기타 1:1 레슨",
    category: "레슨·실무교육 > 음악",
    intro: "코드 잡는 법부터 한 곡 완주까지, 매 회차 연습 과제와 피드백을 드리는 1:1 통기타 레슨입니다. 기타가 없으면 연습용 기타를 빌려 드립니다.",
    price: "45000",
    duration: "60분",
    place: "온라인(화상)"
  };
  var SERVER_COPY = {
    title: "통기타 입문 1:1 레슨 (8회 완주반)",
    intro: "서버에 저장된 이전 작성본입니다. 8회 과정으로 코드·스트로크·한 곡 완주를 진행합니다.",
    price: "320000"
  };

  function clone(o) { return JSON.parse(JSON.stringify(o)); }
  function now() {
    var d = new Date();
    return ("0" + d.getHours()).slice(-2) + ":" + ("0" + d.getMinutes()).slice(-2) + ":" + ("0" + d.getSeconds()).slice(-2);
  }

  function validate(draft) {
    var errors = {};
    FIELDS.forEach(function (f) {
      var v = String(draft[f.key] == null ? "" : draft[f.key]).trim();
      if (f.required && !v) { errors[f.key] = f.label + "을(를) 입력해 주세요."; return; }
      if (!v) return;
      if (f.max && v.length > f.max) errors[f.key] = f.max + "자 이내로 줄여 주세요. (현재 " + v.length + "자)";
      if (f.type === "textarea" && f.min && v.length < f.min) errors[f.key] = f.min + "자 이상 적어 주세요. (현재 " + v.length + "자)";
      if (f.type === "number") {
        var n = Number(v);
        if (!isFinite(n) || n <= 0) errors[f.key] = "숫자로 입력해 주세요.";
        else if (f.min && n < f.min) errors[f.key] = f.min.toLocaleString() + "원 이상이어야 크몽 기본 가격 조건을 맞춥니다.";
      }
    });
    return errors;
  }

  function create(onChange) {
    var s = {
      step: "write",
      scenario: "normal",
      draft: clone(SAMPLE),
      editedSinceSave: false,
      editVersion: 0,          // 편집본(임시저장) 세대
      latest: null,            // 최신본 {v, data, at}
      published: null,         // 반영 확인값(크몽에서 읽어 확인한 값)
      restorePending: false,
      autosaveAt: null,
      errors: {},
      showErrors: false,
      login: "idle",           // idle | opening | ok | expired
      approved: false,
      approval: null,          // {v, key, at}
      run: null,               // {phase, lines, key, log}
      log: [],
      toast: null,
      formEpoch: Date.now()
    };
    var listeners = [];
    var timers = [];

    function emit() { listeners.forEach(function (fn) { fn(s); }); }
    function log(text, kind) { s.log.unshift({ at: now(), text: text, kind: kind || "info" }); if (s.log.length > 30) s.log.pop(); }
    function toast(text) { s.toast = { text: text, id: Date.now() }; emit(); var id = s.toast.id; setTimeout(function () { if (s.toast && s.toast.id === id) { s.toast = null; emit(); } }, 2600); }
    function later(ms, fn) { var t = setTimeout(fn, ms); timers.push(t); }
    function clearTimers() { timers.forEach(clearTimeout); timers = []; }

    var api = {
      STEPS: STEPS, SCENARIOS: SCENARIOS, FIELDS: FIELDS,
      get state() { return s; },
      subscribe: function (fn) { listeners.push(fn); fn(s); },
      stepIndex: function () { for (var i = 0; i < STEPS.length; i++) if (STEPS[i].id === s.step) return i; return 0; },
      canGo: function (id) {
        if (id === "write") return true;
        if (id === "login") return !!s.latest;
        if (id === "review") return !!s.latest && s.login === "ok";
        if (id === "result") return !!s.run;
        return false;
      },
      go: function (id) {
        if (!api.canGo(id)) {
          var why = { login: "먼저 확정 저장으로 최신본을 만들어 주세요.", review: "크몽 로그인이 끝나야 미리보기를 볼 수 있어요.", result: "아직 제출 요청이 없습니다." }[id];
          toast(why || "아직 이동할 수 없어요.");
          return;
        }
        s.step = id; emit();
      },
      setScenario: function (id) {
        clearTimers();
        var keepLog = s.log;
        s = create._fresh(id);
        s.log = keepLog;
        log("시연 조건 변경: " + label(SCENARIOS, id), "muted");
        if (id === "restore") { s.restorePending = true; log("초안 복원 확인 필요: 이 기기와 서버 저장본이 모두 바뀌었습니다.", "warn"); }
        emit();
      },
      edit: function (key, value) {
        s.draft[key] = value;
        s.editedSinceSave = true;
        // 승인 체크 뒤 내용을 고치면 체크도 풀어 다른 최신본에 승인이 넘어가지 않게 한다(KM-T05).
        if (s.approved || s.approval) { s.approval = null; s.approved = false; log("승인 후 내용이 바뀌어 기존 승인이 해제되었습니다.", "warn"); }
        if (s.showErrors) s.errors = validate(s.draft);
        clearTimeout(api._auto);
        api._auto = setTimeout(function () { s.editVersion++; s.autosaveAt = now(); s.editedSinceSave = false; emit(); }, 1200);
        emit();
      },
      chooseRestore: function (which) {
        if (which === "server") { s.draft.title = SERVER_COPY.title; s.draft.intro = SERVER_COPY.intro; s.draft.price = SERVER_COPY.price; s.formEpoch = Date.now(); }
        s.restorePending = false;
        log(which === "server" ? "서버 저장본으로 이어 쓰기를 선택했습니다." : "이 기기 작성분으로 이어 쓰기를 선택했습니다.", "ok");
        toast(which === "server" ? "서버 저장본을 불러왔어요." : "이 기기 작성분을 유지해요.");
      },
      tempSave: function () {
        if (s.restorePending) { toast("먼저 어떤 작성본으로 이어 쓸지 골라 주세요."); return; }
        s.editVersion++; s.autosaveAt = now(); s.editedSinceSave = false;
        log("임시저장: 편집본 " + s.editVersion + "세대 (최신본·반영본은 그대로)", "info");
        toast("편집본을 임시저장했어요.");
      },
      confirmSave: function () {
        if (s.restorePending) { toast("먼저 어떤 작성본으로 이어 쓸지 골라 주세요."); return false; }
        s.errors = validate(s.draft); s.showErrors = true;
        var n = Object.keys(s.errors).length;
        if (n) { log("확정 저장 차단: 필수값·제약 " + n + "건 (원본에 없는 값은 채우지 않음)", "err"); emit(); return false; }
        var v = s.latest ? s.latest.v + 1 : 1;
        s.latest = { v: v, data: clone(s.draft), at: now() };
        s.approved = false;
        s.editedSinceSave = false;
        log("확정 저장: 최신본 v" + v + " 생성", "ok");
        toast("최신본 v" + v + "으로 확정했어요.");
        return true;
      },
      openLogin: function () {
        if (!s.latest) { toast("먼저 확정 저장을 해 주세요."); return; }
        s.login = "opening"; log("크몽 로그인 창 열림 (아이디·비밀번호는 차자유가 받지 않음)", "info"); emit();
        later(1400, function () {
          if (s.scenario === "authExpired") { s.login = "expired"; log("로그인 세션 만료 → 실행 금지, 로그인 창 정리", "err"); }
          else { s.login = "ok"; log("크몽 로그인 확인 (로그인 완료 ≠ 제출 승인)", "ok"); }
          emit();
        });
      },
      retryLogin: function () { s.scenario = s.scenario === "authExpired" ? "normal" : s.scenario; s.login = "idle"; log("로그인 다시 시도 준비", "muted"); api.openLogin(); },
      setApproved: function (v) { s.approved = !!v; emit(); },
      submit: function () {
        if (!s.latest || s.login !== "ok") { toast("로그인과 확정 저장이 먼저 필요해요."); return; }
        if (!s.approved) { toast("미리보기 내용을 확인하고 체크해 주세요."); return; }
        if (s.editedSinceSave) { toast("저장되지 않은 수정이 있어요. 확정 저장 후 다시 승인해 주세요."); return; }
        if (s.rejectedV && s.latest.v === s.rejectedV) { toast("거부된 최신본 v" + s.rejectedV + "은 다시 제출할 수 없어요. 보완 후 확정 저장해 주세요."); return; }
        if (s.run && s.run.phase !== "rejected") {
          // 같은 승인으로 다시 누르면 새 효과 없이 기존 영수증을 보여 준다(KM-T08).
          log("같은 요청 key " + s.run.key + " → 기존 결과 반환, 새 제출 없음", "warn");
          s.step = "result"; toast("이미 접수된 요청이에요. 기존 결과를 보여 드려요."); return;
        }
        var key = "REQ-" + Math.random().toString(36).slice(2, 8).toUpperCase();
        s.approval = { v: s.latest.v, key: key, at: now() };
        s.run = {
          key: key, v: s.latest.v, phase: "running", progress: 0,
          lines: [
            { id: "exec", label: "제출 실행", state: "wait", text: "대기" },
            { id: "receipt", label: "심사 접수", state: "wait", text: "대기" },
            { id: "review", label: "심사 결과", state: "wait", text: "접수 후 크몽이 결정" },
            { id: "public", label: "공개 상태", state: "wait", text: "비공개" },
            { id: "content", label: "반영된 내용", state: "wait", text: "확인 전" }
          ],
          duplicateNotice: false
        };
        log("승인 고정: 최신본 v" + s.latest.v + " · 요청 key " + key, "ok");
        s.step = "result"; emit();
        var r = s.run;
        function line(id, st, text) { r.lines.forEach(function (l) { if (l.id === id) { l.state = st; l.text = text; } }); }
        later(700, function () { r.progress = 1; line("exec", "doing", "크몽 등록 화면에 승인값 입력 중"); log("Runtime: 승인값 입력 시작", "info"); emit(); });
        later(1700, function () { r.progress = 2; line("exec", "ok", "제출 버튼 실행 완료"); log("Runtime: 제출 실행", "info"); emit(); });
        later(2800, function () {
          r.progress = 3;
          if (s.scenario === "rejected" && !s.rejectedV) {
            r.phase = "rejected";
            line("receipt", "err", "크몽이 접수를 거부했습니다");
            line("content", "wait", "반영되지 않음");
            r.reason = "대표 이미지가 652×488px 기준보다 작습니다. (크몽 제공 사유)";
            log("크몽 명시 실패: 대표 이미지 규격 미달 → 반영값 기록 안 함", "err");
          } else if (s.scenario === "lost") {
            r.phase = "unknown";
            line("receipt", "unknown", "심사 접수 여부를 아직 확인하지 못했습니다");
            line("content", "unknown", "확인 전");
            log("응답 유실: 접수 불명 유지, 자동 재제출 안 함", "warn");
          } else {
            r.phase = "received";
            line("receipt", "ok", "심사 접수 확인 (독립 조회로 확인)");
            line("review", "wait", "심사 대기 중 · 보통 1~2 영업일");
            line("content", "ok", "최신본 v" + r.v + "과 일치");
            s.published = { v: r.v, at: now() };
            log("독립 readback: 심사 접수 확인, 반영 확인값 v" + r.v + " 기록", "ok");
            if (s.scenario === "duplicate") { r.duplicateNotice = true; }
          }
          emit();
        });
      },
      recheck: function () {
        var r = s.run; if (!r || r.phase !== "unknown") return;
        r.checking = true; log("접수 여부 확인만 다시 요청 (재제출 아님)", "info"); emit();
        later(1300, function () {
          r.checking = false; r.checks = (r.checks || 0) + 1;
          if (r.checks >= 2) {
            r.phase = "received";
            r.lines.forEach(function (l) {
              if (l.id === "receipt") { l.state = "ok"; l.text = "심사 접수 확인 (재확인 " + r.checks + "회차)"; }
              if (l.id === "content") { l.state = "ok"; l.text = "최신본 v" + r.v + "과 일치"; }
              if (l.id === "review") { l.state = "wait"; l.text = "심사 대기 중"; }
            });
            s.published = { v: r.v, at: now() };
            log("재확인 결과: 접수 확인됨", "ok");
          } else {
            r.lastFail = now();
            log("재확인 실패: 아직 불명 (마지막 확인 " + r.lastFail + ")", "warn");
          }
          emit();
        });
      },
      resubmitDuplicate: function () {
        log("같은 승인으로 다시 제출 시도 → 요청 key " + (s.run && s.run.key) + " 기존 영수증 반환", "warn");
        toast("같은 요청이 이미 접수되어 있어 새로 제출하지 않았어요.");
      },
      restartAfterReject: function () {
        clearTimers();
        s.rejectedV = s.run ? s.run.v : null;
        s.run = null; s.approval = null; s.approved = false; s.step = "write";
        log("반려 사유 보완 → 새 확정·새 승인 필요", "muted");
        emit();
      },
      reset: function () { api.setScenario(s.scenario); }
    };

    function label(list, id) { for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i].label; return id; }
    api.label = function (id) { return label(SCENARIOS, id); };
    api.emit = emit;
    return api;
  }

  create._fresh = function (scenario) {
    return {
      step: "write", scenario: scenario, draft: clone(SAMPLE), editedSinceSave: false, editVersion: 0,
      latest: null, published: null, restorePending: false, autosaveAt: null, errors: {}, showErrors: false,
      login: "idle", approved: false, approval: null, run: null, log: [], toast: null, formEpoch: Date.now()
    };
  };

  // 시안 공통 시연 조건 패널. 색은 각 시안의 --accent 를 따른다.
  function mountScenarioPanel(store, opts) {
    opts = opts || {};
    var css = document.createElement("style");
    css.textContent =
      ".cjm-panel{position:fixed;z-index:9999;right:16px;bottom:16px;width:252px;background:#fff;color:#111;border:1px solid rgba(0,0,0,.12);border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.14);font:13px/1.45 -apple-system,BlinkMacSystemFont,'Pretendard','Apple SD Gothic Neo',sans-serif;overflow:hidden}" +
      ".cjm-panel .cjm-head{display:flex;justify-content:space-between;align-items:center;padding:10px 12px;background:var(--accent,#222);color:#fff;font-weight:700;cursor:pointer}" +
      ".cjm-panel .cjm-body{padding:10px 12px;display:grid;gap:6px}.cjm-panel.min .cjm-body{display:none}" +
      ".cjm-panel button.cjm-opt{all:unset;cursor:pointer;display:flex;justify-content:space-between;gap:6px;padding:7px 9px;border-radius:9px;border:1px solid #e5e5e5}" +
      ".cjm-panel button.cjm-opt[aria-pressed=true]{border-color:var(--accent,#222);background:color-mix(in srgb,var(--accent,#222) 9%,#fff);font-weight:700}" +
      ".cjm-panel small{color:#777}.cjm-panel .cjm-note{font-size:11.5px;color:#666;border-top:1px dashed #ddd;padding-top:7px;margin-top:2px}" +
      ".cjm-panel button.cjm-opt:focus-visible{outline:2px solid var(--accent,#222);outline-offset:2px}";
    document.head.appendChild(css);
    var el = document.createElement("aside");
    el.className = "cjm-panel" + (opts.startMin ? " min" : "");
    el.setAttribute("aria-label", "시연 조건");
    // 시안 CSS의 header 선택자와 충돌하지 않도록 div를 쓴다.
    el.innerHTML = '<div class="cjm-head" role="button" tabindex="0" aria-expanded="true">시연 조건 <span>▾</span></div><div class="cjm-body"></div>';
    document.body.appendChild(el);
    var head = el.querySelector(".cjm-head");
    function toggle() { el.classList.toggle("min"); head.setAttribute("aria-expanded", String(!el.classList.contains("min"))); }
    head.addEventListener("click", toggle);
    head.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } });
    var body = el.querySelector(".cjm-body");
    store.subscribe(function (s) {
      body.innerHTML = SCENARIOS.map(function (sc) {
        return '<button class="cjm-opt" data-sc="' + sc.id + '" aria-pressed="' + (s.scenario === sc.id) + '"><span>' + sc.label + '</span><small>' + sc.ref + '</small></button>';
      }).join("") + '<div class="cjm-note">모든 결과는 모의 결과입니다. 실제 크몽 로그인·접수·저장은 일어나지 않습니다.</div>';
    });
    body.addEventListener("click", function (e) {
      var b = e.target.closest("button[data-sc]"); if (b) store.setScenario(b.getAttribute("data-sc"));
    });
  }

  function esc(v) {
    return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  }
  function won(v) { var n = Number(v); return isFinite(n) && v !== "" ? n.toLocaleString("ko-KR") + "원" : "—"; }

  // 결과 상단 한 줄 요약. 접수·승인·공개를 섞지 않는다(CD-06).
  function headline(s) {
    var r = s.run;
    if (!r) return { tone: "idle", title: "아직 제출 요청이 없습니다", body: "미리보기에서 내용을 확인하고 승인하면 진행 상황이 여기 표시됩니다." };
    if (r.phase === "running") return { tone: "doing", title: "제출을 진행하고 있습니다", body: "승인한 최신본 v" + r.v + "만 크몽 등록 화면에 입력합니다. 창을 닫아도 진행 기록은 남습니다." };
    if (r.phase === "received") return { tone: "ok", title: "크몽 심사 접수를 확인했습니다", body: "접수 확인일 뿐 심사 승인이나 공개가 아닙니다. 심사 결과는 크몽이 결정합니다." };
    if (r.phase === "unknown") return { tone: "unknown", title: "심사 접수 여부를 아직 확인하지 못했습니다", body: "제출 요청 뒤 응답이 끊겼습니다. 중복 등록을 막기 위해 다시 제출하지 않고, 접수 여부만 확인합니다." };
    if (r.phase === "rejected") return { tone: "err", title: "크몽이 접수를 거부했습니다", body: "크몽이 알려 준 사유를 보완한 뒤 새로 확정·승인해야 합니다. 이번 내용은 반영값으로 기록하지 않았습니다." };
    return { tone: "idle", title: "", body: "" };
  }

  window.ChajaMock = { create: create, mountScenarioPanel: mountScenarioPanel, esc: esc, won: won, headline: headline, validate: validate, SAMPLE: SAMPLE };
})();

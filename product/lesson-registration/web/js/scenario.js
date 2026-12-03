// 시연 조건(시안 A 공통 부품). 다음 한 번의 동작에만 걸리는 모의 조건을 고른다. 실제 크몽과 무관하다.
// 실제 R03 모의 서버에서도 되는 것: 로그인 만료(서버에 CLOSE를 실제로 보냄), 응답 유실(요청은 보내고 응답만 버림),
// 중복 요청(같은 요청 키로 다시 보냄), 초안 복원 선택. 크몽 명시 거부는 서버가 결과를 정하므로 시연본(브라우저 모의 서버)에서만 된다.
const KEY = "lr.scenario";

export const SCENARIOS = [
  { id: "normal", label: "정상 접수", ref: "KM-T01", hint: "조건 없이 정상 흐름으로 진행합니다." },
  { id: "restore", label: "초안 복원 선택", ref: "KM-T03", hint: "이 기기 작성분과 서버 저장본 중 이어 쓸 것을 고릅니다." },
  { id: "authExpired", label: "로그인 만료", ref: "KM-T04", hint: "다음 로그인에서 세션이 만료됩니다." },
  { id: "rejected", label: "크몽 명시 거부", ref: "KM-T06", simOnly: true, hint: "다음 제출은 크몽이 거부합니다." },
  { id: "lost", label: "응답 유실·접수 불명", ref: "KM-T07", hint: "다음 제출 요청의 응답이 끊깁니다. 다시 제출하지 않고 확인만 합니다." },
  { id: "duplicate", label: "중복 요청", ref: "KM-T08", hint: "접수 확인 뒤 '같은 내용 다시 제출해 보기'로 중복 요청을 시험합니다." },
];

export function createScenario({ store = sessionStorage, sim = false, enabled = true } = {}) {
  // 시연 모드가 아니면 항상 '정상'이고 어떤 조건도 걸리지 않는다(남아 있던 저장값도 무시).
  const read = () => { if (!enabled) return { id: "normal", armed: false }; try { return JSON.parse(store.getItem(KEY) || "null") || { id: "normal", armed: false }; } catch { return { id: "normal", armed: false }; } };
  const write = (v) => store.setItem(KEY, JSON.stringify(v));
  const listeners = new Set();
  return {
    sim, enabled,
    get id() { return read().id; },
    is: (id) => read().id === id,
    available: (sc) => enabled && (!sc.simOnly || sim),
    /** 조건이 걸려 있으면 한 번만 꺼낸다(다음 동작에만 적용). */
    take(id) { const v = read(); if (v.id === id && v.armed) { write({ id, armed: false }); return true; } return false; },
    set(id) { if (!enabled) return; write({ id, armed: id !== "normal" }); listeners.forEach((f) => f(id)); },
    onChange: (f) => listeners.add(f),
  };
}

/** 오른쪽 아래 '시연 조건' 패널. */
export function mountScenarioPanel(scenario, doc = document) {
  const el = doc.createElement("aside");
  el.className = "cjm-panel";
  el.setAttribute("aria-label", "시연 조건");
  el.innerHTML = '<div class="cjm-head" role="button" tabindex="0" aria-expanded="true">시연 조건 <span>▾</span></div><div class="cjm-body"></div>';
  doc.body.appendChild(el);
  const head = el.querySelector(".cjm-head"), body = el.querySelector(".cjm-body");
  const toggle = () => { el.classList.toggle("min"); head.setAttribute("aria-expanded", String(!el.classList.contains("min"))); };
  head.addEventListener("click", toggle);
  head.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } });
  const paint = () => {
    body.innerHTML = SCENARIOS.map((sc) => {
      const ok = scenario.available(sc);
      return `<button class="cjm-opt" data-sc="${sc.id}" aria-pressed="${scenario.is(sc.id)}" ${ok ? "" : 'disabled title="서버가 결과를 정하므로 시연본(브라우저 모의 서버)에서만 됩니다"'}><span>${sc.label}</span><small>${sc.ref}${ok ? "" : " · 시연본 전용"}</small></button>`;
    }).join("") + '<div class="cjm-note">모든 결과는 모의 결과입니다. 실제 크몽 로그인·접수·저장은 일어나지 않습니다.</div>';
  };
  body.addEventListener("click", (e) => { const b = e.target.closest("button[data-sc]"); if (b && !b.disabled) scenario.set(b.dataset.sc); });
  scenario.onChange(paint);
  paint();
  return el;
}

// 왼쪽 '모의 진행 가이드' 패널. 시연하는 사람이 지금 화면에서 무엇을 누르면 되는지, 필수값을 얼마나 채웠는지 보여 준다.
// 화면 상태를 바꾸지 않는 순수 함수(HTML만 만든다). 버튼 동작은 main.js가 처리한다.
import { STEPS, stepOf } from "./steps.js";
import { esc } from "./ui.js";

const GUIDE = {
  basic: {
    todo: ["칸 아래의 버튼·'예시 문장 고르기'로 값을 고르거나 직접 입력합니다.", "카테고리는 버튼으로 고릅니다.", "'임시저장'은 편집본만 저장합니다. 다시 들어와 '편집본 불러오기'로 서버 저장본을 읽습니다.", "다 채우면 오른쪽 '다음: 진행·가격'을 누릅니다."],
    tips: [{ sc: "restore", text: "임시저장 뒤 제목을 고치고 켜면, 이 기기 작성분과 서버 저장본 중 이어 쓸 것을 고를 수 있어요." }],
  },
  plan: {
    todo: ["모집 형태·진행 방식은 버튼으로 고릅니다.", "요금제는 STANDARD·DELUXE·PREMIUM 탭을 차례로 채웁니다.", "'최신본 확정하고 다음'을 누르면 크몽 규격 확인까지 합니다."],
    tips: [{ text: "회당 수업 시간을 50분으로 고쳐 확정해 보세요. 입력은 그대로 두고 칸 옆에 규격 안내만 뜹니다(60분이면 통과)." }],
  },
  login: {
    todo: ["'크몽 인증 확인'을 누릅니다. 유효한 보존 인증이 있으면 로그인 창 없이 확인됩니다.", "로그인 창이 열리면 크몽 창에서 직접 로그인합니다.", "서버가 계정을 확인하면 미리보기가 열립니다.", "(선택) 보존하려면 ④의 '로그인 보존 설정'으로 돌아와 동의합니다. 동의하지 않으면 보존하지 않습니다."],
    note: "차자유는 아이디·비밀번호를 받지 않습니다. 로그인은 크몽 창에서만 합니다.",
    tips: [{ sc: "authExpired", text: "켜고 로그인하면 세션이 만료되어 다음 단계가 잠긴 채로 남는 모습을 볼 수 있어요." }],
  },
  review: {
    todo: ["미리보기에서 크몽에 올라갈 내용을 확인합니다.", "동의에 체크하고 '크몽 심사 제출 요청'을 누릅니다."],
    note: "승인은 실행이 아닙니다. 실제 제출은 서버 작업자가 하고 결과 화면에서 확인합니다.",
    tips: [{ sc: "lost", text: "켜고 제출하면 응답이 끊긴 상황에서 다시 제출하지 않고 '확인'만 하는 흐름을 볼 수 있어요." }],
  },
  result: {
    todo: ["실행·접수·심사·공개·내용 다섯 줄이 따로 갱신됩니다.", "'저장된 결과 다시 읽기'는 다시 실행하지 않고 읽기만 합니다.", "'레슨 수정해 새 등록 준비'는 접수한 항목을 고치지 않고 새로 준비합니다."],
    tips: [
      { sc: "duplicate", text: "접수 확인 뒤 켜면 같은 요청을 다시 보내도 실행이 1건 그대로인지 볼 수 있어요." },
      { sc: "rejected", text: "켜고 새로 제출하면 크몽이 거부한 경우의 사유 안내를 볼 수 있어요." },
    ],
  },
};

const SC_LABEL = { restore: "초안 복원 선택 · KM-T03", authExpired: "로그인 만료 · KM-T04", lost: "응답 유실 · KM-T07", duplicate: "중복 요청 · KM-T08", rejected: "크몽 명시 거부 · KM-T06" };

/**
 * 단계 잠금은 풀렸어도(done) 성공이 아닌 상태. 서버 판정이 실패·미확인이면 가이드·메뉴·홈에서 '완료'로 보이지 않게 한다.
 * tone: 결과 화면 머리말(headline)의 tone, acceptPending: 제출 요청 응답을 못 받음.
 */
export function attentionOf(step, { tone = null, acceptPending = false } = {}) {
  if (step === "review" && acceptPending) return "제출 요청 응답 미확인";
  if (step === "result" && tone === "unknown") return "접수 여부 미확인 · 성공이 아닙니다";
  if (step === "result" && tone === "err") return "등록 실패 · 사유를 확인하세요";
  return null;
}

/** step: 단계 id, info: { items: 필수 입력 점검표|null, done: 이 단계 완료 여부, available(sc): 시연 조건 사용 가능 여부, active: 켜진 조건 id, demo: 시연 모드 여부 } */
export function guideHTML(step, info = {}) {
  const s = stepOf(step), g = GUIDE[step];
  if (!s || !g) return "";
  const items = info.items || null;
  const filled = items ? items.filter((i) => i.done).length : 0;
  const check = items ? `<div class="g-sec"><p class="g-h">필수 입력 <b data-g-count>${filled}/${items.length}</b></p>
    <ul class="g-check">${items.map((i) => `<li class="${i.done ? "is-done" : ""}"><button type="button" data-gfocus="${esc(i.path)}"><i aria-hidden="true">${i.done ? "✓" : ""}</i>${esc(i.label)}<span class="sr">${i.done ? " 채움" : " 비어 있음"}</span></button></li>`).join("")}</ul>
    <button type="button" class="p-btn is-primary g-auto" data-act="autofill">필수값 자동 세팅</button>
    <p class="g-fine">합성 예시값으로 ①·② 필수값을 한 번에 채웁니다(실제 강사 정보 아님). 저장·확정은 직접 누릅니다.</p></div>` : "";
  const tips = g.tips.map((t) => {
    if (!t.sc) return `<li>${esc(t.text)}</li>`;
    if (info.demo === false) return `<li><b class="g-sc-off">${esc(SC_LABEL[t.sc])}</b> ${esc(t.text)} <em class="g-off">시연 모드(주소 끝에 ?demo=1)에서 켤 수 있어요.</em></li>`;
    const ok = info.available ? info.available(t.sc) : true;
    const on = info.active === t.sc;
    return `<li><button type="button" class="g-sc" data-gsc="${t.sc}" aria-pressed="${on}" ${ok ? "" : "disabled"}>${on ? "켜짐" : "켜기"} · ${esc(SC_LABEL[t.sc])}</button>${esc(t.text)}${ok ? "" : ' <em class="g-off">공유용 시연본에서만 됩니다.</em>'}</li>`;
  }).join("");
  return `<p class="g-eyebrow">모의 진행 가이드</p>
    <h3 class="g-title">STEP ${s.n}/${STEPS.length} · ${esc(s.label)}</h3>
    <p class="g-state ${info.attention ? "is-warn" : info.done ? "is-ok" : ""}" data-g-state>${info.attention ? "! " + esc(info.attention) : info.done ? "✓ 이 단계를 마쳤습니다" : "진행 중"}</p>
    <div class="g-sec"><p class="g-h">이 화면에서 할 일</p><ol class="g-todo">${g.todo.map((t) => `<li>${esc(t)}</li>`).join("")}</ol>${g.note ? `<p class="g-fine">${esc(g.note)}</p>` : ""}</div>
    ${check}
    <div class="g-sec"><p class="g-h">시연 팁</p><ul class="g-tips">${tips}</ul></div>`;
}

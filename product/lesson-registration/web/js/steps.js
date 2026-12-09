// 홈(온보딩) 뒤의 다섯 단계. 각 단계는 따로 전환되는 메뉴 화면이며, 앞 단계가 끝나야 다음 단계가 열린다.
// ①·②는 같은 레슨 작성본을 나눠 입력하는 화면(panel: write)이다. ②에서 크몽 규격 확인(R02 준비)까지 마쳐야 로그인이 열린다.
export const STEPS = [
  { id: "basic", n: 1, label: "기본 정보", script: "write", panel: "write", lead: "크몽 서비스의 제목·카테고리·설명과 대표 이미지를 정합니다." },
  { id: "plan", n: 2, label: "진행·가격", script: "price", panel: "write", lead: "진행 방식과 요금제 3개를 채운 뒤 최신본을 확정하면 크몽 규격 확인까지 함께 합니다." },
  { id: "login", n: 3, label: "크몽 로그인", script: "login", panel: "login", lead: "강사님이 크몽 공식 창에서 직접 로그인합니다." },
  { id: "review", n: 4, label: "미리보기·승인", script: "review", panel: "review", lead: "크몽에 올라갈 내용을 그대로 확인하고 한 번만 승인합니다." },
  { id: "result", n: 5, label: "진행·결과", script: "result", panel: "result", lead: "제출 실행·심사 접수·심사 결과·공개 상태를 나눠 보여 드립니다." },
];
export const STEP_IDS = STEPS.map((s) => s.id);
export const stepOf = (id) => STEPS.find((s) => s.id === id);
export const LOCK_REASON = {
  plan: "먼저 ① 기본 정보를 채우고 '다음'을 눌러 주세요.",
  login: "먼저 ② 진행·가격에서 최신본 확정과 크몽 규격 확인을 마쳐 주세요.",
  review: "크몽 로그인이 끝나야 미리보기를 볼 수 있어요.",
  result: "아직 제출 요청이 없습니다.",
};

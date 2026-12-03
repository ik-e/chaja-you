// 단계별 화면 모듈. P0에서는 골격만 두고, 각 단계는 P1~P5에서 채운다.
// 각 모듈은 mount(body, ctx)로 화면을 그리고, 단계를 떠날 때 unmount()로 정리한다(Viewer·타이머 등).
import { esc } from "./ui.js";
import { createWriteStage } from "./write.js";
import { createReadyStage } from "./ready.js";
import { createLoginStage } from "./login.js";
import { createReviewStage } from "./review.js";

const todo = (label, phase) => ({
  mount(body) {
    body.innerHTML = `<div class="card pink"><div class="placeholder">
      <b>${esc(label)}</b> 화면은 <b>${esc(phase)}</b>에서 구현합니다. 이 단계의 이동·잠금·진행 표시는 지금 동작합니다.</div></div>`;
  },
  unmount() {},
});

export const stages = {
  write: createWriteStage(),
  ready: createReadyStage(),
  login: createLoginStage(),
  review: createReviewStage(),
  result: todo("진행·결과", "P5"),
};

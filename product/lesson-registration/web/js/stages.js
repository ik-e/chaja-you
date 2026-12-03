// 단계별 화면 모듈 등록부(5단계).
// 각 모듈은 mount(body, ctx)로 화면을 그리고, 단계를 떠날 때 unmount()로 정리한다(Viewer·타이머 등).
import { createWriteStage } from "./write.js";
import { createReadyStage } from "./ready.js";
import { createLoginStage } from "./login.js";
import { createReviewStage } from "./review.js";
import { createResultStage } from "./result.js";

export const stages = {
  write: createWriteStage(),
  ready: createReadyStage(),
  login: createLoginStage(),
  review: createReviewStage(),
  result: createResultStage(),
};

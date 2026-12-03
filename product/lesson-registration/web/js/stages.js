// 단계별 화면 모듈. P0에서는 골격만 두고, 각 단계는 P1~P5에서 채운다.
// 각 모듈은 mount(body, ctx)로 화면을 그리고, 단계를 떠날 때 unmount()로 정리한다(Viewer·타이머 등).
import { esc, problemHTML } from "./ui.js";

const todo = (label, phase) => ({
  mount(body) {
    body.innerHTML = `<div class="card pink"><div class="placeholder">
      <b>${esc(label)}</b> 화면은 <b>${esc(phase)}</b>에서 구현합니다. 이 단계의 이동·잠금·진행 표시는 지금 동작합니다.</div></div>`;
  },
  unmount() {},
});

/** 1단계: P0에서는 서버 연결 상태만 실제로 확인해 보여 준다. */
const write = {
  async mount(body, ctx) {
    body.innerHTML = `<div class="grid">
      <div class="card"><h3>레슨 작성</h3>
        <div class="placeholder"><b>입력 양식·임시저장·확정 저장</b>은 <b>P1</b>에서 구현합니다.</div></div>
      <div class="card pink"><h3>서버 연결</h3><div data-conn>확인 중…</div></div></div>`;
    const box = body.querySelector("[data-conn]");
    const res = await ctx.api.ping();
    if (!box.isConnected) return; // 확인 중 화면을 떠난 경우
    box.innerHTML = res.ok
      ? `<div class="alert is-ok"><p><b>서버에 연결됐습니다.</b></p></div>
         <dl class="kv"><dt>서버</dt><dd>${esc(ctx.config.apiBase)}</dd><dt>사용자(모의)</dt><dd>${esc(ctx.config.owner)}</dd></dl>`
      : problemHTML(res) + `<p class="desc">서버 주소: ${esc(ctx.config.apiBase)}</p>`;
  },
  unmount() {},
};

export const stages = {
  write,
  ready: todo("크몽 준비", "P2"),
  login: todo("크몽 로그인", "P3"),
  review: todo("미리보기·승인", "P4"),
  result: todo("진행·결과", "P5"),
};

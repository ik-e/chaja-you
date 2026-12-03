// 공통 화면 부품(시안 A의 p-* 부품). 서버·사용자 문자열은 항상 이스케이프한다.
export const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

export const won = (v) => { const n = Number(v); return v !== "" && v !== null && v !== undefined && Number.isFinite(n) ? n.toLocaleString("ko-KR") + "원" : "—"; };

let toastTimer = null;
export function toast(message, doc = document) {
  const el = doc.getElementById("toast");
  if (!el) return;
  el.innerHTML = `<div class="p-toast" role="status">${esc(message)}</div>`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.innerHTML = ""; }, 2600);
}

/** 서버 거절(problem)·응답 없음(unknown)을 화면 문구로 바꾼다. 응답 유실은 실패로 단정하지 않는다. */
export function problemHTML(result) {
  if (result?.unknown) {
    return `<div class="p-alert is-warn" role="alert"><strong>서버 응답을 받지 못했습니다.</strong>
      <p>${result.timedOut ? "응답이 늦어지고 있습니다." : "연결이 끊겼습니다."} 처리됐는지 아직 알 수 없으니 같은 내용을 다시 보내기 전에 결과를 먼저 확인해 주세요.</p></div>`;
  }
  const p = result?.problem || {};
  return `<div class="p-alert is-err" role="alert"><strong>${esc(p.message || "요청을 처리하지 못했습니다.")}</strong><p>${esc(p.code || "")}</p></div>`;
}

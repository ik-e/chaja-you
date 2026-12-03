// R03 v03 API 호출 래퍼.
// 결과를 세 가지로 구분한다: 서버가 응답함(ok/problem) / 응답을 받지 못함(unknown).
// "응답 유실"은 서버가 처리했는지 알 수 없다는 뜻이므로 실패로 단정하지 않고 같은 request_key로 확인한다.

export const newKey = () => crypto.randomUUID();

export function createApi({ apiBase, owner }, fetchImpl = (...a) => fetch(...a)) {
  async function request(method, path, { body, query, timeoutMs = 15000 } = {}) {
    let url = apiBase + path;
    if (query) {
      const q = new URLSearchParams();
      for (const [k, v] of Object.entries(query)) if (v !== undefined && v !== null) q.set(k, String(v));
      const s = q.toString();
      if (s) url += "?" + s;
    }
    const headers = { "X-Mock-Owner": owner };
    const init = { method, headers, cache: "no-store", credentials: "omit", referrerPolicy: "no-referrer" };
    if (body !== undefined) {
      headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(body);
    }
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), timeoutMs);
    init.signal = ctrl.signal;
    let res;
    try {
      res = await fetchImpl(url, init);
    } catch (err) {
      // 서버에 닿지 않았거나 응답을 못 받음. 쓰기 요청이면 반영 여부를 알 수 없다.
      return { ok: false, unknown: true, timedOut: err?.name === "AbortError", status: 0, data: null, problem: null };
    } finally {
      clearTimeout(timer);
    }
    let data = null;
    try {
      data = await res.json();
    } catch {
      data = null;
    }
    if (res.ok) return { ok: true, unknown: false, status: res.status, data, problem: null };
    // 서버가 거절한 경우 Error 형식: {code, message, issues?, current_revision?}
    const problem = data && typeof data === "object" && data.code ? data : { code: "UNKNOWN", message: "요청을 처리하지 못했습니다." };
    return { ok: false, unknown: false, status: res.status, data, problem };
  }

  return {
    request,
    get: (path, opts) => request("GET", path, opts),
    post: (path, body, opts) => request("POST", path, { ...opts, body }),
    put: (path, body, opts) => request("PUT", path, { ...opts, body }),
    patch: (path, body, opts) => request("PATCH", path, { ...opts, body }),
    del: (path, opts) => request("DELETE", path, opts),
    /** 서버 연결 확인: 읽기 전용 목록 조회 1건. */
    ping: () => request("GET", "/v1/lessons", { query: { view: "ALL", limit: 1 }, timeoutMs: 4000 }),
  };
}

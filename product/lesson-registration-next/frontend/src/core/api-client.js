// A01은 양식 전송(303), F02는 주소 이동(303)이라 fetch 목록에 넣지 않는다.
export const OPERATIONS = Object.freeze({
  A02: ['GET', '/account'], A03: ['DELETE', '/account'], A04: ['DELETE', '/auth/session'], A05: ['PATCH', '/account/settings'],
  L01: ['POST', '/lessons'], L02: ['GET', '/lessons'], L03: ['GET', '/lessons/{lesson_id}'], L04: ['PUT', '/lessons/{lesson_id}/draft'],
  L05: ['PUT', '/lessons/{lesson_id}/latest'], L06: ['DELETE', '/lessons/{lesson_id}'], L07: ['DELETE', '/lessons/{lesson_id}/draft'],
  P01: ['GET', '/platforms'], W01: ['POST', '/preparations'], W02: ['POST', '/external-targets/observe'], W03: ['POST', '/executions'],
  W04: ['GET', '/works/{work_id}'], W02_CANCEL: ['POST', '/works/{work_id}/cancel-login'], W03_CANCEL_TARGET_LOGIN: ['POST', '/works/{work_id}/targets/{goal_index}/cancel-login'], I01: ['POST', '/imports'], F01: ['POST', '/materials/uploads'],
});

const isUuid = (v) => /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(v);
const PARAMS = { lesson_id: isUuid, file_id: isUuid, work_id: (v) => Number.isSafeInteger(v) && v > 0, goal_index: (v) => Number.isSafeInteger(v) && v >= 0 && v <= 99 };

function fillPath(template, params) {
  return template.replace(/\{(\w+)\}/g, (_, name) => {
    if (!PARAMS[name](params[name])) throw new TypeError(`${name} 값이 올바르지 않습니다.`);
    return encodeURIComponent(params[name]);
  });
}
export const materialUrl = (fileId, baseUrl = '') => baseUrl + fillPath('/materials/{file_id}', { file_id: fileId });

const isEnvelope = (v) => v !== null && typeof v === 'object' && typeof v.code === 'string' && typeof v.message === 'string' && 'data' in v;

export function csrfToken(cookies) {
  const pair = cookies.split(/;\s*/).find((c) => c.startsWith('XSRF-TOKEN='));
  if (!pair) return null;
  const raw = pair.slice('XSRF-TOKEN='.length);
  try { return decodeURIComponent(raw); } catch { return raw; }
}

/**
 * 결과: 성공 { ok: true, data, ... } / 실패 { ok: false, effect, code, message, ... }
 * effect 'none'은 처리되지 않은 것이 확인됨, 'unknown'은 처리 여부를 모름(완료로도 실패로도 표시하면 안 됨).
 * 어떤 요청도 자동으로 다시 보내지 않는다. 불명인 변경을 다시 보내면 외부 제출이 두 번 될 수 있다.
 */
export function createApiClient({ baseUrl = '', fetch = (...args) => globalThis.fetch(...args), readCookies = () => document.cookie, timeoutMs = 20_000, onAuthRequired = () => {}, releaseId = '' } = {}) {
  async function call(id, { params = {}, body } = {}) {
    if (!Object.hasOwn(OPERATIONS, id)) throw new TypeError(`알 수 없는 API: ${id}`);
    const [method, template] = OPERATIONS[id];
    const url = baseUrl + fillPath(template, params);
    const write = method !== 'GET';
    const headers = { Accept: 'application/json' };
    if (releaseId) headers['X-Client-Release'] = releaseId;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    if (write) { const token = csrfToken(readCookies()); if (token) headers['X-CSRF-Token'] = token; }

    const lost = (extra) => ({
      ok: false, effect: write ? 'unknown' : 'none', status: null, code: 'NO_RESPONSE', requestId: null, data: null,
      message: write ? '처리 결과를 확인하지 못했습니다. 다시 조회해 확인해 주세요.' : '불러오지 못했습니다. 잠시 후 다시 조회해 주세요.', ...extra,
    });

    let response;
    let payload;
    try {
      // 본문을 읽는 동안에도 끊길 수 있어 시간 제한을 본문까지 적용한다.
      response = await fetch(url, { method, headers, body: body === undefined ? undefined : JSON.stringify(body), credentials: 'same-origin', cache: 'no-store', signal: AbortSignal.timeout(timeoutMs) });
      payload = await response.json();
    } catch {
      return lost(response && { status: response.status, code: 'BAD_RESPONSE', requestId: response.headers.get('X-Request-ID') });
    }
    const { status } = response;
    const requestId = response.headers.get('X-Request-ID');
    if (!isEnvelope(payload)) return lost({ status, code: 'BAD_RESPONSE', requestId });
    if (response.ok) return { ok: true, status, message: payload.message, data: payload.data, requestId };

    const rejected = (status >= 400 && status < 500) || payload.code === 'UNAVAILABLE';
    if (status === 401) onAuthRequired();
    return { ok: false, effect: write && !rejected ? 'unknown' : 'none', status, code: payload.code, message: payload.message, data: payload.data, requestId };
  }
  return { call };
}

// 개발용 접속 설정. 모의 환경 전용이며 실제 인증은 없다(R03 서버는 loopback + X-Mock-Owner만 허용).
const API_KEY = "lr.api";
const OWNER_KEY = "lr.owner";
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
// 로컬 모의 DB에 dev/seed-local-owner.sql로 미리 넣어 두는 기본 사용자. ?owner=로 바꿀 수 있다.
export const DEFAULT_OWNER = "a4a4a4a4-0000-4000-8000-000000000004";
// 로컬 모의 DB에 seed로 넣어 두는 연결된 크몽 계정(모의). 계정 연결 API(A01~A06)는 아직 없어 화면이 고정값을 쓴다.
export const DEFAULT_ACCOUNT = "a4a4a4a4-0000-4000-8000-0000000000e1";
const LOOPBACK = new Set(["127.0.0.1", "localhost", "[::1]"]);

/** loopback http 주소만 허용: 모의 서버 외 주소로 요청이 나가지 않게 막는다. */
export function parseLoopbackOrigin(value) {
  try {
    const url = new URL(value);
    if (url.protocol !== "http:" || !LOOPBACK.has(url.hostname) || url.pathname !== "/" || url.search || url.hash) {
      return null;
    }
    return url.origin;
  } catch {
    return null;
  }
}

function pick(params, name, valid, storageKey, fallback) {
  const fromUrl = params.get(name);
  if (fromUrl !== null && valid(fromUrl)) {
    sessionStorage.setItem(storageKey, fromUrl);
    return fromUrl;
  }
  const saved = sessionStorage.getItem(storageKey);
  if (saved !== null && valid(saved)) return saved;
  const created = fallback();
  sessionStorage.setItem(storageKey, created);
  return created;
}

export function loadConfig(search = location.search) {
  const params = new URLSearchParams(search);
  const api = pick(params, "api", (v) => parseLoopbackOrigin(v) !== null, API_KEY, () => "http://127.0.0.1:8000");
  const owner = pick(params, "owner", (v) => UUID.test(v), OWNER_KEY, () => DEFAULT_OWNER);
  return {
    apiBase: parseLoopbackOrigin(api),
    owner,
    account: pick(params, "account", (v) => UUID.test(v), "lr.account", () => DEFAULT_ACCOUNT),
    // 개발 확인용: 모든 단계 잠금 해제. 제품 동작 시험에는 쓰지 않는다.
    unlockAll: params.get("dev") === "1",
    // 시연 모드: 시연 조건 패널·응답 유실 흉내 같은 시연 전용 기능을 켠다(?demo=1 또는 공유용 시연본).
    // 기본(실서버·CI·L3 검증)에서는 꺼서, 화면이 서버 응답을 바꾸거나 버리지 않게 한다.
    demo: params.get("demo") === "1",
  };
}

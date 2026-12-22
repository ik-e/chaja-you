// 브라우저처럼 쿠키와 Origin을 붙이는 fetch. Node 통합 시험에서만 쓴다.
export function cookieFetch(origin) {
  const jar = new Map();
  const send = async (path, init = {}) => {
    const headers = new Headers(init.headers); headers.set('Cookie', [...jar].map(([k, v]) => `${k}=${v}`).join('; '));
    if ((init.method ?? 'GET') !== 'GET') headers.set('Origin', origin);
    const res = await fetch(new URL(path, origin), { ...init, headers });
    for (const line of res.headers.getSetCookie()) { const [pair] = line.split(';'); const i = pair.indexOf('='); if (/Max-Age=0/.test(line)) jar.delete(pair.slice(0, i)); else jar.set(pair.slice(0, i), pair.slice(i + 1)); }
    return res;
  };
  return { fetch: send, jar, cookies: () => [...jar].map(([k, v]) => `${k}=${v}`).join('; ') };
}

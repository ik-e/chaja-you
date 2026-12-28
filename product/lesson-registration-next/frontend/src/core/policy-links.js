const POLICIES = [
  ['terms-url', '이용약관', '/src/policies/terms.html'],
  ['privacy-url', '개인정보 처리방침', '/src/policies/privacy.html'],
];
const secure = (value) => { try { const url = new URL(value); return url.protocol === 'https:' ? url.href : null; } catch { return null; } };

/** 공식 HTTPS 주소가 설정되지 않은 개발 환경에도 안내 링크는 유지한다. */
export function policyLinks(read, assetBase) {
  return POLICIES.map(([name, label, fallback]) => ({ label, href: secure(read(name)) ?? (assetBase ? new URL(fallback.slice('/src/'.length), assetBase).href : fallback) }));
}

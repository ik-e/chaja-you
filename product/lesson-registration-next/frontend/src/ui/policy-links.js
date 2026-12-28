import { policyLinks } from '../core/policy-links.js';
import { el } from './dom.js';

/** 이용약관·개인정보 처리방침 링크. 공식 주소가 없으면 개발용 안내로 연결한다. */
export function policyNav() {
  const links = policyLinks((name) => document.querySelector(`meta[name="${name}"]`)?.content, new URL("../", import.meta.url));
  return links.length > 0 ? el('nav', { class: 'policy-links', 'aria-label': '약관과 개인정보' }, links.map((x) => el('a', { class: 'ui-btn ui-btn--link', href: x.href, target: '_blank', rel: 'noopener noreferrer' }, `${x.label} ↗`))) : null;
}

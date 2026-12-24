import { policyLinks } from '../core/policy-links.js';
import { el } from './dom.js';

/** 이용약관·개인정보 처리방침 링크. 주소를 하나도 받지 않았으면 null이다. */
export function policyNav() {
  const links = policyLinks((name) => document.querySelector(`meta[name="${name}"]`)?.content);
  return links.length > 0 ? el('nav', { class: 'policy-links', 'aria-label': '약관과 개인정보' }, links.map((x) => el('a', { class: 'ui-btn ui-btn--link', href: x.href, target: '_blank', rel: 'noopener noreferrer' }, `${x.label} ↗`))) : null;
}

const SVG = 'http://www.w3.org/2000/svg';

function build(node, props, children) {
  for (const [name, value] of Object.entries(props ?? {})) {
    if (value === null || value === undefined || value === false) continue;
    // 문자열 이벤트 속성은 코드로 실행되므로 함수만 받는다.
    if (name === 'on') for (const [type, handler] of Object.entries(value)) node.addEventListener(type, handler);
    else if (/^on/i.test(name)) throw new TypeError(`이벤트는 on: {}으로 등록합니다: ${name}`);
    else node.setAttribute(name, value === true ? '' : value);
  }
  node.append(...children.flat().filter((c) => c !== null && c !== undefined && c !== false));
  return node;
}
/** 자식 문자열은 항상 글자로만 들어간다(RULE-SEC-01). */
export const el = (tag, props, ...children) => build(document.createElement(tag), props, children);
export const svg = (tag, props, ...children) => build(document.createElementNS(SVG, tag), props, children);

/** 외부에서 받은 주소는 http(s)일 때만 링크로 쓴다. */
export function externalUrl(value) {
  try { const url = new URL(value); return /^https?:$/.test(url.protocol) ? url.href : null; } catch { return null; }
}

/** 버튼으로 여닫는 목록. Esc와 바깥 누르기로 닫고 Esc에서는 버튼으로 초점을 돌린다. */
export function disclosure(trigger, host) {
  const set = (open) => { host.toggleAttribute('data-open', open); trigger.setAttribute('aria-expanded', String(open)); };
  set(false);
  trigger.addEventListener('click', () => set(!host.hasAttribute('data-open')));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && host.hasAttribute('data-open')) { set(false); trigger.focus(); } });
  document.addEventListener('click', (e) => { const path = e.composedPath(); if (!path.includes(host) && !path.includes(trigger)) set(false); });
  return { close: () => set(false) };
}

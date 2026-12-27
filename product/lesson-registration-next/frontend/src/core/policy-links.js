const POLICIES = [['terms-url', '이용약관'], ['privacy-url', '개인정보 처리방침']];
const secure = (value) => { try { const url = new URL(value); return url.protocol === 'https:' ? url.href : null; } catch { return null; } };

/** 배포할 때 넣은 약관 주소(FN-COM-08). https가 아니거나 비어 있으면 뺀다. 열리지 않는 링크를 보이지 않기 위해서다. */
export const policyLinks = (read) => POLICIES.map(([name, label]) => ({ label, href: secure(read(name)) })).filter((x) => x.href);

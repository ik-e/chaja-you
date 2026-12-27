import { checkUse, USES } from './media-rules.js';
import { youtubeUrl } from './youtube.js';

/**
 * 자료의 사용처와 파일 정보를 두는 곳. 계약(17.5)의 자료에는 { url, targets }만 있어 이 화면을 여는 동안만 자료 객체에 둔다.
 * 서버로 보내지 않으므로 화면에서도 저장된 것처럼 적지 않는다. 저장할 칸이 계약에 생기면 이 모듈만 바꾼다.
 */
export const factsOf = (m) => ({ video: Boolean(youtubeUrl(m.url)), type: m.type || undefined, size: m.size, width: m.width, height: m.height });
/** 그림을 불러온 뒤에야 크기를 안다. */
export function setSize(m, width, height) { m.width = width; m.height = height; }
export function setUses(m, ids) { m.uses = [...ids]; }
/** 고른 뒤에 크기를 알게 되어 쓸 수 없게 된 곳은 뺀다. */
export const usesOf = (m) => USES.filter((use) => m.uses?.includes(use.id) && !['no', undefined].includes(checkUse(use, factsOf(m))?.state)).map((use) => use.id);

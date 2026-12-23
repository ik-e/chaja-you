const MB = 1024 * 1024;
export const MAX_LINKS = 20;
export const FILE_LIMIT = Object.freeze({ count: 6, bytes: 500 * MB });

/**
 * 플랫폼마다 받는 영상(R02 조사, 2026-12-23). 플랫폼이 실제로 거부하는지는 확인하지 않았다.
 * shared: 이미 올린 사진·영상과 합쳐 세는 한도. 차자유는 이미 올린 수를 모르므로 남은 수를 계산하지 않는다.
 */
const RULES = new Map([
  ['탈잉', { kind: 'link', max: 5, note: '공개 유튜브 영상 5개까지' }],
  ['크몽', { kind: 'file', max: FILE_LIMIT.count, bytes: FILE_LIMIT.bytes, note: 'MP4 6개까지, 합계 500MB 이하' }],
  ['숨고', { kind: 'link', max: 20, shared: true, note: '유튜브 영상. 이미 올린 사진·영상과 합쳐 20개까지' }],
  ['프람피', { kind: 'link', max: 20, shared: true, note: '유튜브 영상. 이미 올린 사진·영상과 합쳐 20개까지' }],
  ['힙합LE', { kind: 'link', max: MAX_LINKS, post: true, note: '글에 영상 링크를 넣습니다. 파일을 직접 첨부할 때는 10MB까지' }],
  ['힙합플레이야', { kind: 'link', max: MAX_LINKS, post: true, note: '글에 영상 링크를 넣습니다. 파일 첨부 제한은 아직 확인하지 못했습니다' }],
]);
export const videoRule = (platformName) => RULES.get(platformName) ?? null;

const ID = /^[\w-]{11}$/;
/** 유튜브 영상 주소를 한 모양으로 바꾼다. 영상 주소가 아니면 null. */
export function youtubeUrl(text) {
  let url; try { url = new URL(/^https?:\/\//i.test(text.trim()) ? text.trim() : `https://${text.trim()}`); } catch { return null; }
  const host = url.hostname.replace(/^(www|m)\./, ''); const [first, second] = url.pathname.split('/').filter(Boolean);
  const id = host === 'youtu.be' ? first : host !== 'youtube.com' ? null : first === 'watch' ? url.searchParams.get('v') : ['shorts', 'live', 'embed'].includes(first) ? second : null;
  return id && ID.test(id) ? `https://www.youtube.com/watch?v=${id}` : null;
}

/** 소개 영상과 플랫폼별 선택. API에 저장할 곳이 없어 이 문서의 메모리에만 둔다. */
export function createVideoLibrary() {
  let items = []; const picks = new Map(); let sequence = 0;
  const add = (item) => { sequence += 1; items = [...items, { key: sequence, ...item }]; };
  const of = (kind) => items.filter((x) => x.kind === kind); const bytes = (list) => list.reduce((sum, x) => sum + (x.size ?? 0), 0);
  return {
    get empty() { return items.length === 0; }, of, bytes,
    /** 넣지 못하면 이유를, 넣었으면 null을 돌려준다. */
    addLink(text) {
      const url = youtubeUrl(text); if (!url) return '유튜브 영상 주소를 붙여 넣어 주세요. 예: https://youtu.be/영상번호';
      if (items.some((x) => x.url === url)) return '이미 추가한 영상입니다.'; if (of('link').length >= MAX_LINKS) return `유튜브 영상은 ${MAX_LINKS}개까지 추가할 수 있습니다.`;
      add({ kind: 'link', name: `유튜브 영상 ${url.slice(-11)}`, url }); return null;
    },
    addFile({ name, size, type }) {
      if (type !== 'video/mp4') return `${name}: MP4 파일만 추가할 수 있습니다.`; if (size === 0) return `${name}: 빈 파일입니다.`;
      const files = of('file'); if (files.some((x) => x.name === name && x.size === size)) return `${name}: 이미 추가한 파일입니다.`;
      if (files.length >= FILE_LIMIT.count) return `${name}: MP4 파일은 ${FILE_LIMIT.count}개까지 추가할 수 있습니다.`;
      if (bytes(files) + size > FILE_LIMIT.bytes) return `${name}: 더하면 합계가 500MB를 넘습니다.`;
      add({ kind: 'file', name, size }); return null;
    },
    remove(key) { items = items.filter((x) => x.key !== key); for (const [id, keys] of picks) picks.set(id, keys.filter((k) => k !== key)); },
    picked: (platformId) => items.filter((x) => picks.get(platformId)?.includes(x.key)),
    pick(platformId, keys) { picks.set(platformId, [...keys]); },
    clear() { items = []; picks.clear(); },
  };
}

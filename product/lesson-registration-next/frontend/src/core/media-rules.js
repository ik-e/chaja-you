/**
 * 플랫폼별 사진·영상 사용처와 조건(R02 조사, 2026-12-24).
 * 플랫폼 화면의 안내와 설정값이 기준이며, 어겼을 때 실제로 거부되는지는 확인하지 않았다. 확인하지 못한 조건으로는 막지 않는다.
 * 힙합LE의 파일당 10MB와 힙합플레이야의 300MB·60초는 적용 범위를 모르는 설정값이라 판정에 쓰지 않는다.
 */
const MB = 1024 * 1024; const PNG = 'image/png'; const JPG = 'image/jpeg'; const GIF = 'image/gif';
const NAMES = { [PNG]: 'PNG', [JPG]: 'JPG', [GIF]: 'GIF', 'image/webp': 'WebP' };
const NOT_KNOWN = '조건을 아직 확인하지 못해 막지 않습니다.';

// into: 이유 문장의 조사. more: 안내 목록이 '등'으로 끝나 목록에 없는 형식을 막을 수 없는 곳. unknown: 조건을 확인하지 못한 까닭.
export const USES = [
  { id: 'kmong-main', platform: '크몽', name: '메인 이미지', into: '로', image: { formats: [PNG, JPG], guide: [652, 488] }, note: 'PNG·JPG, 652×488px, 1~4장(필수)' },
  { id: 'kmong-detail', platform: '크몽', name: '상세 이미지', into: '로', image: { formats: [PNG, JPG, GIF], width: [652, 2000], maxHeight: 3000 }, note: 'PNG·JPG·GIF, 가로 652~2,000px, 세로 3,000px 이하, 9장까지' },
  { id: 'kmong-video', platform: '크몽', name: '동영상', video: { fileOnly: true }, note: 'MP4 파일 6개까지, 합계 500MB 이하' },
  { id: 'soomgo-profile', platform: '숨고', name: '프로필 사진 및 동영상', image: { formats: [JPG, PNG], bytes: 10 * MB }, video: {}, note: '사진은 JPG·JPEG·PNG·BMP·HEIC, 10MB 이하. 영상은 유튜브 주소. 합쳐서 20개까지' },
  { id: 'soomgo-portfolio', platform: '숨고', name: '포트폴리오', image: { unknown: NOT_KNOWN }, video: { unknown: NOT_KNOWN }, note: '사진과 영상 조건을 아직 확인하지 못했습니다' },
  { id: 'prompie', platform: '프람피', name: '포트폴리오', image: { formats: [JPG, PNG, GIF], more: true, bytes: 8 * MB, min: 300 }, video: {}, note: '사진은 JPG·JPEG·PNG·GIF 등, 8MB 이하, 가로·세로 300px 이상. 영상은 유튜브 주소를 한 번에 하나씩. 합쳐서 20개까지' },
  { id: 'mule-main', platform: '뮬', name: '메인사진', image: { unknown: NOT_KNOWN }, note: '본문 사진과 올리는 곳이 다릅니다. 형식·용량·장수를 아직 확인하지 못했습니다' },
  { id: 'mule-body', platform: '뮬', name: '본문', image: { bytes: 30 * MB, unknown: '사진 형식 조건을 아직 확인하지 못해 막지 않습니다.' }, video: {}, note: '사진은 30MB 이하. 영상은 유튜브·인스타그램·비메오 주소' },
  { id: 'hiphople', platform: '힙합LE', name: '거래·장터 글', image: { unknown: '사진 형식 조건을 아직 확인하지 못해 막지 않습니다.' }, video: {}, note: '첨부는 합계 20MB 이하. 영상은 본문에 유튜브 주소' },
  { id: 'hiphopplaya', platform: '힙합플레이야', name: '게시글 본문', image: { unknown: NOT_KNOWN }, video: {}, note: '사진 첨부 조건을 아직 확인하지 못했습니다. 영상은 본문에 주소' },
];
export const useName = (id) => { const u = USES.find((x) => x.id === id); return u ? `${u.platform} ${u.name}` : id; };

/** 한도를 조금 넘은 파일이 한도와 같은 숫자로 보이지 않게 올림한다. */
const mb = (n) => `${(Math.ceil((n / MB) * 10) / 10).toFixed(1)}MB`;
const px = (n) => n.toLocaleString('ko-KR');
const oneOf = (formats) => { const names = formats.map((f) => NAMES[f]); return `${names.slice(0, -1).join(', ')} 또는 ${names.at(-1)}`; };
/** 아는 값만으로 본 어긋난 조건: [사진이 어떤지, 무엇을 고르면 되는지]. */
function mismatch(r, m) {
  if (r.formats && !r.more && m.type && !r.formats.includes(m.type)) return [`${NAMES[m.type] ?? m.type}라`, `${oneOf(r.formats)} 사진을`];
  if (r.bytes && m.size > r.bytes) return [`${mb(m.size)}라`, `${r.bytes / MB}MB 이하 사진을`];
  if (r.min && (m.width < r.min || m.height < r.min)) return [`${m.width}×${m.height}px이라`, `가로와 세로가 모두 ${r.min}px 이상인 사진을`];
  if (r.width && (m.width < r.width[0] || m.width > r.width[1])) return [`가로 ${px(m.width)}px이라`, `가로 ${px(r.width[0])}~${px(r.width[1])}px 사진을`];
  if (r.maxHeight && m.height > r.maxHeight) return [`세로 ${px(m.height)}px이라`, `세로 ${px(r.maxHeight)}px 이하 사진을`];
  return null;
}

/**
 * 이 자료를 이 사용처에 쓸 수 있는지 본다. 사진만(영상만) 쓰는 곳이면 null.
 * facts: { video, type, size, width, height } — 모르는 값은 undefined이며, 모른다는 이유로 막지 않는다.
 * state: ok(쓸 수 있음) | no(쓸 수 없음, 잠금) | check(확인 필요) | unknown(조건 미확인)
 */
export function checkUse(use, facts) {
  const rule = facts.video ? use.video : use.image; if (!rule) return null;
  if (rule.fileOnly) return { state: 'no', text: 'MP4 파일만 받습니다. 유튜브 주소는 쓸 수 없습니다.' };
  const wrong = mismatch(rule, facts); if (wrong) return { state: 'no', text: `이 사진은 ${wrong[0]} ${useName(use.id)}${use.into ?? '에'} 쓸 수 없습니다. ${wrong[1]} 선택해 주세요.` };
  if (rule.unknown) return { state: 'unknown', text: rule.unknown };
  if (facts.video) return { state: 'ok', text: '유튜브 주소를 쓸 수 있습니다.' };
  const missing = [rule.formats && !facts.type && '형식', rule.bytes && !facts.size && '용량', (rule.guide || rule.min || rule.width) && !facts.width && '크기'].filter(Boolean);
  if (missing.length > 0) return { state: 'check', text: `이 사진의 ${missing.length > 2 ? '형식·용량·크기' : missing.join('과 ')}${missing.at(-1) === '크기' ? '를' : '을'} 확인하지 못했습니다. 위 조건에 맞는지 확인해 주세요.` };
  if (rule.formats && !rule.formats.includes(facts.type)) return { state: 'check', text: `${use.platform} 안내에 ${NAMES[facts.type] ?? facts.type}가 없습니다. 올라가는지 확인해 주세요.` };
  if (rule.guide && (facts.width !== rule.guide[0] || facts.height !== rule.guide[1])) return { state: 'check', text: `${use.platform}은 ${rule.guide.join('×')}px로 안내합니다. 이 사진은 ${facts.width}×${facts.height}px입니다.` };
  return { state: 'ok', text: '조건에 맞습니다.' };
}
/** 이 자료를 쓰는 곳만, 표의 순서대로. */
export const usesFor = (facts) => USES.map((use) => ({ use, result: checkUse(use, facts) })).filter((x) => x.result);

const ID = /^[\w-]{11}$/;
/** 유튜브 영상 주소를 한 모양으로 바꾼다. 영상 주소가 아니면 null. 같은 영상을 다른 주소로 두 번 넣지 않게 한다. */
export function youtubeUrl(text) {
  let url; try { url = new URL(/^https?:\/\//i.test(text.trim()) ? text.trim() : `https://${text.trim()}`); } catch { return null; }
  const host = url.hostname.replace(/^(www|m)\./, ''); const [first, second] = url.pathname.split('/').filter(Boolean);
  const id = host === 'youtu.be' ? first : host !== 'youtube.com' ? null : first === 'watch' ? url.searchParams.get('v') : ['shorts', 'live', 'embed'].includes(first) ? second : null;
  return id && ID.test(id) ? `https://www.youtube.com/watch?v=${id}` : null;
}

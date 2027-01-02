const ID = /^[\w-]{11}$/;
/** 유튜브 영상 주소를 한 모양으로 바꾼다. 영상 주소가 아니면 null. 같은 영상을 다른 주소로 두 번 넣지 않게 한다. */
export function youtubeUrl(text) {
  let url; try { url = new URL(/^https?:\/\//i.test(text.trim()) ? text.trim() : `https://${text.trim()}`); } catch { return null; }
  const host = url.hostname.replace(/^(www|m)\./, ''); const [first, second] = url.pathname.split('/').filter(Boolean);
  const id = host === 'youtu.be' ? first : host !== 'youtube.com' ? null : first === 'watch' ? url.searchParams.get('v') : ['shorts', 'live', 'embed'].includes(first) ? second : null;
  return id && ID.test(id) ? `https://www.youtube.com/watch?v=${id}` : null;
}


// Public video references are stored as links, not downloaded. Provider
// normalization is optional; W01 decides which links have verified routes.
export function videoReference(text){
  if(typeof text!=='string')return null;
  const raw=text.trim();const youtube=youtubeUrl(raw);if(youtube)return youtube;
  if(!/^https:\/\//.test(raw)||/[\s\\#]/.test(raw))return null;
  let u;try{u=new URL(raw);}catch{return null;}
  const host=u.hostname.toLowerCase();
  const secret=new Set(['signature','sig','token','access_token','id_token','refresh_token','auth','authorization','password','passwd','secret','client_secret','credential','credentials','key','api_key','apikey','session','sessionid','jwt','code']);
  if(u.username||u.password||u.port||raw.match(/^https:\/\/[^/?#]*@/)||![...host].every(c=>/[a-z0-9.-]/.test(c))||!host.includes('.')||!/[a-z]/.test(host.split('.').at(-1))||/(?:^|\.)(?:localhost|local|internal|test|invalid)$/.test(host))return null;
  if(/\/materials\/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(u.pathname))return null;
  if([...u.searchParams.keys()].some(k=>{const n=k.toLowerCase().replaceAll('-','_');return secret.has(n)||['x_amz_','x_goog_','x_ms_'].some(p=>n.startsWith(p));}))return null;
  const vimeo=/^\/video\/(\d+)$/.exec(u.pathname);
  if(host==='player.vimeo.com'&&vimeo)return `https://player.vimeo.com/video/${vimeo[1]}`;
  const publicVimeo=/^\/(\d+)$/.exec(u.pathname);
  if((host==='vimeo.com'||host==='www.vimeo.com')&&publicVimeo&&!u.search)return `https://player.vimeo.com/video/${publicVimeo[1]}`;
  return u.href;
}

// Rounded initial planning upper estimates from the last 36h local verified owner QA
// (4–13 samples per supported operation/platform, 2027-01-01). Not an SLA.
// Excludes queue and interactive login. Unknown platforms have no estimate.
const UPPER = {
  '크몽': { CREATE:60, UPDATE:35, DELETE:20 },
  '숨고': { CREATE:20, UPDATE:35, DELETE:15 },
  '프람피': { CREATE:15, UPDATE:15, DELETE:10 },
  '힙합플레이야': { CREATE:20, UPDATE:15, DELETE:10 },
};
export function estimateWork(name, operation) {
  const upper = UPPER[name]?.[operation];
  return upper ? `약 ${upper}초` : null;
}

export function estimateTotalWork(names,operation) {
  if(!names.length)return null;
  const seconds=names.map(name=>UPPER[name]?.[operation]);
  if(seconds.some(s=>!s))return null;
  const total=seconds.reduce((sum,s)=>sum+s,0),min=Math.floor(total/60),rest=total%60;
  return '약 '+(min?min+'분'+(rest?' '+rest+'초':''):total+'초');
}

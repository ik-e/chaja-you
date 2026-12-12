import fs from "node:fs";
function audit(schema,crosswalk,refs,examples){
 const defs=schema.$defs, deref=s=>s?.$ref?deref(defs[s.$ref.split("/").pop()]):s,clone=x=>JSON.parse(JSON.stringify(x)),tests=[];
 const check=(name,actual,expected=true)=>tests.push({name,actual,expected,pass:JSON.stringify(actual)===JSON.stringify(expected)});
 const has=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
 function valid(x,s){s=deref(s);if(!s)return false;const object=x!==null&&typeof x==="object"&&!Array.isArray(x);if(s.type&&!(s.type==="object"?object:s.type==="array"?Array.isArray(x):s.type==="integer"?Number.isInteger(x):s.type==="null"?x===null:typeof x===s.type))return false;
 if(s.enum&&!s.enum.includes(x)||has(s,"const")&&x!==s.const)return false;
 if(typeof x==="number"&&(has(s,"minimum")&&x<s.minimum||has(s,"maximum")&&x>s.maximum))return false;
 if(typeof x==="string"&&(s.minLength&&x.length<s.minLength||s.pattern&&!new RegExp(s.pattern).test(x)))return false;
 if(Array.isArray(x)&&(s.uniqueItems&&new Set(x.map(v=>JSON.stringify(v))).size!==x.length||s.items&&!x.every(v=>valid(v,s.items))))return false;
 if(object){if(s.required?.some(k=>!has(x,k))||s.minProperties&&Object.keys(x).length<s.minProperties)return false;for(const [k,v] of Object.entries(x)){if(s.properties?.[k]&&!valid(v,s.properties[k]))return false;if(s.additionalProperties===false&&!has(s.properties||{},k))return false;}}
 if(s.anyOf&&!s.anyOf.some(c=>valid(x,c))||s.allOf&&!s.allOf.every(c=>valid(x,c))||s.not&&valid(x,s.not)||s.if&&valid(x,s.if)&&s.then&&!valid(x,s.then))return false;return true;}
 function pathExists(p){let s=deref(schema);for(const part of p.split(".")){const key=part.replace(/\[\]$/,"");s=deref(s?.properties?.[key]);if(part.endsWith("[]"))s=deref(s?.items);if(!s)return false;}return true;}
 function semantic(c){
  if(!valid(c,schema))return false;
  const targets=new Set(),l=c.lesson||{};
  if(c.profile){targets.add("/profile");for(const [i,v] of (c.profile.credentials||[]).entries()){targets.add("/profile/credentials/"+i);if(v.start_month&&v.end_month&&v.start_month>v.end_month)return false;}}
  function scope(v,path){targets.add(path);for(const k of ["stages","sessions"])for(const [i] of (v.curriculum?.[k]||[]).entries())targets.add(path+"/curriculum/"+k+"/"+i);
   if(v.min_participants!=null&&v.max_participants!=null&&v.min_participants>v.max_participants)return false;
   const slots=v.schedule||[];for(const [i,a] of slots.entries()){if(a.start>=a.end)return false;for(const b of slots.slice(i+1))if(a.day===b.day&&a.start<b.end&&b.start<a.end)return false;}return true;}
  if(c.lesson&&!scope(l,"/lesson"))return false;
  for(const [i,v] of (l.packages||[]).entries())if(!scope(v,"/lesson/packages/"+i))return false;
  const triples=new Set();for(const m of c.material_links||[]){const k=JSON.stringify([m.url,m.role,m.target]);if(!targets.has(m.target)||triples.has(k))return false;triples.add(k);}return true;
 }
 function testMutation(name,base,change,expected=false){const x=clone(base);change(x);check(name,semantic(x),expected);}
 check("175 unique row keys",new Set(crosswalk.mapping.map(m=>[m.platform,m.screen,m.field].join("/"))).size,175);
 check("175 mapping rows",crosswalk.mapping.length,175);
 check("all mapped paths exist",crosswalk.mapping.every(m=>m.paths.every(pathExists)));
 check("all material owner paths exist",crosswalk.mapping.every(m=>(m.material_targets||[]).every(pathExists)));
 check("every common row has a candidate",crosswalk.mapping.filter(m=>["SOURCE","TRANSFORM"].includes(m.category)).every(m=>m.paths.length>0));
 check("127 common rows retained",crosswalk.mapping.filter(m=>["SOURCE","TRANSFORM"].includes(m.category)).length,127);
 check("4 original HOLDs retained",crosswalk.mapping.filter(m=>m.category==="HOLD").length,4);
 check("48 non-common rows unchanged",crosswalk.mapping.filter(m=>!["SOURCE","TRANSFORM"].includes(m.category)&&m.category===m.prior_category).length,48);
 for(const r of refs){check(r.platform+" reference blob identical",r.actualBlob,r.blob);const rows=crosswalk.mapping.filter(m=>m.platform===r.platform);const key=m=>JSON.stringify([m.screen,m.field,m.type,m.required]);check(r.platform+" field keys/types/requiredness",rows.map(key).sort(),r.fields.map(key).sort());}
 for(const [name,c] of Object.entries(examples))check("example "+name,semantic(c));
 testMutation("reversed participant range",examples.single,c=>{c.lesson.min_participants=4;c.lesson.max_participants=2});
 testMutation("explicit unlimited participants",examples.single,c=>{c.lesson.min_participants=5;c.lesson.max_participants=null},true);
 testMutation("unknown participant max",examples.single,c=>{delete c.lesson.max_participants},true);
 testMutation("wrong schedule time shape",examples.single,c=>{c.lesson.schedule[0].start="9:00"});
 testMutation("reversed time",examples.single,c=>{c.lesson.schedule[0].start="13:00"});
 testMutation("overlap same day",examples.single,c=>{c.lesson.schedule[1].start="11:00"});
 testMutation("same hours different day",examples.single,c=>{c.lesson.schedule[1]={day:"TUE",start:"10:00",end:"12:00"}},true);
 testMutation("ongoing with end date",examples.single,c=>{c.profile.credentials[0].end_month="2025-01"});
 testMutation("reversed career dates",examples.single,c=>{c.profile.credentials[0].ongoing=false;c.profile.credentials[0].end_month="2020-01"});
 testMutation("missing career end unknown",examples.single,c=>{delete c.profile.credentials[0].ongoing},true);
 testMutation("orphan material target",examples.multi,c=>{c.material_links[0].target="/lesson/packages/5/curriculum/sessions/0"});
 testMutation("removed session target",examples.single,c=>{c.lesson.curriculum.sessions.pop()});
 testMutation("same URL different role allowed",examples.single,c=>{c.material_links.push({...c.material_links[0],role:"포트폴리오"})},true);
 testMutation("duplicate material triple",examples.single,c=>{c.material_links.push({...c.material_links[0]})});
 testMutation("old nested material arrays rejected",examples.single,c=>{c.lesson.material_refs=[]});
 testMutation("common/option price conflict",examples.multi,c=>{c.lesson.price={amount:1000,basis:"SESSION"}});
 testMutation("split count pair conflict",examples.multi,c=>{c.lesson.count_basis="TOTAL"});
 testMutation("split participants scope conflict",examples.multi,c=>{c.lesson.min_participants=1;c.lesson.packages[0].max_participants=4});
 testMutation("same curriculum axis conflict",examples.multi,c=>{c.lesson.packages[0].curriculum.stages=[{title:"other"}]});
 testMutation("separate curriculum axes allowed",examples.multi,c=>{},true);
 testMutation("old currency field rejected",examples.single,c=>{c.lesson.price.currency="KRW"});
 testMutation("invalid price basis rejected",examples.single,c=>{c.lesson.price.basis="WEEK"});
 testMutation("old package count basis rejected",examples.single,c=>{c.lesson.count_basis="PACKAGE"});
 testMutation("unknown delivery type rejected",examples.single,c=>{c.lesson.locations[0].type="VOD"});
 testMutation("unconfirmed location type allowed draft",examples.partial,c=>{},true);
 function convert(p,min,count,basis,to){if(!p||!Number.isSafeInteger(p.amount)||p.amount<0||p.tax_included!==true||!p.basis||p.basis==="MONTH"&&to!=="MONTH")return null;let n=BigInt(p.amount),d=1n;const m=Number.isSafeInteger(min)&&min>0?BigInt(min):null,c=Number.isSafeInteger(count)&&count>0&&basis==="TOTAL"?BigInt(count):null;if(p.basis===to)return p.amount;if(p.basis==="PACKAGE"){if(!c)return null;d*=c;}else if(p.basis==="HOUR"){if(!m)return null;n*=m;d*=60n;}else if(p.basis!=="SESSION")return null;if(to==="PACKAGE"){if(!c)return null;n*=c;}else if(to==="HOUR"){if(!m)return null;n*=60n;d*=m;}else if(to!=="SESSION")return null;return n%d===0n&&n/d<=BigInt(Number.MAX_SAFE_INTEGER)?Number(n/d):null;}
 const p=examples.multi.lesson.packages[1];
 check("exact package total",convert(p.price,p.minutes_per_session,p.session_count,p.count_basis,"PACKAGE"),150000);
 check("exact hourly",convert(p.price,p.minutes_per_session,p.session_count,p.count_basis,"HOUR"),12500);
 check("exact session",convert(p.price,p.minutes_per_session,p.session_count,p.count_basis,"SESSION"),25000);
 check("reject fractional hourly",convert({amount:70000,basis:"SESSION",tax_included:true},90,1,"TOTAL","HOUR"),null);
 check("monthly count cannot be total",convert(p.price,120,6,"MONTH","SESSION"),null);
 check("unknown tax no exact VAT assumption",convert({amount:70000,basis:"SESSION"},60,1,"TOTAL","PACKAGE"),null);
 return {status:tests.every(t=>t.pass)?"STATIC_AND_SYNTHETIC_CHECKS_PASS":"FAIL",counts:{total:tests.length,pass:tests.filter(t=>t.pass).length,fail:tests.filter(t=>!t.pass).length},tests,limitations:["Custom subset validation, not full JSON Schema implementation","Schema shape and synthetic guards only; actual AI extraction, platform converter, external registration, PostgreSQL and migration not tested","Valid array target can silently change semantic identity after reorder: edit transaction must atomically remap target, verify same object and fail on ambiguity; no implementation proof","Actual material availability/ownership/publication, shared profile scope, fixed question text, exact category options, platform acceptance and real data completeness remain separate"]};
}
const read=f=>JSON.parse(fs.readFileSync(new URL(f,import.meta.url),"utf8"));
const result=audit(read("json-values.schema.json"),read("field-crosswalk.json"),read("reference-field-snapshot.json"),read("examples.json"));
console.log(JSON.stringify(result,null,2));
if(result.counts.fail)process.exitCode=1;

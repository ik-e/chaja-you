import fs from "node:fs";
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),"utf8"));
const ps=["kmong","soomgo","prompie","mule","hiphopplaya","hiphople"],oldFiles=["v05.10-source-first-outcomes/kmong.candidate.json","v05.7-locator-information/soomgo.candidate.json","v05.9-action-simplification/prompie.candidate.json","v05.7-locator-information/mule.candidate.json","v05.8-semantic-information/hiphopplaya.candidate.json","hiphople.candidate.json"];
function verify(old,next,oldMap,map,lesson){
const tests=[],can=x=>x===undefined?"undefined":x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(can).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+can(x[k])).join(",")+"}";
function check(name,a,...expected){const b=expected.length?expected[0]:true;tests.push({name,pass:can(a)===can(b),actual:a===undefined?"<missing>":a,expected:b===undefined?"<missing>":b});}
const prop={"마이크몽 링크 표시 여부":"visible","제목 입력값":"value","패키지 활성화 여부":"checked","설문조사 활성화 여부":"checked","경고문구 활성화 여부":"checked","시리즈 활성화 여부":"checked"};
const oldTarget=t=>({locator:t.locator,property:prop[t.information],...(t.page_url?{page_url:t.page_url}:{})});
const oldCond=c=>({target:oldTarget(c.target),expected:c.compare_to});
const oldObs=c=>({phase:c.phase,target:oldTarget(c.test.left.ref),...("value" in c.test.right?{expected:c.test.right.value}:{expected_from:"input"})});
const change=p=>p==="profile.display_name"?["profile.activity_name"]:p==="profile.title"?["profile.headline"]:p==="lesson.packages[].curriculum.groups[]"?["lesson.packages[].curriculum.stages[]","lesson.packages[].curriculum.classes[]"]:p==="material_links[]"?[]:[p.replace(".availability[]",".available_times[]").replace(".pricing.amount_basis",".pricing.price_time_unit").replace(".pricing.charge_basis",".pricing.price_group_scope").replace(".location.description",".location.online_meeting_place")];
const has=(o,k)=>o!=null&&Object.prototype.hasOwnProperty.call(o,k);
function propertyValue(p,v){if(["checked","visible","enabled","exists"].includes(p))return typeof v==="boolean";if(p==="count")return Number.isSafeInteger(v)&&v>=0;if(p==="text")return typeof v==="string";if(p==="attribute")return v===null||typeof v==="string";return p==="value"&&(v===null||["string","boolean","number"].includes(typeof v));}
function evaluate(expect,observation,{page,phase="after",action,input,hasInput=false}={}){
 if(!expect?.target||!observation||observation.verified!==true||observation.page!==(expect.target.page_url??page)||observation.locator!==expect.target.locator||observation.property!==expect.target.property||observation.phase!==phase)return "UNKNOWN";
 const want=has(expect,"expected")?expect.expected:expect.expected_from==="input"&&action==="set"&&hasInput?input:undefined;
 if(!propertyValue(expect.target.property,want)||!propertyValue(expect.target.property,observation.value))return "UNKNOWN";
 return can(want)===can(observation.value)?"MATCH":"MISMATCH";
}
let nCond=0,nObs=0,nTarget=0,nSet=0;
for(const [platform,pages] of Object.entries(old)){
 const curr=next[platform];check(platform+" page order",curr.map(p=>p.page_url),pages.map(p=>p.page_url));
 for(let pi=0;pi<pages.length;pi++){const p=pages[pi],q=curr[pi];check(platform+" page item count "+pi,q.items.length,p.items.length);
 for(let i=0;i<p.items.length;i++){const a=p.items[i],b=q.items[i],k=platform+":"+pi+":"+i,loc=a.locator.fixed??a.locator.pattern;
 check(k+" exact locator",b.locator,a.locator.fixed?{fixed:loc}:{pattern:loc});
 const t=a.locator.information?.map(v=>oldTarget({locator:v.locator??loc,information:v.name}));if(t){nTarget+=t.length;check(k+" property targets",b.targets,t);}else check(k+" no fabricated targets",b.targets,undefined);
 if(a.input){check(k+" input type unchanged",b.input.type,a.input.type);check(k+" constraints unchanged",b.input.constraints,a.input.constraints);if(a.input.lesson_field_mapping){const paths=[...new Set(a.input.lesson_field_mapping.flatMap(change))];check(k+" paths migrated",b.input.lesson_field_mapping,paths.length?paths:undefined);}}
 else check(k+" no new input",b.input,a.input);
 function req(x,y,label){const c=x.requires;if(c){nCond+=c.length;check(label+" equality requirement migrated",y.requires,c.map(oldCond));for(let j=0;j<c.length;j++){const t=y.requires[j],o={verified:true,page:"p",locator:t.target.locator,property:t.target.property,phase:"before",value:t.expected};check(label+" matching "+j,evaluate(t,o,{page:"p",phase:"before"}),"MATCH");check(label+" false branch "+j,evaluate(t,{...o,value:!t.expected},{page:"p",phase:"before"}),"MISMATCH");check(label+" missing observation "+j,evaluate(t,null,{page:"p",phase:"before"}),"UNKNOWN");check(label+" no truthy coercion "+j,evaluate(t,{...o,value:"true"},{page:"p",phase:"before"}),"UNKNOWN");}}else check(label+" requirement missing/null preserved",y.requires,c);}
 req(a,b,k);check(k+" action set",Object.keys(b.flow??{}),Object.keys(a.flow??{}));
 for(const [name,act] of Object.entries(a.flow??{})){const n=b.flow[name];req(act,n,k+" "+name);if(has(act,"fixed_value")){nSet++;check(k+" fixed value exact",n.value,act.fixed_value);}else check(k+" no fixed value invented",n.value,undefined);check(k+" outcomes count",n.outcomes?.length,act.outcomes?.length);
 for(let j=0;j<(act.outcomes??[]).length;j++){const x=act.outcomes[j],y=n.outcomes[j];check(k+" outcome identity "+j,[y.page_url,y.tab,y.writes],[x.page_url,x.tab,x.writes]);const expected=x.checks===null?null:x.checks.map(oldObs);check(k+" observed predicate equivalence "+j,y.observe,expected);
 for(const v of y.observe??[]){nObs++;const val=has(v,"expected")?v.expected:"synthetic-title";const o={verified:true,page:"p",locator:v.target.locator,property:v.target.property,phase:v.phase,value:val};const ctx={page:"p",phase:v.phase,action:name,input:val,hasInput:true};check(k+" observation exact",evaluate(v,o,ctx),"MATCH");check(k+" wrong page blocked",evaluate(v,{...o,page:"wrong"},ctx),"UNKNOWN");check(k+" stale phase blocked",evaluate(v,{...o,phase:"before"},ctx),"UNKNOWN");if(v.expected_from)check(k+" no argument blocked",evaluate(v,o,{...ctx,hasInput:false}),"UNKNOWN");}}
 }
 }}
}
check("condition count",nCond,8);check("observation count",nObs,3);check("target count",nTarget,6);check("fixed value count",nSet,1);
check("missing input argument for click",evaluate({target:{locator:"x",property:"value"},expected_from:"input"},{verified:true,page:"p",locator:"x",property:"value",phase:"after",value:"a"},{page:"p",action:"click",input:"a",hasInput:true}),"UNKNOWN");
const d=lesson.$defs,resolve=x=>x?.$ref?d[x.$ref.split("/").at(-1)]:x;function path(p){let x=resolve(lesson);for(const k of p.split(".")){x=resolve(x?.properties?.[k.replace(/\[\]$/,"")]);if(k.endsWith("[]"))x=resolve(x?.items);if(!x)return false;}return true;}
const bound=[];
for(const r of map.rules){const o=oldMap.rules.find(x=>x.field_id===r.field_id);check(r.field_id+" exact original source and field identity",[r.platform,r.field,r.source],[o.platform,o.field,o.source]);check(r.field_id+" paths resolve",r.lesson_paths.every(path));check(r.field_id+" hold/admission unchanged",[r.classification,r.admission],[o.classification,o.admission]);if(r.reference.binding){const b=r.reference.binding,items=next[r.platform].filter(p=>p.page_url===b.page_url).flatMap(p=>p.items).filter(i=>i.input&&i.locator[b.locator_kind]===b.locator);check(r.field_id+" exact new locator",items.length,1);if(items.length===1){const i=items[0],h=i.input.lesson_field_mapping??[];bound.push({field_id:r.field_id,platform:r.platform,missing_hints:r.lesson_paths.filter(p=>!h.includes(p)),extra_hints:h.filter(p=>!r.lesson_paths.includes(p)),type:i.input.type,material_source:r.material_source??null,admission:"LOCATOR_CANDIDATE_ONLY"});}}}
check("185 fields",map.rules.length,185);check("28 exact rebindings",bound.length,28);
return {counts:{total:tests.length,pass:tests.filter(t=>t.pass).length,fail:tests.filter(t=>!t.pass).length},tests,bound,condition_count:nCond,observation_count:nObs,limits:["Exact old/new candidate source comparison and synthetic property checks, not verified browser observation semantics.","Missing condition data cannot authorize execution. Access and actual supported action remain separate.","Typed property and exact phase/page checks are review helper semantics, not runtime adapter or generic predicate engine.","All 28 matches are locator candidates only; old mapping hints may be incomplete. No concrete writes or Taling reference promoted."]};}
const r=verify(Object.fromEntries(ps.map((p,i)=>[p,read("../"+oldFiles[i])])),Object.fromEntries(ps.map(p=>[p,read("./"+p+".candidate.json")])),read("../../lesson-content-v07/conversion-rules.json"),read("../../lesson-content-v09/conversion-rules.json"),read("../../lesson-content-v09/json-values.schema.json"));
console.log(r.counts);if(r.counts.fail){console.error(r.tests.filter(x=>!x.pass));process.exitCode=1;}

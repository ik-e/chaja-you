// Reproducible pure generator. Supply pinned source {path:{content,sha}} records.
export function generate(f,ps,base,db,out,K){
 const km=JSON.parse(f[K].content),cross=JSON.parse(f[db+"lesson-content-v05/field-crosswalk.json"].content).mapping,ls=JSON.parse(f[db+"lesson-content-v05/json-values.schema.json"].content), schema=JSON.parse(f[out+"reference.schema.json"].content);
 const rows=(s,re)=>s.split(/\r?\n/).filter(l=>l.startsWith("| ")&&re.test(l.slice(2).split(" | ")[0].trim())).map(l=>l.slice(2,l.endsWith(" |")?-2:undefined).split(" | ").map(s=>s.trim()));
 const canon=u=>u?.replaceAll("{글번호}","{postId}")??null, tid=n=>"KM-T"+String(n).padStart(3,"0"), val=value=>({value}), cmp=(left,op,right)=>({left,op,right}), ck=(test,phase="after")=>({phase,test}), oc=(evidence,checks=null,when)=>({checks,writes:null,evidence,...(when?{when}:{})}), cr=(kind,value,id)=>({kind,value,evidence:[id]});
 const fieldsK={"KMONG-P07-F01":"placeholder=제목을 입력해 주세요","KMONG-P08.3.1-F01":"css=#package-type-switch","KMONG-P08.4-F01":"placeholder=키워드를 입력해 주세요","KMONG-P08.4-F03":'css=[name="FAQ.valueData.faqs.{index}.answer"]',"KMONG-P08.5-F04":'css=[name="CURRICULUM.valueData.curriculums.{index}.description"]'};
 const lsPath=path=>{let n=ls.$defs.Content;for(const x of path.split(".")){if(n?.$ref)n=ls.$defs[n.$ref.split("/").pop()];let a=x.endsWith("[]");n=n?.properties?.[a?x.slice(0,-2):x];if(!n)return false;if(a){if(n.type!=="array"||!n.items)return false;n=n.items}}return !!n};
 const loc=(p,x)=>{if(p==="kmong")return fieldsK[x.id]??null;let h=x.hint;if(!/^(DOM|HTML) /.test(h??"")||/숨은 필드|contenteditable|^HTML name=wr_content|travel_option|동적|정확 매핑/.test(h??""))return null;let i=h.match(/\bid=([A-Za-z_][\w-]*)/);if(i)return "css=#"+i[1];let n=h.match(/\bname=([A-Za-z_][\w.-]*)/);if(n)return "css="+(h.match(/^(?:DOM|HTML) (input|textarea|select)\b/)?.[1]??"")+'[name="'+n[1]+'"]';return null};
 const type=(p,x)=>{if(p==="kmong"&&fieldsK[x.id])return x.id.endsWith("P08.3.1-F01")?"boolean":"string";if(/파일 배열/.test(x.type))return "file[]";if(x.type==="파일")return "file";if(/^(체크|스위치|토글)$/.test(x.type))return "boolean";if(/^(문자열|문자열 반복|HTML|본문|본문 반복|URL|금액 문자열|시간 반복)$/.test(x.type))return "string";if(x.type==="숫자")return "number";return null};
 function parseConstraint(raw,id){
  const m=Object.fromEntries(raw.split("; ").filter(x=>x.includes("=")).map(x=>{let i=x.indexOf("=");return [x.slice(0,i),x.slice(i+1)]}));const n=k=>m[k]!==undefined&&/^-?\d+(\.\d+)?$/.test(m[k])?Number(m[k]):undefined;
  const bound=()=>({...Number.isFinite(n("min"))&&{min:n("min")},...Number.isFinite(n("max"))&&{max:n("max")}});
  let rules=[],reason=null;
  if(m.kind==="length"&&Object.keys(bound()).length)rules=[cr("length",{...bound(),basis:"characters"},id)];
  else if(m.kind==="numeric_range"){if(Object.keys(bound()).length)rules.push(cr("range",{...bound(),...(m.unit?{unit:m.unit}:{})},id));if(n("step")>0)rules.push(cr("step",{size:n("step"),...(n("min")!==undefined?{base:n("min")}:{})},id));}
  else if(m.kind==="choices"&&m.values)rules=[cr("choices",{values:m.values.split(",").map(x=>x.trim()).filter(Boolean),complete:m.reported_list_complete==="예",value_kind:"label"},id)];
  else if(m.kind==="dom_attributes"&&m.required_attribute==="예")rules=[cr("required",true,id)];
  else if(m.kind==="file_size"&&n("max")>0&&["per_file_market","total_market","each","total"].includes(m.scope)&&["B","KB","MB","GB","KiB","MiB","GiB"].includes(m.unit))rules=[cr("file_size",{max:n("max"),unit:m.unit,scope:/total/.test(m.scope)?"total":"each"},id)];
  else if(m.kind==="disallowed_prefix_or_type"&&m.value==="0504 안심번호")rules=[cr("prefix",{forbidden:["0504"]},id)];
  else reason="source observation retained; not safely promoted";
  return {raw,layer:m.layer??null,kind:m.kind??null,rules,reason:reason??(!rules.length?"unresolved bounds":null)};
 }
 const all={}, tests=[];const test=(name,ok,detail)=>tests.push({name,pass:Boolean(ok),...(detail!==undefined?{detail}:{})});
 for(const p of ps){
  let pages,fields,actions,transitions,compound,results;
  if(p==="kmong"){
   pages=km.pages.map(x=>({id:x.id,url:canon(x.effective_url),basis:x.effective_url?"source effective_url":"unknown",label:x.name}));
   fields=km.fields.map(x=>({id:x.id,page:x.page,name:x.name,type:x.type,hint:x.identifier,raw:x.constraint,structured:x.r03_source_row?.[5]??"",required:x.required}));
   actions=[];transitions=km.transitions.map(x=>({id:x.id,from:x.from,to:x.to,action:x.action,condition:x.condition,effect:x.effect,limit:x.limit,level:x.level}));compound=km.compound_rules.map(x=>({id:x.id,page:x.page,rule:x.rule}));results=km.outcomes.map((x,i)=>({id:x.id??"KM-RESULT-"+i,source:x}));
  }else{
   const t=f[base+p+"/02-page-transition.md"].content, s=f[base+p+"/03-input-constraints.md"].content,u=p.toUpperCase();
   pages=rows(t,new RegExp("^"+u+"-P[\\d.]+$")).map(r=>{let x=r[2].match(/https?:\/\/[^\s<>,]+/);return {id:r[0],url:x?canon(x[0]):null,basis:x?(/후보/.test(r[1])?"explicit URL candidate":"explicit URL"):"unknown",label:r[1],source_location:r[2]}});
   const pm=new Map(pages.map(x=>[x.id,x]));
   for(let k=0;k<5;k++)for(const x of pages){if(x.url)continue;const pa=x.source_location.match(new RegExp("부모 ("+u+"-P[\\d.]+)"));if(pa&&/ · (메뉴|팝업|영역|알림)(?:$|\/편집창$|\/팝업$)/.test(x.label)&&!(/미확인|후보|이동/.test(x.source_location))&&pm.get(pa[1])?.url){x.url=pm.get(pa[1]).url;x.basis="same-page UI candidate; not verified actual URL"}}
   fields=rows(s,new RegExp("^"+u+"-P[\\d.]+-F\\d+$")).map(r=>({id:r[0],page:r[0].replace(/-F\d+$/,""),name:r[1],type:r[2],hint:r[6],raw:r[4],structured:r[5],required:r[3]}));
   actions=rows(t,new RegExp("^"+u+"-A\\d+$")).map(r=>({id:r[0],page:r[1],action:r[3],observed:r[4],condition:r[5]}));
   const ts=new Map;for(const r of rows(t,new RegExp("^"+u+"-T\\d+$"))){let x={action_ref:r[1],from:r[2],to:r[5],action:r[4],condition:r[3],effect:r[6],limit:r[8]};if(!ts.has(r[0]))ts.set(r[0],[]);const a=ts.get(r[0]);if(!a.some(y=>JSON.stringify(y)===JSON.stringify(x)))a.push(x)}transitions=[...ts].map(([id,cases])=>({id,cases}));
   compound=rows(s,new RegExp("^"+u+"-P[\\d.]+#cross_rule:\\d+$")).map(r=>({id:r[0],page:r[1],rule:r[3],fields:r[2],action_refs:r[4]}));
   results=rows(t,new RegExp("^"+u+"-[CRUD]-RES\\d+$")).map(r=>({id:r[0],target:r[1],refs:r[2],check_proposal:r[3],observed:r[4],limit:r[5]}));
  }
  const pm=new Map(pages.map(x=>[x.id,x])),reference=[...new Set(pages.map(x=>x.url).filter(Boolean))].map(page_url=>({page_url,items:[]})), byURL=new Map(reference.map(x=>[x.page_url,x])),seen=new Set, aud=[];
  for(const x of fields){
   const pg=pm.get(x.page),l=loc(p,x),typ=type(p,x),parts=(x.structured??"").split("<br>").map(s=>s.trim()).filter(s=>s.startsWith("layer=")).map(s=>parseConstraint(s,x.id));
   let constraints=parts.flatMap(y=>y.rules);
   if(p==="kmong"&&["KMONG-P08.4-F01","KMONG-P08.4-F02","KMONG-P08.4-F03","KMONG-P08.5-F04"].includes(x.id))constraints=constraints.filter(y=>y.kind!=="count");
   if(x.id==="KMONG-P07-F01")constraints=[cr("required",true,x.id),cr("length",{min:10,max:30,basis:"characters"},x.id),cr("characters",{allowed_punctuation:[":","+","-","#","/",".","(",")"],complete:false},x.id)];
   if(x.id==="KMONG-P08.4-F01")constraints=[cr("length",{max:20,basis:"characters"},x.id),cr("characters",{forbidden:["<","`"]},x.id)];
   if(x.id==="KMONG-P08.4-F03")constraints=[cr("required",true,x.id),cr("length",{max:255,basis:"characters"},x.id)];
   if(x.id==="KMONG-P08.5-F04")constraints=[cr("length",{min:20,max:500,basis:"characters"},x.id)];
   // Numeric-looking controls with unknown actual value representation are not coerced.
   // A length bound on a numeric input describes its displayed string, not its numeric value.
   if(typ==="number"||typ==="integer")constraints=constraints.filter(y=>y.kind!=="length");
   let m=cross.filter(z=>z.platform===p&&z.field===x.name);
   if(p==="kmong"&&x.name==="제목")m=m.filter(z=>z.screen===(x.page==="KMONG-P07"?"create_service":"title_editor"));
   const ml=m.length===1?m[0]:null;
   let lesson=null;
   if(ml&&ml.paths.length&&["SOURCE","TRANSFORM"].includes(ml.category)&&ml.paths.every(lsPath)&&!(/FAQ 질문|FAQ 답변|커리큘럼 URL|약관|인증/.test(x.name))){
    lesson={paths:ml.paths,...(ml.category==="TRANSFORM"||ml.paths.length>1?{transform:ml.basis}:{})};
   }
   const key=pg?.url+"\n"+l, status=!pg?.url?"hold_url":!l?"hold_locator":seen.has(key)?"hold_collision":"candidate";
   if(status==="candidate"){seen.add(key);byURL.get(pg.url).items.push({locator:{[l.includes("{")?"pattern":"fixed"]:l},input:{type:typ,constraints:constraints.length?constraints:null,...(lesson?{lesson}:{})},evidence:[x.id]})}
   aud.push({id:x.id,page:x.page,name:x.name,source_type:x.type,type:typ,locator_hint:x.hint,locator:l,status,constraint_source:x.raw,structured_rule_rows:parts.map(z=>({raw:z.raw,reason:z.reason})),typed_constraints:constraints,lesson_row:ml?.row??null,lesson_candidate:lesson});
  }
  const find=(id)=>reference.flatMap(x=>x.items).find(i=>i.evidence.includes(id));
  if(p==="kmong"){
   for(const [n,l,method,d] of [[3,"css=header a > img[alt=avatar]","hover",null],[4,"css=a[href='/seller/dashboard']","click","https://kmong.com/seller/dashboard"],[55,"css=a[href='/my_profile']","click","https://kmong.com/my_profile"],[56,"css=a[href='/my_profile/seller']","click","https://kmong.com/my_profile/seller/settings"],[80,"css=a[href='/']","click","https://kmong.com/"]]){
    let t=transitions.find(x=>x.id===tid(n));byURL.get(pm.get(t.from).url).items.push({locator:{fixed:l},flow:{[method]:{outcomes:[oc([t.id],d?[ck(cmp({source:"url"},"matches",val(d)))]:null)]}},evidence:[t.id]});
   }
   const t=find("KMONG-P07-F01");t.flow={fill:{outcomes:[oc([tid(17)],[ck(cmp({ref:{property:"value"}},"eq",{arg:"value"}))]),oc([tid(61)])]}};
   const sw=find("KMONG-P08.3.1-F01");sw.read=[{name:"checked",from:{method:"property",key:"checked"}}];sw.flow={uncheck:{outcomes:[oc([tid(35)],null,cmp({ref:{read:"checked"},at:"before"},"eq",val(true)))]}};
   // Missing grade target locators -> cannot claim full switch result.
  }
  if(p==="prompie"){let x=find("PROMPIE-P15-F01");if(x)x.flow={select:{outcomes:[oc(["PROMPIE-A026","PROMPIE-T026"])]}}}
  if(p==="hiphopplaya"){
   for(const [child,controller] of [["F06","F02"],["F07","F01"],["F09","F01"],["F10","F01"],["F11","F03"]]){
    let a=find("HIPHOPPLAYA-P05.1-"+child),b=find("HIPHOPPLAYA-P05.1-"+controller);
    if(a&&b)a.requires=[cmp({ref:{locator:b.locator.fixed,property:"checked"}},"eq",val(true))];
   }
  }
  const represented=new Set(reference.flatMap(x=>x.items.flatMap(i=>[...i.evidence,...Object.values(i.flow??{}).flatMap(a=>a.outcomes.flatMap(o=>o.evidence))])));
  const ta=transitions.map(t=>({id:t.id,action_ref:t.cases?.map(c=>c.action_ref)??null,from:t.from??t.cases?.map(c=>c.from),to:t.to??t.cases?.map(c=>c.to),status:represented.has(t.id)?"candidate":p==="kmong"&&[52,88,93,94].includes(+t.id.slice(4))?"external_event":p==="kmong"&&[41,45,87].includes(+t.id.slice(4))?"requery":"hold_locator_or_atomicity",effect:t.effect??t.cases?.map(c=>c.effect),limit:t.limit??t.cases?.map(c=>c.limit)}));
  const evidence=new Set([...pages,...fields,...actions,...transitions,...compound,...results].map(x=>x.id));
  const evErr=[];function ev(x){if(!x||typeof x!=="object")return;if(Array.isArray(x)){x.forEach(ev);return}if(x.evidence)for(const id of x.evidence)if(!evidence.has(id))evErr.push(id);Object.values(x).forEach(ev)}ev(reference);
  const data={reference,audit:{pages,fields:aud,actions:actions.map(x=>({id:x.id,page:x.page,description:x.action,status:represented.has(x.id)?"candidate":"hold"})),transitions:ta,compound,results},counts:{pages:pages.length,urls:reference.length,fields:fields.length,field_candidates:aud.filter(x=>x.status==="candidate").length,items:reference.flatMap(x=>x.items).length,transitions:ta.length,transition_candidates:ta.filter(x=>x.status==="candidate").length,compound:compound.length,results:results.length}};
  all[p]=data;
  for(const [name,ok,detail] of [["unique field",new Set(fields.map(x=>x.id)).size===fields.length],["unique transitions",new Set(ta.map(x=>x.id)).size===ta.length],["unique actions",new Set(actions.map(x=>x.id)).size===actions.length],["evidence resolves",!evErr.length,evErr],["page references resolve",fields.every(x=>pm.has(x.page))&&actions.every(x=>pm.has(x.page))],["transition action references resolve",p==="kmong"||ta.every(x=>x.action_ref.every(r=>actions.some(a=>a.id===r)))],["lesson paths resolve",aud.every(x=>!x.lesson_candidate||x.lesson_candidate.paths.every(lsPath))],["no invented URLs",reference.every(x=>pages.some(y=>y.url===x.page_url))],["hidden editor fields excluded",reference.every(x=>x.items.every(i=>!/name="(?:wr_content|content)"/.test(i.locator.fixed??i.locator.pattern)))],["unique URL and selector keys",new Set(reference.map(x=>x.page_url)).size===reference.length&&reference.every(x=>new Set(x.items.map(i=>i.locator.fixed??i.locator.pattern)).size===x.items.length)],["field coverage",aud.length===fields.length&&aud.every(x=>x.status)],["no fabricated writes",reference.every(x=>x.items.every(i=>Object.values(i.flow??{}).every(a=>a.outcomes.every(o=>o.writes===null))))]])test(p+" "+name,ok,detail)
 }
 const expected={kmong:[45,60,94,12],soomgo:[22,20,34,3],prompie:[29,38,50,3],mule:[10,13,18,1],hiphopplaya:[13,15,22,1],hiphople:[14,9,25,2]};
 for(const p of ps){const c=all[p].counts;test(p+" source inventory count",[c.pages,c.fields,c.transitions,c.compound].every((x,i)=>x===expected[p][i]))}
 // Evaluate exact schema keywords present in this contract; fail on unhandled validation keywords.
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function valid(s,v){
  if(s.$ref){const x=s.$ref.split("/").slice(1).reduce((a,k)=>a[k],schema);return valid(x,v)}
  const has=(k)=>Object.prototype.hasOwnProperty.call(v??{},k), ob=v!==null&&typeof v==="object"&&!Array.isArray(v);
  if(s.type){let t=s.type;let ok=t==="null"?v===null:t==="array"?Array.isArray(v):t==="object"?ob:t==="integer"?Number.isInteger(v):t==="number"?typeof v==="number"&&Number.isFinite(v):typeof v===t;if(!ok)return false}
  if("const"in s&&!same(v,s.const))return false;if(s.enum&&!s.enum.some(x=>same(x,v)))return false;
  if(s.anyOf&&!s.anyOf.some(x=>valid(x,v)))return false;if(s.oneOf&&s.oneOf.filter(x=>valid(x,v)).length!==1)return false;if(s.allOf&&!s.allOf.every(x=>valid(x,v)))return false;if(s.not&&valid(s.not,v))return false;
  if(s.if&&(valid(s.if,v)?s.then&&!valid(s.then,v):s.else&&!valid(s.else,v)))return false;
  if(typeof v==="string"&&(s.minLength!==undefined&&[...v].length<s.minLength||s.pattern&&!new RegExp(s.pattern).test(v)))return false;
  if(typeof v==="number"&&(s.minimum!==undefined&&v<s.minimum||s.exclusiveMinimum!==undefined&&v<=s.exclusiveMinimum))return false;
  if(Array.isArray(v)&&(s.minItems!==undefined&&v.length<s.minItems||s.items&&!v.every(x=>valid(s.items,x))))return false;
  if(ob){if(s.required&&!s.required.every(has))return false;for(const [k,x]of Object.entries(v)){if(s.properties?.[k]){if(!valid(s.properties[k],x))return false}else if(s.additionalProperties===false)return false}}
  return true;
 }
 const allowed=new Set(["$schema","title","type","items","minItems","$defs","$ref","minLength","enum","const","properties","required","additionalProperties","anyOf","oneOf","allOf","not","if","then","else","pattern","minimum","exclusiveMinimum"]);
 const kw=new Set;function walk(s){if(!s||typeof s!=="object")return;for(const k of Object.keys(s)){kw.add(k);if(["properties","$defs"].includes(k))Object.values(s[k]).forEach(walk);else if(["anyOf","oneOf","allOf"].includes(k))s[k].forEach(walk);else if(["items","not","if","then","else"].includes(k))walk(s[k])}}walk(schema);
 test("all schema validation keywords supported",[...kw].every(k=>allowed.has(k)),[...kw].filter(k=>!allowed.has(k)));
 for(const p of ps)test(p+" exact V05 JSON schema candidate",valid(schema,all[p].reference));
 // Cross-document structural checks (not DOM uniqueness).
 for(const p of ps){let d=all[p].reference,errs=[];const idx=new Map(d.map(x=>[x.page_url,new Map(x.items.map(i=>[i.locator.fixed??i.locator.pattern,i]))]));
 function visit(x,page,l){if(!x||typeof x!=="object")return;if(Array.isArray(x)){x.forEach(v=>visit(v,page,l));return}if(x.ref){let r=x.ref,t=idx.get(r.page_url??page)?.get(r.locator??l);if(!t||r.read&&!t.read?.some(a=>a.name===r.read))errs.push("dangling ref")}if(x.op==="matches"&&x.left?.source==="url"&&x.right?.value&&!idx.has(x.right.value))errs.push("unknown target URL");Object.values(x).forEach(v=>visit(v,page,l))}
 for(const pg of d)for(const i of pg.items){let l=i.locator.fixed??i.locator.pattern;visit(i,pg.page_url,l);for(const c of i.input?.constraints??[]){let v=c.value;if(v?.min!==undefined&&v?.max!==undefined&&v.min>v.max)errs.push("inverted bounds")}}
 test(p+" cross-reference integrity",!errs.length,errs);
 }
 return {all,tests};
}

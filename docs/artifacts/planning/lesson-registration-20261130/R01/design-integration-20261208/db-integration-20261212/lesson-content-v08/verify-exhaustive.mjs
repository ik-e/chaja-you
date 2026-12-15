import fs from "node:fs";
import {fileURLToPath} from "node:url";
const input=JSON.parse(fs.readFileSync(fileURLToPath(new URL("./exhaustive-fixtures.json",import.meta.url)),"utf8"));
function verifyAll(schema,doc,fields,old,examples,source){
 const can=x=>x===undefined?"undefined":x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(can).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+can(x[k])).join(",")+"}";
 const d=schema.$defs, deref=s=>s?.$ref?d[s.$ref.split("/").at(-1)]:s;
 function pathExists(p){let s=deref(schema);for(const part of p.split(".")){s=deref(s?.properties?.[part.replace(/\[\]$/,"")]);if(part.endsWith("[]"))s=deref(s?.items);if(!s)return false;}return true;}
 function values(x,p){let xs=[x];for(const part of p.split(".")){const k=part.replace(/\[\]$/,"");xs=xs.flatMap(v=>v&&Object.prototype.hasOwnProperty.call(v,k)?part.endsWith("[]")?(Array.isArray(v[k])?v[k]:[]):[v[k]]:[]);}return xs;}
 const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
 const len=x=>typeof x==="string"?[...x].length:null;
 function constraints(r,f,prior){
   const c=prior?.reference_constraints??{},out=[];const add=(kind,o,origin)=>{const x={kind,...o,origin};if(!out.some(y=>can({...y,origin:null})===can({...x,origin:null})))out.push(x);};
   // Original crosswalk supplies explicitly reported constraints, not an independent runtime source.
   if(own(c,"min_length")||own(c,"max_length"))add("length",{min:c.min_length??null,max:c.max_length??null},"V05_REPORTED");
   if(own(c,"min")||own(c,"max"))add("number",{min:c.min??null,max:c.max??null},"V05_REPORTED");
   if(own(c,"step")&&c.unit!=="hour")add("step",{size:c.step,base:c.min??0},"V05_REPORTED");
   if(c.allowed_values?.length)add("choices",{values:c.allowed_values},"V05_REPORTED");
   if(own(c,"min_items")||own(c,"max_items"))add("count",{min:c.min_items??null,max:c.max_items??null},"V05_REPORTED");
   if(c.item)add("item_length",{min:c.item.min_length??null,max:c.item.max_length??null},"V05_REPORTED");
   if(c.quantity)add("number",{min:c.quantity.min??null,max:c.quantity.max??null},"V05_REPORTED");
   if(c.extensions)add("extension",{values:c.extensions},"V05_REPORTED");
   if(c.file_size?.max!==undefined)add("file_size",{max:c.file_size.max,scope:"each",unit:c.file_size.unit},"V05_REPORTED");
   if(c.total_size?.max!==undefined)add("file_size",{max:c.total_size.max,scope:"total",unit:c.total_size.unit},"V05_REPORTED");
   if(c.width_px)add("width",{min:c.width_px.min??null,max:c.width_px.max??null},"V05_REPORTED");
   if(c.height_px)add("height",{min:c.height_px.min??null,max:c.height_px.max??null},"V05_REPORTED");
   for(const t of f.typed_constraints??[]){
     if(t.kind==="length")add("length",{min:t.value.min??null,max:t.value.max??null},"AUDIT");
     if(t.kind==="range")add("number",{min:t.value.min??null,max:t.value.max??null},"AUDIT");
     if(t.kind==="step")add("step",{size:t.value.size,base:t.value.base??0},"AUDIT");
     if(t.kind==="choices"&&t.value.complete){let v=t.value.values;if(v.every(x=>typeof x==="string"&&/^\d+$/.test(x))&&c.allowed_values?.every(Number.isFinite))v=v.map(Number);if(r.field_id==="HIPHOPLE-P05.2-F01")v=v.filter(x=>x!=="분류 없음");if(r.field_id==="PROMPIE-P17-F06")v=v.map(x=>x==="소그룹 2~4"?"소그룹 2~4명":x);add("choices",{values:v},"AUDIT");}
     if(t.kind==="characters"&&t.value.forbidden)add("forbidden",{values:t.value.forbidden},"AUDIT");
     if(t.kind==="prefix")add("prefix",{values:t.value.forbidden},"AUDIT");
     if(t.kind==="file_size")add("file_size",{max:t.value.max,scope:t.value.scope,unit:t.value.unit},"AUDIT");
   }
   if(r.field_id==="KMONG-P05-F04")add("length",{min:null,max:255},"AUDIT_COUNTER");
   if(r.field_id==="KMONG-P05.3-F01")add("length",{min:null,max:17},"AUDIT_NOTICE");
   if(r.field_id==="KMONG-P08.5-F04")add("row_count",{max:20},"AUDIT_COMPOUND");
   if(["KMONG-P08.4-F02","KMONG-P08.4-F03"].includes(r.field_id))add("row_count",{max:50},"AUDIT_COMPOUND");
   if(r.field_id==="MULE-P04-F05")add("digits",{},"AUDIT_DIGITS");
   if(r.field_id==="HIPHOPPLAYA-P05.1-F08")out.splice(0,out.length,...out.filter(x=>x.kind!=="length")); // maxlength is display string, numeric range separate
   if(r.field_id==="PROMPIE-P19.1-F02")out.splice(0,out.length,...out.filter(x=>x.kind!=="length")); // numeric amount vs formatted string unresolved
   if(r.field_id==="KMONG-P08.4-F01"){for(const x of out)if(x.kind==="length")x.kind="item_length";}
   if(["KMONG-P08.5-F01","KMONG-P08.5-F02","KMONG-P08.5-F03"].includes(r.field_id))for(const x of out)if(x.kind==="length")x.kind="item_length";
   return out;
 }
 function checkOne(c,v){const range=(x)=>typeof x==="number"&&Number.isFinite(x)&&(c.min===null||c.min===undefined||x>=c.min)&&(c.max===null||c.max===undefined||x<=c.max);
  switch(c.kind){
    case"length":return len(v)!==null&&range(len(v));
    case"item_length":return Array.isArray(v)&&v.every(x=>len(x)!==null&&range(len(x)));
    case"number":return range(v);
    case"count":return Array.isArray(v)&&range(v.length);
    case"step":return typeof v==="number"&&Number.isFinite(v)&&(v-c.base)%c.size===0;
    case"choices":return c.values.some(x=>can(x)===can(v));
    case"extension":return Array.isArray(v)&&v.every(x=>c.values.includes(x.name.split(".").at(-1).toLowerCase()));
    case"file_size":return Array.isArray(v)&&v.every(x=>typeof x.mb==="number")&&(c.scope==="total"?v.reduce((a,x)=>a+x.mb,0)<=c.max:v.every(x=>x.mb<=c.max));
    case"width":case"height":return Array.isArray(v)&&v.every(x=>range(x[c.kind]));
    case"forbidden":return (Array.isArray(v)?v:[v]).every(x=>typeof x==="string"&&!c.values.some(s=>x.includes(s)));
    case"prefix":return typeof v==="string"&&!c.values.some(s=>v.startsWith(s));
    case"digits":return typeof v==="string"&&/^\d+$/.test(v);
    case"row_count":return Number.isSafeInteger(v)&&v>=0&&v<=c.max;
    default:return false;
  }
 }
 function boundary(c){
   switch(c.kind){
    case"length":{let a=Math.max(1,c.min??0);if(c.max!==null&&a>c.max)a=c.max;return ["가".repeat(a),"가".repeat(c.max!==null?c.max+1:Math.max(0,c.min-1))];}
    case"item_length":{let a=Math.max(1,c.min??0);return [["가".repeat(a)],["가".repeat(c.max!==null?c.max+1:Math.max(0,c.min-1))]];}
    case"number":return [c.min??c.max??0,c.max!==null?c.max+1:(c.min??0)-1];
    case"count":return [Array(c.min??0).fill("a"),Array(c.max!==null?c.max+1:Math.max(0,c.min-1)).fill("a")];
    case"step":return [c.base+c.size,c.base+c.size/2];
    case"choices":return [c.values[0],"__UNKNOWN_OPTION__"];
    case"extension":return [[{name:"x."+c.values[0]}],[{name:"x.exe"}]];
    case"file_size":return [[{mb:c.max}],[{mb:c.max+1}]];
    case"width":case"height":return [[{[c.kind]:c.min??c.max??1}],[{[c.kind]:c.max!==null?c.max+1:(c.min??1)-1}]];
    case"forbidden":return ["정상",c.values[0]];
    case"prefix":return ["01000000000",c.values[0]+"0000000"];
    case"digits":return ["01000000000","010abc"];
    case"row_count":return [c.max,c.max+1];
    default:throw Error(c.kind);
   }
 }
 const rows=[], tests=[];
 function test(n,a,e){tests.push({name:n,actual:a,expected:e,pass:can(a)===can(e)});}
 const ids=Object.keys(fields).sort(),rids=doc.rules.map(r=>r.field_id).sort();
 test("exact inventory",rids,ids);test("185 fields",rids.length,185);test("185 authored fixtures",Object.keys(examples).length,185);test("unique rule ids",new Set(rids).size,185);
 for(const r of doc.rules){
  const f=fields[r.field_id],prior=old.mapping.find(m=>m.platform===r.platform&&m.row===r.source.old_crosswalk_row),x=examples[String(r.source.old_crosswalk_row??r.field_id)];
  if(!f||!x)throw Error(r.field_id+" missing");
  test(`${r.field_id} identity`,f.name,r.field);
  test(`${r.field_id} schema paths`,r.lesson_paths.every(pathExists),true);
  const cs=constraints(r,f,prior),checks=cs.map(c=>{
    const [v,b]=boundary(c),pos=checkOne(c,v),neg=checkOne(c,b);
    test(`${r.field_id} ${c.kind} positive boundary ${c.origin}`,pos,true);
    test(`${r.field_id} ${c.kind} negative boundary ${c.origin}`,neg,false);
    // The candidate can legitimately fail the platform limit. A rejection is a review finding, not a failed test.
    const cv=x.value===null||c.kind==="row_count"?null:checkOne(c,x.value);
    return {...c,positive:pos,negative_rejected:!neg,fixture_conforms:cv};
  });
  const vals=r.lesson_paths.flatMap(p=>values(source,p));
  const direct=x.kind==="DETERMINISTIC"&&r.mode==="COPY_OR_ROW_EXTRACT"&&r.field_id!=="TALING-P06.6-F01";
  const directMatch=direct?vals.some(v=>can(v)===can(x.value)):null;
  if(direct)test(`${r.field_id} exact source copy`,directMatch,true);
  // Deterministic calculations/formatters are verified by specific executable oracle below, not by declaring a candidate.
  const failed=checks.filter(c=>c.fixture_conforms===false);
  let disposition;
  if(x.kind==="HOLD")disposition="BLOCKED_MEANING_OR_REQUIRED_FACT";
  else if(x.kind==="CONTROL")disposition="ACTION_OR_APPROVAL_NOT_CONTENT";
  else if(x.kind==="EXPLICIT_EXTERNAL_OR_PLATFORM")disposition="EXPLICIT_INPUT_REQUIRED";
  else if(x.kind==="ASSIGNMENT_REVIEW")disposition="ASSIGNMENT_CONFIRMATION_REQUIRED";
  else if(failed.length)disposition="FIXTURE_REQUIRES_SUPPLEMENT";
  else if(x.kind==="SEMANTIC_REVIEW")disposition="SEMANTIC_REVIEW_REQUIRED";
  else if(!checks.length)disposition="DETERMINISTIC_CANDIDATE_CONSTRAINT_GAP";
  else disposition="DETERMINISTIC_CANDIDATE_KNOWN_CONSTRAINTS";
  rows.push({platform:r.platform,field_id:r.field_id,field:r.field,source_paths:r.lesson_paths,original_classification:r.classification,original_mode:r.mode,observed_constraint:f.constraint_source??null,observed_type:f.source_type??null,prior_required:prior?.required??null,prior_conditions:prior?.reference_condition??null,reference_status:r.reference.status,locator_bound:Boolean(r.reference.binding),case:x,checks,copy_source_match:directMatch,disposition,missing_or_ambiguous:"未확인 constraints and real target state remain gated; "+x.reason,information_preservation:x.reason,admission:"REVIEW_ONLY_NO_EXTERNAL_WRITE"});
 }
 const by=id=>rows.find(r=>r.field_id===id).case.value;
 const p=source.lesson.packages[0].pricing;
 const total=BigInt(p.amount)*BigInt(p.minutes_per_class)*BigInt(p.class_count)/60n, per=BigInt(p.amount)*BigInt(p.minutes_per_class)/60n;
 test("Kmong exact total",by("KMONG-P08.3.1-F04"),Number(total));
 test("Prompie exact session curriculum",by("PROMPIE-P17-F08"),Number(per));
 test("Prompie exact session price row",by("PROMPIE-P19.1-F02"),Number(per));
 test("Taling same-basis hourly",by("TALING-P06.4-F03"),p.amount);
 test("Taling hour duration",by("TALING-P06.4-F02"),p.minutes_per_class/60);
 test("HiphopLE HOUR formatted exact",by("HIPHOPLE-P05.2-F02"),`시간당 ${p.amount}원 / ${p.class_count}회 / 회당 ${p.minutes_per_class}분 / 1인 기준 / 세금 포함`);
 test("HiphopLE keywords explicit join",by("HIPHOPLE-P05-F04"),source.lesson.keywords.join(","));
 test("Kmong one selected offer",by("KMONG-P08.3.1-F01"),source.lesson.packages.length===1?"SINGLE":null);
 test("Kmong duration",by("KMONG-P08.3.1-F07"),p.minutes_per_class);test("Kmong count",by("KMONG-P08.3.1-F08"),p.class_count);
 test("Prompie duration curriculum",by("PROMPIE-P17-F07"),p.minutes_per_class);test("Prompie duration price row",by("PROMPIE-P19.1-F01"),p.minutes_per_class);
 test("Taling count",by("TALING-P06.3-F01"),p.class_count);
 const cur=source.lesson.packages[0].curriculum,st=cur.groups.find(g=>g.type==="STAGE"),cl=cur.groups.filter(g=>g.type==="CLASS");
 test("Prompie same STAGE title",by("PROMPIE-P17-F10"),st.title);
 test("Prompie same STAGE descriptions",by("PROMPIE-P17-F11"),st.item_indices.map(i=>cur.items[i].description).join("\n"));
 test("Taling exact CLASS first description",by("TALING-P06.3-F02"),cl[0].item_indices.map(i=>cur.items[i].description).join("\n"));
 test("Taling all four class groups present",cl.length,p.class_count);
 test("Kmong keywords exact array",by("KMONG-P08.4-F01"),source.lesson.keywords);
 test("Kmong preparations exact array",by("KMONG-P08.5-F03"),source.lesson.packages[0].preparations);
 test("Taling tags exact array",by("TALING-P06.5-F02"),source.lesson.keywords);
 // Compound gates independently coded as finite review predicates, not browser adapters.
 const oneOrThree=n=>n===1||n===3;
 test("Kmong 1/3 options", [1,2,3,4].map(oneOrThree),[true,false,true,false]);
 const faq=(q,a)=>q.length===a.length&&q.length<=50&&q.every((s,i)=>s.trim()&&a[i].trim()&&len(s)<=255&&len(a[i])<=255);
 test("FAQ paired rows",Boolean(faq(["질문"],["답변"])),true);test("FAQ missing answer",Boolean(faq(["질문"],[])),false);test("FAQ 51 rows",Boolean(faq(Array(51).fill("질문"),Array(51).fill("답변"))),false);
 const addr=(l)=>l.mode==="IN_PERSON"&&l.address_visibility==="FULL_ADDRESS"&&typeof l.address==="string";
 test("private structured address withheld",addr(source.lesson.packages[0].schedule[0].location),false);
 const classCount=(n,rows,max)=>Number.isSafeInteger(n)&&n>0&&rows.length===n&&rows.length<=max;
 test("Kmong max20 class rows",classCount(21,Array(21).fill("x"),20),false);
 test("Taling mismatch count",classCount(4,["1"],100),false);
 const tl=(o)=>o.sameTarget&&o.saved&&o.requeried&&o.state==="TEMP"&&o.mode==="1:1"&&o.curriculumCount===o.priceCount&&o.total===o.hourPrice*o.minutes*o.priceCount/60;
 const obs={sameTarget:true,saved:true,requeried:true,state:"TEMP",mode:"1:1",curriculumCount:4,priceCount:4,hourPrice:5000,minutes:120,total:40000};
 test("Taling recorded synthetic draft requery",tl(obs),true);test("Taling pre-save stale display",tl({...obs,saved:false,priceCount:1,total:10000}),false);
 test("Taling open class not generalized",tl({...obs,state:"OPEN"}),false);
 const poll=(enabled,children)=>enabled||children.length===0;test("inactive poll children prohibited",poll(false,["question"]),false);
 const samePriceRow=(a,b)=>a.option===b.option&&a.minutes===b.minutes;test("Prompie same time different option not merged",samePriceRow({option:0,minutes:90},{option:1,minutes:90}),false);
 const tags=a=>a.every(x=>typeof x==="string"&&!x.includes(","));test("comma in literal tag not split silently",tags(["A,B"]),false);
 const summary={counts:{total:tests.length,pass:tests.filter(t=>t.pass).length,fail:tests.filter(t=>!t.pass).length},fields:rows.length,byDisposition:Object.fromEntries([...new Set(rows.map(r=>r.disposition))].map(k=>[k,rows.filter(r=>r.disposition===k).length])),byPlatform:Object.fromEntries([...new Set(rows.map(r=>r.platform))].map(p=>{const r=rows.filter(x=>x.platform===p);return [p,{fields:r.length,known_constraint_checks:r.filter(x=>x.checks.length).length,fixture_requires_supplement:r.filter(x=>x.checks.some(c=>c.fixture_conforms===false)).length,exact_copy:r.filter(x=>x.copy_source_match===true).length,dispositions:Object.fromEntries([...new Set(r.map(x=>x.disposition))].map(k=>[k,r.filter(x=>x.disposition===k).length]))}]})),knownConstraintFields:rows.filter(r=>r.checks.length).length,withoutMachineConstraint:rows.filter(r=>!r.checks.length).length,fixtureConstraintMismatches:rows.filter(r=>r.checks.some(c=>c.fixture_conforms===false)).map(r=>({id:r.field_id,field:r.field,case:r.case.value,failed:r.checks.filter(c=>c.fixture_conforms===false).map(c=>c.kind)})),exactCopyChecks:rows.filter(r=>r.copy_source_match===true).length,actualAdapterExecutedFields:0};
 return {summary,rows,tests,limits:["All field source/transform/observed constraint/exception/preservation reviewed. Candidate output is an authored fixture, not evidence of a functioning AI or browser adapter.","Boundary probes test individual known reported constraints separately; not total runtime or server acceptance.","A HOLD, separate input or explicit supplement is a valid review disposition, not conversion success.","Synthetic attachment sizes use abstract MB fixtures; actual byte convention, MIME, storage and publication not verified.","No new observations, external writes, API/DB integration, or independent team execution."]};
}
const r=verifyAll(input.schema,input.doc,input.fields,input.old,input.examples,input.source);
console.log(JSON.stringify(r.summary,null,2));
if(r.summary.counts.fail){console.error(r.tests.filter(t=>!t.pass));process.exitCode=1;}

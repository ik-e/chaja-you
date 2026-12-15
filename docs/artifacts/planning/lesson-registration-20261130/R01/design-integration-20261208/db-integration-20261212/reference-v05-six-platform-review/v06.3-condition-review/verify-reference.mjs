// Static review checks and synthetic cases, not a product executor.
import {readFileSync} from "node:fs";
const load=p=>JSON.parse(readFileSync(new URL(p,import.meta.url),"utf8"));
function verify(schema, oldSchema, dbs, before, candidates, conversion, heldLogo){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),stable=x=>JSON.stringify(x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
 function valid(s,v,root){
  const test=x=>valid(x,v,root),has=k=>v!==null&&typeof v==="object"&&!Array.isArray(v)&&Object.hasOwn(v,k);
  if(s.$ref&&!test(root.$defs[s.$ref.slice(8)]))return false;
  if(Object.hasOwn(s,"const")&&!eq(v,s.const))return false;
  if(s.enum&&!s.enum.some(x=>eq(x,v)))return false;
  const type=k=>({null:v===null,object:v!==null&&typeof v==="object"&&!Array.isArray(v),array:Array.isArray(v),string:typeof v==="string",boolean:typeof v==="boolean",number:typeof v==="number"&&Number.isFinite(v),integer:Number.isInteger(v)})[k];
  if(s.type&&!(Array.isArray(s.type)?s.type:[s.type]).some(type))return false;
  if(s.oneOf&&s.oneOf.filter(test).length!==1)return false;
  if(s.anyOf&&!s.anyOf.some(test))return false;
  if(s.allOf&&!s.allOf.every(test))return false;
  if(s.not&&test(s.not))return false;
  if(s.if){if(test(s.if)&&s.then&&!test(s.then))return false;if(!test(s.if)&&s.else&&!test(s.else))return false}
  if(v!==null&&typeof v==="object"&&!Array.isArray(v)){
   if(s.required&&!s.required.every(has))return false;
   if(s.additionalProperties===false&&Object.keys(v).some(k=>!Object.hasOwn(s.properties??{},k)))return false;
   if(s.properties&&Object.entries(s.properties).some(([k,x])=>has(k)&&!valid(x,v[k],root)))return false;
   if(s.minProperties!==undefined&&Object.keys(v).length<s.minProperties)return false;
   if(s.dependentRequired&&Object.entries(s.dependentRequired).some(([k,ks])=>has(k)&&!ks.every(has)))return false;
  }
  if(Array.isArray(v)){if(s.minItems!==undefined&&v.length<s.minItems)return false;if(s.maxItems!==undefined&&v.length>s.maxItems)return false;if(s.uniqueItems&&new Set(v.map(stable)).size!==v.length)return false;if(s.items&&!v.every(x=>valid(s.items,x,root)))return false;if(s.contains&&!v.some(x=>valid(s.contains,x,root)))return false;}
  if(typeof v==="string"){if(s.minLength!==undefined&&Array.from(v).length<s.minLength)return false;if(s.maxLength!==undefined&&Array.from(v).length>s.maxLength)return false;if(s.pattern&&!new RegExp(s.pattern).test(v))return false;}
  if(typeof v==="number"){if(s.minimum!==undefined&&v<s.minimum)return false;if(s.maximum!==undefined&&v>s.maximum)return false;if(s.exclusiveMinimum!==undefined&&v<=s.exclusiveMinimum)return false;if(s.exclusiveMaximum!==undefined&&v>=s.exclusiveMaximum)return false;}
  return true;
 }
 const checks=[],fixtures=[],errors=[],warnings=[],inventory={},bindKey=(n,u,k,l)=>stable([n,u,k,l]),keyTarget=(x,u)=>stable({page_url:x.page_url??u,locator:x.locator,property:x.property,...(x.attribute?{attribute:x.attribute}:{})});
 function check(label,pass){checks.push({name:label,pass:Boolean(pass)});if(!pass)errors.push(label)}
 function test(label,actual,expected){const pass=eq(actual,expected);fixtures.push({name:label,actual,expected,pass});if(!pass)errors.push(label);}
 const isCount=x=>Number.isSafeInteger(x)&&x>=0;
 function atom(e,snapshot){if(!snapshot||snapshot.status!=="OBSERVED"||snapshot.scopeConfirmed!==true)return "UNKNOWN";const a=snapshot.value;if(e.target.property==="count"&&!isCount(a))return "UNKNOWN";if(["checked","visible","enabled","exists"].includes(e.target.property)&&typeof a!=="boolean")return "UNKNOWN";if(e.target.property==="text"&&typeof a!=="string")return "UNKNOWN";if(e.target.property==="attribute"&&a!==null&&typeof a!=="string")return "UNKNOWN";if(!Object.hasOwn(snapshot,"value"))return "UNKNOWN";return (e.op==="lt"?a<e.expected:e.op==="gte"?a>=e.expected:eq(a,e.expected))?"TRUE":"FALSE"}
 function all(e,snapshots){const states=e.map((x,i)=>atom(x,snapshots[i]));return states.includes("FALSE")?"FALSE":states.includes("UNKNOWN")?"UNKNOWN":"TRUE"}
 function observeChange(e,pre,post,sameScope){if(e.op!=="delta")return atom(e,post);if(!sameScope||!pre||!post||pre.status!=="OBSERVED"||post.status!=="OBSERVED"||pre.scopeConfirmed!==true||post.scopeConfirmed!==true||!isCount(pre.value)||!isCount(post.value))return "UNKNOWN";return post.value-pre.value===e.expected?"TRUE":"FALSE";}
 function compatibility(a){
  const out=[],known=a.value_type,scalar=known?.endsWith("[]")?known.slice(0,-2):known;
  if(Object.hasOwn(a,"value")){
   const v=a.value,match=known==="string"?typeof v==="string":known==="boolean"?typeof v==="boolean":known==="integer"?Number.isSafeInteger(v):known==="number"?typeof v==="number"&&Number.isFinite(v):false;
   if(!match)out.push("FIXED_VALUE_TYPE");
  }
  const seen=new Set();
  for(const c of a.constraints??[]){
   if(seen.has(stable(c)))out.push("DUPLICATE_CONSTRAINT");seen.add(stable(c));
   if(c.when===null)out.push("CONSTRAINT_CONDITION_UNKNOWN");
   const v=c.value;
   for(const z of [v,v?.width,v?.height])if(z&&typeof z==="object"&&typeof z.min==="number"&&typeof z.max==="number"&&z.min>z.max)out.push("MIN_MAX_ORDER");
   if(known!==null){
    if(c.kind.startsWith("string_")&&known!=="string")out.push("STRING_CONSTRAINT_SCOPE");
    if(c.kind==="number_limits"&&!["integer","number"].includes(known))out.push("NUMBER_CONSTRAINT_SCOPE");
    if(c.kind==="array_count"&&!known.endsWith("[]"))out.push("ARRAY_CONSTRAINT_SCOPE");
    if(c.kind.startsWith("file_")&&scalar!=="file")out.push("FILE_CONSTRAINT_SCOPE");
    if(c.kind==="value_choices"&&!["string","integer","number","boolean"].includes(scalar))out.push("CHOICE_CONSTRAINT_SCOPE");
    if(c.kind==="value_choices"&&v.values){for(const ch of v.values){if(!Object.hasOwn(ch,"value"))continue;const z=ch.value;if(!(scalar==="string"?typeof z==="string":scalar==="boolean"?typeof z==="boolean":scalar==="integer"?Number.isSafeInteger(z):scalar==="number"?typeof z==="number"&&Number.isFinite(z):false))out.push("CHOICE_VALUE_TYPE");}}
   }
   if(Object.hasOwn(a,"value")&&!Object.hasOwn(c,"when")){
    const x=a.value;
    if(c.kind==="value_required"&&v===true&&(x===null||(typeof x==="string"&&!x.trim())))out.push("FIXED_VALUE_REQUIRED");
    if(c.kind==="string_length"&&typeof x==="string"&&!v.exclude_html_tags&&((v.min!==undefined&&Array.from(x).length<v.min)||(v.max!==undefined&&Array.from(x).length>v.max)))out.push("FIXED_VALUE_LENGTH");
    if(c.kind==="number_limits"&&typeof x==="number"&&((v.min!==undefined&&x<v.min)||(v.max!==undefined&&x>v.max)))out.push("FIXED_VALUE_RANGE");
    if(c.kind==="string_forbidden"&&typeof x==="string"&&v.values.some(z=>v.match==="prefix"?x.startsWith(z):x.includes(z)))out.push("FIXED_VALUE_FORBIDDEN");
    if(c.kind==="value_choices"&&v.values?.every(z=>Object.hasOwn(z,"value"))&&!v.values.some(z=>eq(z.value,x)))out.push("FIXED_VALUE_CHOICE");
   }
  }
  return [...new Set(out)];
 }
 function domain(conditions,key,url){
  let lower=0,upper=Infinity,equals,hasEqual=false,conflict=false;
  const relevant=conditions.filter(x=>keyTarget(x.target,url)===key);
  for(const x of relevant){if(x.op==="lt")upper=Math.min(upper,x.expected-1);else if(x.op==="gte")lower=Math.max(lower,x.expected);else{if(hasEqual&&!eq(equals,x.expected))conflict=true;equals=x.expected;hasEqual=true;}}
  if(lower>upper||(hasEqual&&relevant.some(x=>x.target.property==="count")&&(!isCount(equals)||equals<lower||equals>upper)))conflict=true;
  return{lower,upper,equals,hasEqual,conflict};
 }
 function contradictory(a,url){return [...new Set(a.map(e=>keyTarget(e.target,url)))].some(k=>domain(a,k,url).conflict);}
 function overlap(a,b,url){return !contradictory([...a,...b],url);}
 const knownAccess=new Set(["LOGIN","SELLER","EXPERT"]);
 const inputKeys=new Set(),boundKeys=new Set();
 let totalInputs=0,totalActions=0,actualChangeCount=0,actualRequires=0,actualWhen=0,actualOps=0,empty=0,emptyWithAccess=0,emptyInbound=0,locatorOnly=0;
 for(const [n,pages] of Object.entries(candidates)){
  check(n+" old standalone schema",valid(oldSchema,before[n],oldSchema));
  check(n+" V06.3 standalone schema subset",valid(schema,pages,schema));
  check(n+" V10 integrated schema subset",valid(dbs.$defs.PlatformReference,pages,dbs));
  check(n+" page URLs unique",new Set(pages.map(p=>p.page_url)).size===pages.length);
  const refs=new Set(pages.flatMap(p=>p.items.flatMap(i=>(i.actions??[]).map(a=>a.to).filter(Boolean))));
  const stats={pages:pages.length,items:0,actions:0,inputs:0,empty:[],locator_only:[],access_pages:0,unknown_types:0,unknown_constraints:0};
  for(const p of pages){
   if(p.access){stats.access_pages++;for(const a of p.access)if(!knownAccess.has(a))warnings.push({n,url:p.page_url,code:"ACCESS_CODE_UNRESOLVED",a});}
   if(!p.items.length){empty++;if(p.access)emptyWithAccess++;if(refs.has(p.page_url))emptyInbound++;stats.empty.push({page_url:p.page_url,has_access:!!p.access,inbound_current_action:refs.has(p.page_url),status:p.access?"ACCESS_ONLY_REVIEW":"URL_INVENTORY_ONLY_ROUTE_NEED_UNRESOLVED"});}
   const locs=new Set();
   for(const i of p.items){
    stats.items++;const k=Object.hasOwn(i.locator,"fixed")?"fixed":"pattern",l=i.locator[k];
    if(locs.has(l))errors.push(n+" duplicate locator "+p.page_url+" "+l);locs.add(l);
    if(k==="pattern"&&!/\{[A-Za-z_][A-Za-z0-9_]*\}/.test(l))errors.push("pattern variable missing "+l);
    if(!i.actions){locatorOnly++;stats.locator_only.push(l);continue;}
    if(contradictory(i.requires??[],p.page_url))errors.push("contradictory item requires "+l);
    for(let j=0;j<i.actions.length;j++){
     const a=i.actions[j],req=[...(i.requires??[]),...(a.requires??[])];stats.actions++;totalActions++;
     if(a.requires)actualRequires++;if(i.requires&&j===0)actualRequires++;
     if(contradictory(req,p.page_url))errors.push("contradictory combined requires "+l);
     for(const c of a.changes??[]){actualChangeCount++;if(c.op)actualOps++;if(c.op==="delta"&&(a.to||a.tab||(c.target.page_url&&c.target.page_url!==p.page_url)))errors.push("delta across page/scope "+l);}
     for(const x of a.requires??[])if(x.op)actualOps++;
     if(a.type==="INPUT"){
      stats.inputs++;totalInputs++;const b=bindKey(n,p.page_url,k,l);
      if(inputKeys.has(b))errors.push("duplicate INPUT binding "+b);inputKeys.add(b);
      if(a.value_type===null)stats.unknown_types++;
      if(a.constraints===null)stats.unknown_constraints++;
      for(const c of a.constraints??[])if(Object.hasOwn(c,"when"))actualWhen++;
      const problems=compatibility(a);for(const problem of problems){if(problem==="CONSTRAINT_CONDITION_UNKNOWN")warnings.push({n,url:p.page_url,l,code:problem});else errors.push(n+" "+l+" "+problem);}
     }
     for(const b of i.actions.slice(0,j)){if(a.type!==b.type||a.key!==b.key||!eq(a.value,b.value)||a.property!==b.property||a.attribute!==b.attribute)continue;
      if(overlap(req,[...(i.requires??[]),...(b.requires??[])],p.page_url))errors.push("ambiguous same-intent action cases "+n+" "+l);}
     if(a.to&&!refs.has(a.to))errors.push("unexpected destination inventory failure");
    }
   }
  }
  inventory[n]=stats;
 }
 for(const r of conversion.rules){const b=r.reference?.binding;if(!b)continue;const k=bindKey(r.platform,b.page_url,b.locator_kind,b.locator);if(boundKeys.has(k)||!inputKeys.has(k))errors.push("bad conversion binding "+r.field_id);boundKeys.add(k);}
 check("all 51 INPUT locators remain one-to-one",totalInputs===51&&boundKeys.size===51&&inputKeys.size===51);
 check("199 conversion rule meanings retained",conversion.rules.length===199);
 check("only one source-scoped CLICK held; all other page/item/action facts unchanged",Object.entries(before).every(([n,ps])=>eq(ps.map(p=>({...p,items:p.items.map(i=>n==="kmong"&&p.page_url===heldLogo.page_url&&i.locator.fixed===heldLogo.locator.fixed?Object.fromEntries(Object.entries(i).filter(([k])=>k!=="actions")):i)})),candidates[n])));
 check("actual row counts and access inventory",empty===37&&emptyWithAccess===3&&emptyInbound===0&&locatorOnly===3&&totalActions===55);
 const t=(locator,property="count")=>({locator,property}),count=t("css=select.price-time-input"),eqCount=x=>({target:count,expected:x}),gte=x=>({target:count,op:"gte",expected:x}),lt=x=>({target:count,op:"lt",expected:x}),delta=x=>({target:count,op:"delta",expected:x}),obs=x=>({status:"OBSERVED",scopeConfirmed:true,value:x}),unknown={status:"UNKNOWN"},url="https://prompie.com/partners/profile/me/service-intro/{service_code}/lesson/add/";
 const countAction={type:"CLICK",requires:[gte(1),lt(9)],changes:[delta(1)]},alertAction={type:"CLICK",requires:[eqCount(9)],changes:[delta(1),{target:t("dialog=alert:레슨 비용은 10개까지 작성 가능합니다","exists"),expected:true}]};
 const act=(a,sc=schema)=>valid(sc.$defs.action,a,sc);
 test("old schema cannot express count range and delta without enumeration",act(countAction,oldSchema),false);
 test("new schema represents ordinary add 1..8",act(countAction),true);
 test("new schema can shape-express observed alert branch (runtime event interpretation HOLD)",act(alertAction),true);
 test("AND count lower boundary 0",all(countAction.requires,[obs(0),obs(0)]),"FALSE");
 test("AND count 1",all(countAction.requires,[obs(1),obs(1)]),"TRUE");
 test("AND count 8",all(countAction.requires,[obs(8),obs(8)]),"TRUE");
 test("9 only matches alert branch",all(countAction.requires,[obs(9),obs(9)]),"FALSE");
 test("alert branch at 9",all(alertAction.requires,[obs(9)]),"TRUE");
 test("10 not an admitted add branch",all(alertAction.requires,[obs(10)]),"FALSE");
 test("count unavailable never treated as zero",all(countAction.requires,[unknown,unknown]),"UNKNOWN");
 test("unverified count scope holds",atom(lt(9),{...obs(1),scopeConfirmed:false}),"UNKNOWN");
 test("observed increase 1→2",observeChange(delta(1),obs(1),obs(2),true),"TRUE");
 test("observed increase 8→9",observeChange(delta(1),obs(8),obs(9),true),"TRUE");
 test("observed 9→10 after safe alert resolution",observeChange(delta(1),obs(9),obs(10),true),"TRUE");
 test("delta missing after state",observeChange(delta(1),obs(9),unknown,true),"UNKNOWN");
 test("delta wrong row scope",observeChange(delta(1),obs(1),obs(2),false),"UNKNOWN");
 test("delta not achieved",observeChange(delta(1),obs(5),obs(5),true),"FALSE");
 test("ordinary and alert cases disjoint",overlap(countAction.requires,alertAction.requires,url),false);
 test("overlapping conditions cannot select exactly one branch",overlap([lt(10)],[eqCount(9)],url),true);
 test("contradictory count bounds",contradictory([gte(10),lt(10)],url),true);
 test("boolean property expected number rejected",act({type:"CLICK",requires:[{target:t("css=#x","checked"),expected:1}]}),false);
 test("count expectation negative rejected",act({type:"CLICK",requires:[eqCount(-1)]}),false);
 test("numeric operator on checked rejected",act({type:"CLICK",requires:[{target:t("css=#x","checked"),op:"lt",expected:1}]}),false);
 test("delta forbidden as precondition",act({type:"CLICK",requires:[delta(1)]}),false);
 test("lt forbidden as postcondition",act({type:"CLICK",changes:[lt(9)]}),false);
 test("zero delta rejected",act({type:"CLICK",changes:[delta(0)]}),false);
 test("delta across URL transition rejected",act({type:"CLICK",to:"https://example.invalid/next",changes:[delta(1)]}),false);
 test("expected false is not unknown",atom({target:t("css=#x","exists"),expected:false},unknown),"UNKNOWN");
 test("known absence is observed false",atom({target:t("css=#x","exists"),expected:false},obs(false)),"TRUE");
 test("known missing HTML attribute returns null",atom({target:{locator:"css=#x",property:"attribute",attribute:"data-id"},expected:null},obs(null)),"TRUE");
 test("unknown HTML attribute not null",atom({target:{locator:"css=#x",property:"attribute",attribute:"data-id"},expected:null},unknown),"UNKNOWN");
 const input=(type,constraints,value,has=false)=>({type:"INPUT",value_type:type,constraints,...(has?{value}:{})});
 test("min > max semantic reject",compatibility(input("string",[{kind:"string_length",value:{min:30,max:10}}])),["MIN_MAX_ORDER"]);
 test("numeric limit on text ambiguous",compatibility(input("string",[{kind:"number_limits",value:{max:30}}])),["NUMBER_CONSTRAINT_SCOPE"]);
 test("array count on scalar rejected",compatibility(input("string",[{kind:"array_count",value:{max:10}}])),["ARRAY_CONSTRAINT_SCOPE"]);
 test("file rule on non-file rejected",compatibility(input("number",[{kind:"file_size",value:{each_max:10,unit:"MB"}}])),["FILE_CONSTRAINT_SCOPE"]);
 test("fixed false fits boolean",compatibility(input("boolean",null,false,true)),[]);
 test("fixed string false not boolean",compatibility(input("boolean",null,"false",true)),["FIXED_VALUE_TYPE"]);
 test("fixed value outside length",compatibility(input("string",[{kind:"string_length",value:{min:10}}],"a",true)),["FIXED_VALUE_LENGTH"]);
 test("choice wire type mismatch",compatibility(input("integer",[{kind:"value_choices",value:{values:[{label:"one",value:"1"}]}}])),["CHOICE_VALUE_TYPE"]);
 test("unknown type with partial choices not falsely invalid",compatibility(input(null,[{kind:"value_choices",value:{values:[{label:"A"}]}}])),[]);
 test("unknown conditional constraint held",compatibility(input("string",[{kind:"value_required",value:true,when:null}])),["CONSTRAINT_CONDITION_UNKNOWN"]);
 test("READ cannot have effect",act({type:"READ",property:"text",effect:{operation:"CREATE",target:"draft"}}),false);
 test("actual external effect still representable only as expected kind",act({type:"CLICK",effect:{operation:"CREATE",target:"draft"}}),true);
 test("INPUT can have effect (auto submit)",act({...input("boolean",null),effect:{operation:"UPDATE",target:"service connection"}}),true);
 const oldIn=Object.values(before).flatMap(x=>x).flatMap(x=>x.items).flatMap(x=>x.actions??[]).filter(x=>x.type==="INPUT").length;
 check("input shape inventory preserved",oldIn===51&&totalInputs===51);
 return {status:errors.length?"FAILED":"PASS_STATIC_AND_SEMANTIC_FIXTURES_ONLY",checks,fixtures,errors,warnings,inventory,totals:{pages:Object.values(inventory).reduce((a,b)=>a+b.pages,0),items:Object.values(inventory).reduce((a,b)=>a+b.items,0),actions:totalActions,inputs:totalInputs,locator_only:locatorOnly,empty_pages:empty,empty_pages_access_only:emptyWithAccess,empty_pages_without_access_or_current_inbound:empty-emptyWithAccess,empty_pages_current_inbound:emptyInbound,condition_scopes:actualRequires,constraint_when:actualWhen,change_expectations:actualChangeCount,nondefault_op_in_actual_candidates:actualOps,conversion_bindings:boundKeys.size,shape_and_inventory_checks:checks.length,semantic_fixtures:fixtures.length}};
}
const names=["kmong","soomgo","prompie","mule","hiphopplaya","hiphople","taling"];
const oldSchema=load("../v06.2-source-recheck/reference.v06.2.schema.json");
const schema=load("./reference.v06.3.schema.json");
const dbs=load("../../db-review-v10/json-values.schema.json");
const conv=load("../../db-review-v10/conversion-rules.json");
const before=Object.fromEntries(names.map(n=>[n,load("../v06.2-source-recheck/"+n+".candidate.json")]));
const after=Object.fromEntries(names.map(n=>[n,load("./"+n+".candidate.json")]));
const result=verify(schema,oldSchema,dbs,before,after,conv,load("./semantic-validation.json").held_logo);
console.log(JSON.stringify(result,null,2));
if(result.errors.length)process.exitCode=1;

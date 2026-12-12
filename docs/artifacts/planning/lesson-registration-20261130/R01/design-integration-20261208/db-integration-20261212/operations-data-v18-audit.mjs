// Reproduce V18 from V17; run from its directory with Node.js.
import fs from 'node:fs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
function validate(s,x,d){
 if(s===true)return true;if(s===false)return false;if(!s||typeof s!=="object")throw Error("invalid schema");
 const obj=x!==null&&typeof x==="object"&&!Array.isArray(x),has=k=>Object.hasOwn(x??{},k);
 const stable=z=>z===null||typeof z!=="object"?JSON.stringify(z):Array.isArray(z)?"["+z.map(stable).join(",")+"]":"{"+Object.keys(z).sort().map(k=>JSON.stringify(k)+":"+stable(z[k])).join(",")+"}";
 if(s.$ref&&!validate(d[s.$ref.split("/").pop()],x,d))return false;
 const types={object:obj,array:Array.isArray(x),string:typeof x==="string",boolean:typeof x==="boolean",number:typeof x==="number"&&Number.isFinite(x),integer:Number.isInteger(x),null:x===null};
 if(s.type&&!(Array.isArray(s.type)?s.type:[s.type]).some(t=>types[t]))return false;
 if("const"in s&&stable(x)!==stable(s.const))return false;
 if(s.enum&&!s.enum.some(y=>stable(x)===stable(y)))return false;
 if(typeof x==="number"&&((s.minimum!==undefined&&x<s.minimum)||(s.maximum!==undefined&&x>s.maximum)||(s.exclusiveMinimum!==undefined&&x<=s.exclusiveMinimum)||(s.exclusiveMaximum!==undefined&&x>=s.exclusiveMaximum)||(s.multipleOf!==undefined&&x%s.multipleOf!==0)))return false;
 if(typeof x==="string"&&((s.minLength!==undefined&&[...x].length<s.minLength)||(s.maxLength!==undefined&&[...x].length>s.maxLength)||(s.pattern&&!new RegExp(s.pattern,"u").test(x))))return false;
 if(obj){if(s.required?.some(k=>!has(k)))return false;if(s.minProperties!==undefined&&Object.keys(x).length<s.minProperties||s.maxProperties!==undefined&&Object.keys(x).length>s.maxProperties)return false;
 for(const [k,y] of Object.entries(x)){if(s.properties&&Object.hasOwn(s.properties,k)){if(!validate(s.properties[k],y,d))return false;}else if(s.additionalProperties!==undefined&&!validate(s.additionalProperties,y,d))return false;}}
 if(Array.isArray(x)){if(s.minItems!==undefined&&x.length<s.minItems||s.maxItems!==undefined&&x.length>s.maxItems)return false;if(s.uniqueItems&&new Set(x.map(stable)).size!==x.length)return false;if(s.items&&x.some(y=>!validate(s.items,y,d)))return false;if(s.contains){const count=x.filter(y=>validate(s.contains,y,d)).length;if(count<(s.minContains??1)||s.maxContains!==undefined&&count>s.maxContains)return false;}}
 if(s.allOf&&!s.allOf.every(y=>validate(y,x,d)))return false;if(s.anyOf&&!s.anyOf.some(y=>validate(y,x,d)))return false;if(s.oneOf&&s.oneOf.filter(y=>validate(y,x,d)).length!==1)return false;if(s.not&&validate(s.not,x,d))return false;if(s.if&&validate(s.if,x,d)&&s.then&&!validate(s.then,x,d))return false;if(s.if&&!validate(s.if,x,d)&&s.else&&!validate(s.else,x,d))return false;
 return true;
}
function build(old){
 const v=JSON.parse(JSON.stringify(old)),d=v.schema_registry.$defs;
 const relaxed={DISPOSE_MATERIAL:["lesson_id","url"],DISPOSE_AUTH:["resource_ref"],SYNC_APPLIED_LESSON:["lesson_id"],UPDATE_PLATFORM_REFERENCE:["platform_id","review_ref"]};
 for(const [a,keys] of Object.entries(relaxed))d["TASK_"+a].required=d["TASK_"+a].required.filter(k=>!keys.includes(k));
 d.TASK_EXTRACT_LESSON.properties.plan_ref={type:"string",minLength:1,pattern:"\\S",description:"Exact immutable non-bearer selected plan locator, only if not recoverable from pinned binding and prior references."};
 const refNames=new Set(["reauth_ref","runtime_ref","resource_ref","source_ref","scope_key","review_ref","plan_ref"]);
 for(const k of Object.values(v.schema_dispatch.TASK))for(const b of d[k].oneOf??[d[k]])for(const [n,p] of Object.entries(b.properties??{})){
  if(["lessons_version","platforms_version"].includes(n))p.maximum=2147483647;
  if(["goal_index","prior_projection_ref_index"].includes(n))p.maximum=9007199254740991;
  if(refNames.has(n))p.pattern="\\S";
  if(n==="resource_refs")p.items.pattern="\\S";
 }
 const req=(required,context,conditional={})=>({required,context,conditional});
 const rules={
 CREATE_ACCOUNT:req([],"Exact approved onboarding; restricted pre-account owner."),
 UPDATE_SETTINGS:req([],"Exact request, actual settings change and current authority."),
 DELETE_ACCOUNT:req(["reauth_ref"],"Exact current purpose-bound reauthentication response or immutable non-bearer proof."),
 RESTORE_ACCOUNT:req(["reauth_ref"],"Fresh post-retirement reauthentication, not old activation evidence."),
 SAVE_DRAFT:req([],"Exact saved input and stage refs when needed; recoverable durable source if async."),
 CONFIRM_LESSON:req([],"Exact reviewed saved input and stage refs when needed."),
 DELETE_DRAFT:req([],"Exact requested copy and lifecycle."),
 DELETE_LESSON:req([],"Exact internal lesson; no implied external deletion."),
 SAVE_MATERIAL:req(["reserved_url"],"Exact new immutable URL reserved and durably recorded or referenced before file write; verify owner, lesson and upload."),
 REMOVE_MATERIAL:req([],"Exact actual removal request and staged basis if needed; protected references checked."),
 DISPOSE_MATERIAL:req(["lesson_id","url"],"Unique cleanup basis may supply both; otherwise select exact resource. Recheck protection/fence; H04 retained."),
 EXTRACT_LESSON:req(["lessons_version","method","plan"],"Exact schema and actual selected immutable plan before work. Plan includes method/pipeline and AI provider/model/prompt. plan_ref only when binding or prior source cannot reconstruct it. No hidden reasoning, secrets or raw prompts. Digest is not async content. V05 adoption pending."),
 AUTHENTICATE_EXTERNAL:req(["runtime_ref"],"Exact isolated runtime reservation before creation; restore source is separate old resource and current retained grant.",{restore:["resource_ref"]}),
 TERMINATE_AUTHORITY:req(["resource_refs"],"Exact authority decisions and resource incarnations. Explicit proved no-resource branch can omit resource list. effective_at only distinct real predetermined input, not completion timestamp; no broad termination."),
 DISPOSE_AUTH:req(["resource_ref"],"Exact old resource incarnation, unique cleanup basis preferred. Do not confuse new runtime and preserved source; protect/fence."),
 CONVERT_PLATFORM_INPUT:req(["goal_index","lessons_version","platforms_version","source_ref"],"Actual selected goal, immutable exact source and schemas before conversion. Mutable latest/digest alone insufficient."),
 CREATE_EXTERNAL:req(["goal_index","execution_claim","platforms_version","lessons_version","scope_key"],"Claim-bearing only: exact approval/goal/input, canonical external scope, current authority, pinned rules, atomic durable claim before handoff; prior head if applicable."),
 UPDATE_EXTERNAL:req(["goal_index","execution_claim","platforms_version","scope_key"],"As CREATE, exact existing target and relation/anchor.",{reflect:["lessons_version"]}),
 DELETE_EXTERNAL:req(["goal_index","execution_claim","platforms_version","scope_key"],"As CREATE, exact existing target/delete rule/effects and relation.",{reflect:["lessons_version"]}),
 READ_EXTERNAL:req(["platforms_version","identity"],"Exact verified external identity and query scope, head if linked. Derive identity from current authorized prior END when possible."),
 VERIFY_EXTERNAL:req(["platforms_version"],"Exact original attempt, current read authority and actually used completion rule; never resend."),
 SYNC_APPLIED_LESSON:req(["lesson_id","lessons_version"],"One exact relation, qualified observation, exact prior head/anchor if existing; no external effect."),
 MONITOR_PLATFORM_REFERENCE:req(["platform_id","platforms_version"],"Explicit platform and exact baseline; system/global task need not have request."),
 UPDATE_PLATFORM_REFERENCE:req(["platform_id","platforms_version","review_ref"],"Exact reviewed candidate, platform and current baseline; baseline stays physically required for existing END derivation. Observation alone is not review."),
 PRESERVE_AUTH:req(["resource_ref","location"],"Exact destination reservation and authorized actual placement before write. LOCAL HOLD.")
 };
 for(const r of v.binding.service_inventory.rows.filter(r=>r.type==="TASK")){
  const a=r.action,s=d[r.schema];r.data_fields=Object.keys(s.properties??s.oneOf[0].properties);r.index_paths=r.data_fields.filter(k=>k.endsWith("_ref_index"));r.task_projection_override="V18#/schema_registry/$defs/"+r.schema;r.start_requirements=rules[a];if(relaxed[a])r.omit_when_unique=relaxed[a];
 }
 v.id="operations-data-v18";v.status="TASK_REVIEW_CANDIDATE_NOT_DEPLOYED";
 v.task_revision={base:"operations-data-v17.json",source_revision:"0bcc906f89a24858100a109f3d139b4a0796624b",scope:"TASK only; 25 actions, 8 columns, API/END/error schemas and prior HOLDs preserved",relaxed_required:relaxed,field_addition:{EXTRACT_LESSON:"plan_ref, optional exact immutable locator"},rules,integer_bounds:{versions:2147483647,indices:9007199254740991},projection:"Omit the six relaxed fields only when one exact role-bound immutable source yields the same actual value. Else store necessary actual selector with evidence or stop. Contradictions or ambiguous source block; no current mutable-state reconstruction. Explicit SQL claim keys, baseline and other mandatory shape pins retained. Resolve omitted values for all downstream consumers before activation.",phases:{EARLY_EXIT:"Actual started, claimless non-effect branch with actual failed/unknown precondition; record only known facts, no fabricated TASK or handoff. A claim-bearing attempt that fails after claim retains the original immutable TASK and actual END; never demote/promote it.",READY:"Before actual conversion, query, internal write or external effect; reconstruct required exact facts, verify current authority/scope, durability, actual reservation/claim and source versions. Readiness is a contextual writer gate, not stored phase or proof of effect."},model_limits:"Synthetic trusted resolver/authorization/atomic-claim facts only; real writer/resolver, DB locking, API binding, live execution and independent proof remain."};
 v.precedence+=" V18 supersedes TASK shapes/projection and conditional start requirements only. END, API, physical and all historical versions/holds unchanged.";
 v.base_service_guards.push("V18 task_revision requires pre-work reconstruction, actual role/owner/scope/current authority and durable input/claim/reservation. Optional fields are not authority to act. Omission allowed only by exact immutable source. Historical readers unchanged; no fabricated events.");
 v.changes.push({id:"O18-01",definition:"TASK projection",before:"Six required fields despite reference-first policy",after:"Conditional exact reconstruction, retain direct baseline/claim keys"},{id:"O18-02",definition:"TASK context",after:"25 action-specific pre-work requirements, exact sources, real early failure"},{id:"O18-03",definition:"EXTRACT_LESSON",after:"Conditional plan_ref if immutable binding cannot recover actual selected plan"},{id:"O18-04",definition:"TASK scalar bounds",after:"PG INTEGER versions, safe indices, nonblank refs"});
 v.remaining.push("V18 real resolver/producer/consumer binding, atomic writer gates, all affected END reader reconstruction, PostgreSQL/concurrency and independent verification pending.");
 return v;
}
function audit(old,v,fixtures,v16,sql,validate){
 const d=v.schema_registry.$defs,stable=x=>x===undefined?"undefined":x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(stable).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}",eq=(a,b)=>stable(a)===stable(b),own=(o,k)=>Object.hasOwn(o??{},k),cases=[];
 const test=(id,actual,expected=true,kind="CONTEXT_MODEL")=>cases.push({id,kind,actual,expected,pass:eq(actual,expected)});
 const shape=(a,x,t="TASK")=>validate(d[v.schema_dispatch[t][a]],x,d),actions=Object.keys(v.schema_dispatch.TASK),mutations=["CREATE_EXTERNAL","UPDATE_EXTERNAL","DELETE_EXTERNAL"],relaxed=v.task_revision.relaxed_required,rules=v.task_revision.rules;
 const shapeFields=a=>d["TASK_"+a].properties??d["TASK_"+a].oneOf[0].properties;
 for(const k of ["physical","schema_dispatch","task_meta","error_catalog","retained_exceptions","success_derivation_and_guard","cross_table_guards","context_guard_update"])test("unchanged "+k,eq(v[k],old[k]),true,"SOURCE");
 test("all END/shared defs unchanged",Object.entries(old.schema_registry.$defs).filter(([k])=>!k.startsWith("TASK_")).every(([k,s])=>eq(s,d[k])),true,"SOURCE");
 test("API bindings unchanged",eq(Object.fromEntries(Object.entries(v.binding).filter(([k])=>k!=="service_inventory")),Object.fromEntries(Object.entries(old.binding).filter(([k])=>k!=="service_inventory"))),true,"SOURCE");
 test("END inventory unchanged",eq(v.binding.service_inventory.rows.filter(x=>x.type==="END"),old.binding.service_inventory.rows.filter(x=>x.type==="END")),true,"SOURCE");
 test("all 25 task rules",Object.keys(rules).sort(),actions.slice().sort(),"SOURCE");
 test("exact six relaxed requirements",Object.values(relaxed).flat().length,6,"SOURCE");
 test("baseline required for END derivation",d.TASK_UPDATE_PLATFORM_REFERENCE.required,["platforms_version"],"SOURCE");
 test("claim SQL and schema keys preserved",sql.includes("uq_external_claim_goal")&&sql.includes("ix_external_claim_scope")&&mutations.every(a=>d["TASK_"+a].oneOf[1].required.includes("goal_index")&&d["TASK_"+a].oneOf[1].required.includes("scope_key")&&d["TASK_"+a].oneOf[1].required.includes("platforms_version")),true,"SOURCE");
 test("inventory matches shape",v.binding.service_inventory.rows.filter(x=>x.type==="TASK").every(r=>eq(r.data_fields.slice().sort(),Object.keys(shapeFields(r.action)).sort())),true,"SOURCE");
 for(const z of fixtures){const x=JSON.parse(JSON.stringify(z.payload));if(z.type==="END"&&x.outcome==="SUCCESS"){const m=v16.replace_success_metadata[z.action];for(const k of m?.success_removed??[])delete x.result[k];if(x.result&&Object.keys(x.result).length===0&&m?.success_result_optional)delete x.result;if(z.action==="SYNC_APPLIED_LESSON")x.result.reflected_fields=["/lesson/title"];}test("historical normal "+z.type+" "+z.action,shape(z.action,x,z.type),true,"SHAPE");}
 const nonblank=x=>typeof x==="string"&&/\S/.test(x),pos=x=>Number.isSafeInteger(x)&&x>0&&x<=2147483647,idx=x=>Number.isSafeInteger(x)&&x>=0;
 const uuid=x=>typeof x==="string"&&/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(x),url=x=>typeof x==="string"&&/^https:\/\/[^\/?#@\s]+(?:[/?][^\s#]*)?$/.test(x),arr=x=>Array.isArray(x)&&x.length>0&&x.every(nonblank)&&new Set(x).size===x.length;
 function dateTime(s){const m=typeof s==="string"&&s.match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(?:Z|[+-](\d{2}):(\d{2}))$/);if(!m)return false;const [y,mo,day,h,mi,se,oh=0,om=0]=m.slice(1).map(x=>x===undefined?0:Number(x));const leap=y%4===0&&(y%100!==0||y%400===0);return y>=1&&mo>=1&&mo<=12&&day>=1&&day<=[31,leap?29:28,31,30,31,30,31,31,30,31,30,31][mo-1]&&h<=23&&mi<=59&&se<=59&&oh<=23&&om<=59;}
 const planOK=p=>p&&["AI","DETERMINISTIC"].includes(p.method)&&nonblank(p.pipeline_ref)&&(p.method==="DETERMINISTIC"||[p.provider,p.model_ref,p.prompt_ref].every(nonblank));
 // Inputs here are trusted synthetic resolver facts, not caller-supplied authority.
 function resolve(k,data,c){const p=c.proof?.[k];if(p&&(p.conflict||!p.exact||!p.immutable||!p.authorized))return {ok:false};if(own(data,k)&&p&&!eq(data[k],p.value))return {ok:false};return {ok:true,value:own(data,k)?data[k]:p?.value};}
 function guard(a,data,c){
  if(!shape(a,data)||!c.started||!c.refsValid||!c.scopeValid||!c.nonSecret)return false;
  const fields=shapeFields(a),vals={};
  for(const [k,s] of Object.entries(fields)){const r=resolve(k,data,c);if(!r.ok)return false;vals[k]=r.value;
   // claim has a different const in each shape branch; direct shape already validates it.
   if(r.value!==undefined&&k!=="execution_claim"&&!validate(s,r.value,d))return false;
   if(r.value!==undefined&&(!own(c.actual,k)||!eq(r.value,c.actual[k])))return false;
  }
  if(vals.identity!==undefined&&!nonblank(vals.identity.external_account_id))return false;
  if(vals.effective_at!==undefined&&(!c.effectiveInput||!c.effectiveExact||!dateTime(vals.effective_at)))return false;
  if(vals.goal_index!==undefined&&(!idx(vals.goal_index)||vals.goal_index>=c.goalCount||!c.goalExact))return false;
  if(vals.prior_projection_ref_index!==undefined&&(!idx(vals.prior_projection_ref_index)||vals.prior_projection_ref_index>=c.refCount||!c.headExact))return false;
  if(c.phase==="EARLY_EXIT")return c.earlyActual===true&&c.handoff!==true&&c.claimCommitted!==true&&data.execution_claim!==true;
  if(c.phase!=="READY"||!c.authorized||!c.pinsExact||!c.durableTask||!c.sourceReady||c.async&&!c.durableInput)return false;
  if(c.headRequired&&(!c.headExact||!(vals.prior_projection_ref_index!==undefined||c.headResolved===true)))return false;
  if(mutations.includes(a)&&data.execution_claim!==true)return false;
  const needed=[...rules[a].required,...(c.restore?rules[a].conditional.restore??[]:[]),...(c.reflect?rules[a].conditional.reflect??[]:[])];
  for(const k of needed){
   if(k==="plan"){if(!c.planExact||!c.planImmutable||!c.planAuthorized||!planOK(c.plan)||vals.method!==c.plan.method||!(c.planFromBinding===true||nonblank(vals.plan_ref)&&vals.plan_ref===c.actual.plan_ref))return false;continue;}
   if(k==="resource_refs"&&c.noResourcesExact===true){if(vals[k]!==undefined)return false;continue;}
   const x=vals[k];if(x===undefined||x===null||!own(c.actual,k)||!eq(x,c.actual[k]))return false;
   if(["platforms_version","lessons_version"].includes(k)&&!pos(x)||k==="lesson_id"&&!uuid(x)||k==="platform_id"&&(!idx(x)||x<1)||["reserved_url","url"].includes(k)&&!url(x)||["reauth_ref","runtime_ref","resource_ref","source_ref","review_ref","scope_key"].includes(k)&&!nonblank(x)||k==="resource_refs"&&!arr(x))return false;
  }
  if(a==="SAVE_MATERIAL"&&!c.reservationDurable)return false;
  if(a==="AUTHENTICATE_EXTERNAL"&&(!c.reservationDurable||c.restore&&(!c.restoreAuthorized||vals.runtime_ref===vals.resource_ref)))return false;
  if(a==="PRESERVE_AUTH"&&(!c.reservationDurable||!c.retentionApproved||!c.locationActive))return false;
  if(["DISPOSE_MATERIAL","DISPOSE_AUTH"].includes(a)&&(!c.cleanupEligible||!c.exclusiveFence))return false;
  if(a==="TERMINATE_AUTHORITY"&&!c.exactDecisions)return false;
  if(a==="CONVERT_PLATFORM_INPUT"&&!c.immutableSource)return false;
  if(a==="EXTRACT_LESSON"&&!c.exactLiveOrImmutableSource)return false;
  if(a==="READ_EXTERNAL"&&!c.readScopeExact)return false;
  if(a==="VERIFY_EXTERNAL"&&(!c.originalAttemptExact||!c.readOnly))return false;
  if(a==="SYNC_APPLIED_LESSON"&&(!c.oneRelation||!c.observationQualified||!c.anchorExact))return false;
  if(a==="UPDATE_PLATFORM_REFERENCE"&&(!c.reviewApproved||!c.baselineCurrent))return false;
  if(mutations.includes(a)&&(!c.claimCommitted||!c.claimAtomic||!c.approvalExact||!c.goalExact||!c.scopeCanonical||c.blockingOtherClaim||!c.currentAuthority))return false;
  return true;
 }
 function project(a,x,c){if(!guard(a,x,c))return null;const out={...x};for(const k of relaxed[a]??[]){const p=c.proof?.[k];if(own(out,k)&&p?.exact&&p.immutable&&p.authorized&&!p.conflict&&eq(out[k],p.value))delete out[k];}return guard(a,out,c)?out:null;}
 const proof=value=>({value,exact:true,immutable:true,authorized:true}),id="550e8400-e29b-41d4-a716-446655440000",asset="https://example.invalid/item/101",plan={method:"AI",pipeline_ref:"pipeline-v1",provider:"provider",model_ref:"model-v1",prompt_ref:"prompt-v1"},ident={platform_id:1,environment:"SERVER",external_account_id:"external-a"};
 function ctx(actual={},extra={}){return {started:true,refsValid:true,scopeValid:true,nonSecret:true,pinsExact:true,authorized:true,phase:"READY",proof:{},goalCount:1,refCount:0,headRequired:false,restore:false,reflect:false,async:false,durableTask:true,sourceReady:true,durableInput:true,goalExact:true,actual,...extra};}
 const samples={
 CREATE_ACCOUNT:[{},ctx()],UPDATE_SETTINGS:[{},ctx()],
 DELETE_ACCOUNT:[{},ctx({reauth_ref:"reauth-new"},{proof:{reauth_ref:proof("reauth-new")}})],
 RESTORE_ACCOUNT:[{reauth_ref:"reauth-new"},ctx({reauth_ref:"reauth-new"})],
 SAVE_DRAFT:[{},ctx()],CONFIRM_LESSON:[{},ctx()],DELETE_DRAFT:[{},ctx()],DELETE_LESSON:[{},ctx()],
 SAVE_MATERIAL:[{reserved_url:asset},ctx({reserved_url:asset},{reservationDurable:true})],REMOVE_MATERIAL:[{},ctx()],
 DISPOSE_MATERIAL:[{},ctx({lesson_id:id,url:asset},{proof:{lesson_id:proof(id),url:proof(asset)},cleanupEligible:true,exclusiveFence:true})],
 EXTRACT_LESSON:[{lessons_version:1,method:"AI"},ctx({lessons_version:1,method:"AI"},{plan,planExact:true,planImmutable:true,planAuthorized:true,planFromBinding:true,exactLiveOrImmutableSource:true})],
 AUTHENTICATE_EXTERNAL:[{runtime_ref:"runtime-new"},ctx({runtime_ref:"runtime-new"},{reservationDurable:true})],
 TERMINATE_AUTHORITY:[{resource_refs:["old-a"]},ctx({resource_refs:["old-a"]},{exactDecisions:true})],
 DISPOSE_AUTH:[{},ctx({resource_ref:"old-a"},{proof:{resource_ref:proof("old-a")},cleanupEligible:true,exclusiveFence:true})],
 CONVERT_PLATFORM_INPUT:[{goal_index:0,lessons_version:1,platforms_version:1,source_ref:"snapshot-a"},ctx({goal_index:0,lessons_version:1,platforms_version:1,source_ref:"snapshot-a"},{immutableSource:true})],
 READ_EXTERNAL:[{platforms_version:1},ctx({platforms_version:1,identity:ident},{proof:{identity:proof(ident)},readScopeExact:true})],
 VERIFY_EXTERNAL:[{platforms_version:1},ctx({platforms_version:1},{originalAttemptExact:true,readOnly:true})],
 SYNC_APPLIED_LESSON:[{lessons_version:1},ctx({lesson_id:id,lessons_version:1},{proof:{lesson_id:proof(id)},oneRelation:true,observationQualified:true,anchorExact:true})],
 MONITOR_PLATFORM_REFERENCE:[{platform_id:1,platforms_version:1},ctx({platform_id:1,platforms_version:1})],
 UPDATE_PLATFORM_REFERENCE:[{platforms_version:1},ctx({platform_id:1,platforms_version:1,review_ref:"review-1"},{proof:{platform_id:proof(1),review_ref:proof("review-1")},reviewApproved:true,baselineCurrent:true})],
 PRESERVE_AUTH:[{resource_ref:"reserve-new"},ctx({resource_ref:"reserve-new",location:"SERVER"},{proof:{location:proof("SERVER")},reservationDurable:true,retentionApproved:true,locationActive:true})]};
 for(const a of mutations){const x={goal_index:0,platforms_version:1,lessons_version:1,scope_key:"canonical-scope",execution_claim:true};samples[a]=[x,ctx({...x},{claimCommitted:true,claimAtomic:true,approvalExact:true,scopeCanonical:true,currentAuthority:true})];}
 for(const a of actions){const [x,c]=samples[a];test(a+" normal ready",guard(a,x,c));test(a+" wrong owner or scope",guard(a,x,{...c,scopeValid:false}),false);test(a+" no durable task",guard(a,x,{...c,durableTask:false}),false);}
 for(const a of Object.keys(relaxed)){const [x,c]=samples[a];const expanded={...x,...Object.fromEntries(relaxed[a].map(k=>[k,c.actual[k]]))};
  test(a+" V17 rejected omitted duplicates",validate(old.schema_registry.$defs["TASK_"+a],x,old.schema_registry.$defs),false,"COUNTEREXAMPLE");
  test(a+" V18 minimal shape",shape(a,x),true,"SHAPE");test(a+" projection removes duplicates",project(a,expanded,c),x);test(a+" missing evidence",guard(a,x,{...c,proof:{}}),false);
  test(a+" conflicting evidence",guard(a,x,{...c,proof:{...c.proof,[relaxed[a][0]]:{...proof(c.actual[relaxed[a][0]]),conflict:true}}}),false);
  test(a+" mutable proof",guard(a,x,{...c,proof:{...c.proof,[relaxed[a][0]]:{...proof(c.actual[relaxed[a][0]]),immutable:false}}}),false);
  test(a+" actual explicit values still work",guard(a,expanded,{...c,proof:{}}),true);
 }
 const run=(a,x,extra={},expected=false,label="")=>test(a+" "+label,guard(a,x,{...samples[a][1],...extra}),expected);
 for(const a of ["SAVE_MATERIAL","AUTHENTICATE_EXTERNAL","PRESERVE_AUTH","EXTRACT_LESSON","CONVERT_PLATFORM_INPUT","READ_EXTERNAL","VERIFY_EXTERNAL"]){const x=a==="CONVERT_PLATFORM_INPUT"?{goal_index:0}:{};run(a,x,{phase:"EARLY_EXIT",earlyActual:true,claimCommitted:false,handoff:false},true,"actual early exit allowed");run(a,x,{},false,"missing required readiness evidence");}
 run("SAVE_MATERIAL",{reserved_url:asset},{reservationDurable:false},false,"reservation not committed");run("SAVE_MATERIAL",{reserved_url:"https://example.invalid/wrong"},{},false,"wrong URL");run("SAVE_MATERIAL",{},{proof:{reserved_url:proof(asset)}},true,"exact prior reservation");
 run("AUTHENTICATE_EXTERNAL",{runtime_ref:"runtime-new",resource_ref:"old-a"},{restore:true,restoreAuthorized:true,actual:{runtime_ref:"runtime-new",resource_ref:"old-a"}},true,"distinct restore resource");
 run("AUTHENTICATE_EXTERNAL",{runtime_ref:"runtime-new",resource_ref:"runtime-new"},{restore:true,restoreAuthorized:true,actual:{runtime_ref:"runtime-new",resource_ref:"runtime-new"}},false,"restore source equals runtime");
 run("AUTHENTICATE_EXTERNAL",{runtime_ref:"runtime-new"},{restore:true,restoreAuthorized:true},false,"missing restore source");
 run("PRESERVE_AUTH",{resource_ref:"reserve-new"},{locationActive:false},false,"inactive location");
 const effective="2026-12-12T00:00:00Z",term={resource_refs:["old-a"],effective_at:effective};
 run("TERMINATE_AUTHORITY",term,{actual:term},false,"invented time");run("TERMINATE_AUTHORITY",term,{actual:term,effectiveInput:true,effectiveExact:true},true,"confirmed predetermined time");
 const invalidTime={...term,effective_at:"2026-02-30T00:00:00Z"};run("TERMINATE_AUTHORITY",invalidTime,{actual:invalidTime,effectiveInput:true,effectiveExact:true},false,"invalid calendar time");
 run("TERMINATE_AUTHORITY",{},{actual:{},noResourcesExact:true},true,"proved empty resource set");run("TERMINATE_AUTHORITY",{},{},false,"missing exact resources");
 run("EXTRACT_LESSON",{lessons_version:1,method:"AI"},{planFromBinding:false},false,"dynamic plan missing reference");
 const pinned={lessons_version:1,method:"AI",plan_ref:"plan-v1"};run("EXTRACT_LESSON",pinned,{planFromBinding:false,actual:pinned},true,"actual immutable plan pin");run("EXTRACT_LESSON",pinned,{actual:{lessons_version:1,method:"AI"}},false,"unverified plan reference");
 run("EXTRACT_LESSON",samples.EXTRACT_LESSON[0],{plan:{...plan,prompt_ref:undefined}},false,"missing prompt pin");run("EXTRACT_LESSON",samples.EXTRACT_LESSON[0],{planImmutable:false},false,"mutable plan");
 run("CONVERT_PLATFORM_INPUT",samples.CONVERT_PLATFORM_INPUT[0],{immutableSource:false},false,"mutable latest");run("CONVERT_PLATFORM_INPUT",{...samples.CONVERT_PLATFORM_INPUT[0],source_ref:"digest-only"},{},false,"digest not source");
 run("CONVERT_PLATFORM_INPUT",{...samples.CONVERT_PLATFORM_INPUT[0],goal_index:1},{},false,"goal out of bounds");run("SAVE_DRAFT",{},{async:true,durableInput:false},false,"async source not recoverable");
 run("VERIFY_EXTERNAL",samples.VERIFY_EXTERNAL[0],{originalAttemptExact:false},false,"wrong original attempt");run("VERIFY_EXTERNAL",samples.VERIFY_EXTERNAL[0],{readOnly:false},false,"never resend");
 run("SYNC_APPLIED_LESSON",samples.SYNC_APPLIED_LESSON[0],{oneRelation:false},false,"ambiguous relation");run("SYNC_APPLIED_LESSON",samples.SYNC_APPLIED_LESSON[0],{headRequired:true,headExact:false},false,"stale head");run("SYNC_APPLIED_LESSON",samples.SYNC_APPLIED_LESSON[0],{headRequired:true,headExact:true,headResolved:true},true,"exact head by role");
 run("UPDATE_PLATFORM_REFERENCE",samples.UPDATE_PLATFORM_REFERENCE[0],{reviewApproved:false},false,"observation not approval");run("UPDATE_PLATFORM_REFERENCE",samples.UPDATE_PLATFORM_REFERENCE[0],{baselineCurrent:false},false,"stale baseline");
 for(const a of mutations){const [x,c]=samples[a],claimless={goal_index:0,execution_claim:false};
  run(a,claimless,{actual:claimless,phase:"EARLY_EXIT",earlyActual:true,claimCommitted:false,handoff:false},true,"actual claimless exit");run(a,claimless,{actual:claimless,phase:"EARLY_EXIT",earlyActual:true,claimCommitted:false,handoff:true},false,"claimless handoff prohibited");
  run(a,claimless,{actual:claimless,claimCommitted:false},false,"claimless ready prohibited");run(a,x,{claimAtomic:false},false,"not atomic");run(a,x,{blockingOtherClaim:true},false,"other unresolved claim");run(a,x,{approvalExact:false},false,"wrong approval");run(a,x,{currentAuthority:false},false,"revoked authority");run(a,{...x,scope_key:"wrong"},{},false,"wrong scope");
  run(a,{...x,prior_projection_ref_index:99},{refCount:2,headExact:true,actual:{...c.actual,prior_projection_ref_index:99}},false,"bad ref index");
  run(a,{...x,prior_projection_ref_index:1},{refCount:2,headExact:true,headRequired:true,actual:{...c.actual,prior_projection_ref_index:1}},true,"exact prior head index");
 }
 test("max PG integer",shape("MONITOR_PLATFORM_REFERENCE",{platform_id:1,platforms_version:2147483647}),true,"SHAPE");test("PG overflow",shape("MONITOR_PLATFORM_REFERENCE",{platform_id:1,platforms_version:2147483648}),false,"SHAPE");test("unsafe index",shape("CONVERT_PLATFORM_INPUT",{goal_index:9007199254740992}),false,"SHAPE");test("blank plan ref",shape("EXTRACT_LESSON",{plan_ref:"  "}),false,"SHAPE");test("blank resource ref",shape("DISPOSE_AUTH",{resource_ref:"  "}),false,"SHAPE");test("duplicate resource refs",shape("TERMINATE_AUTHORITY",{resource_refs:["old-a","old-a"]}),false,"SHAPE");
 return {status:cases.every(c=>c.pass)?"STATIC_AND_CONTEXT_MODEL_PASS":"FAIL",counts:{total:cases.length,passed:cases.filter(c=>c.pass).length,failed:cases.filter(c=>!c.pass).length,by_kind:Object.fromEntries([...new Set(cases.map(c=>c.kind))].map(k=>[k,cases.filter(c=>c.kind===k).length]))},cases,limits:["V17 subset JSON Schema evaluator; full standard formats not implemented.","Synthetic trusted resolver, authority and claim facts, not real graph resolver/transaction/lock implementation.","Historical 50 normal fixtures and equality of END schemas/guards checked, not full rerun of V17 104 cases.","No API or DB activation, live execution, real writer, independent verification."]};
}
const old=read('./operations-data-v17.json'),v=build(old),saved=read('./operations-data-v18.json');
if(JSON.stringify(v)!==JSON.stringify(saved))throw Error('V18 materialization mismatch');
const result=audit(old,v,read('../operations-task-end-verification-v14.json').normal_fixtures,read('../operations-recording-contract-v16.json'),fs.readFileSync(new URL('./schema.sql',import.meta.url),'utf8'),validate);
console.log(JSON.stringify(result,null,2));if(result.counts.failed)process.exitCode=1;

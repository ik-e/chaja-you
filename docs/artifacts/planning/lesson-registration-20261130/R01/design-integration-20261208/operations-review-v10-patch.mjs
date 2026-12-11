// R01 operations V10 targeted patch candidate; V09 is immutable base.
// Run: node operations-review-v10-patch.mjs [path-to-V09.json] [path-to-V08-audit.json] [output-dir]
// Local shape evaluator covers used keywords, does not assert format or meta-schema.
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import crypto from "node:crypto";
function stable(x){return x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(stable).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}"}

function validateShape(s,x,d){if(s===true)return true;if(s===false)return false;if(!s||typeof s!=="object")throw Error("invalid schema");const o=x!==null&&typeof x==="object"&&!Array.isArray(x),has=k=>Object.prototype.hasOwnProperty.call(x??{},k);if(s.$ref&&!validateShape(d[s.$ref.split("/").pop()],x,d))return false;const types={object:o,array:Array.isArray(x),string:typeof x==="string",boolean:typeof x==="boolean",number:typeof x==="number"&&Number.isFinite(x),integer:Number.isInteger(x),null:x===null};if(s.type&&!(Array.isArray(s.type)?s.type:[s.type]).some(t=>types[t]))return false;if("const"in s&&stable(x)!==stable(s.const))return false;if(s.enum&&!s.enum.some(v=>stable(v)===stable(x)))return false;if(typeof x==="number"&&((s.minimum!==undefined&&x<s.minimum)||(s.maximum!==undefined&&x>s.maximum)))return false;if(typeof x==="string"&&((s.minLength!==undefined&&[...x].length<s.minLength)||(s.pattern&&!new RegExp(s.pattern,"u").test(x))))return false;if(o){if(s.required?.some(k=>!has(k)))return false;if(s.minProperties!==undefined&&Object.keys(x).length<s.minProperties)return false;for(const [k,y] of Object.entries(x)){if(s.properties&&Object.prototype.hasOwnProperty.call(s.properties,k)){if(!validateShape(s.properties[k],y,d))return false}else if(s.additionalProperties!==undefined&&!validateShape(s.additionalProperties,y,d))return false}}if(Array.isArray(x)){if(s.minItems!==undefined&&x.length<s.minItems)return false;if(s.uniqueItems&&new Set(x.map(stable)).size!==x.length)return false;if(s.items&&x.some(y=>!validateShape(s.items,y,d)))return false;if(s.contains&&!x.some(y=>validateShape(s.contains,y,d)))return false}if(s.allOf&&!s.allOf.every(y=>validateShape(y,x,d)))return false;if(s.anyOf&&!s.anyOf.some(y=>validateShape(y,x,d)))return false;if(s.oneOf&&s.oneOf.filter(y=>validateShape(y,x,d)).length!==1)return false;if(s.not&&validateShape(s.not,x,d))return false;if(s.if&&validateShape(s.if,x,d)&&s.then&&!validateShape(s.then,x,d))return false;if(s.if&&!validateShape(s.if,x,d)&&s.else&&!validateShape(s.else,x,d))return false;return true}

function recordShape(j,t,a,x){const k=j.schema_dispatch[t]?.[a];return k?validateShape(j.schema_registry.$defs[k],x,j.schema_registry.$defs):null}

function buildCandidate(original){
 const j=JSON.parse(JSON.stringify(original)),d=j.schema_registry.$defs;
 j.id="R01-OPERATIONS-REVIEW-V10-PATCH-CANDIDATE";j.status="REVIEW_CANDIDATE_NOT_DEPLOYED";j.source={...j.source,v09_commit:"0643d059f5f7483620b440df21d50762ef6deff4",v09_blob:"cfba1ab2e7e253b475e37d51fba50d59f58ed844"};
 // Exact source P13 branch already declares this condition.
 const action="CONVERT_PLATFORM_INPUT",step="CHECK_SOURCE_RULE",code="INPUT_INVALID";
 const u=j.internal_contract.units[action].find(x=>x.unit===step);if(!u.confirmed_failure.includes(code))u.confirmed_failure.push(code);
 const m=j.tasks[action].step_error_map[code];if(!m.includes(step))m.unshift(step);
 const e=d["END_ERROR_"+action].oneOf.find(x=>x.properties.code.const===code);e.properties.step.enum=[...m];
 j.internal_contract.source_branch_mapping_gaps=j.internal_contract.source_branch_mapping_gaps.filter(x=>!(x.node==="P13"&&x.action===action&&x.code===code&&x.step===step));
 // Conditions use existing fields. No additional persistent field or internal-task record.
 const hasResult=(key,value)=>({type:"object",properties:{result:{type:"object",properties:{[key]:value},required:[key]}},required:["result"]});
 const hasErrors=items=>({type:"object",properties:{errors:{contains:{anyOf:items}}},required:["errors"]});
 const matching=(a,unit,outcome)=>Object.entries(j.tasks[a].step_error_map).flatMap(([c,steps])=>{
  if(!steps.includes(unit)||outcome&&!j.error_catalog[c].outcomes.includes(outcome))return [];
  const props={code:{const:c}},required=["code"];if(steps.length>1){props.step={const:unit};required.push("step")}if(c==="UNCLASSIFIED"&&outcome){props.certainty={const:outcome};required.push("certainty")}return [{type:"object",properties:props,required}];
 });
 for(const a of ["CREATE_EXTERNAL","UPDATE_EXTERNAL","DELETE_EXTERNAL"]){
  const s=d["END_"+a];s.allOf??=[];
  const early=[...matching(a,"VERIFY_APPROVAL_RULE"),...matching(a,"CHECK_DUPLICATE_AND_CLAIM")];
  s.allOf.push({if:hasErrors(early),then:{properties:{result:{properties:{effect_state:{const:"NOT_ATTEMPTED"}},allOf:["target","observed_status","confirmed_facts","local_apply","observation_ref"].map(k=>({not:{required:[k]}}))}}}});
  for(const [local,outcome] of [["FAILED","FAILED"],["UNKNOWN","UNKNOWN"]]){
   s.allOf.push({if:hasResult("local_apply",{const:local}),then:{required:["errors"],properties:{result:{required:["effect_state","observation_ref"],properties:{effect_state:{enum:["CONFIRMED","PARTIAL"]}}},errors:{contains:{anyOf:matching(a,"APPLY_LESSON",outcome)}}}}});
  }
  s.allOf.push({if:hasResult("local_apply",{const:"APPLIED"}),then:{properties:{result:{required:["effect_state","observation_ref"],properties:{effect_state:{enum:["CONFIRMED","PARTIAL"]}}}},not:hasErrors(matching(a,"APPLY_LESSON"))}});
 }
 const read=d.END_READ_EXTERNAL;read.allOf??=[];read.allOf.push({if:hasResult("query_result",{const:"FOUND"}),then:{properties:{result:{required:["targets"],properties:{targets:{minItems:1}}}}}});
 // Success implies the mandatory effect: no need to duplicate it as an extra state value.
 j.reference_and_semantic_guards.push(
 "V10: For every END, trusted writer supplies actual terminal goal verdict, actual observed business errors with internal units, and non-derivable independent effects. Match errors exactly after resolving uniquely implied step; missing errors or fabricated errors/effects reject. No persisted trace or new field; derive from actual execution and durable evidence. If trace/required evidence cannot be obtained, do not claim confirmed success.",
 "V10: For external mutation, a blocking error in VERIFY_APPROVAL_RULE or CHECK_DUPLICATE_AND_CLAIM cannot coexist with own attempted/confirmed effect or local apply. Earlier work effects belong to its exact original record, never the duplicate. A claimed local apply failure/unknown must have observed confirmed/partial external effect and actual apply error. Actual successful local apply may coexist with independent residual failure only where verified by source path; no extra success log.",
 "V10: READ_EXTERNAL FOUND requires at least one exact target; LIST may be empty; ABSENT is separately observed. SAVE_MATERIAL/PRESERVE_AUTH SUCCESS implies required storage confirmed, so storage_state may be omitted when logically implied; if explicitly supplied it must be STORED. On failure/unknown preserve independently observed storage facts, resource identity and evidence, never infer missing effect as false.",
 "V10: Async acceptance is an atomic durable obligation and finalized RESPONSE before dispatch for response-first path; response delivery is separate. Sync TASK may precede RESPONSE. Multi-goal/nondeterministic admission records exact plan, accepted/rejected/unresolved partition, disjoint in-range indices and explicit verified goal/action relation; no accepted task after denial unless independently required cleanup is explicitly authorized. No fabricated TASK for unstarted item, and recovery reads only actually durable acceptance and exact recorded obligations. First response lost without exact client-known correlation remains OPEN.",
 "V10: Per-resource effect arrays must have unique resource_ref keys, and required actual partial facts must match trusted observations. Extracted content fields require exact grounded path/source/location and verified source digest; concrete field list and semantic validation remain platform/content-contract HOLD. Platform changed version must be greater than pinned active version, unchanged must retain pinned version; activation/archiving atomicity still OPEN."
 );
 j.design_decisions.v10={status:"TARGETED_REPAIR_CANDIDATE",physical:"unchanged 4/33, operations 8 fields",storage_success:"SUCCESS implies stored; no redundant state mandatory",scope:"patch only; not new DDL, deployment, activation, or platform survey decision"};
 j.validation={status:"SEE_V10_VALIDATION_REPORT",limitations:"Targeted structural and synthetic context validation only."};return j;
}

function normalizeErrors(j,a,errors){return errors.map(e=>{const steps=j.tasks[a]?.step_error_map[e.code];if(!steps||!steps.length)throw Error("unknown code "+e.code);const step=e.step??(steps.length===1?steps[0]:null);if(!step||!steps.includes(step))throw Error("missing/wrong error step "+e.code);return {...e,step}}).map(stable).sort()}

function checkEndContext(j,a,data,c){
 if(recordShape(j,"END",a,data)!==true||c?.terminal!==true||c?.endCommitKnown!==true)return false;
 if(!["SUCCESS","FAILED","UNKNOWN"].includes(c.goalVerdict)||data.outcome!==c.goalVerdict||!Array.isArray(c.actualErrors)||!c.requiredFacts||typeof c.requiredFacts!=="object")return false;
 let actual,recorded;try{actual=normalizeErrors(j,a,c.actualErrors);recorded=normalizeErrors(j,a,data.errors??[])}catch{return false}
 if(stable(actual)!==stable(recorded))return false;
 for(const [key,val]of Object.entries(c.requiredFacts))if(stable(data.result?.[key])!==stable(val))return false;
 // The trusted writer's complete non-derivable fact projection is exact, not arbitrary caller input.
 for(const key of ["access_effects","resources","runtime_effect","storage_state","collection_ref","effect_state","local_apply","target","observed_status","confirmed_facts","observation_ref","existing_state"]){
  if(data.result&&Object.prototype.hasOwnProperty.call(data.result,key)&&!Object.prototype.hasOwnProperty.call(c.requiredFacts,key))return false;
 }
 for(const key of ["access_effects","resources"]){const arr=data.result?.[key];if(arr&&new Set(arr.map(x=>x.resource_ref)).size!==arr.length)return false;}
 if(a==="EXTRACT_LESSON"&&data.outcome==="SUCCESS"){
  if(!Array.isArray(c.expectedPaths)||!Array.isArray(c.verifiedGrounding)||!Number.isInteger(c.sourceCount)||c.sourceCount<1)return false;
  const g=data.result.grounding;if(g.some(x=>x.source_index>=c.sourceCount)||stable(g.map(stable).sort())!==stable(c.verifiedGrounding.map(stable).sort()))return false;
  const fields=new Set(g.map(x=>x.field));if(c.expectedPaths.some(x=>!fields.has(x))||[...fields].some(x=>!c.expectedPaths.includes(x)))return false;
  if(c.method==="AI"&&(!c.verifiedUsage||stable(data.result.usage)!==stable(c.verifiedUsage)))return false;
 }
 if(a==="UPDATE_PLATFORM_REFERENCE"&&data.outcome==="SUCCESS"){if(!Number.isInteger(c.pinnedActiveVersion))return false;const {changed,platforms_version:n}=data.result;if(changed?n<=c.pinnedActiveVersion:n!==c.pinnedActiveVersion)return false;}
 return true;
}

function checkAdmission(j,a,request,response,c){
 if(recordShape(j,"REQUEST",a,request)!==true||recordShape(j,"RESPONSE",a,response)!==true||response.disposition!=="ACCEPTED"||request.invalid_input===true||!c?.durableAdmission||!Array.isArray(c.expectedPlan))return false;
 const admission=j.schema_registry.$defs["ADMISSION_"+a];if(!admission||!validateShape(admission,request,j.schema_registry.$defs))return false;
 if(request.decision==="DENY"&&c.expectedPlan.some(x=>["CREATE_EXTERNAL","UPDATE_EXTERNAL","DELETE_EXTERNAL","PRESERVE_AUTH","CREATE_ACCOUNT"].includes(x.action)))return false;
 if(!response.plan){if(!c.deterministicSingle||!c.recoverableInput||c.expectedPlan.length!==1)return false;}
 else if(stable(response.plan.map(stable).sort())!==stable(c.expectedPlan.map(stable).sort()))return false;
 if(request.goals||a==="DECIDE_EXTERNAL_CHANGE"){
  const n=c.goalCount;if(!Number.isInteger(n)||n<1||(request.goals&&n!==request.goals.length))return false;
  const plan=response.plan??c.expectedPlan;
  if(plan.some(x=>x.goal_index!==undefined&&(!Number.isInteger(x.goal_index)||x.goal_index<0||x.goal_index>=n)))return false;
  const accepted=new Set(plan.filter(x=>x.goal_index!==undefined).map(x=>x.goal_index)),rejected=(response.rejected_items??[]).map(x=>x.goal_index),unresolved=(response.unresolved_items??[]).map(x=>x.goal_index);
  if(new Set(rejected).size!==rejected.length||new Set(unresolved).size!==unresolved.length)return false;
  const union=[...accepted,...rejected,...unresolved];if(union.length!==n||new Set(union).size!==n||union.some(x=>!Number.isInteger(x)||x<0||x>=n))return false;
  if(!c.goalActionVerified)return false;
 }
 return true;
}

function checkPair(record,prior,c){
 if(!c?.priorCommitted||!c.exactRoleVerified||!c.sameScopeVerified||!Array.isArray(record.record_refs)||record.record_refs[0]!==prior.id||new Set(record.record_refs).size!==record.record_refs.length||record.account_id!==prior.account_id||record.version!==prior.version||c.existingPair)return false;
 if(record.type==="END"?prior.type!=="TASK":record.type==="RESPONSE"?prior.type!=="REQUEST":true)return false;
 if(record.account_id===null&&!c.accountlessScopeVerified)return false;return true;
}

function runTests(original,audit){
 const j=buildCandidate(original),d=j.schema_registry.$defs,report={raw_v08_replay:[],normalized_fixtures:[],targeted_shape:[],context:[],mapping:[],error_step_contract:[]};
 const shape=(section,id,type,action,data,expected,note)=>{const before=recordShape(original,type,action,data),after=recordShape(j,type,action,data);report[section].push({id,type,action,data,expected,before,after,pass:after===expected,note})};
 for(const c of audit.probe_results.cases)report.raw_v08_replay.push({id:c.id,original_expected:c.expected,classification:c.classification,v09:recordShape(original,c.type,c.action,c.data),v10:recordShape(j,c.type,c.action,c.data),note:"Raw V08 fixture; renamed fields/required steps and context-dependent expected values must not be counted as V10 failures."});
 const S=(id,a,x,expected,note)=>shape("normalized_fixtures",id,"END",a,x,expected,note);
 const ext={effect_state:"CONFIRMED",observation_ref:"obs",local_apply:"FAILED"};
 S("S19-adapt","PRESERVE_AUTH",{outcome:"SUCCESS",result:{storage_state:"UNKNOWN",collection_ref:"ref",observation_ref:"obs"}},false,"renamed task, explicit unknown not success");
 S("S20-adapt","PRESERVE_AUTH",{outcome:"SUCCESS",result:{storage_state:"STORED"}},false,"missing actual reference/evidence");
 S("S21-adapt","PRESERVE_AUTH",{outcome:"FAILED",result:{storage_state:"STORED",collection_ref:"ref",observation_ref:"obs"},errors:[{code:"DB_WRITE_FAILED"}]},true,"stored independent effect");
 S("S23-adapt","SAVE_MATERIAL",{outcome:"FAILED",result:{storage_state:"STORED"},errors:[{code:"DB_WRITE_FAILED"}]},true,"stored but attach failed; exact reserved URL in TASK, actual proof writer");
 S("S25/S40-adapt","DISPOSE_AUTH",{outcome:"FAILED",result:{resources:[{resource_ref:"a",state:"DISPOSED"},{resource_ref:"b",state:"REMAINS"}]},errors:[{code:"STORAGE_FAILED",step:"DISPOSE_RESOURCES"}]},true,"partial disposal existing V09 format");
 S("S29-adapt","READ_EXTERNAL",{outcome:"SUCCESS",result:{query_result:"FOUND",targets:[{platform_id:1,url:"https://example.com/item/1"}],observation_ref:"obs"}},true,"exact result state");
 S("S32-adapt","CONVERT_PLATFORM_INPUT",{outcome:"FAILED",errors:[{code:"AI_CALL_FAILED"}]},true,"unique implied origin");
 S("S33-adapt","CONVERT_PLATFORM_INPUT",{outcome:"FAILED",errors:[{code:"AI_OUTPUT_INVALID",step:"GENERATE_INPUT"}]},true,"exact origin");
 S("S34-adapt","CONVERT_PLATFORM_INPUT",{outcome:"UNKNOWN",errors:[{code:"AI_RESULT_UNKNOWN",step:"GENERATE_INPUT"}]},true,"exact origin");
 S("S35-adapt","UPDATE_SETTINGS",{outcome:"FAILED",result:{access_effects:[{resource_ref:"a",state:"BLOCKED"}]},errors:[{code:"DB_WRITE_FAILED"}]},true,"actual block then rollback");
 S("S36-adapt","RESTORE_ACCOUNT",{outcome:"FAILED",result:{access_effects:[{resource_ref:"a",state:"BLOCKED"}]},errors:[{code:"DB_WRITE_FAILED"}]},true,"actual isolation then rollback");
 S("S37-adapt","AUTHENTICATE_EXTERNAL",{outcome:"FAILED",result:{runtime_effect:{resource_ref:"r",state:"ALLOCATED"}},errors:[{code:"IDENTITY"}]},true,"retained runtime cleanup basis");
 S("S38/S41-adapt","CREATE_EXTERNAL",{outcome:"FAILED",result:ext,errors:[{code:"DB_WRITE_FAILED",step:"APPLY_LESSON"}]},true,"confirmed effect / local apply failed");
 S("S44-adapt","CREATE_EXTERNAL",{outcome:"FAILED",result:{existing_state:"IN_PROGRESS"},errors:[{code:"DUPLICATE",step:"CHECK_DUPLICATE_AND_CLAIM"}]},true,"known duplicate");
 S("S45-adapt","CREATE_EXTERNAL",{outcome:"UNKNOWN",errors:[{code:"DUPLICATE_UNKNOWN",step:"CHECK_DUPLICATE_AND_CLAIM"}]},true,"uncertain duplicate");
 const T=(id,a,x,expected,note)=>shape("targeted_shape",id,"END",a,x,expected,note);
 for(const a of ["CREATE_EXTERNAL","UPDATE_EXTERNAL","DELETE_EXTERNAL"]){
  T(a+"-early-failure",a,{outcome:"FAILED",result:ext,errors:[{code:"DB_WRITE_FAILED",step:"APPLY_LESSON"},{code:"AUTH",step:"VERIFY_APPROVAL_RULE"}]},false,"blocked prior to effect");
  T(a+"-no-observation",a,{outcome:"FAILED",result:{local_apply:"FAILED"},errors:[{code:"DB_WRITE_FAILED",step:"APPLY_LESSON"}]},false,"local apply lacks observed effect");
  T(a+"-wrong-origin",a,{outcome:"FAILED",result:ext,errors:[{code:"DB_WRITE_FAILED",step:"OBSERVE_EFFECT"}]},false,"actual local apply failure needs apply error");
  T(a+"-wrong-prior",a,{outcome:"UNKNOWN",result:{effect_state:"CONFIRMED",observation_ref:"obs",local_apply:"APPLIED"},errors:[{code:"EFFECT_UNKNOWN",step:"CHECK_DUPLICATE_AND_CLAIM"}]},false,"prior effect is not own");
  T(a+"-valid-partial",a,{outcome:"FAILED",result:ext,errors:[{code:"DB_WRITE_FAILED",step:"APPLY_LESSON"}]},true,"actual apply failure");
  T(a+"-known-fail-possible-effect",a,{outcome:"FAILED",result:{effect_state:"POSSIBLE"},errors:[{code:"EXTERNAL_REJECT",step:"EXECUTE_MUTATION"}]},true,"known goal unmet can coexist with uncertain residual; block replay");
  T(a+"-duplicate-unknown",a,{outcome:"UNKNOWN",errors:[{code:"DUPLICATE_UNKNOWN",step:"CHECK_DUPLICATE_AND_CLAIM"}]},true,"no invented effect");
 }
 T("P13","CONVERT_PLATFORM_INPUT",{outcome:"FAILED",errors:[{code:"INPUT_INVALID",step:"CHECK_SOURCE_RULE"}]},true,"source mapping gap");
 T("FOUND-empty","READ_EXTERNAL",{outcome:"SUCCESS",result:{query_result:"FOUND",targets:[],observation_ref:"obs"}},false,"FOUND cannot be empty");
 T("LIST-empty","READ_EXTERNAL",{outcome:"SUCCESS",result:{query_result:"LIST",targets:[],observation_ref:"obs"}},true,"empty LIST is valid");
 T("ABSENT","READ_EXTERNAL",{outcome:"SUCCESS",result:{query_result:"ABSENT",observation_ref:"obs"}},true,"actual absence");
 T("retention-minimal-success","PRESERVE_AUTH",{outcome:"SUCCESS",result:{collection_ref:"ref",observation_ref:"obs"}},true,"storage confirmed implied by success, no redundant field");
 T("material-minimal-success","SAVE_MATERIAL",{outcome:"SUCCESS",result:{placement:"ATTACHED",changed:true}},true,"storage implied, exact URL/evidence writer");
 T("material-unknown-success","SAVE_MATERIAL",{outcome:"SUCCESS",result:{placement:"ATTACHED",changed:true,storage_state:"UNKNOWN"}},false,"unknown not success");
 const C=(id,actual,expected,note)=>report.context.push({id,actual,expected,pass:actual===expected,note});
 const ctx=(goal,errors,facts={})=>({terminal:true,endCommitKnown:true,goalVerdict:goal,actualErrors:errors,requiredFacts:facts});
 const err={code:"DB_WRITE_FAILED",step:"APPLY_LESSON"},valid={outcome:"FAILED",result:ext,errors:[err]};
 C("C01-partial-effect",checkEndContext(j,"CREATE_EXTERNAL",valid,ctx("FAILED",[err],ext)),true,"observed effect survives local rollback");
 C("C02-omitted-effect",checkEndContext(j,"CREATE_EXTERNAL",{outcome:"FAILED",errors:[err]},ctx("FAILED",[err],ext)),false,"required effect cannot disappear");
 C("C03-fake-effect",checkEndContext(j,"CREATE_EXTERNAL",valid,ctx("FAILED",[err],{})),false,"no observed effect proof");
 C("C04-incomplete-task",checkEndContext(j,"CREATE_EXTERNAL",valid,{...ctx("FAILED",[err],ext),terminal:false}),false,"no fake END");
 C("C05-unknown-END-commit",checkEndContext(j,"CREATE_EXTERNAL",valid,{...ctx("FAILED",[err],ext),endCommitKnown:false}),false,"reconcile exact commit");
 C("C06-omitted-error",checkEndContext(j,"CREATE_EXTERNAL",valid,ctx("FAILED",[err,{code:"EVIDENCE_CONFLICT",step:"APPLY_LESSON"}],ext)),false,"every actual relevant error retained");
 const two={outcome:"FAILED",result:ext,errors:[err,{code:"EVIDENCE_CONFLICT",step:"APPLY_LESSON"}]};
 C("C07-multiple-errors",checkEndContext(j,"CREATE_EXTERNAL",two,ctx("FAILED",two.errors,ext)),true,"known failure plus uncertain evidence");
 C("C08-false-verdict",checkEndContext(j,"CREATE_EXTERNAL",two,ctx("UNKNOWN",two.errors,ext)),false,"goal verdict independent of residual effect");
 const resources=[{resource_ref:"a",state:"DISPOSED"},{resource_ref:"b",state:"REMAINS"}],de={code:"STORAGE_FAILED",step:"DISPOSE_RESOURCES"},dispose={outcome:"FAILED",result:{resources},errors:[de]};
 C("C09-disposal-partial",checkEndContext(j,"DISPOSE_AUTH",dispose,ctx("FAILED",[de],{resources})),true,"known partial disposal");
 C("C10-disposal-omitted",checkEndContext(j,"DISPOSE_AUTH",{outcome:"FAILED",errors:[de]},ctx("FAILED",[de],{resources})),false,"no missing remaining resource");
 const dupResources=[{resource_ref:"a",state:"DISPOSED"},{resource_ref:"a",state:"REMAINS"}];
 C("C11-contradictory-resource",checkEndContext(j,"DISPOSE_AUTH",{...dispose,result:{resources:dupResources}},ctx("FAILED",[de],{resources:dupResources})),false,"unique resource key not unique object");
 const gr=[{field:"/title",source_index:0,location:"text:0-1"}],ex={outcome:"SUCCESS",result:{content:{title:"A",price:10},grounding:gr}};
 const gc={...ctx("SUCCESS",[]),expectedPaths:["/title","/price"],verifiedGrounding:gr,sourceCount:1,method:"DETERMINISTIC"};
 C("C12-ungrounded-field",checkEndContext(j,"EXTRACT_LESSON",ex,gc),false,"grounding coverage from trusted content contract");
 C("C13-source-index",checkEndContext(j,"EXTRACT_LESSON",{...ex,result:{content:{title:"A"},grounding:[{...gr[0],source_index:999}]}},{...gc,expectedPaths:["/title"]}),false,"exact source bound");
 C("C14-grounded-extract",checkEndContext(j,"EXTRACT_LESSON",{...ex,result:{content:{title:"A"},grounding:gr}},{...gc,expectedPaths:["/title"]}),true,"actual verified path");
 const upd={outcome:"SUCCESS",result:{changed:true,platforms_version:1}};
 C("C15-reference-version",checkEndContext(j,"UPDATE_PLATFORM_REFERENCE",upd,{...ctx("SUCCESS",[]),pinnedActiveVersion:1}),false,"changed cannot retain same version");
 C("C16-reference-version",checkEndContext(j,"UPDATE_PLATFORM_REFERENCE",{...upd,result:{changed:true,platforms_version:2}},{...ctx("SUCCESS",[]),pinnedActiveVersion:1}),true,"known next definition version; runtime activation still unproven");
 const req={decision:"APPROVE",review_ref_indices:[0,1],execute:true},plan=[{action:"CREATE_EXTERNAL",goal_index:0},{action:"UPDATE_EXTERNAL",goal_index:1}],resp={disposition:"ACCEPTED",plan},ac={durableAdmission:true,expectedPlan:plan,goalCount:2,goalActionVerified:true};
 C("C17-async-plan",checkAdmission(j,"DECIDE_EXTERNAL_CHANGE",req,resp,ac),true,"two exact accepted obligations");
 C("C18-overlap",checkAdmission(j,"DECIDE_EXTERNAL_CHANGE",req,{...resp,rejected_items:[{goal_index:0,errors:[{code:"SUPPORT",step:"ADMIT_TASKS"}]}]},ac),false,"accepted and rejected overlap");
 C("C19-deny-execution",checkAdmission(j,"DECIDE_EXTERNAL_CHANGE",{...req,decision:"DENY",execute:false},resp,ac),false,"denial cannot admit mutation");
 C("C20-uncommitted-admission",checkAdmission(j,"DECIDE_EXTERNAL_CHANGE",req,resp,{...ac,durableAdmission:false}),false,"response cannot stand for undurable work");
 C("C21-out-of-range",checkAdmission(j,"DECIDE_EXTERNAL_CHANGE",req,{...resp,plan:[{action:"CREATE_EXTERNAL",goal_index:2}]},{...ac,expectedPlan:[{action:"CREATE_EXTERNAL",goal_index:2}]}),false,"index range");
 C("C22-wrong-goal-action",checkAdmission(j,"DECIDE_EXTERNAL_CHANGE",req,resp,{...ac,goalActionVerified:false}),false,"needs verified goal/action correspondence");
 const task={id:1,type:"TASK",version:1,account_id:7},end={type:"END",version:1,account_id:7,record_refs:[1]},pc={priorCommitted:true,exactRoleVerified:true,sameScopeVerified:true,existingPair:false};
 C("C23-exact-pair",checkPair(end,task,pc),true,"exact pair");
 C("C24-wrong-owner",checkPair({...end,account_id:8},task,pc),false,"owner isolation");
 C("C25-wrong-version",checkPair({...end,version:2},task,pc),false,"pair pins source definition");
 C("C26-double-END",checkPair(end,task,{...pc,existingPair:true}),false,"one END");
 C("C27-null-owner",checkPair({...end,account_id:null},{...task,account_id:null},pc),false,"null owner is not authorization");
 C("C28-null-scope-proof",checkPair({...end,account_id:null},{...task,account_id:null},{...pc,accountlessScopeVerified:true}),true,"synthetic trusted scope proof; runtime unproven");
 C("C29-uncommitted-ref",checkPair(end,task,{...pc,priorCommitted:false}),false,"earlier committed record");
 for(const [a,units] of Object.entries(j.internal_contract.units)){
  const by={};for(const u of units)for(const e of [...u.confirmed_failure,...u.unresolved,...u.global_errors]){if(e==="DB_RESULT_UNKNOWN")continue;(by[e]??=[]).push(u.unit)}
  const m=j.tasks[a].step_error_map;const exact=Object.keys(by).length===Object.keys(m).length&&Object.entries(by).every(([e,steps])=>stable([...new Set(steps)].sort())===stable([...(m[e]??[])].sort()));
  report.mapping.push({action:a,pass:exact});
  for(const [code,steps]of Object.entries(m)){const s=d["END_ERROR_"+a];for(const step of steps){const obj={code,...(steps.length>1?{step}:{}),...(code==="UNCLASSIFIED"?{certainty:"FAILED"}:{})};report.error_step_contract.push({action:a,code,step,positive:validateShape(s,obj,d),negative:!validateShape(s,{...obj,step:"__WRONG_UNIT__"},d),pass:validateShape(s,obj,d)&&!validateShape(s,{...obj,step:"__WRONG_UNIT__"},d)});}}
 }
 report.mapping.push({action:"all-dispatch-references",pass:Object.values(j.schema_dispatch).flatMap(Object.values).every(k=>!!d[k])},{action:"explicit-source-mapping-gap",pass:j.internal_contract.source_branch_mapping_gaps.length===0});
 const groups=["normalized_fixtures","targeted_shape","context","mapping","error_step_contract"];report.summary=Object.fromEntries(groups.map(k=>[k,{pass:report[k].filter(x=>x.pass).length,total:report[k].length}]));
 report.summary.raw_v08={total:report.raw_v08_replay.length,v09_raw_exact:report.raw_v08_replay.filter(x=>x.v09===x.original_expected).length,v10_raw_exact:report.raw_v08_replay.filter(x=>x.v10===x.original_expected).length,obsolete_action:report.raw_v08_replay.filter(x=>x.v09===null).length,not_a_completion_metric:true};
 return {candidate:j,report};
}
export {buildCandidate,recordShape,checkEndContext,checkAdmission,checkPair,runTests};
if(process.argv[1] && path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const dir=path.dirname(fileURLToPath(import.meta.url));const input=fs.readFileSync(process.argv[2]??path.join(dir,"operations-review-v09.json"));const sha=crypto.createHash("sha1").update(Buffer.from("blob "+input.length+"\\0".replace("\\0","\0"))).update(input).digest("hex");if(sha!=="cfba1ab2e7e253b475e37d51fba50d59f58ed844")throw Error("V09 blob mismatch "+sha);const audit=JSON.parse(fs.readFileSync(process.argv[3]??path.join(dir,"operations-logical-audit-v08-20261211.json"),"utf8"));const {candidate,report}=runTests(JSON.parse(input),audit);const out=process.argv[4]??dir;fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,"operations-review-v10-generated.json"),JSON.stringify(candidate,null,2)+"\n");fs.writeFileSync(path.join(out,"operations-review-v10-local-validation.json"),JSON.stringify(report,null,2)+"\n");console.log(JSON.stringify(report.summary,null,2));if(Object.entries(report.summary).some(([k,v])=>k!=="raw_v08"&&v.pass!==v.total))process.exitCode=1;}

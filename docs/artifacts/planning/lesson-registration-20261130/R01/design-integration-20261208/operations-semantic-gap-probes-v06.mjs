// Synthetic shape/semantic gap probes; not the production trusted writer.
import fs from "node:fs";
function review(source,projected,prior,manifest){
 const cp=x=>JSON.parse(JSON.stringify(x)),obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x),own=(x,k)=>Object.hasOwn(x,k);
 const canonical=x=>Array.isArray(x)?"["+x.map(canonical).join(",")+"]":obj(x)?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}":JSON.stringify(x);
 const eq=(a,b)=>canonical(a)===canonical(b);
 // Bounded keyword validator; not a standards-conformance engine.
 function valid(s,v,root=s){if(s===true)return true;if(s===false)return false;if(!s)return true;
 if(s.$ref&&!valid(root.$defs?.[s.$ref.split("/").pop()]??false,v,root))return false;
 if(own(s,"const")&&!eq(v,s.const)||s.enum&&!s.enum.some(x=>eq(v,x)))return false;
 if(s.type&&!(Array.isArray(s.type)?s.type:[s.type]).some(t=>({object:obj(v),array:Array.isArray(v),string:typeof v==="string",integer:Number.isSafeInteger(v),number:typeof v==="number"&&Number.isFinite(v),boolean:typeof v==="boolean",null:v===null})[t]))return false;
 if(s.oneOf&&s.oneOf.filter(x=>valid(x,v,root)).length!==1||s.anyOf&&!s.anyOf.some(x=>valid(x,v,root))||s.allOf&&!s.allOf.every(x=>valid(x,v,root))||s.not&&valid(s.not,v,root))return false;
 if(s.if){const q=valid(s.if,v,root)?s.then:s.else;if(q&&!valid(q,v,root))return false;}
 if(typeof v==="number"&&(s.minimum!==undefined&&v<s.minimum||s.maximum!==undefined&&v>s.maximum))return false;
 if(typeof v==="string"){const n=Array.from(v).length;if(s.minLength!==undefined&&n<s.minLength||s.maxLength!==undefined&&n>s.maxLength||s.pattern&&!new RegExp(s.pattern).test(v))return false;if(s.format==="date-time"&&!Number.isFinite(Date.parse(v)))return false;if(s.format==="uuid"&&!/^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(v))return false;if(s.format==="uri"&&!/^[A-Za-z][A-Za-z0-9+.-]*:[^\s]+$/.test(v))return false;}
 if(Array.isArray(v)){if(s.minItems!==undefined&&v.length<s.minItems||s.maxItems!==undefined&&v.length>s.maxItems||s.uniqueItems&&new Set(v.map(canonical)).size!==v.length||s.items&&!v.every(x=>valid(s.items,x,root))||s.contains&&!v.some(x=>valid(s.contains,x,root)))return false;}
 if(obj(v)){if(s.minProperties!==undefined&&Object.keys(v).length<s.minProperties||s.required&&!s.required.every(k=>own(v,k)))return false;for(const k of Object.keys(v)){if(s.properties&&own(s.properties,k)){if(!valid(s.properties[k],v[k],root))return false;}else if(s.additionalProperties===false)return false;else if(obj(s.additionalProperties)&&!valid(s.additionalProperties,v[k],root))return false;}}
 return true;}
 const fixture=(task,outcome)=>cp(prior.fixtures.find(x=>x.kind==="END"&&x.code===task+"@2.TASK"&&x.stored.outcome===outcome).stored),results=[];
 function probe(id,task,p,context,predicate,guard){const shape=valid(projected.schemas[task+"@2.TASK=>END"],p),sem=predicate(p,context);results.push({id,task,guard,shape_accepts:shape,reference_predicate_accepts:sem,reproduced:shape&&!sem,payload:p,context});}
 function partition(p,c){const xs=p.result.items??p.result.admissions,ids=xs.map(x=>x.goal_index);return new Set(ids).size===ids.length&&ids.every(i=>Number.isSafeInteger(i)&&i>=0&&i<c.goal_count)&&(p.outcome==="CONFIRMED"?ids.length===c.goal_count:xs.every(x=>!["READY","ACCEPTED"].includes(x.status)));}
 function pairs(p,c){const a=p.result.admissions.filter(x=>x.status==="ACCEPTED").map(x=>canonical(x.approval));return partition(p,c)&&new Set(a).size===a.length&&a.every(x=>!c.used.includes(x));}
 let p=fixture("PREPARE","CONFIRMED"),item=cp(p.result.items[0]);p.result.items.push({...item,reviewed_goal:{...item.reviewed_goal,review_digest:"b".repeat(64)}});probe("PREP_DUPLICATE_GOAL","PREPARE",p,{goal_count:2},partition,"G03");
 p=fixture("PREPARE","CONFIRMED");probe("PREP_MISSING_GOAL","PREPARE",p,{goal_count:2},partition,"G03");
 p=fixture("PREPARE","CONFIRMED");p.result.items[0].goal_index=2;probe("PREP_OUT_OF_RANGE","PREPARE",p,{goal_count:2},partition,"G03");
 p=fixture("ACCEPT_EXTERNAL","CONFIRMED");p.result.admissions.push({...cp(p.result.admissions[0]),approval:{decision_end_id:2,item_index:0}});probe("ACCEPT_DUPLICATE_GOAL","ACCEPT_EXTERNAL",p,{goal_count:2,used:[]},pairs,"G03/G04");
 p=fixture("ACCEPT_EXTERNAL","CONFIRMED");p.result.admissions.push({...cp(p.result.admissions[0]),goal_index:1});probe("ACCEPT_APPROVAL_REUSED_IN_BATCH","ACCEPT_EXTERNAL",p,{goal_count:2,used:[]},pairs,"G04/G20");
 p=fixture("ACCEPT_EXTERNAL","CONFIRMED");probe("ACCEPT_ALREADY_USED_APPROVAL","ACCEPT_EXTERNAL",p,{goal_count:1,used:[canonical(p.result.admissions[0].approval)]},pairs,"G20");
 p=fixture("PREPARE","CONFIRMED");p.result.items=[{goal_index:0,status:"INPUT_REQUIRED",issues:[{code:"AI_RESULT_UNKNOWN"}],requirements:[]}];probe("PREP_ITEM_STATUS_ERROR_MISMATCH","PREPARE",p,{goal_count:1},(p,c)=>partition(p,c)&&p.result.items.every(x=>x.status!=="INPUT_REQUIRED"||x.issues.every(e=>e.code!=="AI_RESULT_UNKNOWN")),"V06 batch rule");
 p=fixture("EXECUTE_EXTERNAL","UNKNOWN");p.errors=[{code:"EFFECT_UNKNOWN"}];p.result.effect_disposition="NOT_ATTEMPTED";probe("EXEC_UNKNOWN_EFFECT_NOT_ATTEMPTED","EXECUTE_EXTERNAL",p,{same_attempt_handoff_possible:true},(p,c)=>!c.same_attempt_handoff_possible||p.result.effect_disposition!=="NOT_ATTEMPTED","G11/G20");
 p=fixture("EXECUTE_EXTERNAL","CONFIRMED");p.result.effect_disposition="EFFECT_CONFIRMED";probe("EXEC_DB_COMMIT_NOT_EXTERNAL_PROOF","EXECUTE_EXTERNAL",p,{qualified_external_observations:[]},(p,c)=>p.result.effect_disposition!=="EFFECT_CONFIRMED"||c.qualified_external_observations.length>0,"G11");
 p=fixture("EXECUTE_EXTERNAL","CONFIRMED");p.result.effect_disposition="EFFECT_CONFIRMED";probe("EXEC_EVIDENCE_OTHER_ATTEMPT","EXECUTE_EXTERNAL",p,{current_attempt:11,observations:{fixture:{attempt_id:10,qualified:true}}},(p,c)=>p.evidence.every(e=>c.observations[e.ref]?.attempt_id===c.current_attempt&&c.observations[e.ref]?.qualified),"G11");
 p=fixture("VERIFY_EXTERNAL","CONFIRMED");p.result.resolution="NO_EFFECT";probe("VERIFY_NO_EFFECT_CONTRADICTS_CONFIRMED_EFFECT","VERIFY_EXTERNAL",p,{same_original_effect_confirmed:true},(p,c)=>!(p.result.resolution==="NO_EFFECT"&&c.same_original_effect_confirmed),"G11");
 p=fixture("EXECUTE_EXTERNAL","CONFIRMED");probe("EXEC_ALREADY_SATISFIED_WITHOUT_QUALIFIED_PROOF","EXECUTE_EXTERNAL",p,{goal_already_satisfied_qualified:false},(p,c)=>p.result.effect_disposition!=="OBSERVED_ALREADY_SATISFIED"||c.goal_already_satisfied_qualified,"G11");
 const raw=cp(prior.fixtures.find(x=>x.kind==="END"&&x.code==="SAVE_LESSON@2.TASK"&&x.actual.outcome==="NOT_REACHED").actual);
 raw.errors=[{code:"INPUT_INVALID",field:"/title",message:"first"},{code:"INPUT_INVALID",field:"/title",message:"second"}];
 const save=source.operations.find(x=>x.id==="SAVE_LESSON@1.END").data_schema,projectedError={outcome:"NOT_REACHED",errors:raw.errors.map(({message,...e})=>e)},deduped={...projectedError,errors:[...new Map(projectedError.errors.map(e=>[canonical(e),e])).values()]};
 const collision={id:"ERROR_MESSAGE_PROJECTION_COLLISION",raw_shape_accepts:valid(save,raw),projected_shape_accepts:valid(projected.schemas["SAVE_LESSON@2.TASK=>END"],projectedError),deduped_shape_accepts:valid(projected.schemas["SAVE_LESSON@2.TASK=>END"],deduped),raw,projected:projectedError,deduped};collision.reproduced=collision.raw_shape_accepts&&!collision.projected_shape_accepts&&collision.deduped_shape_accepts;
 const roles=id=>source.operations.find(x=>x.id===id)?.ref_rules?.roles?.map(x=>({role:x.role,allowed:x.allowed_ops_ids,requirements:x.requirements??x.result_requirements??null}))??[];
 return {results,collision,reference_review:{q23_roles:roles("Q23@1.REQUEST"),termination_roles:roles("TERMINATE_AUTHORITY@1.START"),q18_roles:roles("Q18@1.REQUEST"),G12:source.semantic_guards.find(x=>x.id==="G12")?.rule},derived_rule_sources:{projected:projected.refsProjection,projected_same_result:projected.sameResultProjection}};
}
const names=["db-operations-review-v05.json","operations-projected-schemas-v06.json","operations-projection-validation-v06.json","operations-single-table-contract-v06.json"];
const r=review(...names.map(n=>JSON.parse(fs.readFileSync(new URL(n,import.meta.url),"utf8"))));
console.log(JSON.stringify(r,null,2));
if(r.results.some(x=>!x.reproduced)||!r.collision.reproduced)process.exitCode=1;

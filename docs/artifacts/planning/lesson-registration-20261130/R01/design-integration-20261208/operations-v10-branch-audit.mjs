// Reproduce static V10 branch audit. Does not execute product or actual V10 writer.
// node operations-v10-branch-audit.mjs [V05 JSON] [V09 JSON] [output JSON]
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import crypto from "node:crypto";
function branchAudit(old,j){
 j=JSON.parse(JSON.stringify(j));const d=j.schema_registry.$defs,M=j.internal_contract.source_branch_matrix,G=j.internal_contract.source_global_exits;
 const stable=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(stable).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}";
 const conv="CONVERT_PLATFORM_INPUT",step="CHECK_SOURCE_RULE",code="INPUT_INVALID",u=j.internal_contract.units[conv].find(x=>x.unit===step),map=j.tasks[conv].step_error_map[code];if(!u.confirmed_failure.includes(code))u.confirmed_failure.push(code);if(!map.includes(step))map.unshift(step);d["END_ERROR_"+conv].oneOf.find(x=>x.properties.code.const===code).properties.step.enum=[...map];
 const fit=(t,a,e,s,v)=>{const i=d[`${t}_ERROR_${a}`]?.oneOf?.find(x=>x.properties.code.const===e);return !!i&&(!i.properties.step||i.properties.step.enum.includes(s))&&!!d[`${t}_ERROR_${a}_${v}`]?.contains?.anyOf?.some(x=>x.properties.code.const===e&&(!x.properties.certainty||x.properties.certainty.const===v))};
 const codes=u=>[...u.confirmed_failure,...u.unresolved,...u.global_errors],verdicts=e=>j.error_catalog[e]?.outcomes??[];
 const taskFit=(m,e,v)=>{const u=j.internal_contract.units[m.action]?.find(x=>x.unit===m.step);return !!u&&codes(u).includes(e)&&fit("END",m.action,e,m.step,v)};
 const decision=["DECIDE_ACCESS","DECIDE_RETENTION","DECIDE_EXTERNAL_CHANGE"],admission=["CREATE_EXTERNAL","UPDATE_EXTERNAL","DELETE_EXTERNAL","CHANGE_EXTERNAL","DECIDE_EXTERNAL_CHANGE"];
 const resp=(acts,e,v)=>acts.map(a=>{const steps=Object.entries(j.internal_contract.request_units[a]?.validation_steps??{}).filter(([s,cs])=>cs.includes(e)&&fit("RESPONSE",a,e,s,v)).map(([s])=>s);return {action:a,error:e,verdict:v,steps,pass:steps.length>0}});
 const branches=[],globalExits=[],graph=[];let expanded=0,shapeChecks=0;
 for(const o of old.operations.filter(x=>x.type==="START")){
  const f=o.id.split("@")[0],nodes=new Map(o.actions.nodes.map(n=>[n.id,n])),seen=new Set(),active=new Set(),memo=new Map();
  function paths(id){if(active.has(id)||!nodes.has(id))throw Error("invalid graph "+f+"/"+id);if(memo.has(id))return memo.get(id);seen.add(id);active.add(id);const n=nodes.get(id).branches.reduce((s,b)=>s+(b.next?paths(b.next):1),0);active.delete(id);memo.set(id,n);return n}
  const count=paths(o.actions.entry);graph.push({family:f,entry:o.actions.entry,nodes:nodes.size,reachable:seen.size,terminal_paths:count,outputs_match:o.actions.nodes.every(n=>stable([...n.outputs].sort())===stable(n.branches.map(b=>b.value).sort()))});
  for(const n of o.actions.nodes){const nm=M.find(m=>m.family===f&&m.node===n.id);
   for(const b of n.branches){const bm=nm?.branches.find(z=>z.value===b.value),key=f+"/"+n.id+"/"+b.value,errors=bm?.errors??[],checks=[];
    const exact=!!bm&&nm.action===n.action&&(bm.source_next??null)===(b.next??null)&&(bm.source_exit??null)===(b.exit??null)&&(bm.source_outcome??null)===(b.outcome??null)&&(bm.source_error??null)===(b.error??null);
    const hold=bm?.disposition==="HOLD"||bm?.disposition==="CONDITIONAL_HOLD";
    if(!hold)for(const m of nm?.applies_to??[]){
     if(m.action){expanded++;for(const e of errors){
      if(e==="DB_RESULT_UNKNOWN"){checks.push({action:m.action,step:m.step,error:e,pass:bm.disposition==="RECONCILE"&&j.error_catalog[e].recordable===false,kind:"RECONCILE"});continue;}
      const vs=verdicts(e).filter(v=>bm.disposition==="CONDITIONAL"||bm.disposition==="KNOWN_DUPLICATE"||bm.disposition===v);
      for(const v of vs){shapeChecks++;checks.push({action:m.action,step:m.step,error:e,verdict:v,pass:taskFit(m,e,v),kind:"END_ERROR_DISPATCH"});}
      if(!vs.length)checks.push({action:m.action,step:m.step,error:e,pass:false,kind:"OUTCOME_MISMATCH"});
     }}else{const acts=m.context.includes("decision validation")?decision:m.context.includes("async admission")?admission:[];for(const e of errors)for(const v of e==="DB_RESULT_UNKNOWN"?["UNKNOWN"]:verdicts(e).filter(v=>bm.disposition===v)){const r=resp(acts,e,v);shapeChecks+=r.length;checks.push(...r);}}
    }
    const preserved=!b.error||errors.includes(b.error)||hold||(f==="EXECUTE_EXTERNAL"&&n.id==="X22"&&b.value==="UNKNOWN"&&errors.includes("DUPLICATE_UNKNOWN")&&errors.includes("EFFECT_UNKNOWN"));
    const ctx=!hold&&(!b.next||bm?.disposition==="FINALIZE_COMPUTED_OUTCOME")&&!["RECONCILE","NO_NEW_TASK"].includes(bm?.disposition);
    const status=!exact||!preserved||checks.some(c=>!c.pass)?"GAP":hold?"HOLD":ctx?"CONTEXT_REQUIRED":"MAPPED";
    branches.push({key,source:b,mapped:{disposition:bm?.disposition,next:bm?.next??null,errors,steps:nm?.applies_to},exact_source:exact,source_error_preserved:preserved,status,checks});
   }
  }
  for(const [i,g]of o.actions.global_exits.entries()){
   const matches=G.filter(x=>x.family===f&&stable(x.source)===stable(g)),m=matches[0],e=g.error,v=m?.disposition,checks=[],exact=matches.length===1;
   if(v!=="HOLD"&&v!=="RECONCILE"){const acts=j.source_family_disposition[f].mapped_to.filter(x=>j.tasks[x]);
    if(acts.length)for(const action of acts){const steps=j.internal_contract.units[action].filter(u=>u.source_nodes.some(id=>nodes.has(id))&&codes(u).includes(e)&&fit("END",action,e,u.unit,v)).map(u=>u.unit);shapeChecks++;checks.push({action,error:e,verdict:v,steps,pass:steps.length>0});}
    else{const r=resp(f==="ACCEPT_AUTH_DECISION"?decision:f==="ACCEPT_EXTERNAL"?admission:[],e,v);shapeChecks+=r.length;checks.push(...r);}
   }
   const reconcile=v!=="RECONCILE"||(e==="DB_RESULT_UNKNOWN"&&j.error_catalog[e].recordable===false);
   globalExits.push({key:f+"/GLOBAL/"+i,source:g,mapped:v,exact_source:exact,status:!exact||!reconcile||checks.some(c=>!c.pass)?"GAP":v==="HOLD"?"HOLD":v==="RECONCILE"?"MAPPED":"CONTEXT_REQUIRED",checks});
  }
 }
 const tally=rs=>rs.reduce((out,r)=>(out[r.status]=(out[r.status]??0)+1,out),{});
 return {summary:{families:graph.length,nodes:graph.reduce((n,x)=>n+x.nodes,0),branches:branches.length,global_exits:globalExits.length,matrix_nodes:M.length,matrix_branches:M.reduce((n,x)=>n+x.branches.length,0),matrix_global_exits:G.length,duplicate_branch_keys:branches.length-new Set(branches.map(x=>x.key)).size,exact_branch_tuples:branches.filter(r=>r.exact_source).length,exact_global_tuples:globalExits.filter(r=>r.exact_source).length,reachable_nodes:graph.reduce((n,x)=>n+x.reachable,0),terminal_source_paths:graph.reduce((n,x)=>n+x.terminal_paths,0),expanded_task_branch_mappings:expanded,error_dispatch_checks:shapeChecks,failed_dispatch_routes:[...branches,...globalExits].flatMap(x=>x.checks).filter(c=>!c.pass).length,branch_status:tally(branches),global_status:tally(globalExits)},graph,branches,globalExits};
}

function evaluate(s,x,d){
 if(s===true)return true;if(s===false)return false;if(s.$ref&&!evaluate(d[s.$ref.split("/").pop()],x,d))return false;
 const obj=x!==null&&typeof x==="object"&&!Array.isArray(x),types={object:obj,array:Array.isArray(x),string:typeof x==="string",integer:Number.isInteger(x),number:typeof x==="number"&&Number.isFinite(x),boolean:typeof x==="boolean",null:x===null};
 const stable=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(stable).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}";
 if(s.type&&!(Array.isArray(s.type)?s.type:[s.type]).some(t=>types[t]))return false;
 if(Object.hasOwn(s,"const")&&stable(s.const)!==stable(x)||s.enum&&!s.enum.some(v=>stable(v)===stable(x)))return false;
 if(typeof x==="number"&&((s.minimum!==undefined&&x<s.minimum)||(s.maximum!==undefined&&x>s.maximum)))return false;
 if(typeof x==="string"&&((s.minLength!==undefined&&[...x].length<s.minLength)||(s.pattern&&!new RegExp(s.pattern,"u").test(x))))return false;
 if(obj){if(s.required?.some(k=>!Object.hasOwn(x,k))||s.minProperties!==undefined&&Object.keys(x).length<s.minProperties)return false;for(const [k,v]of Object.entries(x)){if(s.properties&&Object.hasOwn(s.properties,k)){if(!evaluate(s.properties[k],v,d))return false}else if(s.additionalProperties!==undefined&&!evaluate(s.additionalProperties,v,d))return false}}
 if(Array.isArray(x)){if(s.minItems!==undefined&&x.length<s.minItems||s.uniqueItems&&new Set(x.map(stable)).size!==x.length||s.items&&x.some(v=>!evaluate(s.items,v,d))||s.contains&&!x.some(v=>evaluate(s.contains,v,d)))return false;}
 return (!s.allOf||s.allOf.every(v=>evaluate(v,x,d)))&&(!s.anyOf||s.anyOf.some(v=>evaluate(v,x,d)))&&(!s.oneOf||s.oneOf.filter(v=>evaluate(v,x,d)).length===1)&&(!s.not||!evaluate(s.not,x,d))&&(!s.if||!evaluate(s.if,x,d)||!s.then||evaluate(s.then,x,d))&&(!s.if||evaluate(s.if,x,d)||!s.else||evaluate(s.else,x,d));
}

function admissionAudit(j){
 const d=j.schema_registry.$defs,shape=(t,a,x)=>evaluate(d[j.schema_dispatch[t][a]],x,d);
 // Reproduce the relevant V10 admission logic from the pinned module; no runtime execution.
 const guard=(a,req,res,c)=>{
  if(!shape("REQUEST",a,req)||!shape("RESPONSE",a,res)||res.disposition!=="ACCEPTED"||req.invalid_input||!c.durableAdmission||!Array.isArray(c.expectedPlan))return false;
  if(!evaluate(d["ADMISSION_"+a],req,d))return false;
  if(req.decision==="DENY"&&c.expectedPlan.some(p=>["CREATE_EXTERNAL","UPDATE_EXTERNAL","DELETE_EXTERNAL","PRESERVE_AUTH","CREATE_ACCOUNT"].includes(p.action)))return false;
  if(JSON.stringify(res.plan)!==JSON.stringify(c.expectedPlan))return false; // fixtures use identical order
  const n=c.goalCount;if(!Number.isInteger(n)||n<1||(req.goals&&n!==req.goals.length))return false;
  if(res.plan.some(p=>p.goal_index!==undefined&&(!Number.isInteger(p.goal_index)||p.goal_index<0||p.goal_index>=n)))return false;
  const accepted=new Set(res.plan.filter(p=>p.goal_index!==undefined).map(p=>p.goal_index)),r=(res.rejected_items??[]).map(p=>p.goal_index),u=(res.unresolved_items??[]).map(p=>p.goal_index),union=[...accepted,...r,...u];
  return new Set(r).size===r.length&&new Set(u).size===u.length&&union.length===n&&new Set(union).size===n&&union.every(x=>Number.isInteger(x)&&x>=0&&x<n)&&c.goalActionVerified;
 };
 const req={decision:"APPROVE",review_ref_indices:[0],execute:false},p=[{action:"CREATE_EXTERNAL",goal_index:0}],res={disposition:"ACCEPTED",plan:p},ctx={durableAdmission:true,expectedPlan:p,goalCount:1,goalActionVerified:true};
 const a="DECIDE_EXTERNAL_CHANGE";
 const mixed={disposition:"UNRESOLVED",rejected_items:[{goal_index:0,errors:[{code:"SUPPORT",step:"ADMIT_TASKS"}]}],unresolved_items:[{goal_index:1,errors:[{code:"EFFECT_UNKNOWN"}]}]};
 const duplicates=[{action:"CREATE_EXTERNAL",goal_index:0},{action:"UPDATE_EXTERNAL",goal_index:0}];
 const end={outcome:"SUCCESS",result:{input:{title:"example"}}},task={goal_index:0};
 const out=[
 {id:"A01",description:"APPROVE with execute=false nevertheless accepted mutation",expected:false,actual:guard(a,req,res,ctx),fixture:{request:req,response:res},scope:"V10 reference guard reproduction"},
 {id:"A02",description:"APPROVE with execute=true and single correct goal",expected:true,actual:guard(a,{...req,execute:true},res,ctx),scope:"positive control"},
 {id:"A03",description:"Two different primary mutation actions for same goal, despite set partition; trusted plan/action verification must reject independently",expected:false,actual:guard(a,{...req,execute:true},{...res,plan:duplicates},{...ctx,expectedPlan:duplicates}),scope:"synthetic context intentionally inconsistent; defense-in-depth gap, not actual writer bypass"},
 {id:"A04",description:"No accepted goals; mixed per-goal rejected and unresolved partition represented in UNRESOLVED",expected:true,actual:shape("RESPONSE","CREATE_EXTERNAL",mixed),fixture:mixed,scope:"schema representation; existing REJECTED/UNRESOLVED have errors only, ACCEPTED plan nonempty"},
 {id:"A05",description:"APPROVE with execute=false as returned decision",expected:true,actual:shape("RESPONSE",a,{disposition:"RETURNED",result:{decision_accepted:true}}),scope:"positive control"},
 {id:"A06",description:"Successful conversion shape and TASK allow omission of source/rule pins; references may resolve them but no proof in shape",expected:null,actual:shape("TASK","CONVERT_PLATFORM_INPUT",task)&&shape("END","CONVERT_PLATFORM_INPUT",end),fixture:{task,end},scope:"requires immutable reference resolver; not necessarily additional columns"}
 ];
 return out.map(x=>({...x,status:x.expected===null?"CONTEXT_REQUIRED":x.actual===x.expected?"EXPECTED":"GAP"}));
}
const dir=path.dirname(fileURLToPath(import.meta.url));
function load(f,expected){const b=fs.readFileSync(f);const h=crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex");if(h!==expected)throw Error("source blob mismatch "+f+" "+h);return JSON.parse(b);}
const old=load(process.argv[2]??path.join(dir,"db-operations-review-v05.json"),"e5c33bb42d6972c60fce474f7d53cfcbf5b709c3");const j=load(process.argv[3]??path.join(dir,"operations-review-v09.json"),"cfba1ab2e7e253b475e37d51fba50d59f58ed844");const r=branchAudit(old,j);r.admissionFixtures=admissionAudit(j);fs.writeFileSync(process.argv[4]??path.join(dir,"operations-v10-branch-audit-reproduced.json"),JSON.stringify(r,null,2)+"\n");console.log(JSON.stringify(r.summary,null,2));

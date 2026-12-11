// Standalone review-only Node.js harness. Run from any directory with paths to pinned catalog and DDL.
// node db-operations-counterexample-review-v02.mjs db-operations-review-v02.json db-physical-review-v02.sql
import fs from "node:fs";
function verify(j,sql){
 const by=new Map(j.operations.map(x=>[x.id,x])),S=(n,p="END")=>n+"@1."+p, q=n=>S(n,"REQUEST"),schema=k=>by.get(k).data_schema;
 const own=(v,k)=>Object.prototype.hasOwnProperty.call(v,k),obj=v=>v!==null&&typeof v==="object"&&!Array.isArray(v);
 const canon=v=>Array.isArray(v)?"["+v.map(canon).join(",")+"]":obj(v)?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}":JSON.stringify(v),eq=(a,b)=>canon(a)===canon(b);
 // Deliberately bounded validator for the keywords actually used in the pinned catalog.
 function valid(s,v,root=s){
  if(s===true)return true;if(s===false)return false;if(!s)return true;
  if(s.$ref){let k=s.$ref.split("/").pop();if(!root.$defs||!own(root.$defs,k)||!valid(root.$defs[k],v,root))return false}
  if(own(s,"const")&&!eq(s.const,v)||s.enum&&!s.enum.some(x=>eq(x,v)))return false;
  if(s.type){let ts=Array.isArray(s.type)?s.type:[s.type];if(!ts.some(t=>({object:obj(v),array:Array.isArray(v),string:typeof v==="string",integer:Number.isInteger(v),number:typeof v==="number",boolean:typeof v==="boolean",null:v===null})[t]))return false;}
  if(s.oneOf&&s.oneOf.filter(x=>valid(x,v,root)).length!==1)return false;
  if(s.anyOf&&!s.anyOf.some(x=>valid(x,v,root)))return false;
  if(s.allOf&&!s.allOf.every(x=>valid(x,v,root)))return false;
  if(s.not&&valid(s.not,v,root))return false;
  if(s.if){const then=valid(s.if,v,root)?s.then:s.else;if(then&&!valid(then,v,root))return false}
  if(typeof v==="number"&&(s.minimum!==undefined&&v<s.minimum||s.maximum!==undefined&&v>s.maximum))return false;
  if(typeof v==="string"){let length=Array.from(v).length;if(s.minLength!==undefined&&length<s.minLength||s.maxLength!==undefined&&length>s.maxLength||s.pattern&&!new RegExp(s.pattern).test(v))return false;if(s.format==="date-time"&&(!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/i.test(v)||!Number.isFinite(Date.parse(v))))return false;if(s.format==="uuid"&&!/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(v))return false;if(s.format==="uri"&&!/^[A-Za-z][A-Za-z0-9+.-]*:[^\s]+$/.test(v))return false}
  if(Array.isArray(v)){if(s.minItems!==undefined&&v.length<s.minItems||s.maxItems!==undefined&&v.length>s.maxItems||s.uniqueItems&&new Set(v.map(canon)).size!==v.length||s.items&&!v.every(x=>valid(s.items,x,root))||s.contains&&!v.some(x=>valid(s.contains,x,root)))return false}
  if(obj(v)){if(s.minProperties!==undefined&&Object.keys(v).length<s.minProperties||s.required&&!s.required.every(k=>own(v,k)))return false;for(const k of Object.keys(v)){if(s.properties&&own(s.properties,k)){if(!valid(s.properties[k],v[k],root))return false}else if(s.additionalProperties===false)return false;else if(obj(s.additionalProperties)&&!valid(s.additionalProperties,v[k],root))return false}}
  return true
 }
 const supported=new Set(["$defs","$ref","$schema","additionalProperties","allOf","anyOf","const","contains","description","else","enum","format","if","items","maxItems","maxLength","maximum","minItems","minLength","minimum","minProperties","not","oneOf","pattern","properties","required","then","type","uniqueItems","x-error_rules","x-hold"]),keywords=new Set(),staticTests=[],test=(id,pass,detail)=>staticTests.push({id,pass:!!pass,...(detail?{detail}:{})});
 function walkSchema(s){if(!obj(s))return;Object.keys(s).forEach(k=>keywords.add(k));for(const k of ["properties","$defs"])if(s[k])Object.values(s[k]).forEach(walkSchema);for(const k of ["oneOf","anyOf","allOf"])s[k]?.forEach(walkSchema);for(const k of ["items","additionalProperties","contains","not","if","then","else"])walkSchema(s[k])}
 for(const o of j.operations)walkSchema(o.data_schema);test("SUPPORTED_SCHEMA_KEYWORDS",Array.from(keywords).every(k=>supported.has(k)),[...keywords].sort());
 test("DEFINITION_COUNT",by.size===75&&j.operations.length===75);
 test("PHYSICAL_FIELD_COUNT",Object.keys(j.physical.tables).length===5&&Object.values(j.physical.tables).reduce((n,t)=>n+t.length,0)===33);
 test("DDL_TABLE_COUNT",(sql.match(/CREATE TABLE /g)||[]).length===5);
 for(const [name,fields] of Object.entries(j.physical.tables)){const t=sql.split("CREATE TABLE "+name+" (")[1]?.split("\n);")[0]??"";test("DDL_FIELDS_"+name,fields.every(f=>t.includes(f.name+" "+f.type+" ")||t.includes(f.name+" "+f.type+",")))}
 for(const o of j.operations){const refs=o.ref_rules.roles.flatMap(x=>x.allowed_ops_ids);test("REF_IDS_"+o.id,refs.every(x=>by.has(x)));const check=x=>x===null||typeof x!=="object"||(!x.$ref||own(o.data_schema.$defs??{},x.$ref.split("/").pop()))&&Object.values(x).every(check);test("SCHEMA_CLOSURE_"+o.id,check(o.data_schema));}
 const branches=[];
 for(const o of j.operations.filter(o=>o.type==="START")){
  const a=o.actions,ns=new Map(a.nodes.map(n=>[n.id,n])),seen=new Set(),stack=new Set(),exits=[];let graphOk=true;
  function visit(k){if(stack.has(k)||!ns.has(k)){graphOk=false;return}if(seen.has(k))return;seen.add(k);stack.add(k);const n=ns.get(k);if(n.outputs.length!==n.branches.length||new Set(n.outputs).size!==n.outputs.length||!n.outputs.every(v=>n.branches.some(b=>b.value===v)))graphOk=false;for(const b of n.branches){if(b.next)visit(b.next);else exits.push({node:k,...b})}stack.delete(k)}
  visit(a.entry);test("GRAPH_"+o.id,graphOk&&seen.size===ns.size);
  const end=by.get(a.end_ops_id);test("END_PHASE_"+o.id,!!end&&end.ref_rules.unique_per_start&&end.ref_rules.roles[0].allowed_ops_ids[0]===o.id);
  const rs=end?.data_schema,branches2=rs?.oneOf??rs?.$defs?.[rs?.$ref?.split('/').pop()]?.oneOf??[];
  for(const b of [...exits,...(a.global_exits??[]).map(x=>({node:"GLOBAL",...x}))]){
   if(b.exit!=="RECORD_END")continue;
   const p=branches2.find(v=>valid(v.properties.outcome,b.outcome,rs))?.properties;
   let permitted=!!p;
   if(p&&b.error){const e={code:b.error,message:"synthetic review"};const choices=b.error==="INPUT_INVALID"?["/auth_storage","/auth_discard_at","/fixture","field"]:[];permitted=valid(p.errors,[e],rs)||choices.some(field=>valid(p.errors,[{...e,field}],rs));}
   branches.push({ops_id:o.id,node:b.node,outcome:b.outcome,error:b.error??null,pass:permitted});
  }
 }
 const T="2026-12-11T00:00:00Z",future="2026-12-12T00:00:00Z",L="00000000-0000-4000-8000-000000000001",L2="00000000-0000-4000-8000-000000000002",U="https://files.example.invalid/a",U2="https://files.example.invalid/b",h="a".repeat(64);
 const iden={platform_id:"P_FIXTURE",environment:"SERVER",external_account_id:"external-A"},goalA={action:"CREATE",platform_id:"P_FIXTURE",object_kind:"fixture",lesson_id:L},goalB={...goalA,lesson_id:L2};
 const err=code=>({code,message:"synthetic review"}),ev=(kind="DISPOSAL_OBSERVATION",ref="proof-A")=>({kind,ref,observed_at:T}),frame=(data,{outcome="CONFIRMED",errors=[],effects=[],evidence=[]}={})=>({outcome,errors,effects,evidence,data});
 const access={condition_ref:"condition",decision:"APPROVE",scope:{kind:"ACCESS",identity:iden,purpose:"read",valid_until:future}},retain={...access,scope:{...access.scope,kind:"RETAIN",location:"SERVER"}};
 const planAI={method:"AI",pipeline_ref:"pipeline@1",provider:"fixture",model_ref:"fixture@1",prompt_ref:"prompt@1"},usageAI={method:"AI",actual_model:"fixture@1",call_count:1},usageDet={method:"DETERMINISTIC",call_count:0};
 const grounding={field_path:"/title",sources:[{source_index:0,locator:{kind:"TEXT_RANGE",start:0,end:3}}],kind:"DIRECT"},candidate={content:{title:"abc"},grounding:[grounding],issues:[],status:"READY",usage:usageAI};
 const aiStart={content_schema:{ref:"fixture-content@1",digest:h},plan:planAI};
 const req43={lesson_id:L,sources:[{kind:"TEXT",digest:h,character_count:3}]};
 const admission={goal_index:0,status:"ACCEPTED",approval:{decision_end_id:100,item_index:0}},rejected={goal_index:0,status:"NOT_ACCEPTED",reason:err("APPROVAL")};
 const reviewed={goal:goalA,rule:{rule_ref:"fixture@1",digest:h},identity:iden,scope_key:"scope-fixture",values:{title:"abc"},assets:[],expected_effect_scopes:["effect-A"],latest_digest:h,review_digest:h,valid_until:future,shared_impact_refs:[],required_consent_refs:[],conversion:{plan:planAI,usage:usageAI,grounding:[{field_key:"title",source_kind:"LATEST_FIELD",source_ref:"latest-fixture"}]}};
 const ready={goal_index:0,status:"READY",reviewed_goal:reviewed},needs={goal_index:0,status:"INPUT_REQUIRED",issues:[{...err("INPUT_INVALID"),field:"/fixture"}],requirements:[]};
 const proofFrame=(resource_ref,proof_resource_ref=resource_ref,proof_ref="proof-A")=>frame({resource_ref,disposal:"CONFIRMED",proofs:[{resource_ref:proof_resource_ref,evidence_ref:proof_ref}]},{evidence:[ev()]});
 const execution=(effect,disposition="EFFECT_CONFIRMED")=>frame({goal_kind:"CREATE",external_target_id:"external-A",confirmed_facts:[],effect_disposition:disposition},{effects:effect?[effect]:[],evidence:[ev("EXTERNAL_OBSERVATION")]});
 const goodEffect={scope:"effect-A",outcome:"CONFIRMED",evidence_refs:["proof-A"]};
 const fixtures=[],controls=[];
 function control(name,k,data,expected){const actual=valid(schema(k),data);controls.push({name,ops_id:k,expected,actual,pass:actual===expected,data});}
 function counter(name,k,data,rule,guard,context={},severity="P0",classification="EXISTING_WRITER_RULE_NOT_ENFORCED_BY_SCHEMA"){
  const accepted=valid(schema(k),data);fixtures.push({name,ops_id:k,severity,classification,baseline_schema_accepts:accepted,proposed_guard_accepts:!!guard,exposed:accepted&&!guard,rule,context,data});
 }
 control("valid access approval",q("Q24"),access,true);
 control("valid retention approval",q("Q25"),retain,true);
 control("missing decision",q("Q24"),{condition_ref:"c",scope:access.scope},false);
 control("duplicate same index list",q("Q27"),{preparation_end_id:1,item_indices:[0,0],decision:"APPROVE"},false);
 control("valid admission",S("ACCEPT_EXTERNAL"),frame({admissions:[admission]}),true);
 control("identical duplicate admission rejected",S("ACCEPT_EXTERNAL"),frame({admissions:[admission,admission]}),false);
 control("valid preparation fixture",S("PREPARE"),frame({items:[ready]}),true);
 control("valid AI candidate fixture",S("CONVERT_LESSON"),frame(candidate),true);
 control("READY with issue rejected",S("CONVERT_LESSON"),frame({...candidate,issues:[{field_path:"/title",code:"MISSING",message:"missing",source_indices:[]}]}),false);
 control("review required without issues rejected",S("CONVERT_LESSON"),frame({...candidate,status:"REVIEW_REQUIRED"}),false);
 control("disposal no proof rejected",S("DISPOSE_AUTH"),frame({resource_ref:"A",disposal:"CONFIRMED",proofs:[]},{evidence:[ev()]}),false);
 control("valid disposal proof",S("DISPOSE_AUTH"),proofFrame("A"),true);
 control("already satisfied with effect rejected",S("EXECUTE_EXTERNAL"),execution(goodEffect,"OBSERVED_ALREADY_SATISFIED"),false);
 control("effect confirmed missing effect rejected",S("EXECUTE_EXTERNAL"),execution(null),false);
 control("valid effect fixture",S("EXECUTE_EXTERNAL"),execution(goodEffect),true);
 control("delete no change with new impacts rejected",S("DELETE_LESSON"),frame({lesson_id:L,changed:false,draft_removed:false,lesson_retired:false,retired_at:null,affected_acceptance_ids:[1],open_attempt_ids:[]}),false);
 control("local preserve with collection rejected",S("PRESERVE_AUTH"),frame({resource_ref:"r",location:"LOCAL",secret_disposition:"PUBLISHED",collection_ref:"collection"},{evidence:[ev("STORAGE_OBSERVATION")]}),false);
 control("valid AI START",S("CONVERT_LESSON","START"),aiStart,true);
 control("nonempty unknown field rejected",S("SAVE_LESSON","START"),{raw:"bad"},false);
 const uniqueBy=(xs,k)=>new Set(xs.map(x=>x[k])).size===xs.length;
 const partition=(xs,n)=>xs.length===n&&uniqueBy(xs,"goal_index")&&xs.every(x=>Number.isInteger(x.goal_index)&&x.goal_index>=0&&x.goal_index<n);
 counter("C01 access approval carries RETAIN",q("Q24"),retain,"Q24 requires ACCESS",retain.scope.kind==="ACCESS",{},"P0","SCHEMA_REFINEMENT");
 counter("C02 retention approval carries ACCESS",q("Q25"),access,"Q25 requires RETAIN",access.scope.kind==="RETAIN",{},"P0","SCHEMA_REFINEMENT");
 counter("C03 accepted APPROVE contradicts user DENY",S("ACCEPT_AUTH_DECISION"),frame({accepted:true,decision:"APPROVE"}),"END decision equals exact REQUEST decision","APPROVE"==="DENY",{request:{decision:"DENY"}});
 counter("C04 multiple admissions same goal index",S("ACCEPT_EXTERNAL"),frame({admissions:[admission,rejected]}),"one and only one admission per goal index",partition([admission,rejected],1),{goal_count:1});
 counter("C05 missing admission for second goal",S("ACCEPT_EXTERNAL"),frame({admissions:[admission]}),"CONFIRMED admission covers entire request",partition([admission],2),{goal_count:2});
 counter("C06 acceptance uses unapproved goal B",S("ACCEPT_EXTERNAL"),frame({admissions:[{...admission,goal_index:1}]}),"resolve approval END -> request -> prepared item and exact approved goal; index membership and goal identity equal",eq(goalA,goalB),{approved_goal:goalA,actual_goal:goalB,approved_indices:[0]});
 counter("C07 repeated prepare index with different states",S("PREPARE"),frame({items:[ready,needs]}),"one item per requested goal",partition([ready,needs],1),{goal_count:1});
 counter("C08 preparation omits one goal",S("PREPARE"),frame({items:[ready]}),"CONFIRMED partition covers all goals",partition([ready],2),{goal_count:2});
 counter("C09 correction contains no actual change",q("Q29"),{preparation_end_id:20,corrections:[{goal_index:0}]},"if correction supplied it must have nonempty answers or inherit_fields; plain reprepare omits corrections",false,{},"P1","SCHEMA_REFINEMENT");
 counter("C10 repeated goal correction",q("Q29"),{preparation_end_id:20,corrections:[{goal_index:0,answers:{title:"a"}},{goal_index:0,answers:{title:"b"}}]},"each correction item index appears once",uniqueBy([{goal_index:0},{goal_index:0}],"goal_index"),{},"P1","SCHEMA_REFINEMENT");
 counter("C11 same target field answered and inherited",q("Q29"),{preparation_end_id:20,corrections:[{goal_index:0,answers:{title:"a"},inherit_fields:["title"]}]},"normalized answer/inherit fields disjoint or explicit precedence",false,{synthetic_field:"title"},"P1","POLICY_NEEDS_FORMALIZATION");
 counter("C12 PREPARE plan AI but usage deterministic",S("PREPARE"),frame({items:[{...ready,reviewed_goal:{...reviewed,conversion:{...reviewed.conversion,usage:usageDet}}}]}),"actual path matches plan or separately recorded permitted transition",planAI.method===usageDet.method);
 counter("C13 AI candidate lacks any grounding for actual field",S("CONVERT_LESSON"),frame({...candidate,grounding:[]}),"every output field has qualified source basis",false);
 counter("C14 AI source index out of range",S("CONVERT_LESSON"),frame({...candidate,grounding:[{...grounding,sources:[{source_index:9,locator:{kind:"TEXT_RANGE",start:0,end:3}}]}]}),"source index references exact source manifest",9<req43.sources.length,{request:req43});
 counter("C15 AI locator reversed text range",S("CONVERT_LESSON"),frame({...candidate,grounding:[{...grounding,sources:[{source_index:0,locator:{kind:"TEXT_RANGE",start:3,end:1}}]}]}),"0<=start<end<=source length",3<1,{request:req43});
 counter("C16 AI plan/usage mismatch",S("CONVERT_LESSON"),frame({...candidate,usage:usageDet}),"actual conversion path equals START plan",planAI.method===usageDet.method,{start:aiStart});
 counter("C17 AI UNKNOWN asserts produced false",S("CONVERT_LESSON"),frame({produced:false},{outcome:"UNKNOWN",errors:[err("AI_RESULT_UNKNOWN")]}),"provider generation unknown distinct from no accepted usable candidate; produced needs explicit meaning or tri-state",false,{actual_candidate_generation:"UNKNOWN"},"P1","AMBIGUOUS_RESULT_SEMANTICS");
 counter("C18 disposal proof concerns other resource",S("DISPOSE_AUTH"),proofFrame("A","B"),"exact proof resource equals target and current cleanup obligation","A"==="B");
 counter("C19 disposal proof reference absent from qualified evidence",S("DISPOSE_AUTH"),proofFrame("A","A","unrelated-proof"),"proof references resolve to actual qualified evidence; fixture contains only proof-A",false,{available_evidence_refs:["proof-A"]});
 counter("C20 preserved resource differs from START",S("PRESERVE_AUTH"),frame({resource_ref:"B",location:"SERVER",secret_disposition:"PUBLISHED",collection_ref:"collection"},{evidence:[ev("STORAGE_OBSERVATION")]}),"published resource is exact reserved START resource","A"==="B",{start:{resource_ref:"A",location:"SERVER"}});
 counter("C21 material result differs from reserved URL",S("SAVE_MATERIAL"),frame({lesson_id:L,url:U2,placement:"ATTACHED",changed:true},{evidence:[ev("STORAGE_OBSERVATION")]}),"result URL equals exact immutable reservation and lesson",U===U2,{start:{reserved_url:U},request:{lesson_id:L}});
 counter("C22 Q10 draft save claims latest write",S("SAVE_LESSON"),frame({lesson_id:L,copy:"LATEST",changed:true,attached_urls:[]}),"Q10 only writes DRAFT",false,{request_ops_id:q("Q10")});
 counter("C23 save result refers to different lesson",S("SAVE_LESSON"),frame({lesson_id:L2,copy:"DRAFT",changed:true,attached_urls:[]}),"result lesson equals exact request",L===L2,{request:{lesson_id:L}});
 counter("C24 Q20 retirement success but still active",S("DELETE_LESSON"),frame({lesson_id:L,changed:true,draft_removed:false,lesson_retired:false,retired_at:null,affected_acceptance_ids:[],open_attempt_ids:[]}),"explicit retire Q20 CONFIRMED must be retired",false,{request_ops_id:q("Q20")});
 counter("C25 material removal result refers to other URL",S("REMOVE_MATERIAL"),frame({lesson_id:L,url:U2,changed:true,removed:true,cleanup_required:true}),"exact requested URL removed",U===U2,{request:{lesson_id:L,url:U}});
 counter("C26 effect confirmed with sole UNKNOWN effect",S("EXECUTE_EXTERNAL"),execution({...goodEffect,outcome:"UNKNOWN"}),"if sole required effect is unknown, actual goal cannot be effect confirmed",false,{required_effect_scopes:["effect-A"]});
 counter("C27 effect evidence ref unrelated",S("EXECUTE_EXTERNAL"),execution({...goodEffect,evidence_refs:["wrong-proof"]}),"actual scope/effect evidence resolves to qualified observations",false,{available_evidence_refs:["proof-A"]});
 counter("C28 verification says NO_EFFECT and confirms original effect",S("VERIFY_EXTERNAL"),frame({resolution:"NO_EFFECT",confirmed_facts:[]},{effects:[goodEffect],evidence:[ev("EXTERNAL_OBSERVATION")]}),"NO_EFFECT cannot coexist with confirmation of same original effect",false,{original_effect_scope:"effect-A"});
 counter("C29 Q18 prior anchor differs from reference",q("Q18"),{lesson_id:L,previous_anchor_id:30,target:{platform_id:"P_FIXTURE",object_kind:"fixture",external_id:"X"}},"previous_anchor_id equals resolved current prior binding",30===31,{record_refs:[3,31]});
 counter("C30 external approval field lacks corresponding exact decision ref",q("Q33"),{goals:[goalA],approvals:[{decision_end_id:100,item_index:0}]},"every approval decision_end_id equals actual prior decision ref",false,{record_refs:[3,101]});
 // These are missing representable facts, not merely invalid instances that pass.
 const missing=[];
 const props=(k)=>{const s=schema(k);return s.$ref?s.$defs[s.$ref.split("/").pop()].properties:s.properties??{}};
 const miss=(id,priority,problem,evidence,needed)=>missing.push({id,priority,problem,evidence,needed});
 if(!("resource_ref" in props(S("VERIFY_AUTH","START"))))miss("M01","P0","Direct auth runtime cleanup cannot be reconstructed from START alone if it ends before publishing END.",{start_fields:Object.keys(props(S("VERIFY_AUTH","START"))),cleanup_basis:by.get(S("DISPOSE_AUTH","START")).ref_rules.roles[0].allowed_ops_ids},"Before creating isolated runtime, durable exact reservation ref or independent authoritative durable runtime registry; each temporary resource tied to exact attempt.");
 if(!("binding_anchor_id" in props(S("REFLECT_EXTERNAL","START"))))miss("M02","P0","Reflect after unlink/relink: same external identity/target is not necessarily same binding incarnation. Existing causal chain may not pin the old relationship for generic READ_EXTERNAL.",{reflect_refs:by.get(S("REFLECT_EXTERNAL","START")).ref_rules.roles,read_fields:Object.keys(props(S("READ_EXTERNAL","START"))),applied_fields:Object.keys(j.physical.json_contracts.lessons_applied.items.properties)},"Pin exact relationship creation/replacement anchor in read/execute preparation and reflect; check current anchor before write, no new column necessarily.");
 const cv=by.get(S("CONVERT_LESSON","START"));if(cv.actions.nodes.some(n=>n.id==="AI02"&&n.action.includes("확정"))&&own(props(cv.id),"plan"))miss("M03","P1","START plan and content schema required before AI02 selects/finalizes them.",{start_fields:Object.keys(props(cv.id)),node:cv.actions.nodes.find(n=>n.id==="AI02")},"Separate pre-start acquisition (plan selection) from actual START checks or move later-known values to END; distinguish actual rejected pre-start vs actual started rejection.");
 const da=schema(S("DISPOSE_AUTH")),dm=schema(S("DISPOSE_MATERIAL"));
 for(const [name,s] of [["AUTH",da],["MATERIAL",dm]]){const p=s.oneOf.find(x=>x.properties.outcome.const==="FAILED")?.properties.data.properties.disposal;if(p&&!p.enum?.includes("NOT_DISPOSED"))miss("M04_"+name,"P1","Known unsuccessful physical disposal (attempted, resource still exists) is not representable as distinct state.",{allowed:p},"Separate NOT_ATTEMPTED / NOT_DISPOSED / UNKNOWN / CONFIRMED and exact observation; prior access block remains.");}
 const claimed=by.get(S("EXECUTE_EXTERNAL","START"));if(!sql.includes("scope_key")&&!sql.includes("item_index"))miss("M05","P0","Durable execution claim/unique accepted-item dispatch protocol not implemented by DDL; two workers can both create distinct START rows for same accepted item.",{start_data_fields:Object.keys(props(claimed.id)),sql_end_unique:sql.includes("uq_operation_records_end_start")},"Atomic claim across acceptance item and external scope, explicit lock/transaction protocol, exact recheck before handoff, durable recovery. DDL alone insufficient; existing spec requires writer enforcement.");
 if(!sql.includes("guard_account_update")&&!sql.includes("guard_lesson_update"))miss("M06","P1","DDL allows ordinary UPDATE of google_sub/lesson account_id/created_at if role can write directly; actual grants and trusted writer not supplied.",{ddl_guard:"record and definition immutability triggers only"},"Restrict column mutation via trusted writer and privileges or minimal identity update guard; runtime role tests.");
 miss("M07","P1","Historical referenced schema/prompt/AI pipeline/rule content must exist immutably; digest alone does not restore content.",{pins:["content_schema.ref+digest","model_ref","prompt_ref","pipeline_ref","platform rule ref+digest"]},"Retained content-addressed registry/projection and immutable publication rules; verify old-version resolution. No arbitrary DB-editable interpreter.");
 miss("M08","P1","Q29/PREPARE model provenance only in READY items; failed AI calls may be observable yet usage is not expressible in non-ready item data.",{prepared_nonready_fields:Object.keys(schema(S("PREPARE")).$defs.PreparedItem.oneOf[1].properties)},"Retain minimal actual call/validation disposition for failed/non-ready AI attempts when needed for quality, not raw prompts or responses.");
 miss("M09","P0","SAVE_LESSON REQUEST lacks exact original content by deliberate retention policy, so durable START cannot replay after crash. Correct only as synchronous non-replayable input.",{save_request_fields:Object.keys(props(q("Q10"))),save_start_fields:Object.keys(props(S("SAVE_LESSON","START")))},"Enforce no async acceptance for ID-only requests, compare durable record/actual tx outcome and return interruption; never recreate content from current draft.");
 // A small deterministic interleaving model checks risks, not database/runtime concurrency.
 const scenarios=[
 {id:"RACE01",steps:["read active","concurrent delete commits","write without recheck"],unguarded:"retired lesson may be changed",guarded:"same account/lesson gate + recheck rejects",basis:"SAVE_LESSON/DELETE_LESSON"},
 {id:"RACE02",steps:["material protection scan says unused","another transaction attaches same URL","delete old file"],unguarded:"referenced file destroyed",guarded:"exclusive URL protection/attach/disposal claim under same lock",basis:"REMOVE_MATERIAL/DISPOSE_MATERIAL"},
 {id:"RACE03",steps:["worker A scans no execution","worker B scans no execution","A inserts START","B inserts START","both handoff"],unguarded:"two actual effects",guarded:"unique accepted item and canonical scope claim before handoff",basis:"EXECUTE_EXTERNAL"},
 {id:"RACE04",steps:["old request admitted under activation 3","account retired","restored under activation 50","old request sees active=true"],unguarded:"old authority resurrected",guarded:"exact activation ancestry equals current actual activation",basis:"RESTORE_ACCOUNT/dispatch"},
 {id:"RACE05",steps:["old binding A observation","unlink A","relink same target as B","reflect A observation"],unguarded:"old relationship evidence overwrites B",guarded:"pin original binding incarnation and check same current anchor",basis:"READ_EXTERNAL/REFLECT_EXTERNAL"},
 {id:"RACE06",steps:["worker verifies current permission","account deletion commits","worker sends request"],unguarded:"new effect after deletion",guarded:"actual handoff and deletion fence share exact dispatch gate; already handed-off effect observed separately",basis:"DELETE_ACCOUNT/EXECUTE_EXTERNAL"},
 {id:"RACE07",steps:["mutation and END commit","response lost","caller blindly retries"],unguarded:"duplicate work or external effect",guarded:"reconcile exact prior record, no new effect when uncertain",basis:"all mutation/operation records"}
 ];
 const branchFailures=branches.filter(x=>!x.pass),controlFailures=controls.filter(x=>!x.pass);
 return {method:"Pinned catalog read, bounded JS validator for used JSON Schema keywords, explicit synthetic data and semantic counterexample predicates; structural traversal of every definition and every recorded terminal branch. Interleavings are design traces, not executed concurrent database tests.",counts:{definitions:j.operations.length,workflows:j.validation.tasks,static_tests:staticTests.length,static_pass:staticTests.filter(x=>x.pass).length,terminal_branches:branches.length,terminal_branch_pass:branches.filter(x=>x.pass).length,controls:controls.length,control_pass:controls.filter(x=>x.pass).length,negative_cases:fixtures.length,schema_accepts_negative:fixtures.filter(x=>x.baseline_schema_accepts).length,exposed:fixtures.filter(x=>x.exposed).length,review_findings:missing.length,interleaving_traces:scenarios.length},static_tests:staticTests,branch_failures:branchFailures,controls,counterexamples:fixtures,missing_or_unresolved:missing,interleaving_traces:scenarios,limitations:["Not a standards-conformant JSON Schema implementation; only used keyword subset tested. Fixture timestamps and IDs synthetic.","The proposed guards are explicit reference expectations, not current writer implementation. Acceptance at schema level does not prove a runtime bug where documented writer rules already forbid it. Some findings require design clarification, not a new table.","No real PostgreSQL execution, standard validator over entire repository catalog, concurrent transactions, implementation, AI provider, or platform survey. Local psql/postgres/initdb absent; raw GitHub DNS unavailable. No implementation changes."]};
}
const [catalog,ddl]=process.argv.slice(2);
if(!catalog||!ddl)throw new Error("Pass catalog JSON and DDL paths");
const result=verify(JSON.parse(fs.readFileSync(catalog,"utf8")),fs.readFileSync(ddl,"utf8"));
process.stdout.write(JSON.stringify(result,null,2)+"\n");
if(result.counts.static_pass!==result.counts.static_tests||result.counts.terminal_branch_pass!==result.counts.terminal_branches||result.counts.control_pass!==result.counts.controls)process.exitCode=1;

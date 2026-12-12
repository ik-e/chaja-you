// Rebuild and audit V17 candidate. No live DB or external action.
import fs from 'node:fs';
import crypto from 'node:crypto';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
const str=p=>fs.readFileSync(new URL(p,import.meta.url),'utf8');
function build(v09,v11,v16){
 const copy=x=>JSON.parse(JSON.stringify(x)),defs=copy(v09.schema_registry.$defs),tasks=copy(v09.tasks),dispatch={TASK:copy(v09.schema_dispatch.TASK),END:copy(v09.schema_dispatch.END)};
 // Reproduce the reviewed V10 service-schema transformations only, in its original order.
 const action="CONVERT_PLATFORM_INPUT",step="CHECK_SOURCE_RULE",code="INPUT_INVALID",m=tasks[action].step_error_map[code];
 if(!m.includes(step))m.unshift(step);
 defs["END_ERROR_"+action].oneOf.find(x=>x.properties.code.const===code).properties.step.enum=[...m];
 const hasResult=(key,value)=>({type:"object",properties:{result:{type:"object",properties:{[key]:value},required:[key]}},required:["result"]});
 const hasErrors=items=>({type:"object",properties:{errors:{contains:{anyOf:items}}},required:["errors"]});
 const matching=(a,unit,outcome)=>Object.entries(tasks[a].step_error_map).flatMap(([c,steps])=>{
  if(!steps.includes(unit)||outcome&&!v09.error_catalog[c].outcomes.includes(outcome))return [];
  const props={code:{const:c}},required=["code"];if(steps.length>1){props.step={const:unit};required.push("step")}if(c==="UNCLASSIFIED"&&outcome){props.certainty={const:outcome};required.push("certainty")}return [{type:"object",properties:props,required}];
 });
 for(const a of ["CREATE_EXTERNAL","UPDATE_EXTERNAL","DELETE_EXTERNAL"]){
  const s=defs["END_"+a];s.allOf??=[];
  const early=[...matching(a,"VERIFY_APPROVAL_RULE"),...matching(a,"CHECK_DUPLICATE_AND_CLAIM")];
  s.allOf.push({if:hasErrors(early),then:{properties:{result:{properties:{effect_state:{const:"NOT_ATTEMPTED"}},allOf:["target","observed_status","confirmed_facts","local_apply","observation_ref"].map(k=>({not:{required:[k]}}))}}}});
  for(const [local,outcome] of [["FAILED","FAILED"],["UNKNOWN","UNKNOWN"]]){
   s.allOf.push({if:hasResult("local_apply",{const:local}),then:{required:["errors"],properties:{result:{required:["effect_state","observation_ref"],properties:{effect_state:{enum:["CONFIRMED","PARTIAL"]}}},errors:{contains:{anyOf:matching(a,"APPLY_LESSON",outcome)}}}}});
  }
  s.allOf.push({if:hasResult("local_apply",{const:"APPLIED"}),then:{properties:{result:{required:["effect_state","observation_ref"],properties:{effect_state:{enum:["CONFIRMED","PARTIAL"]}}}},not:hasErrors(matching(a,"APPLY_LESSON"))}});
 }
 const read=defs.END_READ_EXTERNAL;read.allOf??=[];read.allOf.push({if:hasResult("query_result",{const:"FOUND"}),then:{properties:{result:{required:["targets"],properties:{targets:{minItems:1}}}}}});
 // V11 replaced only historical REQUEST/RESPONSE definitions; V12 supersedes those.
 for(const [k,x] of Object.entries(v16.replace_schema_defs))defs[k]=copy(x);
 const before=copy({PRESERVE_AUTH:defs.END_PRESERVE_AUTH,SYNC_APPLIED_LESSON:defs.END_SYNC_APPLIED_LESSON});
 // V17: server collection reference is only retained for actual SERVER resource; context enforces conditional requiredness.
 const preserve=defs.END_PRESERVE_AUTH;
 preserve.oneOf[0].properties.result.required=["observation_ref"];
 const storedRule=preserve.allOf.find(x=>x.if?.properties?.result?.properties?.storage_state?.const==="STORED");
 storedRule.then.properties.result.required=["observation_ref"];
 // V05 explicitly supports a real URL-only projection change with zero normalized content fields.
 const sync=defs.END_SYNC_APPLIED_LESSON.oneOf[0].properties.result;
 sync.allOf=[{if:{type:"object",properties:{changed:{const:false}},required:["changed"]},then:{not:{required:["reflected_fields"]}}}];
 // Keep nonempty array if present, and verify actual accepted fields / exact URL-only change in the contextual guard.
 const binding=copy(v16.binding);
 const find=(a,t)=>binding.service_inventory.rows.find(r=>r.action===a&&r.type===t);
 const pr=find("PRESERVE_AUTH","END");pr.success_required=["observation_ref"];pr.conditional_required={collection_ref:"Exact resolved SERVER location and actual confirmed storage/success; forbidden for LOCAL server-collection projection; actual location/resource proof required."};pr.projection_override="V17#/schema_registry/$defs/END_PRESERVE_AUTH";pr.status="CANDIDATE_LOCAL_ACTIVATION_HOLD";
 const sr=find("SYNC_APPLIED_LESSON","END");sr.conditional_required={reflected_fields:"Exact nonempty accepted normalized content field paths when actually reflected. Omit only for no such fields (e.g. qualified URL-only change). changed=false cannot carry accepted paths."};sr.projection_override="V17#/schema_registry/$defs/END_SYNC_APPLIED_LESSON";
 const rm=find("REMOVE_MATERIAL","TASK");rm.record_refs.roles.push({role:"staged_material",targets:["END:SAVE_MATERIAL"],condition:"Exact owned STAGED END for actual stage abandonment or its same-stage confirmed no-op, only when not uniquely recoverable from exact causal REQUEST. Must resolve original SAVE TASK reserved_url, owner/lesson, placement, actual lifecycle and no protected use; consumed stage is not abandonable.",status:"CONDITIONAL_API_BINDING_OPEN"});
 // Keep exact service shape, plus only definitions transitively required by its dispatch. No REQUEST/RESPONSE schema clones.
 const kept={},vis=new Set();
 function traverse(x){if(!x||typeof x!=="object")return;if(x.$ref){const k=x.$ref.split("/").pop();if(!Object.hasOwn(defs,k))throw Error("unresolved ref "+k);include(k);}Object.values(x).forEach(traverse);}
 function include(k){if(vis.has(k))return;vis.add(k);kept[k]=defs[k];traverse(defs[k]);}
 for(const t of ["TASK","END"])for(const k of Object.values(dispatch[t]))include(k);
 const task_meta=Object.fromEntries(Object.entries(tasks).map(([action,t])=>[action,{purpose:t.purpose,status:t.status,success_condition:t.success_condition,step_error_map:t.step_error_map,errors:t.errors,source_families:t.source_families}]));
 const error_catalog=Object.fromEntries(Object.entries(v09.error_catalog).filter(([code])=>Object.values(tasks).some(t=>Object.hasOwn(t.step_error_map,code))));
 return {schema_registry:{$schema:v09.schema_registry.$schema,$defs:kept},schema_dispatch:dispatch,binding,task_meta,error_catalog,before};
}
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
function audit(v09,v10,v11,v14,v16,v05,design,lesson,prior,built,pins){
 const cases=[],copy=x=>JSON.parse(JSON.stringify(x)),stable=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(stable).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}",eq=(a,b)=>stable(a)===stable(b);
 const test=(id,actual,expected,kind="SOURCE")=>cases.push({id,kind,actual,expected,pass:eq(actual,expected)});
 const defs=built.schema_registry.$defs,rows=built.binding.service_inventory.rows,api=built.binding.api_inventory.rows,shape=(t,a,x)=>validate(defs[built.schema_dispatch[t][a]],x,defs);
 test("all V16 pinned sources match actual Git blobs",pins.every(x=>x.expected===x.actual),true);
 test("physical 4/33/8 retained",[design.physical.table_count,design.physical.column_count,design.physical.tables.operations.length],[4,33,8]);
 test("service dispatch 25 TASK and 25 END",[Object.keys(built.schema_dispatch.TASK).length,Object.keys(built.schema_dispatch.END).length],[25,25]);
 test("service inventory exact 50 unique keys",new Set(rows.map(x=>x.type+":"+x.action)).size,50);
 test("service dispatch and inventory agree",rows.every(x=>built.schema_dispatch[x.type][x.action]===x.schema),true);
 test("API binding 33 rows identical, no invented contracts",api, v16.binding.api_inventory.rows);
 test("no independent API schema dispatch",Object.keys(built.schema_dispatch).sort(),["END","TASK"]);
 test("all transitive defs exist",Object.values(defs).every(x=>[...JSON.stringify(x).matchAll(/"\$ref":"#\/\$defs\/([^"]+)"/g)].every(m=>Object.hasOwn(defs,m[1]))),true);
 test("V11 changes request-only",Object.keys(v11.targeted_patch.replace_schema_defs).every(x=>/^(ADMISSION_|REQUEST_|RESPONSE_)/.test(x)),true);
 test("V10 exact reviewed code references",v10.includes('const action="CONVERT_PLATFORM_INPUT",step="CHECK_SOURCE_RULE",code="INPUT_INVALID"')&&v10.includes('const read=d.END_READ_EXTERNAL'),true);
 test("V10 conversion mapping preserved",built.task_meta.CONVERT_PLATFORM_INPUT.step_error_map.INPUT_INVALID.includes("CHECK_SOURCE_RULE"),true);
 test("V16 four END definitions exactly preserved",Object.entries(v16.replace_schema_defs).every(([k,s])=>eq(defs[k],s)),true);
 test("V05 LOCAL null collection source",v05.operations.find(x=>x.id==="PRESERVE_AUTH@1.END").data_schema.oneOf[0].properties.data.allOf[0].then.properties.collection_ref.type,"null");
 test("V05 URL-only sync source",v05.operations.find(x=>x.id==="REFLECT_EXTERNAL@1.START").actions.semantic_rules.some(s=>s.includes("URL-only")&&s.includes("empty list")),true);
 test("Q42 stage conditional role source",v05.operations.find(x=>x.id==="Q42@1.REQUEST").ref_rules.roles.some(r=>r.role==="staged_material"),true);
 test("current stage condition included",rows.find(x=>x.type==="TASK"&&x.action==="REMOVE_MATERIAL").record_refs.roles.some(r=>r.role==="staged_material"&&r.status==="CONDITIONAL_API_BINDING_OPEN"),true);
 test("accounts stored shape unchanged",lesson.$defs.StoredSettings.oneOf.length,3);
 test("prior reviews present",prior.every(x=>x.counts.passed===x.counts.total),true);
 // Verify all actual schema keywords are recognized by this targeted shape evaluator (format not asserted).
 const supported=new Set(["$ref","type","const","enum","minimum","maximum","exclusiveMinimum","exclusiveMaximum","multipleOf","minLength","maxLength","pattern","format","description","title","default","examples","properties","required","additionalProperties","minProperties","maxProperties","items","minItems","maxItems","uniqueItems","contains","minContains","maxContains","allOf","anyOf","oneOf","not","if","then","else","$comment"]);
 const unknown=new Set();function scan(s){if(!s||typeof s!=="object")return;for(const [k,x] of Object.entries(s)){if(!supported.has(k))unknown.add(k);if(k==="properties")Object.values(x).forEach(scan);else if(["items","contains","additionalProperties","not","if","then","else"].includes(k))scan(x);else if(["allOf","anyOf","oneOf"].includes(k))x.forEach(scan);}}Object.values(defs).forEach(scan);test("unsupported structural schema keywords",[...unknown],[]);
 // Normal historical fixtures: project only V16 derived fields; correct V14 SYNC fixture with actual accepted path.
 for(const z of v14.normal_fixtures){let x=copy(z.payload);if(z.type==="END"&&x.outcome==="SUCCESS"){const m=v16.replace_success_metadata[z.action];for(const k of m?.success_removed??[])delete x.result[k];if(x.result&&Object.keys(x.result).length===0&&m?.success_result_optional)delete x.result;if(z.action==="SYNC_APPLIED_LESSON")x.result.reflected_fields=["/lesson/title"];}
 test("normal "+z.type+" "+z.action,shape(z.type,z.action,x),true,"SHAPE");}
 // Reproduce the two source-backed incompatibilities without inventing actual runtime behavior.
 const end=(a,x)=>shape("END",a,x),local={outcome:"SUCCESS",result:{observation_ref:"proof-local"}},server={outcome:"SUCCESS",result:{collection_ref:"collection-1",observation_ref:"proof-server"}},urlOnly={outcome:"SUCCESS",result:{changed:true}};
 test("old LOCAL no collection rejected",validate(built.before.PRESERVE_AUTH,local,defs),false,"COUNTEREXAMPLE");
 test("old URL-only sync rejected",validate(built.before.SYNC_APPLIED_LESSON,urlOnly,defs),false,"COUNTEREXAMPLE");
 test("new LOCAL success shape",end("PRESERVE_AUTH",local),true,"SHAPE");
 test("new SERVER success unchanged shape",end("PRESERVE_AUTH",server),true,"SHAPE");
 test("new LOCAL known stored partial shape",end("PRESERVE_AUTH",{outcome:"FAILED",result:{storage_state:"STORED",observation_ref:"proof-local"},errors:[{code:"DB_WRITE_FAILED"}]}),true,"SHAPE");
 test("known stored without observation still rejected",end("PRESERVE_AUTH",{outcome:"FAILED",result:{storage_state:"STORED"},errors:[{code:"DB_WRITE_FAILED"}]}),false,"SHAPE");
 test("new URL-only sync shape",end("SYNC_APPLIED_LESSON",urlOnly),true,"SHAPE");
 test("no-op cannot record reflected fields",end("SYNC_APPLIED_LESSON",{outcome:"SUCCESS",result:{changed:false,reflected_fields:["/lesson/title"]}}),false,"SHAPE");
 test("empty reflected array omitted, not persisted",end("SYNC_APPLIED_LESSON",{outcome:"SUCCESS",result:{changed:true,reflected_fields:[]}}),false,"SHAPE");
 test("V16 rejects duplicate success changed",end("REMOVE_MATERIAL",{outcome:"SUCCESS",result:{removal_kind:"ATTACHED",changed:true}}),false,"SHAPE");
 test("V16 rejects duplicate success access_blocked",end("TERMINATE_AUTHORITY",{outcome:"SUCCESS",result:{access_blocked:true}}),false,"SHAPE");
 test("V16 failure preserves independent access effect",end("UPDATE_SETTINGS",{outcome:"FAILED",result:{access_effects:[{resource_ref:"res1",state:"BLOCKED"}]},errors:[{code:"DB_WRITE_FAILED"}]}),true,"SHAPE");
 test("V10 FOUND requires nonempty targets",end("READ_EXTERNAL",{outcome:"SUCCESS",result:{query_result:"FOUND",targets:[],observation_ref:"obs"}}),false,"SHAPE");
 test("V10 exact conversion INPUT_INVALID step",end("CONVERT_PLATFORM_INPUT",{outcome:"FAILED",errors:[{code:"INPUT_INVALID",step:"CHECK_SOURCE_RULE"}]}),true,"SHAPE");
 // Two new conditional writer guards: shape alone never grants authority or proves actual effects.
 function preserve(x,c){
  if(!end("PRESERVE_AUTH",x)||!c.terminal||!c.commitKnown)return false;const r=x.result??{},actual=c.actual??{};
  if(x.outcome!==c.verdict)return false;
  if(Object.hasOwn(r,"collection_ref")&&(!c.locationExact||c.location!=="SERVER"||r.collection_ref!==actual.collection_ref||!c.nonBearer))return false;
  const stored=x.outcome==="SUCCESS"||r.storage_state==="STORED";
  if(stored){if(!c.locationExact||!c.resourceExact||!c.durableReservation||!c.proofExact||!c.authorizedAtWrite||r.observation_ref!==actual.observation_ref)return false;if(c.location==="SERVER"){if(!Object.hasOwn(r,"collection_ref")||r.collection_ref!==actual.collection_ref||!c.nonBearer)return false;}else if(c.location!=="LOCAL"||Object.hasOwn(r,"collection_ref"))return false;}
  if(x.outcome==="SUCCESS"&&(!c.authorizedAtCommit||!c.actualPlacement))return false;
  if(x.outcome!=="SUCCESS"&&actual.storage_state!==undefined&&r.storage_state!==actual.storage_state)return false;
  return true;
 }
 const ctx={terminal:true,commitKnown:true,verdict:"SUCCESS",locationExact:true,location:"LOCAL",resourceExact:true,durableReservation:true,proofExact:true,authorizedAtWrite:true,authorizedAtCommit:true,actualPlacement:true,nonBearer:true,actual:{observation_ref:"proof-local"}};
 const sc={...ctx,location:"SERVER",actual:{collection_ref:"collection-1",observation_ref:"proof-server"}};
 for(const [id,x,c,e] of [["local exact",local,ctx,true],["server exact",server,sc,true],["server missing ref",local,{...sc,actual:{...sc.actual,observation_ref:"proof-local"}},false],["local fake collection",server,{...ctx,actual:sc.actual},false],["unknown location",local,{...ctx,locationExact:false},false],["unproved local storage",local,{...ctx,proofExact:false},false],["no reservation",local,{...ctx,durableReservation:false},false],["expired before commit",local,{...ctx,authorizedAtCommit:false},false],["bearer collection",server,{...sc,nonBearer:false},false],["commit unknown",local,{...ctx,commitKnown:false},false]])test("preserve guard "+id,preserve(x,c),e,"CONTEXT_MODEL");
 const partial={outcome:"FAILED",result:{storage_state:"STORED",observation_ref:"proof-local"},errors:[{code:"DB_WRITE_FAILED"}]};const pc={...ctx,verdict:"FAILED",authorizedAtCommit:false,actualPlacement:false,actual:{observation_ref:"proof-local",storage_state:"STORED"}};
 test("preserve partial actual local storage retained",preserve(partial,pc),true,"CONTEXT_MODEL");
 test("preserve partial storage fact omitted",preserve({outcome:"FAILED",errors:[{code:"DB_WRITE_FAILED"}]},pc),false,"CONTEXT_MODEL");
 function sync(x,c){if(!end("SYNC_APPLIED_LESSON",x)||x.outcome!=="SUCCESS"||!c.terminal||!c.commitKnown||!c.evidenceExact||!c.ownerExact||!c.oneRelation||!c.currentHead||!c.anchorMatch)return false;const r=x.result,fields=c.acceptedFields??[];if(r.changed!==c.actualChanged||!eq(r.reflected_fields??[],fields))return false;return r.changed?(fields.length>0||c.qualifiedUrlOnly===true):fields.length===0&&!c.qualifiedUrlOnly;}
 const sy={terminal:true,commitKnown:true,evidenceExact:true,ownerExact:true,oneRelation:true,currentHead:true,anchorMatch:true,actualChanged:true,acceptedFields:[],qualifiedUrlOnly:true};
 test("sync actual URL-only change",sync(urlOnly,sy),true,"CONTEXT_MODEL");
 test("sync omitted actual field rejected",sync(urlOnly,{...sy,acceptedFields:["/lesson/title"],qualifiedUrlOnly:false}),false,"CONTEXT_MODEL");
 test("sync no actual effect rejected",sync(urlOnly,{...sy,actualChanged:false,qualifiedUrlOnly:false}),false,"CONTEXT_MODEL");
 test("sync accepted field explicit",sync({outcome:"SUCCESS",result:{changed:true,reflected_fields:["/lesson/title"]}},{...sy,acceptedFields:["/lesson/title"],qualifiedUrlOnly:false}),true,"CONTEXT_MODEL");
 test("sync stale head",sync(urlOnly,{...sy,currentHead:false}),false,"CONTEXT_MODEL");
 test("sync ambiguous relation",sync(urlOnly,{...sy,oneRelation:false}),false,"CONTEXT_MODEL");
 test("sync old anchor",sync(urlOnly,{...sy,anchorMatch:false}),false,"CONTEXT_MODEL");
 test("sync exact no-op",sync({outcome:"SUCCESS",result:{changed:false}},{...sy,actualChanged:false,qualifiedUrlOnly:false}),true,"CONTEXT_MODEL");
 // Inventory-level comparison for projected field names, not actual API/service source binding.
 function collect(s,path){const out=new Set();function w(x){if(!x||typeof x!=="object")return;const target=path==="result"?x.properties?.result:x;if(target?.properties)Object.keys(target.properties).forEach(k=>out.add(k));for(const k of ["oneOf","anyOf","allOf"])for(const z of x[k]??[])w(z);}w(s);return [...out].sort();}
 const mismatch=rows.flatMap(r=>{const s=defs[r.schema],actual=collect(s,r.type==="END"?"result":"data"),declared=(r.type==="END"?r.result_fields:r.data_fields).slice().sort();return eq(actual,declared)?[]:[{type:r.type,action:r.action,actual,declared}];});
 test("inventory field names match materialized definitions",mismatch,[]);
 return {counts:{total:cases.length,passed:cases.filter(x=>x.pass).length,failed:cases.filter(x=>!x.pass).length,by_kind:Object.fromEntries([...new Set(cases.map(x=>x.kind))].map(k=>[k,cases.filter(x=>x.kind===k).length]))},schema_defs:Object.keys(defs).length,cases};
}
const v09=read('../operations-review-v09.json'),v10=str('../operations-review-v10-patch.mjs'),v11=read('../operations-data-contract-v11.json'),v14=read('../operations-task-end-verification-v14.json'),v16=read('../operations-recording-contract-v16.json'),v05=read('../db-operations-review-v05.json'),design=read('./design.json'),lesson=read('./lesson-content-v02/json-values.schema.json');
const prior=['applied','materials','platform-reference','accounts-settings'].map(x=>read('./'+x+'-validation-20261212.json'));
const blob=p=>{const b=fs.readFileSync(new URL(p,import.meta.url));return crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex');};
const pins=v16.sources.map(x=>({path:x.path,expected:x.blob,actual:blob('../'+x.path.split('/').pop())}));
const built=build(v09,v11,v16),saved=read('./operations-data-v17.json');
const r=audit(v09,v10,v11,v14,v16,v05,design,lesson,prior,built,pins);
const stable=x=>x===null||typeof x!=='object'?JSON.stringify(x):Array.isArray(x)?'['+x.map(stable).join(',')+']':'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+stable(x[k])).join(',')+'}';
for(const k of ['schema_registry','schema_dispatch','binding','task_meta','error_catalog'])if(stable(saved[k])!==stable(built[k]))throw Error('materialization mismatch: '+k);
console.log(JSON.stringify(r,null,2));if(r.counts.failed)process.exitCode=1;

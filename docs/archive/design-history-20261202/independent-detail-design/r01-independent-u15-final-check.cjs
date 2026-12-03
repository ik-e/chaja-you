// U15 pinned snapshot selected design checks. Node 18+ and Git; run from repository root.
// Does not execute PostgreSQL, HTTP, browser, provider, or full JSON Schema validation.
const cp=require('node:child_process');
const manifest={
  "p": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-purpose-first-v11.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "2d6d786a523d97355da13fa209de39b8ee7862bd"
  },
  "s": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-native-schema-v11.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "fa4d107a5428512d6625f532c39ea579b586c301"
  },
  "t": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-native-trace-v11.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "74b2a6f823834edbb6592db7bbcfed1c27340dc7"
  },
  "db": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r02-independent-native-dictionary-v11.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "cc6ca392d73e0bb40f31e6c1f56ec24c0f57f033"
  },
  "st": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r02-independent-native-structures-v11.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "bd379765a0daf912d3ac2c1a30e33d8628f81bd0"
  },
  "sql": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r02-independent-native-schema-v11.sql",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "f8e56f26d15a13b3a734b1083d37a2ae4c2b1677"
  },
  "u": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-semantic-work-units-v01.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "eae55f8a7ba88d6d11e640a795c8b3c17af15f87"
  },
  "a": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-purpose-audit-v01.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "3b1e66d36a64a741bf5c8edf748afdcdc11e1964"
  },
  "o": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-operations-evaluation-v01.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "e35f6ba48a53219c7567f63dad2ffdaaaaf40513"
  },
  "e": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r05-independent-external-integration.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "d3e04934812b9f510bb8e8633c0aa2c2d65f139c"
  },
  "process": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r03-independent-service-process-detail.json",
    "ref": "12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb",
    "blob": "a3fd64357b8dd0f025350d4670fbf4cf7a031f77"
  },
  "plan": {
    "path": "docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.json",
    "ref": "5b764ef43e7646a93b7657cd937b70e0a9c836ff",
    "blob": "d3cac078a8e0d1898e0e249e670327497c657b07"
  },
  "story": {
    "path": "docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-user-stories.json",
    "ref": "5b764ef43e7646a93b7657cd937b70e0a9c836ff",
    "blob": "d4e41db3112a3f2e8cd453b7a0684be60e3c8713"
  },
  "state": {
    "path": "docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-state-transition-ledger.json",
    "ref": "5b764ef43e7646a93b7657cd937b70e0a9c836ff",
    "blob": "9f836a66478256955fa29889e4f65f248f1dc5f4"
  },
  "baseline": {
    "path": "docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-baseline.json",
    "ref": "5b764ef43e7646a93b7657cd937b70e0a9c836ff",
    "blob": "804f20270501cc87f18393b250ba8428e76fd2bb"
  },
  "criteria": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/service-criteria-v0.3.json",
    "ref": "42c56c7d5496827255a506c631eb690194c8a4b9",
    "blob": "94691cfce3c731449fc830c27920f09d16fe16a8"
  },
  "metrics": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/measurement-v0.2.json",
    "ref": "42c56c7d5496827255a506c631eb690194c8a4b9",
    "blob": "96b48b11affa7e9afb1723466cc06677a0a9580a"
  },
  "ops": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/operations-v0.3.json",
    "ref": "42c56c7d5496827255a506c631eb690194c8a4b9",
    "blob": "3e80e2981953cefebd5727b5b1cf5ebbb3968089"
  },
  "gate": {
    "path": "docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json",
    "ref": "498942e1661dc95216c8e5141bf8ec16e8b501e7",
    "blob": "9df34e576f8a7c63c7ee84d01893a77631ce0360"
  }
};
const dataKeys=["p","s","t","db","st","sql","u","a","o","e","process"];
function verify(data,source){
 const {p,s,t,db,st,sql,u,a,o,e,process}=data,{plan,story,state,baseline,criteria,metrics,ops,gate}=source;
 const rows=[],check=(group,id,pass,detail)=>rows.push({group,id,pass:!!pass,...(detail?{detail}: {})}),map=(ar,key="id")=>Object.fromEntries(ar.map(x=>[x[key],x])),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&new Set(a).size===a.length&&a.every(x=>b.includes(x)),exists=(a,m)=>Array.isArray(a)&&a.every(x=>Object.hasOwn(m,x));
 const R=map(p.routes),S=map(story.stories),T=map(t.actions),SA=map(story.action_review),AR=map(t.api_stories),UR=map(t.ui_stories),UI=map([...t.screens,...t.panels]),C=map(p.components),TX=map(p.transactions),FT=map(a.feature_trace),D=map(db.tables,"name"),defs=s.$defs;
 for(const f of plan.core_features){let v=FT[f.id];check("planning_feature",f.id,v&&f.action===v.action&&f.output===v.output&&v.stories.length&&exists(v.stories,S)&&v.stories.every(id=>AR[id]&&UR[id]&&UR[id].screen_refs.length>0));}
 for(const x of story.stories){let a=AR[x.id],b=UR[x.id];let annotation={US45:" U13 A26 active impact or minimal retirement status; A15 acceptance only, no external/physical deletion.",US47:" U13 accepted DELETING blocks OWN, no post-loss generic receipt; exact final result path H04.",US48:" U13 revoke receipt fence only, W03 current cleanup and separate official provider revoke HOLD."}[x.id]??"";check("story",x.id,a&&b&&a.title===x.title&&(a.acceptance===x.acceptance||a.acceptance===x.acceptance+annotation)&&same(a.route_refs,b.route_refs)&&exists(a.route_refs,R)&&exists(b.screen_refs,UI)&&a.route_refs.every(id=>R[id].stories.includes(x.id)));}
 for(const x of story.action_review){let y=T[x.id];check("action",x.id,y&&same(x.stories,y.stories)&&eq(x.svo,y.svo)&&exists(y.screens,UI)&&exists(y.api_refs,R));}
 const owned=new Set(u.units.slice(0,14).flatMap(x=>x.action_refs)),outside=t.actions.filter(x=>!owned.has(x.id));
 for(const x of outside)check("conditional_action",x.id,x.stories.length===0&&x.api_refs.length===0&&["HOLD_NO_ENDPOINT","HOLD_INTERNAL","LOCAL_RECOVERY_CONDITIONAL_NO_SERVER_ENDPOINT","EXCLUDED"].includes(x.mode));
 for(const x of p.routes){const schemas=[x.request.path,x.request.query,x.request.body,x.response.success_schema,x.response.error_schema].filter(Boolean);const tx=x.transaction==="read"?x.method==="GET":x.transaction==="no durable write"?x.id==="A35":x.transaction.split("/").every(id=>Object.hasOwn(TX,id));check("route",x.id,schemas.every(k=>Object.hasOwn(defs,k))&&exists(x.stories,S)&&exists(x.consumers,UI)&&exists(x.providers,C)&&x.providers.length>0&&tx&&x.stories.every(id=>AR[id].route_refs.includes(x.id))&&x.consumers.every(id=>UI[id].routes.includes(x.id)));}
 for(const x of [...t.screens,...t.panels])check("ui",x.id,exists(x.routes,R)&&x.routes.every(id=>R[id].consumers.includes(x.id))&&(!x.stories||exists(x.stories,S)&&x.stories.every(id=>UR[id].screen_refs.includes(x.id)))&&(!x.parents||exists(x.parents,UI)));
 for(const x of p.transactions)check("transaction",x.id,exists(x.tables,D)&&x.actions.every(id=>SA[id]||/^W05-Q/.test(id)));
 for(let i=0;i<state.rows.length;i++){const x=state.rows[i],y=process.transitions[i];check("state_source_trace",`${x.axis}:${x.action}:${i+1}`,y&&["axis","action","owner","from","to","condition","actor","scope"].every(k=>eq(x[k],y[k]))&&T[x.action]&&(owned.has(x.action)||outside.some(z=>z.id===x.action)));}
 let refCount=0;const walk=(x,f)=>{if(x&&typeof x==="object"){f(x);for(const v of Object.values(x))walk(v,f)}};
 for(const [k,v] of Object.entries(defs)){let bad=[];walk(v,x=>{if(x.$ref){refCount++;if(!x.$ref.startsWith("#/$defs/")||!Object.hasOwn(defs,x.$ref.slice(8)))bad.push(x.$ref)}});check("schema_reference",k,bad.length===0,bad.length?bad.join(","):undefined);}
 for(const [k,v] of Object.entries(st.schemas))check("storage_shape",k,Object.hasOwn(defs,v.type==="native_schema_ref"?v.ref:"Store_"+k));
 const sqlTables={};for(const m of sql.matchAll(/CREATE TABLE\s+([a-z_]+)\s*\(\n([\s\S]*?)\n\);/g)){sqlTables[m[1]]=m[2].split("\n").map(l=>l.match(/^\s{2}([a-z_][a-z0-9_]*)\s+([a-z][a-z0-9_]*(?:\[\])?)(?:\s|,|$)/)).filter(Boolean).map(m=>({name:m[1],type:m[2]})).filter(m=>!["constraint","primary","unique","foreign","check"].includes(m.name));}
 for(const tab of db.tables){const actual=sqlTables[tab.name]||[],actualMap=map(actual,"name");check("table",tab.name,same(actual.map(x=>x.name),tab.fields.map(x=>x.name)));for(const f of tab.fields)check("column",tab.name+"."+f.name,actualMap[f.name]?.type===f.type&&!!f.meaning&&!!f.requiredness&&Object.hasOwn(f,"sample")&&(!f.schema_ref||Object.hasOwn(st.schemas,f.schema_ref)));}
 for(const x of e.goals){const y=story.platform_goal_templates.find(z=>z.id===x.id);check("external_goal",x.id,y&&x.story===y.story&&x.scope===y.scope&&x.operation===y.operation&&same(x.effects.map(q=>q.action),y.semantic_effects.semantic_all)&&eq(x.verification,y.verification)&&eq(x.additional_mandatory,y.additional_mandatory)&&x.actual_support==="HOLD"&&x.actual_delegation==="HOLD");}
 for(const x of e.supplemental)check("supplemental",x.id,x.activation==="HOLD");
 const M=map(o.metric_trace),roles=map(criteria.metric_roles,"metric_ref"),OC=map(o.service_criteria);
 for(const x of metrics.metrics){const y=M[x.id],r=roles[x.id];check("metric",x.id,y&&r&&y.revision===x.revision&&y.name===x.name&&y.unit===x.unit&&y.type===x.type&&same(y.scenario_refs,x.scenario_refs)&&same(y.stage_refs,x.stage_refs)&&y.role===r.role&&y.required===(r.role==="REQUIRED_CONDITION_WHEN_APPLICABLE")&&y.status==="NOT_EVALUATED"&&exists(y.components,C));}
 for(const x of criteria.service_criteria){const y=OC[x.id];check("criterion",x.id,y&&["revision","name","definition","measurement","acceptance","response_direction"].every(k=>eq(x[k],y[k]))&&same(x.required_condition_refs,y.required_condition_refs)&&y.assessment==="NOT_EVALUATED");}
 for(const x of criteria.numeric_target_candidates){const y=o.numeric_targets.find(q=>q.goal_ref===x.goal_ref);check("numeric_target",x.goal_ref,y&&y.metric_ref===x.metric_ref&&y.value===null&&y.actual_value===null&&y.enabled===false);}
 for(const x of ops.response_modes){const y=o.response_modes.find(q=>q.id===x.id);check("operation_mode",x.id,y&&["name","trigger","action","scope","review","close"].every(k=>eq(x[k],y[k]))&&y.enabled===false);}
 for(const x of gate.gate.tests){const y=o.gate_reuse.find(q=>q.gate_id===x.id);check("product_gate",x.id,y&&x.execution==="not_run"&&x.scenario===y.scenario&&x.expected===y.expected);}
 for(const x of u.units.slice(0,14)){let v=x.review.validation;check("prior_unit_record",x.id,x.status==="DESIGN_REVIEW_COMPLETE_CONDITIONAL_IMPLEMENTATION"&&v.total===v.tests.length&&v.passed===v.total&&v.tests.every(x=>x.pass));}
 check("count","features",plan.core_features.length===29);check("count","stories",story.stories.length===48&&AR.US48&&t.api_stories.length===48&&t.ui_stories.length===48);check("count","actions",story.action_review.length===349&&t.actions.length===349&&outside.length===26);
 check("count","physical",Object.keys(sqlTables).length===9&&db.tables.length===9&&db.tables.reduce((n,x)=>n+x.fields.length,0)===97&&p.counts.relations===9&&p.counts.columns===97);
 check("count","route",p.routes.length===40&&new Set(p.routes.map(x=>x.method+" "+x.path)).size===40&&p.counts.routes===40);
 check("count","architecture",t.screens.length===8&&t.panels.length===4&&p.components.length===11&&p.ports.length===5);
 check("count","holds",baseline.remaining_holds.length===7&&baseline.interfaces.length===8&&baseline.local_recovery.hold==="HOLD01"&&e.goals.length===34&&e.supplemental.length===8);
 check("count","SV",o.metric_trace.length===71&&o.service_criteria.length===7&&o.metric_trace.filter(q=>q.required).length===30&&o.numeric_targets.length===6&&o.response_modes.length===4&&o.decisions.auto_alerts_enabled===0&&o.decisions.approved_numeric_values===0);
 check("count","no_compat_storage",!sqlTables.legacy_sources&&!sqlTables.lesson_copies&&!p.routes.some(q=>["H1","H2","H3","H4","H5","H6","H7","H8","H9","A08"].includes(q.id)));
 check("count","measurement_binding",o.native_contract_ref.schema==="r01-independent-native-schema-v11.json"&&o.native_contract_ref.structures==="r02-independent-native-structures-v11.json"&&o.native_contract_ref.trace==="r01-independent-native-trace-v11.json");
 // Selected schema subset, not an official complete JSON Schema implementation.
 function valid(q,v){
  if(q===true)return true;if(q===false)return false;if(!q)return false;
  if(q.$ref&&!valid(defs[q.$ref.slice(8)],v))return false;
  if(q.const!==undefined&&!eq(v,q.const))return false;if(q.enum&&!q.enum.some(x=>eq(x,v)))return false;
  const typ=v===null?"null":Array.isArray(v)?"array":typeof v, types=Array.isArray(q.type)?q.type:[q.type];
  if(q.type&&!types.some(t=>t===typ||t==="integer"&&Number.isInteger(v)))return false;
  if(typeof v==="string"&&(q.minLength!==undefined&&[...v].length<q.minLength||q.maxLength!==undefined&&[...v].length>q.maxLength||q.pattern&&!new RegExp(q.pattern).test(v)||q.format==="uuid"&&!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(v)))return false;
  if(typeof v==="number"&&(q.minimum!==undefined&&v<q.minimum||q.maximum!==undefined&&v>q.maximum))return false;
  if(Array.isArray(v)){if(q.minItems!==undefined&&v.length<q.minItems||q.maxItems!==undefined&&v.length>q.maxItems||q.uniqueItems&&new Set(v.map(x=>JSON.stringify(x))).size!==v.length)return false;if(q.items&&!v.every(x=>valid(q.items,x)))return false;}
  if(v&&typ==="object"){if(q.required&&!q.required.every(k=>Object.hasOwn(v,k)))return false;if(q.minProperties!==undefined&&Object.keys(v).length<q.minProperties)return false;for(const [k,x] of Object.entries(v)){if(q.propertyNames&&!valid(q.propertyNames,k))return false;if(q.properties?.[k]){if(!valid(q.properties[k],x))return false;}else if(q.additionalProperties===false||q.additionalProperties&&typeof q.additionalProperties==="object"&&!valid(q.additionalProperties,x))return false;}}
  if(q.allOf&&!q.allOf.every(x=>valid(x,v))||q.anyOf&&!q.anyOf.some(x=>valid(x,v))||q.oneOf&&q.oneOf.filter(x=>valid(x,v)).length!==1||q.not&&valid(q.not,v))return false;
  if(q.if){if(valid(q.if,v)){if(q.then&&!valid(q.then,v))return false;}else if(q.else&&!valid(q.else,v))return false;}
  return true;
 }
 const fixtures=[],fixture=(id,schema,value,expected)=>{let actual=valid(defs[schema],value);fixtures.push({id,schema,value,expected,actual});check("selected_schema_fixture",id,actual===expected);};
 const id="00000000-0000-4000-8000-000000000001",query={purpose:"STATUS",route:"MANAGEMENT",paths:["/status"],prior_query_ref:id}, intent={platform_id:"PL01",goal_key:"status",operation:"READ",query};
 for(const name of ["GoalIntent","GoalIntentInput"]){fixture(name+"-status-followup",name,intent,true);fixture(name+"-no-anchor",name,{...intent,query:{purpose:"STATUS",route:"MANAGEMENT",paths:["/status"]}},false);fixture(name+"-effect-needs-proof",name,{...intent,query:{...query,purpose:"EFFECT"}},false);}
 fixture("QueryRequest-status","QueryRequest",{query},true);fixture("QueryRequest-unscoped","QueryRequest",{query:{purpose:"STATUS",route:"MANAGEMENT",paths:["/status"]}},false);fixture("discovery-no-prior","QuerySpec",{...query,purpose:"DISCOVERY"},false);
 fixture("effect-exact","QuerySpec",{...query,purpose:"EFFECT",prior_effect:{kind:"CANONICAL",work_id:id,goal_id:id,effect_id:id}},true);
 fixture("store-query-correlates","Store_query_spec",query,true);
 const observed={metric_ref:"SV-M-055@1",state:"OBSERVED",unit:"ms",value_decimal:"0"};
 for(const [n,value,expect] of [["zero",observed,true],["no-unit",{metric_ref:observed.metric_ref,state:"OBSERVED",value_decimal:"0"},false],["no-value",{metric_ref:observed.metric_ref,state:"OBSERVED",unit:"ms"},false],["unversioned",{...observed,metric_ref:"SV-M-055"},false],["missing",{metric_ref:observed.metric_ref,state:"MISSING",reason_code:"not_collected"},true],["fake-zero",{...observed,state:"MISSING",reason_code:"not_collected"},false],["conflict-no-reason",{metric_ref:observed.metric_ref,state:"CONFLICT"},false],["nonapplicable",{metric_ref:observed.metric_ref,state:"NOT_APPLICABLE",reason_code:"not_applicable"},true],["conflict-fake-value",{...observed,state:"CONFLICT",reason_code:"conflict"},false]])fixture("measurement-"+n,"Store_facts_MEASUREMENT",value,expect);
 for(const n of ["WorkCreate","WorkEdit","AcceptRequest","A15Path"]){let k=defs[n].properties.request_key;check("receipt_key",n,k.minLength===1&&k.maxLength===256&&valid(k,"x".repeat(256))&&!valid(k,"x".repeat(257))&&!valid(k,""));}
 check("selected_boundary","account-delete-no-postloss-generic-receipt",!AR.US47.route_refs.includes("A15")&&!UR.US47.route_refs.includes("A15"));
 check("selected_boundary","metric-version-and-evaluation-context",defs.Store_correlation.properties.evaluation_basis.$ref==="#/$defs/Store_evaluation_basis"&&["manifest_revision","build_ref","contract_ref","instrument_ref","scenario_ref"].every(k=>defs.Store_evaluation_basis.required.includes(k)));
 check("selected_boundary","measurement-unit-gateway",st.schemas.facts_MEASUREMENT.conditions.some(x=>x.includes("definition/applicability/unit/independent manifest"))&&o.storage_contracts.find(x=>x.id==="STV03").contract.includes("missing")&&o.comparison.aggregation.includes("분모 0 null"));
 check("selected_boundary","mandatory-not-offset",p.value_evaluation_boundary.rule.includes("mandatory safety/accuracy not offset")&&p.value_evaluation_boundary.required_conditions===30);
 check("selected_boundary","hold-no-activation",p.value_evaluation_boundary.numeric_targets.every(x=>x.value===null&&!x.enabled)&&p.value_evaluation_boundary.response_modes.every(x=>!x.enabled)&&o.decisions.actual_execution==="HOLD");
 const groups={};for(const r of rows){groups[r.group]??={total:0,passed:0};groups[r.group].total++;groups[r.group].passed+=Number(r.pass);}
 return {total:rows.length,passed:rows.filter(r=>r.pass).length,groups,tests:rows,fixtures,reference_count:refCount,conditional_actions:outside.map(x=>({id:x.id,mode:x.mode,stories:x.stories,api_refs:x.api_refs})),counts:{tables:db.tables.length,columns:db.tables.reduce((n,x)=>n+x.fields.length,0),routes:p.routes.length,schemas:Object.keys(defs).length,storage_shapes:Object.keys(st.schemas).length},previous_unit_records:u.units.slice(0,14).map(x=>({id:x.id,total:x.review.validation.total,passed:x.review.validation.passed}))};
}
function includePins(result,pinChecks){result.tests.unshift(...pinChecks);result.groups.source_pin={total:pinChecks.length,passed:pinChecks.filter(x=>x.pass).length};result.total+=pinChecks.length;result.passed+=pinChecks.filter(x=>x.pass).length;return result;}
function load(){const inputs=Object.fromEntries(Object.entries(manifest).map(([k,p])=>{const spec=p.ref+':'+p.path;if(cp.execFileSync('git',['rev-parse',spec],{encoding:'utf8'}).trim()!==p.blob)throw Error('pin mismatch '+k);const v=cp.execFileSync('git',['show',spec],{encoding:'utf8',maxBuffer:30*1024*1024});return [k,k==='sql'?v:JSON.parse(v)];}));return {data:Object.fromEntries(dataKeys.map(k=>[k,inputs[k]])),source:Object.fromEntries(Object.keys(inputs).filter(k=>!dataKeys.includes(k)).map(k=>[k,inputs[k]]))};}
module.exports={verify,includePins,manifest,load};
if(require.main===module){const {data,source}=load();const result=includePins(verify(data,source),Object.keys(source).map(id=>({group:'source_pin',id,pass:true})));console.log(JSON.stringify(result,null,2));if(result.total!==1286||result.passed!==result.total)process.exitCode=1;}

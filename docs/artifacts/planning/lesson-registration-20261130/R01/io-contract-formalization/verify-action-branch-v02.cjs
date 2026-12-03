// Reproduce pinned-source action review (not implementation/SQL verification).
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const local=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),'utf8'));
const expected=local('action-branch-validation-v02.json'),ledger=local('action-branch-review-v02.json'),rules=local('action-branch-review-rules-v02.json');
const read=(k)=>{const s=expected.sources[k];const sha=cp.execFileSync('git',['rev-parse',s.ref+':'+s.path],{encoding:'utf8'}).trim();assert.equal(sha,s.blob);return JSON.parse(cp.execFileSync('git',['show',s.ref+':'+s.path],{encoding:'utf8',maxBuffer:64*1024*1024}));};
function build(tr,phys,overlay,src,rules){
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),seteq=(a,b)=>same([...new Set(a)].sort(),[...new Set(b)].sort()),ptr=(o,p)=>p.split("/").slice(1).reduce((x,k)=>x?.[k.replace(/~1/g,"/").replace(/~0/g,"~")],o);
 const bm=new Map(phys.branches.map(x=>[x.id,x])),rm=new Map(src.contract.routes.map(x=>[x.id,x])),binds=new Map(tr.bindingIndex.map(x=>[x.id,x])),gm=new Map(),issues=[],rows=[],counts={},assertions={source_identity:0,guard:0,effective_rule:0,state_transition:0,contract_binding:0,route:0,branch:0,action_class:0,logical_operands:0};
 const check=(id,type,pass,detail)=>{if(pass)assertions[type]++;else issues.push({id,type,detail})};
 const all=new Set(tr.rows.map(x=>x.id));rules.groups.forEach((g,i)=>g.actions.forEach(id=>{if(gm.has(id)||!all.has(id))issues.push({id,type:"group",detail:"duplicate or unknown"});gm.set(id,{...g,index:i})}));
 const norm=a=>[...new Set((a??[]).map(y=>typeof y==="string"?y:y.target))].filter(Boolean);
 for(const x of tr.rows){
  const s=ptr(src.stories,x.source.story_action),t=ptr(src.trace,x.source.trace_action);
  check(x.id,"source_identity",s?.id===x.id&&t?.id===x.id&&same(s.svo,x.svo)&&same(t.svo,x.svo)&&s.actor===x.actor&&s.scope===x.scope&&seteq(s.stories,x.story_refs)&&seteq(s.plan_refs,x.plan_refs)&&seteq(t.stories,x.story_refs),"source ID/SVO/actor/scope/story/plan");
  check(x.id,"guard",ptr(src.stories,x.guard.source)!=null,"original guard");
  if(x.guard.effective)check(x.id,"effective_rule",ptr(src.semantics,x.guard.effective)!==undefined&&ptr(src.semantics,x.guard.effective.split("/").slice(0,-1).join("/"))?.id===x.id,"effective rule");
  check(x.id,"logical_operands",seteq(norm(s?.reads),x.logical_read_refs)&&seteq(norm(s?.changes),x.logical_change_refs),"original logical operands");
  for(const st of x.state_transitions){const b=src.state.rows[st.base_row-1],e=st.overlay_index===null?b:src.semantics.state_transition_changes[st.overlay_index];check(x.id,"state_transition",b?.action===x.id&&e?.action===x.id&&e.axis===st.axis&&e.owner===st.subject&&same(e.from,st.from)&&same(e.to,st.to)&&(st.overlay_index===null||e.row===st.base_row),"transition "+st.base_row)}
  for(const id of x.contract.refs){const b=binds.get(id);check(x.id,"contract_binding",!!b&&ptr(src.contract,b.pointer)!==undefined,"binding "+id)}
  for(const t of x.transport){const q=rm.get(t.id);check(x.id,"route",!!q&&(!q.request.body||!!src.exchange.$defs[q.request.body])&&(!q.response.success_schema||!!src.exchange.$defs[q.response.success_schema]),"route/schema "+t.id)}
  const g=gm.get(x.id);let kind=g?.kind,note=g?.note,links=g?.branch_refs??[];
  if(!kind){if(x.profile==="P30"||["conditional_inactive","excluded"].includes(x.scope)){kind="HELD_OR_EXCLUDED";note="Original HOLD/conditional/excluded scope, no activation."}else if(x.actor==="X"){kind="EXTERNAL_FACT_ONLY";note="External fact only; local authority must qualify independent evidence."}else if(x.actor==="U"){if(["H-013","E-003","E-005"].includes(x.id)){kind="DIRECT_HUMAN_EXTERNAL";note="Human external/auth action, exact permitted path; no local success inferred."}else if(x.effect_domain==="EXPLICIT_REQUEST_NOT_SERVER_COMMIT"){kind="REQUEST_OR_EXPLICIT_INTENT";note="Explicit request only; server guard/receipt separately decide commit."}else{kind="LOCAL_INTENT_OR_VIEW";note="Local selection/confirmation/view; related route not automatic request or write."}}else{kind="UNCLASSIFIED";note="Missing review"}}
  if(["HELD_OR_EXCLUDED","HELD_PROFILE_POLICY","HELD_BRANCH","EXTERNAL_FACT_ONLY"].includes(kind))links=[];
  for(const id of links)check(x.id,"branch",bm.has(id),"candidate branch "+id);
  check(x.id,"action_class",kind!=="UNCLASSIFIED"&&!!note,"semantic class");
  const direct=phys.branches.filter(b=>b.action_refs.includes(x.id)).map(b=>b.id);
  const linkRole=/^(LOCAL_COMMIT|DELEGATED_COMMIT|GUARDED_PREPARATION_DELTA|HISTORY_EFFECT_COMMIT|CONDITIONAL_CHILD_DELTA|CONDITIONAL_LINK)$/.test(kind)?"CONDITIONAL_DELTA_CONTEXT":/^(HISTORY_APPEND|RESPONSE_EVIDENCE|ATTEMPT_EVIDENCE)$/.test(kind)?"EVIDENCE_CONTEXT":"GUARD_OR_PROJECTION_CONTEXT";
  rows.push({id:x.id,actor:x.actor,scope:x.scope,profile:x.profile,source:x.source,guard:x.guard,story_refs:x.story_refs,plan_refs:x.plan_refs,logical_read_refs:x.logical_read_refs,logical_change_refs:x.logical_change_refs,state_transitions:x.state_transitions,contract_refs:x.contract.refs,review_class:kind,rule_group:g?.index??null,semantic_boundary:note,hold_refs:x.hold_refs,route_contexts:x.transport.map(t=>({route:t.id,role:t.role,branch_candidates:phys.branches.filter(b=>b.route.split(" ").includes(t.id)).map(b=>b.id),authorization:"REFERENCE_ONLY"})),branch_contexts:links.map(id=>({branch:id,role:linkRole})),v02_direct_refs:direct,v02_direct_refs_not_selected:direct.filter(id=>!links.includes(id)),v03_overlay_context:overlay.items.filter(o=>o.base_branches.some(b=>links.includes(b))).map(o=>o.id),finding_refs:rules.findings.filter(f=>f.actions.includes(x.id)).map(f=>f.id),proof_status:"SOURCE_TRACE_AND_SEMANTIC_REVIEW_CANDIDATE_NOT_PHYSICAL_PROOF"});
  counts[kind]=(counts[kind]??0)+1;
 }
 return {rows,issues,assertions,counts};
}
function boundaryTests(rows){const i=new Map(rows.map(x=>[x.id,x])),k=id=>i.get(id)?.review_class,has=(id,b)=>i.get(id)?.branch_contexts.some(x=>x.branch===b);return [
["J018 never release",k("J-018")==="COMMAND_SAFETY_GUARD"&&!has("J-018","04-CLAIM")],
["N12 no consume",k("N12")==="ATTEMPT_JUDGMENT"&&!has("N12","03-CONSUME-WRITE")&&!has("N12","03-CONSUME-READ")],
["I019/I024 pure candidates",k("I-019")==="PURE_TRANSFORM"&&k("I-024")==="PURE_TRANSFORM"&&!has("I-019","04-EFFECT")],
["A06 profile hold",["A-011","A-012","A-013"].every(id=>k(id)==="HELD_PROFILE_POLICY"&&!has(id,"01-SET"))],
["K014 A34 only",has("K-014","R-A34")&&!has("K-014","R-A31")],
["held/external no selected write branches",rows.filter(x=>["HELD_OR_EXCLUDED","HELD_PROFILE_POLICY","HELD_BRANCH","EXTERNAL_FACT_ONLY"].includes(x.review_class)).every(x=>x.branch_contexts.length===0)],
["child retirement conditional",["K-007","K-101","K-102","K-026"].every(id=>k(id)==="CONDITIONAL_CHILD_DELTA")],
["I020 separate link authority",k("I-020")==="CONDITIONAL_LINK"&&!has("I-020","04-APPLIED")],
["request/result not automatic mutation",k("B-005")==="LOCAL_INTENT_OR_VIEW"&&k("A-102")==="PROJECTION"&&k("E-002")==="PROJECTION"],
["source held branches retained",["K-038","K-040","L-005","B-105"].every(id=>k(id)==="HELD_OR_EXCLUDED")],
["delegated saves not new action",["B-103","D-022"].every(id=>k(id)==="DELEGATED_COMMIT")],
["official preview read no invented branch",k("G-004")==="PROVIDER_READ"&&i.get("G-004").branch_contexts.length===0]
].map(([name,pass])=>({name,pass}));}
const src=Object.fromEntries(["stories","state","semantics","trace","contract","exchange","proposal","composition"].map(k=>[k,read(k)]));const v=build(read('action_trace'),read('physical_v02'),read('physical_v03'),src,rules);const tests=boundaryTests(v.rows);assert.equal(v.rows.length,349);assert.deepEqual(v.issues,[]);assert.deepEqual(v.rows,ledger.rows);assert.deepEqual(v.assertions,expected.counts.assertions);assert.deepEqual(v.counts,expected.counts.classification);assert.deepEqual(tests,expected.boundary_tests);assert(tests.every(t=>t.pass));console.log(JSON.stringify({status:expected.status,counts:expected.counts}));

// Reproduce pinned selected composition; no product/standard schema execution.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');const read=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),'utf8'));const v=read('final-composition-validation-v05.json'),m=read('final-composition-v05.json'),f=read('final-composition-fixtures-v05.json');const raw=Object.fromEntries(Object.entries(v.sources).map(([k,x])=>{assert.equal(cp.execFileSync('git',['rev-parse',x.ref+':'+x.path],{encoding:'utf8'}).trim(),x.blob);return [k,cp.execFileSync('git',['show',x.ref+':'+x.path],{encoding:'utf8',maxBuffer:64*1024*1024})];}));
function load(raw){
 const s=JSON.parse(raw["internal-io-v03.schema.json"]),e=JSON.parse(raw["exchange-v03.json"]),v=raw["verify-composition-v04.cjs"],end=v.indexOf('\nconst s=read("internal-io-v03.schema.json")');
 if(end<0)throw Error("reference markers changed");
 const {loadRef,composition,runSuite}=Function(v.slice(v.indexOf("function loadRef"),end)+"\nreturn {loadRef,composition,runSuite};")(),ref=loadRef(raw["verify-relations-v03.cjs"],s,e);
 return {s,e,ref,oldGuard:composition(ref.g,x=>ref.valid(e.$defs.Store_goal_state,x,e)),history:runSuite(s,e,...["internal-io-fixtures-v01.json","composition-fixtures-v01.json","semantic-audit-fixtures-v02.json","composition-audit-fixtures-v03.json"].map(n=>JSON.parse(raw[n])),ref)};
}
function guards(g,validD,validG){
 const eq=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const k=Object.keys(a).sort(),l=Object.keys(b).sort();return k.length===l.length&&k.every((x,i)=>x===l[i]&&eq(a[x],b[x]));},same=(a,b)=>a!==undefined&&b!==undefined&&eq(a,b),has=(o,k)=>Object.hasOwn(o??{},k);
 function access(q,t){
  if(!g.access(q,t))return false;
  if(!["ACCEPTED_READ","VERIFICATION_READ"].includes(q.kind))return true;
  const d=t.dispatch,x=t.readBoundary;
  if(!d||!validD(d)||d.kind!=="READ"||d.state!=="STARTED"||!d.started_at||d.effect_ids.length||has(d,"execution_guard")||!x||x.fresh!==true||x.currentAuthorization!==true||x.fenced!==false||!same(x.scope,q.goal.scope)||x.dispatch_id!==q.dispatch_id||x.query_ref!==q.query_ref||!same(x.query,q.query)||!same(x.dispatch,d)||!same(x.access,q.access))return false;
  if(q.access.kind==="MANAGEMENT"&&d.access_id!==q.access.access_id)return false;
  return q.access.kind!=="PUBLIC"||!has(d,"access_id")||x.publicAccessAssociationQualified===true;
 }
 function qualifiedExecution(r,t){
  return g.execution(r,t)&&(r.evidence??[]).every(v=>{const x=t.occurrences?.[v.correlation.occurrence_id];return !!x&&x.independent===true&&["facts","source","scope","correlation","occurred_at","proof_refs"].every(k=>same(x[k],v[k]))&&x.dispatch_id===t.dispatch_id&&x.query_ref===t.query_ref&&x.environment===t.environment;});
 }
 function readDelta(q,r,t){
  if(!r.read)return true;const old={attempt:q.prior.attempt_verdict,outcome:q.prior.query_result};if(same(old,r.read))return true;
  const x=t.readResolution;if(!x||!same(x.scope,q.goal.scope)||!same(x.prior,old)||!same(x.next,r.read)||!x.query_ref||!x.dispatch_id||!same(x.query,q.goal.selection.query)||x.independent!==true||!x.proof_refs?.length||!x.proof_refs.every(id=>q.evidence_refs.includes(id)))return false;
  const rec=x.proof_refs.map(id=>t.records?.[id]);if(rec.some(v=>!v||v.independent!==true||!same(v.scope,q.goal.scope)||v.query_ref!==x.query_ref||v.dispatch_id!==x.dispatch_id||!same(v.query,x.query)))return false;
  if(r.read.attempt!==old.attempt&&!rec.some(v=>v.kind==="ATTEMPT"&&v.attempt===r.read.attempt&&(v.attempt!=="NOT_ATTEMPTED"||v.nonreach===true)))return false;
  if(r.read.outcome!==old.outcome&&!rec.some(v=>v.kind==="QUERY"&&v.outcome===r.read.outcome))return false;
  if(r.read.outcome==="RETURNED"&&!rec.some(v=>v.kind==="ATTEMPT"&&v.attempt==="ATTEMPTED"))return false;
  if(r.read.outcome==="NOT_REACHED"&&!rec.some(v=>v.kind==="ATTEMPT"&&v.attempt==="NOT_ATTEMPTED"&&v.nonreach===true))return false;return true;
 }
 function appliedDelta(q,r,t){
  return (r.applied??[]).every(x=>{const bs=(t.currentAppliedBindings??[]).filter(y=>same(y.scope,x.scope)),b=bs[0];if(bs.length!==1||b.accountLifecycle!=="ACTIVE"||b.lessonLifecycle!=="ACTIVE"||b.linkState!=="LINKED"||b.currentBinding!==true||b.explicitScope!==true||b.currentAuthorized!==true||x.scope.owner_id!==q.goal.scope.owner_id||x.scope.environment!==q.goal.scope.environment)return false;
  const ps=(t.appliedResolutions??[]).filter(y=>same(y.candidate,x)&&same(y.scope,b.scope)),z=ps[0];if(ps.length!==1||z.independent!==true||!z.proof_refs?.length||!z.proof_refs.every(id=>q.evidence_refs.includes(id)))return false;
  return x.kind==="UPSERT_FACT"?z.order==="NEWER"&&z.anchor_ref===x.fact.anchor_ref&&z.proof_refs.includes(x.fact.anchor_ref)&&z.path===x.fact.path&&z.field_key===x.fact.field_key:x.kind==="RETIRE_SCOPE"&&z.retireQualified===true&&z.path===x.path&&x.proof_refs.every(id=>z.proof_refs.includes(id));});
 }
 function claimDelta(q,r,t){
  const seen=[];for(const x of r.claim_releases??[]){const plan=q.goal.accepted.effect_plan[x.effect.effect_id],i=x.resolution.claim_index;if(!plan||!Number.isInteger(i)||i<0||i>=plan.claims.length||seen.some(y=>same(y,x)))return false;seen.push(x);const y=(t.claimResolutionProofs??[]).filter(y=>same(y.candidate,x)&&same(y.scope,q.goal.scope)&&same(y.claim,plan.claims[i]));if(y.length!==1||y[0].independent!==true||y[0].canonicalLock!==true||y[0].noDelayedEffect!==true||y[0].exactResolvedSegments!==true||!["OCCURRED","PROVEN_NONOCCURRENCE"].includes(y[0].causal)||!x.proof_refs.includes(x.resolution.evidence_id)||!x.proof_refs.every(id=>q.evidence_refs.includes(id)))return false;}return true;
 }
 function judge(q,r,t){return g.judge(q,r,t)&&(r.kind!=="PROPOSED"||readDelta(q,r,t)&&appliedDelta(q,r,t)&&claimDelta(q,r,t));}
 function settle(q,t){return g.settle(q,t)&&judge(q.input,q.proposal,t);}
 function poststate(q,t,post,delta){
  if(!g.poststate(q,t,post,delta)||!settle(q,t))return false;const pre=q.input.prior,p=q.proposal;
  if(post.phase==="ENDED"&&pre.phase!=="ENDED"){const z=t.goalEndFence;if(!z||!same(z.scope,q.input.goal.scope)||!same(z.dispatches,pre.dispatches)||z.noFurtherEgress!==true||z.executionOrSafeConfirmationEnded!==true)return false;}
  for(const id of Object.keys(pre.effects)){const a=pre.effects[id],b=post.effects[id],x=p.effects.find(y=>y.effect_id===id),rels=p.claim_releases.filter(y=>y.effect.effect_id===id);if(!x&&rels.length&&a.evidence_id!==b.evidence_id)return false;if(rels.length){const expected=[...a.claim_resolutions];for(const rel of rels)if(!expected.some(z=>same(z,rel.resolution)))expected.push(rel.resolution);if(!same(expected,b.claim_resolutions))return false;const z=(t.claimPoststates??[]).filter(y=>y.effect_id===id&&same(y.scope,q.input.goal.scope)&&same(y.prior,a)&&same(y.resolutions,expected));if(z.length!==1||z[0].independent!==true||z[0].claim_state!==b.claim_state||b.claim_state==="RELEASED"&&z[0].allEffectiveClaimsResolved!==true)return false;}}
  return true;
 }
 function closeDispatch(q){const a=q.prior,b=q.next,z=q.proof;if(!validD(a)||!validD(b)||!validG(q.currentGoal)||!same(q.currentGoal.dispatches[q.dispatch_id],a)||!z||z.independent!==true||!same(z.scope,q.scope)||z.dispatch_id!==q.dispatch_id||!same(z.prior,a)||z.noFurtherCrossing!==true||z.exactClosure!==true)return false;if(a.state==="ENDED")return same(a,b);return ["RESERVED","STARTED"].includes(a.state)&&b.state==="ENDED"&&same({...a,state:"ENDED"},b)&&(a.state!=="RESERVED"||z.nonreach===true);}
 return {access,qualifiedExecution,judge,settle,poststate,closeDispatch};
}
function evaluate(cases,ref,s,oldGuard,strict){return cases.map(f=>{const shape=f.schemas.every((n,i)=>ref.valid(s.$defs[n],f.args[i],s)),previous=f.old_guard===null?null:shape&&oldGuard[f.old_guard](...f.args),actual=shape&&strict[f.guard](...f.args);return {id:f.id,shape,expected:f.expected,previous,actual,pass:shape&&actual===f.expected};});}
function staticChecks(raw,rules){const v4=JSON.parse(raw["composition-contract-v04.json"]),ph=JSON.parse(raw["physical-branch-access-v03.json"]),ar=JSON.parse(raw["action-branch-review-v02.json"]),mb=JSON.parse(raw["missing-handoffs-v01.json"]),n=JSON.parse(raw["structure-necessity-review-v01.json"]),c=JSON.parse(raw["contract-v03.json"]);return [
["G01-08",v4.rules.length===8],["PX01-07",ph.items.length===7],["MB01-08",mb.handoffs.length===8],["349 actions/97 fields",ar.rows.length===349&&n.fields.length===97],["all cross-layer rule refs",rules.every(x=>x.extends.every(k=>v4.rules.some(q=>q.id===k))&&x.physical.every(k=>ph.items.some(q=>q.id===k))&&x.handoffs.every(k=>mb.handoffs.some(q=>q.id===k))&&x.actions.every(k=>ar.rows.some(q=>q.id===k)))],["READ independent",c.external_effect_read_direct_execution_boundary.bindings.find(x=>x.id==="U11-04").effect.includes("empty effect_ids, no write guard")],["READ unknown-first",c.external_effect_read_direct_execution_boundary.bindings.find(x=>x.id==="U11-04").effect.includes("mark unproven attempt UNKNOWN")],["no delayed effect",c.result_observation_applied_boundary.bindings.claim_release.includes("no delayed dispatch")],["retired historical",c.result_observation_applied_boundary.bindings.applied.includes("Retired lesson late evidence is historical only")],["ENDED no dispatch",c.external_effect_read_direct_execution_boundary.bindings.find(x=>x.id==="U11-05").effect.includes("ENDED never dispatches again")],["physical minimum unproven",n.status.includes("NO_PHYSICAL_MINIMUM_PROVEN")]].map(([name,pass])=>({name,pass:!!pass}));}
const {s,e,ref,oldGuard,history}=load(raw);assert(!history.cases.some(x=>!x.pass)&&!history.prior.failures.length&&!history.prior.unresolved.length&&!history.prior.unsupported.length&&!history.compositionShapes.some(x=>!x.pass)&&!history.sequenceViolations);const strict=guards(oldGuard,x=>ref.valid(e.$defs.Store_dispatch,x,e),x=>ref.valid(e.$defs.Store_goal_state,x,e)),results=evaluate(f,ref,s,oldGuard,strict);assert.deepEqual(results,v.results);assert(results.every(x=>x.pass));const checks=staticChecks(raw,m.rules);assert.deepEqual(checks,v.checks);assert(checks.every(x=>x.pass));console.log(JSON.stringify({status:v.status,counts:v.counts}));

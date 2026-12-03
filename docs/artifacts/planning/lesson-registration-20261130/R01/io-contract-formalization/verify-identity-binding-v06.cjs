// V06 selected candidate relation overlay, not an actual trusted resolver.
// Canonical facts are a distinct server-resolved operand; never client DTO fields.
const cp=x=>JSON.parse(JSON.stringify(x));
const eq=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const k=Object.keys(a).sort(),l=Object.keys(b).sort();return k.length===l.length&&k.every((x,i)=>x===l[i]&&eq(a[x],b[x]));};
const same=(a,b)=>a!==undefined&&b!==undefined&&eq(a,b);
const id=n=>"00000000-0000-4000-8000-0000000000"+n;
function load(raw){
 const s=JSON.parse(raw["internal-io-v03.schema.json"]),e=JSON.parse(raw["exchange-v03.json"]),v4=raw["verify-composition-v04.cjs"],v5=raw["verify-final-composition-v05.cjs"];
 const end=v4.indexOf('\nconst s=read("internal-io-v03.schema.json")');if(end<0)throw Error("V04 marker missing");
 const {loadRef,composition}=Function(v4.slice(v4.indexOf("function loadRef"),end)+"\nreturn {loadRef,composition};")();
 const ref=loadRef(raw["verify-relations-v03.cjs"],s,e),old=composition(ref.g,x=>ref.valid(e.$defs.Store_goal_state,x,e));
 const {guards,evaluate}=Function(v5.slice(v5.indexOf("function guards"),v5.indexOf("function staticChecks"))+"\nreturn {guards,evaluate};")();
 const validD=x=>ref.valid(e.$defs.Store_dispatch,x,e),validG=x=>ref.valid(e.$defs.Store_goal_state,x,e);
 return {s,e,ref,old,v5:guards(old,validD,validG),evaluate,validD,validG};
}
function anchored(v5,validD,validG){
 function current(q,a){return !!a&&a.independent===true&&same(q.goal,a.goal)&&same(q.prior,a.prior)&&validG(a.prior);}
 function read(q,r,t,a){
  if(!r.read||same({attempt:q.prior.attempt_verdict,outcome:q.prior.query_result},r.read))return true;
  const o=a.originalRead,x=t.readResolution;
  if(!o||o.independent!==true||!x||!same(o.scope,q.goal.scope)||!same(o.query,q.goal.selection.query)||!o.query_ref||!o.dispatch_id||!o.attempt_id||!validD(o.dispatch)||o.dispatch.kind!=="READ"||!same(a.prior.dispatches[o.dispatch_id],o.dispatch)||!same(x.query,o.query)||x.query_ref!==o.query_ref||x.dispatch_id!==o.dispatch_id||x.attempt_id!==o.attempt_id)return false;
  if(q.followup){const f=a.followup;if(!f||f.independent!==true||!same(f.request,q.followup)||q.followup.query.prior_query_ref!==o.query_ref||q.followup.query_ref===o.query_ref||!same(f.originalScope,o.scope)||f.originalAttempt!==o.attempt_id)return false;}
  return x.proof_refs.every(k=>{const v=t.records?.[k],p=o.proofs?.[k];return !!v&&!!p&&p.independent===true&&same(p.record,v)&&same(v.scope,o.scope)&&v.query_ref===o.query_ref&&v.dispatch_id===o.dispatch_id&&v.attempt_id===o.attempt_id&&same(v.query,o.query)&&(!q.followup||q.followup.qualified_evidence_refs.includes(k));});
 }
 function patch(q,r,t,a){return (r.applied??[]).every(x=>{
   const b=(a.applied??[]).filter(z=>same(z.candidate,x)&&same(z.goalScope,q.goal.scope));
   if(b.length!==1||b[0].independent!==true)return false;
   const z=b[0],current=(t.currentAppliedBindings??[]).filter(y=>same(y.scope,x.scope)),resolved=(t.appliedResolutions??[]).filter(y=>same(y.candidate,x));
   return current.length===1&&resolved.length===1&&same(z.binding,current[0])&&same(z.resolution,resolved[0])&&z.proof_refs.length>0&&same(z.proof_refs,resolved[0].proof_refs)&&z.proof_refs.every(k=>q.evidence_refs.includes(k));
 });}
 function claims(q,r,t,a){return (r.claim_releases??[]).every(x=>{
  const g=q.goal.scope,plan=a.goal.accepted.effect_plan[x.effect.effect_id],i=x.resolution.claim_index;
  if(x.effect.work_id!==g.work_id||x.effect.goal_id!==g.goal_id||!plan||!same(plan.claims[i],q.goal.accepted.effect_plan[x.effect.effect_id]?.claims[i]))return false;
  const proof=(a.claims??[]).filter(z=>same(z.goalScope,g)&&same(z.candidate,x)&&same(z.frozenClaim,plan.claims[i])),actual=(t.claimResolutionProofs??[]).filter(z=>same(z.candidate,x)&&same(z.scope,g));
  return proof.length===1&&actual.length===1&&proof[0].independent===true&&same(proof[0].proof,actual[0])&&same(proof[0].proof_refs,x.proof_refs);
 });}
 function judge(q,r,t,a){return v5.judge(q,r,t)&&(r.kind!=="PROPOSED"||current(q,a)&&read(q,r,t,a)&&patch(q,r,t,a)&&claims(q,r,t,a));}
 function settle(q,t,a){return v5.settle(q,t)&&judge(q.input,q.proposal,t,a);}
 function poststate(q,t,post,delta,a){
  if(!v5.poststate(q,t,post,delta)||!settle(q,t,a))return false;
  if(post.phase==="ENDED"&&q.input.prior.phase!=="ENDED"){if(!a.goalEnd||a.goalEnd.independent!==true||!same(a.goalEnd.scope,a.goal.scope)||!same(a.goalEnd.proof,t.goalEndFence))return false;}
  for(const x of q.proposal.claim_releases??[]){const id=x.effect.effect_id,actual=(t.claimPoststates??[]).filter(y=>y.effect_id===id),trusted=(a.claimPoststates??[]).filter(y=>y.effect_id===id);if(actual.length!==1||trusted.length!==1||!same(actual[0],trusted[0]))return false;}
  return true;
 }
 function closeDispatch(q,a){
  if(!v5.closeDispatch(q)||!a||a.independent!==true||!same(a.scope,q.scope)||!validG(a.currentGoal)||!same(a.currentGoal,q.currentGoal)||a.dispatch_id!==q.dispatch_id||!validD(a.dispatch)||!same(a.currentGoal.dispatches[a.dispatch_id],a.dispatch)||!same(a.dispatch,q.prior)||!same(a.closureProof,q.proof))return false;
  return same(a.closureProof.scope,a.scope)&&a.closureProof.dispatch_id===a.dispatch_id;
 }
 function access(q,t,a){
  if(!v5.access(q,t))return false;
  if(!["ACCEPTED_READ","VERIFICATION_READ"].includes(q.kind))return true;
  return !!a&&a.independent===true&&same(a.goal,q.goal)&&a.dispatch_id===q.dispatch_id&&a.query_ref===q.query_ref&&same(a.query,q.query)&&same(a.access,q.access)&&same(a.dispatch,t.dispatch)&&same(a.boundary,t.readBoundary)&&same(a.scope,q.goal.scope);
 }
 function qualifiedExecution(r,t,a){
  if(!v5.qualifiedExecution(r,t)||!a||a.independent!==true||a.kind!==r.kind||!same(a.scope,t.scope)||a.dispatch_id!==t.dispatch_id||a.query_ref!==t.query_ref||a.environment!==t.environment)return false;
  return (r.evidence??[]).every(v=>{const p=a.occurrences?.[v.correlation.occurrence_id],x=t.occurrences?.[v.correlation.occurrence_id];return !!p&&!!x&&same(p,x)&&p.kind===v.kind&&same(p.correlation,v.correlation)&&p.dispatch_id===a.dispatch_id&&p.query_ref===a.query_ref;});
 }
 return {access,qualifiedExecution,judge,settle,poststate,closeDispatch};
}
// Fixed positive fixtures supply synthetic canonical facts BEFORE mutations.
// This does not simulate fetching/locking a live authoritative record.
function run(raw){
 const {s,ref,old,v5,evaluate,validD,validG}=load(raw),orig=JSON.parse(raw["final-composition-fixtures-v05.json"]);
 const historical=evaluate(orig,ref,s,old,v5),v6=anchored(v5,validD,validG),by=n=>cp(orig.find(x=>x.id===n)),dispatch=by("F06-close").args[0].prior;
 function enrich(f){if(f.id.startsWith("F03")){const [q,r,t]=f.args;q.prior.dispatches[id("05")]=cp(dispatch);t.prior=cp(q.prior);if(t.readResolution){t.readResolution.attempt_id=id("25");for(const v of Object.values(t.records??{}))v.attempt_id=id("25");}}return f;}
 function seed(f){
   const a=f.args,g=f.guard;
   if(g==="access"){const [q,t]=a;return {independent:true,scope:cp(q.goal.scope),goal:cp(q.goal),dispatch_id:q.dispatch_id,query_ref:q.query_ref,query:cp(q.query),access:cp(q.access),dispatch:cp(t.dispatch),boundary:cp(t.readBoundary)};}
   if(g==="qualifiedExecution"){const [r,t]=a;return {independent:true,kind:r.kind,scope:cp(t.scope),dispatch_id:t.dispatch_id,query_ref:t.query_ref,environment:t.environment,occurrences:cp(t.occurrences??{})};}
   if(g==="closeDispatch"){const q=a[0];return {independent:true,scope:cp(q.scope),currentGoal:cp(q.currentGoal),dispatch_id:q.dispatch_id,dispatch:cp(q.prior),closureProof:cp(q.proof)};}
   const q=g==="judge"?a[0]:a[0].input,r=g==="judge"?a[1]:a[0].proposal,t=g==="judge"?a[2]:a[1],out={independent:true,goal:cp(q.goal),prior:cp(q.prior)};
   if(f.id.startsWith("F03")&&t.readResolution){const x=t.readResolution;out.originalRead={independent:true,scope:cp(q.goal.scope),query:cp(q.goal.selection.query),query_ref:x.query_ref,dispatch_id:x.dispatch_id,attempt_id:x.attempt_id,dispatch:cp(q.prior.dispatches[x.dispatch_id]),proofs:Object.fromEntries(Object.entries(t.records).map(([k,v])=>[k,{independent:true,record:cp(v)}]))};}
   if(r.applied.length)out.applied=r.applied.map(x=>({independent:true,goalScope:cp(q.goal.scope),candidate:cp(x),binding:cp(t.currentAppliedBindings.find(y=>same(y.scope,x.scope))),resolution:cp(t.appliedResolutions.find(y=>same(y.candidate,x))),proof_refs:cp(t.appliedResolutions.find(y=>same(y.candidate,x)).proof_refs)}));
   if(r.claim_releases.length){out.claims=r.claim_releases.map(x=>({independent:true,goalScope:cp(q.goal.scope),candidate:cp(x),frozenClaim:cp(q.goal.accepted.effect_plan[x.effect.effect_id].claims[x.resolution.claim_index]),proof:cp(t.claimResolutionProofs.find(y=>same(y.candidate,x))),proof_refs:cp(x.proof_refs)}));out.claimPoststates=cp(t.claimPoststates??[]);}
   if(t.goalEndFence)out.goalEnd={independent:true,scope:cp(q.goal.scope),proof:cp(t.goalEndFence)};
   return out;
 }
 const seeds={F01:by("F01-started"),F02:by("F02-exact"),F03:enrich(by("F03-proof")),unchanged:enrich(by("F03-nochange")),F04:by("F04-exact"),F05:by("F05-exact"),F06:by("F06-close"),end:by("F06-end-fenced"),reserved:by("F06-reserved-nonreach")};
 const roots=Object.fromEntries(Object.entries(seeds).map(([k,f])=>[k,seed(f)])),cases=[];
 const add=(f,a,expected=f.expected)=>cases.push({f,a,expected});
 const family=f=>f.id==="F03-nochange"?"unchanged":f.id.startsWith("F06-end-")?"end":f.id.startsWith("F06-reserved")?"reserved":f.id.slice(0,3);
 for(const base of orig){const f=enrich(cp(base));add(f,cp(roots[family(f)]));}
 function mut(name,k,fn,expected=false){const f=cp(seeds[k]),a=cp(roots[k]);f.id=name;fn(f.args,a);add(f,a,expected);}
 const different=id("99");
 mut("CODY-F03-other-query-dispatch","F03",([q,r,t])=>{t.readResolution.query_ref=id("96");t.readResolution.dispatch_id=id("95");for(const v of Object.values(t.records)){v.query_ref=id("96");v.dispatch_id=id("95");}});
 for(const k of ["attempt_id","query_ref","dispatch_id"]){mut("F03-other-"+k+"-synchronized","F03",([q,r,t])=>{t.readResolution[k]=different;for(const v of Object.values(t.records))v[k]=different;});}
 mut("F03-no-original-anchor","F03",(args,a)=>delete a.originalRead);
 mut("F03-no-original-dispatch","F03",([q,r,t],a)=>{q.prior.dispatches={};t.prior=cp(q.prior);a.prior=cp(q.prior);});
 mut("F03-missing-attempt-id","F03",([q,r,t])=>{delete t.readResolution.attempt_id;for(const v of Object.values(t.records))delete v.attempt_id;});
 mut("F03-unrelated-proof-record","F03",([q,r,t])=>{const k=t.readResolution.proof_refs[0],v=t.records[k];delete t.records[k];t.records[different]=v;t.readResolution.proof_refs[0]=different;q.evidence_refs[0]=different;});
 mut("F03-record-mutated-in-place","F03",([q,r,t])=>{t.records[t.readResolution.proof_refs[0]].attempt="NOT_ATTEMPTED";});
 mut("F03-untrusted-original","F03",(args,a)=>a.originalRead.independent=false);
 mut("F03-unchanged-no-new-proof","unchanged",()=>{},true);
 mut("CODY-F06-other-goal","F06",([q])=>{q.scope.goal_id=different;q.proof.scope.goal_id=different;});
 for(const key of ["owner_id","work_id","environment","selection_change_no"]){mut("F06-other-"+key,"F06",([q])=>{const v=key==="environment"?"LIVE":key==="selection_change_no"?2:different;q.scope[key]=v;q.proof.scope[key]=v;});}
 mut("F06-other-dispatch-synchronized","F06",([q])=>{q.currentGoal.dispatches[different]=q.currentGoal.dispatches[q.dispatch_id];delete q.currentGoal.dispatches[q.dispatch_id];q.dispatch_id=different;q.proof.dispatch_id=different;});
 mut("F06-no-canonical-scope","F06",(args,a)=>delete a.scope);
 mut("F06-no-authoritative-proof","F06",(args,a)=>delete a.closureProof);
 mut("F06-canonical-state-stale","F06",(args,a)=>{a.currentGoal.phase="EXECUTING";});
 mut("F06-idempotent-exact-ended","F06",([q],a)=>{q.prior.state="ENDED";q.next=cp(q.prior);q.currentGoal.dispatches[q.dispatch_id]=cp(q.prior);q.proof.prior=cp(q.prior);a.currentGoal=cp(q.currentGoal);a.dispatch=cp(q.prior);a.closureProof=cp(q.proof);},true);
 mut("F06-goal-end-other-proof","end",([q,t])=>{t.goalEndFence.scope.goal_id=different;});
 mut("F06-goal-end-missing-trusted-proof","end",(args,a)=>delete a.goalEnd);
 mut("F01-other-query-synchronized","F01",([q,t])=>{q.query_ref=different;t.readBoundary.query_ref=different;});
 mut("F01-other-dispatch-synchronized","F01",([q,t])=>{q.dispatch_id=different;t.dispatch_id=different;t.readBoundary.dispatch_id=different;});
 mut("F01-missing-independent-boundary","F01",(args,a)=>delete a.boundary);
 mut("F02-other-attempt-synchronized","F02",([r,t])=>{r.evidence[0].correlation.attempt_id=different;t.occurrences[r.evidence[0].correlation.occurrence_id].correlation.attempt_id=different;});
 mut("F02-wrong-evidence-kind-in-resolver","F02",([r,t])=>{t.occurrences[r.evidence[0].correlation.occurrence_id].kind="QUERY";});
 mut("F02-other-occurrence-synchronized","F02",([r,t])=>{const prev=r.evidence[0].correlation.occurrence_id,rec=t.occurrences[prev];delete t.occurrences[prev];r.evidence[0].correlation.occurrence_id=different;rec.correlation.occurrence_id=different;t.occurrences[different]=rec;});
 mut("F04-foreign-binding-synchronized","F04",([q,r,t])=>{for(const x of [q.bindings[0],r.applied[0].scope,t.qualifiedPatches[0].scope,t.currentAppliedBindings[0].scope,t.appliedResolutions[0].scope,t.appliedResolutions[0].candidate.scope])x.binding_token=different;});
 mut("F04-unresolved-binding-provenance","F04",(args,a)=>delete a.applied);
 mut("F05-other-proof-record-synchronized","F05",([q,t,post,delta])=>{const x=q.proposal.claim_releases[0];q.input.evidence_refs.push(different);x.resolution.evidence_id=different;x.proof_refs=[different];t.qualifiedReleases=[cp(x)];t.claimResolutionProofs[0].candidate=cp(x);const id=x.effect.effect_id;post.effects[id].claim_resolutions=[cp(x.resolution)];t.claimPoststates[0].resolutions=[cp(x.resolution)];delta.proposal=cp(q.proposal);delta.post=cp(post);});
 mut("F05-unresolved-claim-provenance","F05",(args,a)=>delete a.claims);
 const results=cases.map(({f,a,expected})=>{try{const shape=f.schemas.every((n,i)=>ref.valid(s.$defs[n],f.args[i],s));const previous=shape&&v5[f.guard](...f.args);const actual=shape&&v6[f.guard](...f.args,a);return {id:f.id,shape,expected,previous,actual,pass:shape&&actual===expected};}catch(err){return {id:f.id,expected,pass:false,error:String(err)};}});
 return {historical,results};
}

const sources={
  "verify-final-composition-v05.cjs": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/io-contract-formalization/verify-final-composition-v05.cjs",
    "ref": "3652a9a40946ceb66b3e1a6b08e9c28e19281a7d",
    "blob": "284b8af4061ecff9b6ef3e2e357669517cad4834"
  },
  "final-composition-fixtures-v05.json": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/io-contract-formalization/final-composition-fixtures-v05.json",
    "ref": "3652a9a40946ceb66b3e1a6b08e9c28e19281a7d",
    "blob": "f64085b38b0d6bbcd3817c67fd13eb8f8e149a66"
  },
  "verify-composition-v04.cjs": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/io-contract-formalization/verify-composition-v04.cjs",
    "ref": "3652a9a40946ceb66b3e1a6b08e9c28e19281a7d",
    "blob": "56adeb9fa91a20220105bf5a4b0af7825449a16c"
  },
  "verify-relations-v03.cjs": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/io-contract-formalization/verify-relations-v03.cjs",
    "ref": "3652a9a40946ceb66b3e1a6b08e9c28e19281a7d",
    "blob": "4a96acf3f6ef1108105089e91740506fa5a516f9"
  },
  "internal-io-v03.schema.json": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/io-contract-formalization/internal-io-v03.schema.json",
    "ref": "3652a9a40946ceb66b3e1a6b08e9c28e19281a7d",
    "blob": "368b56a2047bdfdf573a9f6f93c7f73d61f1700b"
  },
  "exchange-v03.json": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json",
    "ref": "d81081486b7f14b277c367d5b1fdac882022b247",
    "blob": "69d749e6a46e54244c3461a6e1d8306b81df94b1"
  }
};
if(typeof require!=="undefined"&&require.main===module){const cp=require("node:child_process"),assert=require("node:assert/strict");const raw=Object.fromEntries(Object.entries(sources).map(([k,v])=>{assert.equal(cp.execFileSync("git",["rev-parse",v.ref+":"+v.path],{encoding:"utf8"}).trim(),v.blob);return [k,cp.execFileSync("git",["show",v.ref+":"+v.path],{encoding:"utf8",maxBuffer:64*1024*1024})]}));const x=run(raw);assert(x.historical.every(r=>r.pass)&&x.results.every(r=>r.pass));console.log(JSON.stringify(x,null,2));}

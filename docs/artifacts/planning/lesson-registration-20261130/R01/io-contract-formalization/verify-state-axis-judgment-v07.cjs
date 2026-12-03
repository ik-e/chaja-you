// V07: independent goal verdict, query axes, execution closure, and durable anchor.
// Candidate reference only. "trusted" values are independently seeded model
// operands, not wire DTO fields, DB columns, credentials, or a product resolver.
const copy=x=>JSON.parse(JSON.stringify(x));
const eq=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const k=Object.keys(a).sort(),l=Object.keys(b).sort();return k.length===l.length&&k.every((x,i)=>x===l[i]&&eq(a[x],b[x]));};
const same=(a,b)=>a!==undefined&&b!==undefined&&eq(a,b);
const id=n=>"00000000-0000-4000-8000-0000000000"+n;
const proofSet=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length>0&&new Set(a).size===a.length&&new Set(b).size===b.length&&eq([...a].sort(),[...b].sort());
const own=(o,k)=>Object.hasOwn(o??{},k);
const qualification={CONFIRMED:"SATISFIED",FAILED:"TERMINAL_UNMET",NOT_REACHED:"NONREACH",UNKNOWN:"UNRESOLVED"};
function loadV6(raw){
 const body=raw["verify-identity-binding-v06.cjs"].split("\nconst sources=")[0],marker=" const results=cases.map";
 if(!body.includes(marker))throw Error("V06 case marker missing");
 const lib=Function(body+"\nreturn {run,load,anchored};")();
 // Keep V06 original execution intact. Expose its exact synthetic input
 // construction before evaluation, without altering the case mutations.
 const collect=Function(body.slice(0,body.indexOf(marker))+"\nreturn {historical,cases};\n}\nreturn run;")();
 return {...lib,collect};
}
function overlay(v6,validD){
 const scope=q=>q.goal.scope;
 function original(q,a){
   const o=a.originalRead;
   return !!o&&o.independent===true&&same(o.scope,scope(q))&&same(o.query,q.goal.selection.query)&&!!o.query_ref&&!!o.dispatch_id&&!!o.attempt_id&&!!o.dispatch&&validD(o.dispatch)&&o.dispatch.kind==="READ"&&same(a.prior.dispatches[o.dispatch_id],o.dispatch);
 }
 function direct(record,o){
   return same(record.scope,o.scope)&&same(record.query,o.query)&&record.query_ref===o.query_ref&&record.dispatch_id===o.dispatch_id&&record.attempt_id===o.attempt_id;
 }
 function followup(q,a,record,link,k){
   const f=q.followup,t=a.followup,o=a.originalRead,n=t?.actual;
   // The actual new occurrence is preserved. Qualification binds it to the
   // original; never rewrite the follow-up occurrence to the old IDs.
   return !!f&&!!t&&t.independent===true&&same(t.request,f)&&same(t.originalScope,o.scope)&&t.originalAttempt===o.attempt_id&&f.query.prior_query_ref===o.query_ref&&f.query_ref!==o.query_ref&&f.original_scope.goal_id===o.scope.goal_id&&f.new_read_scope.goal_id!==o.scope.goal_id&&f.qualified_evidence_refs.includes(k)&&!!n&&n.independent===true&&same(n.scope,f.new_read_scope)&&same(n.query,f.query)&&n.query_ref===f.query_ref&&!!n.dispatch_id&&!!n.attempt_id&&same(record.scope,n.scope)&&same(record.query,n.query)&&record.query_ref===n.query_ref&&record.dispatch_id===n.dispatch_id&&record.attempt_id===n.attempt_id&&same(link.original,{scope:o.scope,query_ref:o.query_ref,dispatch_id:o.dispatch_id,attempt_id:o.attempt_id})&&same(link.actual,n);
 }
 function goal(q,r,t,a){
   if(!r.goal_judgment)return true; // Only the ST03 transition has this guard.
   const j=r.goal_judgment,c=a?.completion;
   if(!c||c.independent!==true||!same(c.scope,scope(q))||c.completion_ref!==q.completion_ref||c.result!==j.result||c.qualification!==qualification[j.result]||!proofSet(c.proof_refs,j.proof_refs))return false;
   const isRead=q.goal.selection.operation==="READ",o=a.originalRead;
   if(isRead){
     const pair=r.read;
     if(!pair)return false;
     if(j.result==="CONFIRMED"&&(pair.attempt!=="ATTEMPTED"||pair.outcome!=="RETURNED"||!original(q,a)))return false;
     if(j.result==="FAILED"&&(pair.attempt!=="ATTEMPTED"||!original(q,a)))return false;
     if(j.result==="NOT_REACHED"&&(pair.attempt!=="NOT_ATTEMPTED"||c.positiveNonreach!==true||c.noDelayedEgress!==true))return false;
     // Unknown or pre-dispatch nonreach need no invented query/attempt IDs.
     // If the independent basis names an occurrence it must be exact.
     if(own(c,"origin")&&(!original(q,a)||!same(c.origin,{scope:o.scope,query_ref:o.query_ref,dispatch_id:o.dispatch_id,attempt_id:o.attempt_id})))return false;
     if(["CONFIRMED","FAILED"].includes(j.result)&&!own(c,"origin"))return false;
     if(j.result==="NOT_REACHED"&&!own(c,"origin")&&(Object.keys(a.prior.dispatches).length!==0||pair.attempt!=="NOT_ATTEMPTED"))return false;
   }
   return j.proof_refs.every(k=>{
     const entry=c.evidence?.[k],record=t.records?.[k];
     if(!entry||entry.independent!==true||!record||record.independent!==true||!same(entry.record,record)||!q.evidence_refs.includes(k)||!same(record.subject,{scope:scope(q),result:j.result,completion_ref:q.completion_ref}))return false;
     if(!isRead)return entry.kind==="MUTATION_GOAL"; // Existing V06 effect guards also apply.
     if(entry.kind==="ORIGINAL_READ")return original(q,a)&&own(c,"origin")&&direct(record,o);
     if(entry.kind==="QUALIFIED_FOLLOWUP")return own(c,"origin")&&followup(q,a,record,entry,k);
     if(entry.kind==="GOAL_ONLY")return ["UNKNOWN","NOT_REACHED"].includes(j.result)&&!own(c,"origin")&&same(record.scope,scope(q))&&!own(record,"query_ref")&&!own(record,"dispatch_id")&&!own(record,"attempt_id");
     return false;
   });
 }
 function judge(q,r,t,a){return v6.judge(q,r,t,a)&&(r.kind!=="PROPOSED"||goal(q,r,t,a));}
 function settle(q,t,a){return v6.settle(q,t,a)&&judge(q.input,q.proposal,t,a);}
 function poststate(q,t,post,delta,a){
   if(!v6.poststate(q,t,post,delta,a)||!settle(q,t,a))return false;
   const j=q.proposal.goal_judgment;
   if(!j)return true;
   const z=a.resultRecord;
   // This is the exact resolved/authorized result record, which can be a
   // newly appended local judgment record, distinct from supporting proof.
   return !!z&&z.independent===true&&!!z.record_id&&post.result_evidence_id===z.record_id&&delta.resultEvidence===z.record_id&&same(z.scope,scope(q.input))&&z.result===j.result&&z.completion_ref===q.input.completion_ref&&proofSet(z.proof_refs,j.proof_refs);
 }
 return {...v6,judge,settle,poststate};
}
function run(raw){
 const lib=loadV6(raw),historical=lib.run(raw),recorded=JSON.parse(raw["identity-binding-validation-v06.json"]);
 const historyParity=eq(historical.results,recorded.results)&&eq(historical.historical,recorded.historical);
 const {s,ref,v5,validD,validG}=lib.load(raw),v6=lib.anchored(v5,validD,validG),v7=overlay(v6,validD),old=lib.collect(raw).cases;
 const by=n=>copy(old.find(x=>x.f.id===n));
 // Canonical completion for the historical mutation case is seeded once
 // from its fixed positive, then held fixed for every negative mutation.
 const m=by("F06-end-fenced"),mq=m.f.args[0].input,mj=m.f.args[0].proposal.goal_judgment,mt=m.f.args[1];
 function seedCompletion(q,r,t,kind){
   const j=r.goal_judgment;
   return {independent:true,scope:copy(q.goal.scope),completion_ref:q.completion_ref,result:j.result,qualification:qualification[j.result],proof_refs:copy(j.proof_refs),evidence:Object.fromEntries(j.proof_refs.map(k=>[k,{independent:true,kind,record:copy(t.records[k])}]))};
 }
 const mc=seedCompletion(mq,m.f.args[0].proposal,mt,"MUTATION_GOAL"),mr={independent:true,record_id:m.f.args[2].result_evidence_id,scope:copy(mq.goal.scope),result:mj.result,completion_ref:mq.completion_ref,proof_refs:copy(mj.proof_refs)};
 const migrated=old.map(x=>{if(x.f.guard==="poststate"&&x.f.args[0].proposal.goal_judgment){x.a.completion=copy(mc);x.a.resultRecord=copy(mr);}return x;});
 const oldResults=migrated.map(({f,a,expected})=>{try{const shape=f.schemas.every((n,i)=>ref.valid(s.$defs[n],f.args[i],s)),actual=shape&&v7[f.guard](...f.args,a);return {id:f.id,shape,expected,actual,pass:shape&&actual===expected};}catch(e){return {id:f.id,expected,pass:false,error:String(e)};}});
 const n=by("F03-nochange"),[q,r,t]=n.f.args,a=n.a,dispatchId=id("05"),queryRef=id("06"),attemptId=id("25"),ev=id("31"),resultId=id("33");
 const dispatch=copy(by("F06-close").f.args[0].prior);
 q.prior.dispatches[dispatchId]=dispatch;t.prior=copy(q.prior);a.prior=copy(q.prior);
 q.evidence_refs=[ev];r.goal_judgment={result:"CONFIRMED",proof_refs:[ev]};
 const record={independent:true,subject:{scope:copy(q.goal.scope),result:"CONFIRMED",completion_ref:q.completion_ref},kind:"QUERY",scope:copy(q.goal.scope),query:copy(q.goal.selection.query),query_ref:queryRef,dispatch_id:dispatchId,attempt_id:attemptId,outcome:"RETURNED"};
 t.records={[ev]:copy(record)};t.terminalResult="CONFIRMED";t.currentPrior=copy(q.prior);t.currentAccepted=copy(q.goal.accepted);t.currentSelection=copy(q.goal.selection);t.lockGuard=true;t.goalEndFence={scope:copy(q.goal.scope),dispatches:copy(q.prior.dispatches),noFurtherEgress:true,executionOrSafeConfirmationEnded:true};
 a.originalRead={independent:true,scope:copy(q.goal.scope),query:copy(q.goal.selection.query),query_ref:queryRef,dispatch_id:dispatchId,attempt_id:attemptId,dispatch:copy(dispatch),proofs:{[ev]:{independent:true,record:copy(record)}}};
 a.goalEnd={independent:true,scope:copy(q.goal.scope),proof:copy(t.goalEndFence)};
 a.completion=seedCompletion(q,r,t,"ORIGINAL_READ");a.completion.origin={scope:copy(q.goal.scope),query_ref:queryRef,dispatch_id:dispatchId,attempt_id:attemptId};
 a.resultRecord={independent:true,record_id:resultId,scope:copy(q.goal.scope),result:"CONFIRMED",completion_ref:q.completion_ref,proof_refs:[ev]};
 const baseline={q,r,t,a,resultId};
 function syncState(x){x.t.prior=copy(x.q.prior);x.t.currentPrior=copy(x.q.prior);x.a.prior=copy(x.q.prior);x.t.goalEndFence.dispatches=copy(x.q.prior.dispatches);x.a.goalEnd.proof=copy(x.t.goalEndFence);}
 function verdict(x,value){x.r.goal_judgment.result=value;x.t.terminalResult=value;x.t.records[ev].subject.result=value;x.a.completion=seedCompletion(x.q,x.r,x.t,"ORIGINAL_READ");if(x.a.originalRead)x.a.completion.origin={scope:copy(x.a.originalRead.scope),query_ref:x.a.originalRead.query_ref,dispatch_id:x.a.originalRead.dispatch_id,attempt_id:x.a.originalRead.attempt_id};x.a.resultRecord.result=value;}
 function goalOnly(x,value,pair){
   delete x.a.originalRead;x.q.prior.dispatches={};x.q.prior.query_result=pair.outcome;x.q.prior.attempt_verdict=pair.attempt;x.r.read=copy(pair);syncState(x);
   for(const k of ["query_ref","dispatch_id","attempt_id","query","outcome"])delete x.t.records[ev][k];x.t.records[ev].kind="ACTION";
   verdict(x,value);x.a.completion.evidence[ev].kind="GOAL_ONLY";
   if(value==="NOT_REACHED"){x.a.completion.positiveNonreach=true;x.a.completion.noDelayedEgress=true;}
 }
 const cases=[];
 function add(name,mut,expect=true,seed=baseline,postEdit=null){
   const x=copy(seed);mut(x);
   const {q,r,t,a}=x,req={authority:copy(q.authority),input:q,proposal:r};
   const post={...copy(q.prior)};
   if(r.goal_judgment){post.phase="ENDED";post.result=r.goal_judgment.result;post.ended_at=q.prior.ended_at??"2026-12-03T00:01:00Z";post.result_evidence_id=x.resultId;}
   if(r.read){post.query_result=r.read.outcome;post.attempt_verdict=r.read.attempt;}
   const delta={scope:copy(q.goal.scope),prior:copy(q.prior),proposal:copy(r),post:copy(post),effectEvidence:{},attemptAnchors:{}};
   if(r.goal_judgment)delta.resultEvidence=x.resultId;
   if(postEdit)postEdit(post,delta,x);
   const expected=typeof expect==="boolean"?{judge:expect,settle:expect,poststate:expect}:expect;
   try{
     const shape=ref.valid(s.$defs.I5Request,q,s)&&ref.valid(s.$defs.I5Response,r,s)&&ref.valid(s.$defs.SettlementTxRequest,req,s)&&validG(post);
     const previous={judge:v6.judge(q,r,t,a),settle:v6.settle(req,t,a),poststate:v6.poststate(req,t,post,delta,a)};
     const actual={judge:v7.judge(q,r,t,a),settle:v7.settle(req,t,a),poststate:v7.poststate(req,t,post,delta,a)};
     cases.push({id:name,shape,expected,previous,actual,pass:shape&&eq(actual,expected)});
   }catch(err){cases.push({id:name,expected,pass:false,error:String(err)});}
 }
 add("READ-confirmed-original-qualified",()=>{});
 add("CODY-F03-unchanged-read-foreign-execution",x=>{x.t.records[ev].query_ref=id("96");x.t.records[ev].dispatch_id=id("95");x.t.records[ev].attempt_id=id("99");},false);
 add("F03-unchanged-read-no-origin",x=>delete x.a.originalRead,false);
 add("F03-unchanged-read-no-completion",x=>delete x.a.completion,false);
 add("F03-only-returned-not-completion",x=>x.a.completion.qualification="UNRESOLVED",false);
 add("F03-completion-wrong-rule",x=>x.a.completion.completion_ref="synthetic:other-completion",false);
 add("F03-completion-foreign-goal",x=>x.a.completion.scope.goal_id=id("99"),false);
 add("F03-completion-record-substitution",x=>{const k=id("98");x.q.evidence_refs=[k];x.r.goal_judgment.proof_refs=[k];x.t.records[k]=copy(x.t.records[ev]);},false);
 for(const k of ["query_ref","dispatch_id","attempt_id"]){add("F03-synchronized-foreign-"+k,x=>{x.t.records[ev][k]=id("99");x.a.completion.evidence[ev].record[k]=id("99");},false);}
 add("F03-unchanged-no-judgment-no-new-proof",x=>{delete x.r.goal_judgment;delete x.a.completion;delete x.a.originalRead;delete x.a.resultRecord;x.q.evidence_refs=[];x.t.records={};});
 add("F03-changed-pair-and-judgment",x=>{x.q.prior.query_result="UNKNOWN";x.q.prior.attempt_verdict="UNKNOWN";syncState(x);const att=id("32");x.q.evidence_refs.push(att);x.t.records[att]={independent:true,scope:copy(x.q.goal.scope),query:copy(x.q.goal.selection.query),query_ref:queryRef,dispatch_id:dispatchId,attempt_id:attemptId,kind:"ATTEMPT",attempt:"ATTEMPTED"};x.a.originalRead.proofs[att]={independent:true,record:copy(x.t.records[att])};x.t.readResolution={scope:copy(x.q.goal.scope),prior:{attempt:"UNKNOWN",outcome:"UNKNOWN"},next:copy(x.r.read),query:copy(x.q.goal.selection.query),query_ref:queryRef,dispatch_id:dispatchId,attempt_id:attemptId,independent:true,proof_refs:[ev,att]};});
 add("F03-poststate-result-record-substitution",()=>{}, {judge:true,settle:true,poststate:false},baseline,(post,delta)=>{post.result_evidence_id=id("97");delta.resultEvidence=post.result_evidence_id;delta.post=copy(post);});
 add("F03-poststate-no-result-record",x=>delete x.a.resultRecord,{judge:true,settle:true,poststate:false});
 add("F03-poststate-record-other-goal",x=>x.a.resultRecord.scope.goal_id=id("99"),{judge:true,settle:true,poststate:false});
 add("F03-poststate-record-other-proof",x=>x.a.resultRecord.proof_refs=[id("99")],{judge:true,settle:true,poststate:false});
 add("F03-distinct-local-judgment-record",()=>{}); // source ev != resultId
 add("READ-FAILED-qualified-terminal-unmet",x=>verdict(x,"FAILED"));
 add("READ-FAILED-error-alone",x=>{verdict(x,"FAILED");x.a.completion.qualification="UNRESOLVED";},false);
 add("READ-NOT_REACHED-pre-dispatch",x=>goalOnly(x,"NOT_REACHED",{attempt:"NOT_ATTEMPTED",outcome:"NOT_REACHED"}));
 add("READ-NOT_REACHED-no-positive-proof",x=>{goalOnly(x,"NOT_REACHED",{attempt:"NOT_ATTEMPTED",outcome:"NOT_REACHED"});x.a.completion.positiveNonreach=false;},false);
 add("READ-NOT_REACHED-delayed-egress",x=>{goalOnly(x,"NOT_REACHED",{attempt:"NOT_ATTEMPTED",outcome:"NOT_REACHED"});x.a.completion.noDelayedEgress=false;},false);
 add("READ-UNKNOWN-pre-dispatch",x=>goalOnly(x,"UNKNOWN",{attempt:"UNKNOWN",outcome:"UNKNOWN"}));
 add("READ-UNKNOWN-not-known-completion",x=>{goalOnly(x,"UNKNOWN",{attempt:"UNKNOWN",outcome:"UNKNOWN"});x.a.completion.qualification="SATISFIED";},false);
 function late(x){
   x.q.prior.phase="ENDED";x.q.prior.result="UNKNOWN";x.q.prior.ended_at="2026-12-03T00:00:30Z";x.q.prior.result_evidence_id=id("34");syncState(x);x.t.newOriginalProof=true;
 }
 add("READ-late-original-proof",x=>late(x));
 add("READ-late-other-execution",x=>{late(x);x.t.records[ev].dispatch_id=id("99");},false);
 add("READ-known-terminal-immutable",x=>{late(x);x.q.prior.result="CONFIRMED";syncState(x);},false);
 function follow(x){
   late(x);
   const ns={...copy(x.q.goal.scope),goal_id:id("83"),work_id:id("82")},fq={...copy(x.q.goal.selection.query),prior_query_ref:queryRef};
   x.q.followup={original_scope:copy(x.q.goal.scope),new_read_scope:ns,query_ref:id("86"),query:fq,qualified_evidence_refs:[ev]};x.t.qualifiedFollowup=copy(x.q.followup);
   const actual={independent:true,scope:copy(ns),query:copy(fq),query_ref:id("86"),dispatch_id:id("85"),attempt_id:id("84")};
   x.a.followup={independent:true,request:copy(x.q.followup),originalScope:copy(x.q.goal.scope),originalAttempt:attemptId,actual};
   const rec=x.t.records[ev];Object.assign(rec,{scope:copy(ns),query:copy(fq),query_ref:actual.query_ref,dispatch_id:actual.dispatch_id,attempt_id:actual.attempt_id});
   x.a.completion=seedCompletion(x.q,x.r,x.t,"QUALIFIED_FOLLOWUP");x.a.completion.origin={scope:copy(x.q.goal.scope),query_ref:queryRef,dispatch_id:dispatchId,attempt_id:attemptId};Object.assign(x.a.completion.evidence[ev],{original:copy(x.a.completion.origin),actual:copy(actual)});
 }
 add("READ-late-qualified-distinct-followup",x=>follow(x));
 add("READ-followup-wrong-original-query",x=>{follow(x);x.q.followup.query.prior_query_ref=id("99");x.t.qualifiedFollowup=copy(x.q.followup);x.a.followup.request=copy(x.q.followup);},false);
 add("READ-followup-no-independent-link",x=>{follow(x);delete x.a.followup;},false);
 add("READ-followup-substituted-actual-attempt",x=>{follow(x);x.t.records[ev].attempt_id=id("99");x.a.completion.evidence[ev].record.attempt_id=id("99");},false);
 // A mutation goal verdict has the same independent result proof requirement;
 // retain all existing V06 effect/claim/closure conditions.
 const mutationResults=[];
 function mutCheck(name,fn,expected){const x=copy(migrated.find(y=>y.f.id==="F06-end-fenced"));fn(x);const [q,t,post,d]=x.f.args,a=x.a;const actual=v7.poststate(q,t,post,d,a),previous=v6.poststate(q,t,post,d,a);mutationResults.push({id:name,expected,actual,previous,pass:actual===expected});}
 mutCheck("mutation-existing-exact-goal-proof",()=>{},true);
 mutCheck("mutation-foreign-proof-record",x=>{const t=x.f.args[1],k=mj.proof_refs[0];t.records[k].otherOccurrence=id("99");},false);
 mutCheck("mutation-result-record-substitution",x=>{const post=x.f.args[2],d=x.f.args[3];post.result_evidence_id=id("99");d.resultEvidence=id("99");d.post=copy(post);},false);
 return {historyParity,historical:historical.results,migrated:oldResults,readCases:cases,mutationCases:mutationResults};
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
  },
  "verify-identity-binding-v06.cjs": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/io-contract-formalization/verify-identity-binding-v06.cjs",
    "ref": "7acc07085023a9325d0fcc6af93f0f68c3ff653c",
    "blob": "3076d7cb4a17134ae8919a5bd0dd73407b88a699"
  },
  "identity-binding-validation-v06.json": {
    "path": "docs/artifacts/planning/lesson-registration-20261130/R01/io-contract-formalization/identity-binding-validation-v06.json",
    "ref": "7acc07085023a9325d0fcc6af93f0f68c3ff653c",
    "blob": "ed8850ca91886ae56c31f2c532ca00d983b6246d"
  }
};
if(typeof require!=="undefined"&&require.main===module){const child=require("node:child_process"),assert=require("node:assert/strict");const raw=Object.fromEntries(Object.entries(sources).map(([k,v])=>{assert.equal(child.execFileSync("git",["rev-parse",v.ref+":"+v.path],{encoding:"utf8"}).trim(),v.blob);return [k,child.execFileSync("git",["show",v.ref+":"+v.path],{encoding:"utf8",maxBuffer:64*1024*1024})]}));const x=run(raw);assert(x.historyParity&&[...x.historical,...x.migrated,...x.readCases,...x.mutationCases].every(r=>r.pass));console.log(JSON.stringify(x,null,2));}

// Reference composition review only; pinned V0.3 helpers, no provider calls.
const fs=require("node:fs"),path=require("node:path");const read=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),"utf8"));
function loadRef(code,s,e){
 const a=code.indexOf("function makeGuards(){"),b=code.indexOf("function runRelations("),z=code.indexOf("function shapeTests("),end=code.indexOf("\nconst f=read(",z),cut=code.indexOf(" const reject=new Set(",z);
 if([a,b,z,end,cut].some(x=>x<0))throw Error("pinned reference source markers changed");
 return {g:Function(code.slice(a,b)+"\nreturn makeGuards();")(),run:Function(code.slice(a,z)+"\nreturn runRelations;")(),shape:Function(code.slice(a,b)+code.slice(z,end)+"\nreturn shapeTests;")(),valid:Function("s","e",code.slice(a,b)+code.slice(z,cut).replace("function shapeTests(s,e,f,old){","function shapeTests(s,e){")+"\nreturn valid;}\nreturn shapeTests(s,e);")(s,e)};
}
function composition(base,canonical){
 const eq=base.eq,has=(a,k)=>Object.hasOwn(a??{},k),same=(a,b)=>a!==undefined&&b!==undefined&&eq(a,b),keys=(a,b)=>eq(Object.keys(a??{}).sort(),Object.keys(b??{}).sort()),copy=x=>JSON.parse(JSON.stringify(x)),terminal=new Set(["CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"]);
 const equalFields=(a,b,fields)=>!!a&&!!b&&fields.every(k=>eq(a[k],b[k])),before=(now,expiry)=>Number.isFinite(Date.parse(now))&&Number.isFinite(Date.parse(expiry))&&Date.parse(now)<Date.parse(expiry);
 const ruleKey=(k,sel,scope)=>k?.platform_id===sel?.platform_id&&k?.goal_key===sel?.goal_key&&k?.operation===sel?.operation&&k?.environment===scope?.environment,owner=(a,g)=>!!g&&a?.owner_id===g.owner_id;
 function preparePair(q,r,t){
  if(!t||!same(q.scope,r.scope)||!owner(q.authority,q.scope))return false;
  if(r.kind==="REJECTED_INPUT")return true; 
  if(!same(t.scope,q.scope)||!same(t.selection,q.selection)||!same(t.rule,q.rule)||!same(t.source,q.source)||!ruleKey(q.rule.key,q.selection,q.scope)||q.selection.disposition!=="SELECTED"||q.selection.preaccept_phase!=="PREPARING"||!base.preparePair(q,r,t))return false;
  const v=r.values,b=v.latest_basis;
  if(q.source.requirement==="NOT_REQUIRED")return !has(v,"latest_basis");
  if(!b)return !v.ready;
  if(!q.source.latest||b.lesson_id!==q.source.lesson_id||!same(b.profile_ref,q.rule.profile))return false;
  if(b.lesson_revision===q.source.latest.revision)return true;
  if(b.lesson_revision>q.source.latest.revision)return false;
  const x=t.equivalence;return !!x&&x.verified===true&&same(x.scope,q.scope)&&x.lesson_id===b.lesson_id&&x.from_revision===b.lesson_revision&&x.to_revision===q.source.latest.revision&&x.relevant_digest===b.input_digest&&same(x.profile_ref,b.profile_ref)&&x.prep_token===v.prep_token&&same(q.current_preparation?.i2_basis,b)&&q.current_preparation?.prep_token===v.prep_token;
 }
 function accepted(q){return base.accepted(q)&&(q.goal.selection.operation==="READ"||Object.values(q.goal.accepted.effect_plan).some(x=>x.required===true))}
 function access(q,t){
  if(!t||t.currentAccess!==true||t.qualifiedRoute!==true||!same(t.authority,q.authority)||!same(t.access,q.access))return false;
  const scope=q.goal?.scope??q.scope??q.request?.scope,query=q.query??q.request?.request?.query??null,a=q.access;
  if(!same(t.scope,scope)||!eq(t.query,query))return false;
  if(a.kind==="MANAGEMENT"&&(a.permission?.verdict!=="granted"||a.permission.generation!==a.generation||!before(t.at,a.permission.expires_at)))return false;
  if(q.goal){
   const g=q.goal,op=g.selection.operation;
   if(!owner(q.authority,scope)||!same(t.selection,g.selection)||!same(t.accepted,g.accepted)||t.dispatch_id!==q.dispatch_id||g.selection.disposition!=="ACCEPTED"||!["EXECUTING","VERIFYING"].includes(t.phase))return false;
   if(q.kind==="ACCEPTED_WRITE"){
    if(op==="READ"||!Object.values(g.accepted.effect_plan).some(x=>x.required)||t.phase!=="EXECUTING"||t.fenceDisposition!=="CONSUMED"||t.liveGate!==true||!same(t.dispatch,q.dispatch)||!base.access(q))return false;
    return q.dispatch.effect_ids.every(id=>g.accepted.effect_plan[id]?.performer===g.accepted.effect_plan[q.dispatch.effect_ids[0]]?.performer);
   }
   if(!base.access(q))return false;
   if(q.kind==="ACCEPTED_READ")return op==="READ"&&same(g.selection.query,q.query);
   if(q.kind==="VERIFICATION_READ"){
    if(op==="READ")return false;
    if(q.query.purpose==="EFFECT"){const x=q.query.prior_effect;return x?.work_id===scope.work_id&&x?.goal_id===scope.goal_id&&has(g.accepted.effect_plan,x.effect_id);}
    return q.query.purpose==="STATUS"&&t.qualifiedRoute===true;
   }
   return false;
  }
  if(q.kind==="DISCOVERY"){
   if(query?.purpose!=="DISCOVERY"||!["MANAGEMENT","PUBLIC"].includes(query.route))return false;
   if(scope.kind==="STANDALONE"){
    if(scope.platform_id!==q.rule.platform_id||scope.environment!==q.rule.environment)return false;
    if(query.route==="PUBLIC")return a.kind==="PUBLIC";
    return a.kind==="STANDALONE_MANAGEMENT"&&scope.external_account_id===a.external_account_id&&scope.access_id===a.access_id&&scope.generation===a.generation;
   }
   if(scope.kind==="WORK_GOAL"){
    const w=t.workGoal;return !!w&&owner(q.authority,w.scope)&&w.scope.work_id===scope.work_id&&w.scope.goal_id===scope.goal_id&&w.scope.selection_change_no===scope.expected_selection_change_no&&w.scope.environment===q.rule.environment&&w.selection.platform_id===q.rule.platform_id&&w.selection.disposition!=="ACCEPTED"&&w.selection.preaccept_phase==="PREPARING"&&(query.route==="PUBLIC"?a.kind==="PUBLIC":a.kind==="MANAGEMENT");
   }return false;
  }
  if(q.kind==="OFFICIAL_PREVIEW")return owner(q.authority,scope)&&t.phase==="PREPARING"&&t.selection?.disposition==="SELECTED"&&t.selection?.preaccept_phase==="PREPARING"&&ruleKey(q.rule.key,t.selection,scope)&&t.prep_token===q.prep_token&&same(t.rule,q.rule)&&same(t.zeroMutationProofRefs,q.zero_mutation_proof_refs)&&t.zeroMutationQualified===true&&query?.purpose==="DISCOVERY"&&query.route==="OFFICIAL_PREVIEW"&&["PUBLIC","MANAGEMENT"].includes(a.kind);
  return false;
 }
 function execution(r,t){
  if(!t||r.kind!==t.kind||has(r,"scope")&&!same(r.scope,t.scope)||has(r,"dispatch_id")&&r.dispatch_id!==t.dispatch_id)return false;
  if(has(r,"query_ref")&&(r.query_ref!==t.query_ref||r.receipt?.query_ref!==r.query_ref||r.receipt?.purpose!==t.query?.purpose||r.receipt?.query_outcome!==r.read?.outcome||r.receipt?.environment!==t.environment))return false;
  if(r.kind==="OFFICIAL_PREVIEW"&&r.prep_token!==t.prep_token)return false;
  if(!base.execution(r,t))return false;
  return (r.evidence??[]).every(v=>v.source.environment===t.environment&&(!has(r,"scope")||(!has(v.scope,"work_id")||v.scope.work_id===r.scope.work_id)&&(!has(v.scope,"goal_id")||v.scope.goal_id===r.scope.goal_id))&&(!has(t,"access_id")||!has(v.scope,"access_id")||v.scope.access_id===t.access_id));
 }
 function followup(q,t){
  const f=q.followup;if(!f)return true;const g=q.goal.scope,n=f.new_read_scope;
  if(!same(f.original_scope,g)||n.owner_id!==g.owner_id||n.environment!==g.environment||same(n,g)||!same(f,t?.qualifiedFollowup)||q.prior.phase!=="ENDED")return false;
  if(q.goal.selection.operation==="READ")return q.prior.result==="UNKNOWN"&&!!f.query.prior_query_ref&&f.query_ref!==f.query.prior_query_ref;
  const x=f.query.prior_effect;
  return !!x&&x.work_id===g.work_id&&x.goal_id===g.goal_id&&has(q.goal.accepted.effect_plan,x.effect_id)&&(["UNKNOWN","UNDETERMINED"].includes(q.prior.effects[x.effect_id]?.verdict)||q.prior.effects[x.effect_id]?.effect_assessment?.verdict==="DISPUTED"||q.prior.effects[x.effect_id]?.attempt_verdict==="UNKNOWN");
 }
 function judge(q,r,t){
  if(!accepted(q)||!t||!followup(q,t)||!base.judge(q,r,t))return false;
  if(r.kind!=="PROPOSED")return true;
  if(r.read){
   if(q.prior.attempt_verdict==="ATTEMPTED"&&r.read.attempt!=="ATTEMPTED")return false;
   if(q.prior.query_result==="RETURNED"&&r.read.outcome!=="RETURNED")return false;
   if(q.prior.phase==="ENDED"&&q.prior.result!=="UNKNOWN"&&!equalFields(r.read,{attempt:q.prior.attempt_verdict,outcome:q.prior.query_result},["attempt","outcome"]))return false;
   return true;
  }
  const next=Object.fromEntries(Object.entries(q.prior.effects).map(([id,v])=>[id,v.verdict]));
  for(const x of r.effects){const prior=q.prior.effects[x.effect_id];if(!prior||prior.attempt_verdict==="ATTEMPTED"&&x.attempt!=="ATTEMPTED")return false;next[x.effect_id]=x.result;}
  return !r.goal_judgment||Object.values(next).every(v=>terminal.has(v));
 }
 function safety(q,r,t){
  if(!base.safety(q,r,t)||!same(t.platform_id,q.platform_id)||!same(t.environment,q.environment)||!same(t.trigger,q.trigger)||q.trigger==="A30_REVOKE"&&(!q.command_ref||q.command_ref!==t.command_ref))return false;
  return r.evidence.every(v=>v.scope.access_id===q.access_id&&v.scope.platform_id===q.platform_id&&v.source.environment===q.environment&&(v.kind!=="ACCESS"||v.facts.generation===q.generation&&v.facts.verdict!=="VERIFIED"));
 }
 function settle(q,t){return !!t&&same(t.scope,q.input.goal.scope)&&same(t.currentSelection,q.input.goal.selection)&&base.settle(q,t)&&judge(q.input,q.proposal,t)}
 function poststate(q,t,post,delta){
  if(!settle(q,t)||!canonical(post)||!delta||!same(delta.scope,q.input.goal.scope)||!same(delta.prior,q.input.prior)||!same(delta.proposal,q.proposal)||!same(delta.post,post))return false;
  const pre=q.input.prior,p=q.proposal,ended=!!p.goal_judgment;
  if(!keys(pre.effects,post.effects)||!eq(pre.dispatches,post.dispatches))return false;
  if(pre.phase==="ENDED"){if(post.phase!=="ENDED"||post.ended_at!==pre.ended_at||pre.result!=="UNKNOWN"&&post.result!==pre.result)return false;}
  else if(ended){if(post.phase!=="ENDED"||post.result!==p.goal_judgment.result||!post.ended_at)return false;}
  else if(post.phase!==pre.phase||post.result!==pre.result)return false;
  if(!ended&&(post.result_evidence_id!==pre.result_evidence_id||post.ended_at!==pre.ended_at))return false;
  if(ended&&(post.result!==p.goal_judgment.result||delta.resultEvidence!==post.result_evidence_id||!post.result_evidence_id))return false;
  if(p.read&&(post.query_result!==p.read.outcome||post.attempt_verdict!==p.read.attempt))return false;
  for(const id of Object.keys(pre.effects)){
   const a=pre.effects[id],b=post.effects[id],x=p.effects.find(y=>y.effect_id===id),rels=p.claim_releases.filter(y=>y.effect.effect_id===id);
   if(!x&&!rels.length){if(!eq(a,b))return false;continue;}
   if(x){if(b.verdict!==x.result||b.attempt_verdict!==x.attempt||!b.evidence_id||!same(delta.effectEvidence?.[id],b.evidence_id))return false;
    if(x.assessment&&(b.effect_assessment?.verdict!==x.assessment.verdict||!eq(b.effect_assessment?.proof_refs,x.assessment.proof_refs)))return false;
   }else if(!equalFields(a,b,["verdict","attempt_verdict","effect_assessment","attempt_id"]))return false;
   if(a.attempt_id&&a.attempt_id!==b.attempt_id)return false;
   if(!a.attempt_id&&b.attempt_id&&delta.attemptAnchors?.[id]!==b.attempt_id)return false;
   if(!rels.length){if(!eq(a.claim_resolutions,b.claim_resolutions)||a.claim_state!==b.claim_state&&b.claim_state!=="UNRESOLVED")return false;}
   else if(!rels.every(y=>b.claim_resolutions.some(z=>same(z,y.resolution)))||!a.claim_resolutions.every(y=>b.claim_resolutions.some(z=>same(z,y)))||!same(delta.claimStates?.[id],b.claim_state))return false;
  }return true;
 }
 // Sequential model of runtime-owned gate, NOT a product concurrency guarantee.
 function gateStep(state,event){
  const x=copy(state);let sent=false;
  if(event==="CONSUME"){if(x.access&&x.phase==="RESERVED"){x.phase="CONSUMED";x.gate=true;x.attempt="UNKNOWN";x.claim="UNRESOLVED";x.fresh=true;}else x.fresh=false;}
  else if(event==="REVOKE"||event==="EXPIRE"){x.access=false;x.gate=false;x.fresh=false;}
  else if(event==="LOSS"){x.gate=false;x.fresh=false;}
  else if(event==="SEND"){if(x.access&&x.phase==="CONSUMED"&&x.gate&&x.fresh&&x.sends===0){x.gate=false;x.fresh=false;x.sends++;sent=true;}}
  return {state:x,sent};
 }
 return {preparePair,access,execution,accepted,judge,safety,settle,poststate,gateStep};
}
function runSuite(s,e,old,co,af,fx,ref){
 const cp=x=>JSON.parse(JSON.stringify(x)),by=id=>cp(fx.cases.find(x=>x.id===id)),coBy=id=>cp(co.cases.find(x=>x.id===id).value),oldBy=id=>cp(old.cases.find(x=>x.id.startsWith(id+"-"))),same=ref.g.eq,guards=composition(ref.g,v=>ref.valid(e.$defs.Store_goal_state,v,e)),res=[];
 function test(id,expected,fn,group){try{let actual=fn();res.push({id,group,expected,actual,pass:same(actual,expected)})}catch(err){res.push({id,group,expected,pass:false,error:String(err)})}}
 for(const x of fx.cases)test(x.id,x.expected,()=>x.schemas.every((n,i)=>ref.valid(s.$defs[n],x.args[i],s))&&guards[x.guard](...x.args),x.group);
 const priorR=ref.run(af,old,ref.g),priorS=ref.shape(s,e,af,old),prior=[...priorR,...priorS.cases,...priorS.controls,...priorS.regression,...priorS.routing];
 const migrate={"CE02":false,"CE04":false,"CE13":false};
 const compositionShapes=co.cases.map(x=>{let actual=ref.valid(s.$defs[x.schema],x.value,s),expected=Object.hasOwn(migrate,x.id)?migrate[x.id]:x.next;return {id:x.id,actual,expected,pass:actual===expected}});
 const checked=(id,g,args,schemas,expected)=>test(id,expected,()=>schemas.every((n,i)=>ref.valid(s.$defs[n],args[i],s))&&guards[g](...args),"EXPANDED");
 let x=by("P02");x.args[2].equivalence.relevant_digest="c".repeat(64);checked("X01-retained-wrong-digest","preparePair",x.args,x.schemas,false);
 x=by("P01");x.args[2].source.latest.revision++;checked("X02-source-snapshot-stale","preparePair",x.args,x.schemas,false);
 x=by("P01");x.args[1].values.latest_basis.lesson_revision=x.args[0].source.latest.revision+1;checked("X03-future-basis","preparePair",x.args,x.schemas,false);
 x=by("P03");x.args[1].phase="ENDED";checked("X04-ended-read","access",x.args,x.schemas,false);
 x=by("P05");x.args[1].phase="VERIFYING";checked("X05-no-write-in-verifying","access",x.args,x.schemas,false);
 x=by("P05");x.args[1].at=x.args[0].access.permission.expires_at;checked("X06-expiry-boundary","access",x.args,x.schemas,false);
 x=by("P05");delete x.args[1].liveGate;checked("X07-missing-live-gate","access",x.args,x.schemas,false);
 x=by("P05");x.args[0].dispatch.execution_guard.plan_digest="c".repeat(64);checked("X08-plan-digest-changed","access",x.args,x.schemas,false);
 x=by("P03");x.args[0].query.paths=["/other"];x.args[1].query=x.args[0].query;checked("X09-query-context-cannot-change-frozen-query","access",x.args,x.schemas,false);
 x=by("P03");x.args[1].qualifiedRoute=false;checked("X10-public-not-qualified","access",x.args,x.schemas,false);
 x=by("P04");x.args[0].request.scope={kind:"STANDALONE",platform_id:x.args[0].rule.platform_id,environment:x.args[0].rule.environment};x.args[0].request.request.query={purpose:"DISCOVERY",route:"PUBLIC",paths:["/title"],locator:"https://example.invalid/item"};x.args[0].access={kind:"PUBLIC",allowance_refs:x.args[0].authorization_refs};Object.assign(x.args[1],{scope:x.args[0].request.scope,query:x.args[0].request.request.query,access:x.args[0].access});checked("X11-public-discovery-no-fake-account","access",x.args,x.schemas,true);
 x=by("P04");x.args[0].request.scope={kind:"WORK_GOAL",work_id:by("P03").args[0].goal.scope.work_id,goal_id:by("P03").args[0].goal.scope.goal_id,expected_selection_change_no:1};const w=by("P03").args[0].goal;w.selection.disposition="SELECTED";w.selection.preaccept_phase="PREPARING";x.args[0].request.request.query={purpose:"DISCOVERY",route:"PUBLIC",paths:["/title"],locator:"https://example.invalid/item"};x.args[0].access={kind:"PUBLIC",allowance_refs:x.args[0].authorization_refs};Object.assign(x.args[1],{scope:x.args[0].request.scope,query:x.args[0].request.request.query,access:x.args[0].access,workGoal:w});checked("X12-work-goal-discovery","access",x.args,x.schemas,true);
 x.args[1].workGoal.scope.selection_change_no++;checked("X13-work-goal-discovery-stale","access",x.args,x.schemas,false);
 x=by("P03");let vr=coBy("CE01");Object.assign(x.args[1],{authority:vr.authority,scope:vr.goal.scope,selection:vr.goal.selection,accepted:vr.goal.accepted,query:vr.query,dispatch_id:vr.dispatch_id,access:vr.access,phase:"VERIFYING"});checked("X14-verification-read","access",[vr,x.args[1]],["I4Request"],true);
 x=by("P07");x.args[0].receipt.environment="ACTUAL";checked("X15-unknown-wrong-env","execution",x.args,x.schemas,false);
 x=by("P07");checked("X16-unknown-missing-context","execution",[x.args[0],null],x.schemas,false);
 x=by("P07");x.args[0].evidence=[coBy("CE06")];x.args[0].evidence[0].scope.goal_id="00000000-0000-4000-8000-000000000099";checked("X17-unknown-foreign-evidence","execution",x.args,x.schemas,false);
 x=by("P11");x.args[0].followup.new_read_scope.environment="ACTUAL";x.args[2].qualifiedFollowup=x.args[0].followup;checked("X18-followup-wrong-environment","judge",x.args,x.schemas,false);
 x=by("P12");x.args[1].evidence[0].facts.verdict="VERIFIED";checked("X19-safety-no-revival","safety",x.args,x.schemas,false);
 x=by("P12");x.args[2].trigger="WORK_END";checked("X20-wrong-safety-trigger","safety",x.args,x.schemas,false);
 x=by("P13");x.args[1].scope.selection_change_no++;checked("X21-settle-selection-generation","settle",x.args,x.schemas,false);
 x=by("P13");x.args[1].lockGuard=false;checked("X22-settle-lock-required","settle",x.args,x.schemas,false);
 // Explicit post-state test uses existing consumed attempt anchor, not fabricated transition from never attempted.
 const p10=by("P10"),q=p10.args[0],r=p10.args[1],t=p10.args[2],id=r.effects[0].effect_id,pid=q.evidence_refs[0],at="2026-12-03T00:00:00Z",attemptId="00000000-0000-4000-8000-000000000055";
 q.prior.effects[id]={claim_state:"UNRESOLVED",attempt_id:attemptId,attempt_verdict:"UNKNOWN",verdict:"UNDETERMINED",claim_resolutions:[]};
 const d0=oldBy("F16").request.dispatch,d1={...cp(d0),effect_ids:[id],state:"ENDED"};q.prior.dispatches[oldBy("F16").request.dispatch_id]=d1;
 t.prior=q.prior;t.currentPrior=q.prior;t.currentAccepted=q.goal.accepted;t.currentSelection=q.goal.selection;t.lockGuard=true;
 const req={authority:q.authority,input:q,proposal:r},post={...cp(q.prior),phase:"ENDED",result:"CONFIRMED",ended_at:at,result_evidence_id:pid};post.effects[id]={...post.effects[id],verdict:"UNKNOWN",evidence_id:pid,effect_assessment:{verdict:"UNKNOWN",reason:"UNRESOLVED",proof_refs:[]}};
 const delta={scope:q.goal.scope,prior:q.prior,proposal:r,post,resultEvidence:pid,effectEvidence:{[id]:pid},attemptAnchors:{}};
 test("S01-terminal-exact-poststate",true,()=>ref.valid(s.$defs.SettlementTxRequest,req,s)&&guards.poststate(req,t,post,delta),"POSTSTATE");
 test("S02-terminal-missing-effect-disposition",false,()=>{let y=cp(post);y.effects[id]=cp(q.prior.effects[id]);return guards.poststate(req,t,y,{...delta,post:y})},"POSTSTATE");
 test("S03-terminal-no-silent-claim-release",false,()=>{let y=cp(post);y.effects[id].claim_state="RELEASED";return guards.poststate(req,t,y,{...delta,post:y})},"POSTSTATE");
 test("S04-terminal-no-attempt-rewrite",false,()=>{let y=cp(post);y.effects[id].attempt_id=pid;return guards.poststate(req,t,y,{...delta,post:y})},"POSTSTATE");
 test("S05-no-resolved-delta-context",false,()=>guards.poststate(req,t,post,null),"POSTSTATE");
 test("S06-no-other-effect-mutation",false,()=>{let y=cp(post),other=Object.keys(y.effects).find(k=>k!==id);y.effects[other].evidence_id=attemptId;return guards.poststate(req,t,y,{...delta,post:y})},"POSTSTATE");
 const rs=by("P13"),rreq=rs.args[0],rt=rs.args[1],rpost=cp(rreq.input.prior),rd={scope:rreq.input.goal.scope,prior:rreq.input.prior,proposal:rreq.proposal,post:rpost};
 test("S07-read-no-change-exact",true,()=>guards.poststate(rreq,rt,rpost,rd),"POSTSTATE");
 test("S08-read-no-unrequested-termination",false,()=>{let y={...rpost,phase:"ENDED",result:"CONFIRMED",ended_at:at,result_evidence_id:pid};return guards.poststate(rreq,rt,y,{...rd,post:y})},"POSTSTATE");
 const initial={phase:"RESERVED",access:true,gate:false,fresh:false,sends:0,attempt:"NOT_ATTEMPTED",claim:"RESERVED"};
 const seq=events=>events.reduce((a,event)=>guards.gateStep(a.state,event),{state:cp(initial),sent:false}).state;
 test("F01-consume-send-once",1,()=>seq(["CONSUME","SEND","SEND"]).sends,"FENCE");
 test("F02-revoke-before-egress",0,()=>seq(["CONSUME","REVOKE","SEND"]).sends,"FENCE");
 test("F03-expire-before-egress",0,()=>seq(["CONSUME","EXPIRE","SEND"]).sends,"FENCE");
 test("F04-lost-receipt-no-replay",0,()=>seq(["CONSUME","LOSS","CONSUME","SEND"]).sends,"FENCE");
 test("F05-no-claim-release-on-loss",["UNKNOWN","UNRESOLVED"],()=>{let y=seq(["CONSUME","LOSS"]);return [y.attempt,y.claim]},"FENCE");
 test("F06-after-send-revoke-not-rollback",[1,"UNKNOWN","UNRESOLVED"],()=>{let y=seq(["CONSUME","SEND","REVOKE"]);return [y.sends,y.attempt,y.claim]},"FENCE");
 let sequences=0,violations=0;const events=["CONSUME","SEND","REVOKE","EXPIRE","LOSS"];
 function walk(state,depth){if(depth===0){sequences++;if(state.sends>1||state.phase==="CONSUMED"&&(state.attempt!=="UNKNOWN"||state.claim!=="UNRESOLVED"))violations++;return;}for(const ev of events){const n=guards.gateStep(state,ev);if(n.sent&&(!state.access||!state.gate||!state.fresh||state.sends!==0))violations++;walk(n.state,depth-1);}}
 walk(initial,5);test("F07-exhaustive-small-interleavings",0,()=>violations,"FENCE");
 return {cases:res,prior:{count:prior.length,failures:prior.filter(x=>!x.pass),unresolved:priorS.unresolved,unsupported:priorS.unsupported},compositionShapes,sequenceCount:sequences,sequenceViolations:violations};
}
const s=read("internal-io-v03.schema.json"),e=read("../team-integrated-detail-design/exchange-v03.json"),old=read("internal-io-fixtures-v01.json"),co=read("composition-fixtures-v01.json"),af=read("semantic-audit-fixtures-v02.json"),fx=read("composition-audit-fixtures-v03.json"),code=fs.readFileSync(path.join(__dirname,"verify-relations-v03.cjs"),"utf8"),out=runSuite(s,e,old,co,af,fx,loadRef(code,s,e));console.log(JSON.stringify(out,null,2));process.exitCode=out.cases.some(x=>!x.pass)||out.compositionShapes.some(x=>!x.pass)||out.prior.failures.length||out.prior.unresolved.length||out.prior.unsupported.length||out.sequenceViolations?1:0;

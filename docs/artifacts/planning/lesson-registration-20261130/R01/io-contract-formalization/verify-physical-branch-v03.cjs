// Reproduce targeted design oracle; not actual PostgreSQL or runtime tests.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const read=p=>JSON.parse(fs.readFileSync(path.join(__dirname,p),'utf8'));
function sourceChecks(old,c,d,overlay){
 const branchIds=new Set(old.branches.map(q=>q.id)),u03=c.lesson_identity_edit_boundary.bindings,u11=c.external_effect_read_direct_execution_boundary.bindings,receipt=c.command_receipt_integration.mapping;
 const checks=[
 ["V02 81 branches",old.branches.length===81],
 ["all overlay base refs exist",overlay.items.every(i=>i.base_branches.every(b=>branchIds.has(b)))],
 ["A11 UPDATE forbids creating missing inactive row",c.routes.find(x=>x.id==="A11").guard.includes("UPDATE never creates missing/inactive row")],
 ["DraftSave UPDATE permits null edit absent true rebase",d.DraftSave.properties.edit_id.anyOf.some(x=>x.type==="null")&&d.DraftSave.allOf[1].then.properties.edit_id.$ref==="#/$defs/UUID"],
 ["new open server edit and generation",u03.find(x=>x.id==="U03-03").effect.includes("new open draft gets new server edit_id")],
 ["A10 no open null edit",d.DraftRead.allOf[0].then.properties.save_token.type==="null"],
 ["setting whitelist exact",Object.keys(d.SettingsPatch.properties.patch.properties).sort().join(",")==="local_restore_enabled,preview_enabled"],
 ["local restore true HOLD",c.routes.find(x=>x.id==="A06").guard.includes("local_restore_enabled true")],
 ["WORK_EDIT required immutable refs",JSON.stringify(receipt.find(x=>x.kind==="WORK_EDIT").committed_required_refs)===JSON.stringify(["work_id","selection_change_no"])],
 ["work projection independent",d.WorkCommandView.description.includes("independent")],
 ["reserve dispatch evidence required",d.Store_dispatch.required.includes("evidence_id")],
 ["ATTEMPT RESERVED has no verdict",d.Store_facts_ATTEMPT.allOf.some(x=>x.if?.properties?.stage?.const==="RESERVED"&&x.then?.not?.required?.includes("attempt_verdict"))],
 ["consume not actual attempt",u11.find(x=>x.id==="U11-02").effect.includes("not actual attempt")],
 ["verification read distinct",u11.find(x=>x.id==="U11-04").effect.includes("separate READ dispatch/history")],
 ["READ state empty effects",d.Store_goal_state.allOf.some(x=>x.then?.properties?.effects?.maxProperties===0)],
 ["unknown effect claim unresolved",d.Store_effect_state.allOf.some(x=>x.if?.properties?.verdict?.const==="UNKNOWN"&&x.then?.properties?.claim_state?.const==="UNRESOLVED")],
 ["V02 end lacks dispatch delta",!old.branches.find(x=>x.id==="04-END").writes.some(x=>x.includes("/dispatches/"))]
 ];
 return checks.map(([name,pass])=>({name,pass}));
}
function decision(x){
 if(x.kind==="draft"){
  if(x.replay)return x.auth&&x.sameDigest?"REPLAY":"REJECT";
  if(!x.auth||!x.active||x.mode!=="UPDATE"||x.open||x.edit!==null||x.gen!==x.currentGen||x.basis!==x.currentBasis||x.rebase||!x.intent||!x.refs||x.blocked||x.gen>=Number.MAX_SAFE_INTEGER)return "REJECT";
  return "NEW_EDIT";
 }
 if(x.kind==="settings"){
  if(!x.auth||Object.keys(x.patch).length===0||Object.entries(x.patch).some(([k,v])=>!["preview_enabled","local_restore_enabled"].includes(k)||typeof v!=="boolean")||x.patch.local_restore_enabled===true)return "REJECT";
  if(x.patch.local_restore_enabled===false&&x.stored.local_restore_enabled!==false&&!x.disablePolicy)return "OWNER_REVIEW";
  const changed=Object.entries(x.patch).filter(([k,v])=>(k==="preview_enabled"?(x.stored[k]??true):x.stored[k])!==v).map(([k])=>k).sort();
  return changed.length?changed.join(","):"NOCHANGE";
 }
 if(x.kind==="work"){
  if(x.replay)return x.auth&&x.sameDigest?"REPLAY":"REJECT";
  if(!x.auth||!x.phaseOk||!x.cas||!x.tokenOk||!x.eligible||!x.revalidated||x.blocked)return "REJECT";
  if(x.action==="ADD"||x.action==="END_PREPARATION"||x.effectiveChanged)return "CHANGE";
  return "COMMITTED_NOCHANGE";
 }
 if(x.kind==="reserve"){
  if(!x.exact||!x.executing||!x.authorized||!x.unique||!x.anchor)return "REJECT";
  if(x.dispatch==="READ")return x.effects.length===0&&!x.writeGuard?"RESERVE_READ":"REJECT";
  return x.effects.length>0&&new Set(x.effects).size===x.effects.length&&x.claimsSafe&&x.writeGuard&&!x.consumed?"RESERVE_WRITE":"REJECT";
 }
 if(x.kind==="n12"){
  if(!x.exact||!x.qualified||!x.anchor)return "REJECT";
  if(x.prior===x.next)return "SAME";
  if(x.prior!=="UNKNOWN")return "REJECT";
  if(x.next==="ATTEMPTED"&&x.actualProof)return "ATTEMPT_ONLY";
  if(x.next==="NOT_ATTEMPTED"&&x.nonreach&&x.noDelayed)return "ATTEMPT_ONLY";
  return "REJECT";
 }
 if(x.kind==="read"){
  if(!x.exact||!x.authorized||x.effects.length||x.writeGuard||x.protected&&!x.access)return "REJECT";
  if(x.acceptedRead&&!x.mutationGoal)return "READ_AXES";
  if(x.mutationGoal&&!x.acceptedRead&&x.verificationScope)return "READ_HISTORY_ONLY";
  return "REJECT";
 }
 if(x.kind==="post"){
  if(x.unknownEffect&&x.claim!=="UNRESOLVED")return "REJECT";
  if(x.release&&!x.releaseProof)return "REJECT";
  if(x.ended&&!x.allTerminal)return "REJECT";
  if(x.ended&&x.newDispatch)return "REJECT";
  if(x.closeDispatch&&!x.closureProof)return "OWNER_REVIEW";
  return "ELIGIBLE_MODEL_ONLY";
 }
 throw Error("unknown case");
}
const overlay=read('physical-branch-access-v03.json'), old=read('physical-branch-access-v02.json'), c=read('../team-integrated-detail-design/contract-v03.json'), d=read('../team-integrated-detail-design/exchange-v03.json').$defs;
const fixtures=read('physical-branch-fixtures-v03.json'), expected=read('physical-branch-validation-v03.json');
const checks=sourceChecks(old,c,d,overlay), results=fixtures.map(f=>({id:f.id,expected:f.expected,actual:decision(f.input),pass:decision(f.input)===f.expected}));
assert(checks.every(x=>x.pass));assert(results.every(x=>x.pass));assert.deepEqual(checks,expected.checks);assert.deepEqual(results,expected.results);console.log(JSON.stringify({status:expected.status,source_assertions:checks.length,fixtures:results.length}));

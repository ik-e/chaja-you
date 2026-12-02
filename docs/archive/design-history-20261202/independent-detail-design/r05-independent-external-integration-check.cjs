// Synthetic goal/effect predicate model. No DB, runtime, browser or provider calls.
const fs=require('fs'),path=require('path');const input=JSON.parse(fs.readFileSync(path.join(__dirname,'r05-independent-external-integration.json'),'utf8'));
function run(input){
 const {goals,platforms,interfaces,supplemental,predicates}=input;
 const results=[],eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),add=(id,name,actual,expected)=>results.push({id,name,actual,expected,pass:eq(actual,expected)});
 const clone=x=>JSON.parse(JSON.stringify(x));
 const scope={owner:"U1",environment:"MOCK",platform_id:"PL01",account:"A1",target:"T1",parent:"P1",goal:"G1",work:"W1",path:"/listing",binding:"B1",generation:1};
 const keys=Object.keys(scope),same=(x,y)=>keys.every(k=>x?.[k]===y?.[k]);
 const baseEvidence=(g,p)=>({predicate:p,scope:{...scope,platform_id:g.platform_id,goal:g.id},qualified:true,source:"MOCK",attempt:"AT1",linked:true,proof_ref:"proof-"+p});
 const selectPreds=(g,publicScope)=>[...new Set([...g.required_predicates,...(g.id==="PL01-U02"&&publicScope?["P06"]:[])])];
 function verdict(g,x){
  if(!x.accepted)return null;
  if(!x.ended)return "UNDETERMINED";
  if(x.provenNotReached&&x.noPartialEffect&&x.provenNoDelayedEffect)return "NOT_REACHED";
  if(x.provenTried&&x.provenGoalMiss)return "FAILED";
  if(!x.attemptProven||x.disputed||x.unresolvedEffects||x.scope.environment!=="MOCK")return "UNKNOWN";
  const required=selectPreds(g,x.publicScope);
  if(!required.every(p=>x.proofs.some(r=>r.predicate===p&&r.qualified&&r.source==="MOCK"&&same(r.scope,x.scope)&&r.proof_ref&&(p!=="P02"||(r.linked&&r.attempt===x.attempt)))))return "UNKNOWN";
  if(g.additional_mandatory.length&&!x.additional.every((v,i)=>v===g.additional_mandatory[i].profile_id)||x.additional.length!==g.additional_mandatory.length)return "UNKNOWN";
  if(!g.effects.every(e=>x.confirmedEffects.includes(e.kind)))return "UNKNOWN";
  return "CONFIRMED";
 }
 const expectedScope=g=>({...scope,platform_id:g.platform_id,goal:g.id});
 const good=g=>({accepted:true,ended:true,scope:expectedScope(g),attempt:"AT1",attemptProven:true,disputed:false,unresolvedEffects:false,publicScope:false,proofs:g.required_predicates.map(p=>baseEvidence(g,p)),additional:g.additional_mandatory.map(x=>x.profile_id),confirmedEffects:g.effects.map(e=>e.kind)});
 for(const g of goals){
  const x=good(g);add(g.id+"-01","logical mock sufficient evidence",verdict(g,x),"CONFIRMED");
  add(g.id+"-02","unaccepted not counted",verdict(g,{...x,accepted:false}),null);
  add(g.id+"-03","ongoing not terminal",verdict(g,{...x,ended:false}),"UNDETERMINED");
  for(const p of g.required_predicates)add(g.id+"-"+p,"missing required predicate "+p,verdict(g,{...x,proofs:x.proofs.filter(v=>v.predicate!==p)}),"UNKNOWN");
  add(g.id+"-TARGET","exact target mismatch",verdict(g,{...x,proofs:x.proofs.map(v=>({...v,scope:{...v.scope,target:"OTHER"}}))}),"UNKNOWN");
  add(g.id+"-ENV","MOCK proof in ACTUAL context",verdict(g,{...x,scope:{...x.scope,environment:"ACTUAL"}}),"UNKNOWN");
  add(g.id+"-LINK","unlinked attempt",verdict(g,{...x,proofs:x.proofs.map(v=>v.predicate==="P02"?{...v,linked:false}:v)}),"UNKNOWN");
  add(g.id+"-EFFECT","required effect unconfirmed",verdict(g,{...x,confirmedEffects:[]}),"UNKNOWN");
  add(g.id+"-DISPUTE","disputed outcome",verdict(g,{...x,disputed:true}),"UNKNOWN");
  if(g.additional_mandatory.length)add(g.id+"-NEW","new target causality supplemental missing",verdict(g,{...x,additional:[]}),"UNKNOWN");
 }
 function executeGate(x){
  if(x.environment==="ACTUAL")return "HOLD_ACTUAL";
  if(x.sns||x.reauth||x.noChangeCompletion)return "HOLD_POLICY";
  if(!x.accepted||!x.supportVerified||!x.allowed||!x.permissionVerified||!x.identityVerified||!x.frozen||!x.exactScope||!x.lease||!x.generationCurrent||!x.fenceDurable||!x.permitUnused||x.revoked||x.overlapUnresolved)return "BLOCK";
  if(x.directAssigned)return "DIRECT_ONLY";
  if(x.priorSameEffect==="CONFIRMED"||x.priorSameEffect==="UNKNOWN"||x.priorSameEffect==="DISPUTED")return "BLOCK";
  if(x.priorSameEffect==="PROVEN_ABSENT"&&(!x.newAdmission||!x.absenceProof||!x.noLateEffectProof))return "BLOCK";
  return "MOCK_ONLY";
 }
 const e={environment:"MOCK",sns:false,reauth:false,noChangeCompletion:false,accepted:true,supportVerified:true,allowed:true,permissionVerified:true,identityVerified:true,frozen:true,exactScope:true,lease:true,generationCurrent:true,fenceDurable:true,permitUnused:true,revoked:false,overlapUnresolved:false,directAssigned:false,priorSameEffect:"NONE"};
 add("G01","actual disabled",executeGate({...e,environment:"ACTUAL"}),"HOLD_ACTUAL");
 add("G02","verified mock gate",executeGate(e),"MOCK_ONLY");
 for(const k of ["accepted","supportVerified","allowed","permissionVerified","identityVerified","frozen","exactScope","lease","generationCurrent","fenceDurable","permitUnused"])add("G-"+k,"missing "+k,executeGate({...e,[k]:false}),"BLOCK");
 for(const k of ["revoked","overlapUnresolved"])add("G-"+k,k,executeGate({...e,[k]:true}),"BLOCK");
 for(const k of ["sns","reauth","noChangeCompletion"])add("G-"+k,k,executeGate({...e,[k]:true}),"HOLD_POLICY");
 add("G03","direct route no system write",executeGate({...e,directAssigned:true}),"DIRECT_ONLY");
 for(const v of ["CONFIRMED","UNKNOWN","DISPUTED"])add("G-"+v,"same logical effect "+v,executeGate({...e,priorSameEffect:v}),"BLOCK");
 add("G04","absence without delayed effect proof",executeGate({...e,priorSameEffect:"PROVEN_ABSENT",newAdmission:true,absenceProof:true}),"BLOCK");
 add("G05","proven absent, fresh admission",executeGate({...e,priorSameEffect:"PROVEN_ABSENT",newAdmission:true,absenceProof:true,noLateEffectProof:true}),"MOCK_ONLY");
 add("G06","same admission after absence",executeGate({...e,priorSameEffect:"PROVEN_ABSENT",newAdmission:false,absenceProof:true,noLateEffectProof:true}),"BLOCK");
 const g=goals.find(x=>x.id==="PL01-U02"),x=good(g);
 add("S01","public update requires P06 even U02 conditional",verdict(g,{...x,publicScope:true}),"UNKNOWN");
 add("S02","public update conditional proof",verdict(g,{...x,publicScope:true,proofs:[...x.proofs,baseEvidence(g,"P06")]}),"CONFIRMED");
 add("S03","known failed goal distinct from not reached",verdict(g,{...x,provenTried:true,provenGoalMiss:true}),"FAILED");
 add("S04","known not reached no partial effects",verdict(g,{...x,provenNotReached:true,noPartialEffect:true,provenNoDelayedEffect:true}),"NOT_REACHED");
 add("S05","partial effect not not-reached",verdict(g,{...x,attemptProven:false,provenNotReached:true,noPartialEffect:false,provenNoDelayedEffect:true}),"UNKNOWN");
 add("S06","unresolved effect overrides apparent proof",verdict(g,{...x,unresolvedEffects:true}),"UNKNOWN");
 add("S07","missing actual attempt boundary",verdict(g,{...x,attemptProven:false}),"UNKNOWN");
 add("S08","BUMP stays conditional under OV01",goals.find(g=>g.id==="PL05-U02").actual_support,"HOLD");
 add("S09","public read not implicit management permission",executeGate({...e,permissionVerified:false}),"BLOCK");
 add("S10","expired/consumed permit blocks",executeGate({...e,permitUnused:false}),"BLOCK");
 add("S11","scope loss blocks remaining writes",executeGate({...e,revoked:true}),"BLOCK");
 add("S12","existing draft submit candidate has no CREATE/SAVE",input.supplemental.find(x=>x.id==="SX02").effect,"SUBMIT");
 add("S13","all actual platform goals held",goals.every(g=>g.execution_permission==="unconfirmed_do_not_execute"&&g.actual_support==="HOLD"),true);
 add("S14","all supplement candidates held",supplemental.every(s=>s.activation==="HOLD"),true);
 return results;
}
const results=run(input);console.log(JSON.stringify({total:results.length,passed:results.filter(x=>x.pass).length,results},null,2));if(results.some(x=>!x.pass))process.exitCode=1;

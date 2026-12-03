// CV12 strict selected-model checks; synthetic only. No external calls.
function run(){
 const rows=[], own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k), obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x), id=x=>typeof x==="string"&&x.length>0&&x.trim()===x, rev=x=>Number.isSafeInteger(x)&&x>0, bool=x=>typeof x==="boolean", one=(v,a)=>a.includes(v), same=(a,b,keys)=>obj(a)&&obj(b)&&keys.every(k=>own(a,k)&&own(b,k)&&a[k]===b[k]), jsonValue=x=>x===null||typeof x==="string"||bool(x)||(typeof x==="number"&&Number.isFinite(x))||(Array.isArray(x)&&x.every(jsonValue))||(obj(x)&&Object.values(x).every(jsonValue));
 const add=(group,n,description,actual,expected)=>rows.push({group,id:n,description,actual,expected,pass:JSON.stringify(actual)===JSON.stringify(expected)});
 const envs=["MOCK","ACTUAL"],ops=["REGISTER","UPDATE","DELETE","READ"],term=["CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"],apiKeys=["environment","operation","scope_ref","rule_revision","goal_ref"],obsKeys=["environment","scope_ref","dimension_ref","observation_revision"],cohortKeys=["environment","run_ref","build_ref","contract_ref","instrument_ref","opportunity_id","goal_ref"];
 const binding=(x,keys)=>obj(x)&&keys.every(k=>own(x,k)&&((k.endsWith("_revision")&&!k.endsWith("_ref"))?rev(x[k]):id(x[k])));
 const proof=(p,b,keys)=>obj(p)&&p.qualified===true&&id(p.evidence_ref)&&binding(p,keys)&&same(p,b,keys);
 // Proof records are independently supplied synthetic fixtures, never derived from request flags.
 function accept(r,p){
  if(!obj(r)||!one(r.environment,envs)||!one(r.operation,ops)||!binding(r,apiKeys))return "BLOCK";
  if(r.environment==="ACTUAL")return "HOLD_ACTUAL";
  const flags=["exact","allowed","current","mutation","approved","explicit_read","query","frozen","permission"];
  if(flags.some(k=>own(r,k)&&!bool(r[k]))||r.exact!==true||r.allowed!==true||r.current!==true||!proof(p,r,apiKeys))return "BLOCK";
  if(r.operation==="READ")return r.explicit_read===true&&r.query===true&&r.mutation===false&&p.read_scope_verified===true?"ACCEPT_MOCK_READ":"BLOCK";
  return r.mutation===true&&r.approved===true&&id(r.review_digest)&&r.frozen===true&&r.permission===true&&p.write_scope_verified===true&&p.approval_digest===r.review_digest?"ACCEPT_MOCK_WRITE":"BLOCK";
 }
 function observe(old,r,p){
  const unknown={value:old,display:"이번 조회 미확인"};
  if(!obj(r)||r.environment!=="MOCK"||!binding(r,obsKeys)||!one(r.applicability,["APPLICABLE","NOT_APPLICABLE"])||r.query!=="RETURNED"||r.qualified!==true||r.exact!==true||!proof(p,r,obsKeys))return unknown;
  // NOT_APPLICABLE requires its own verified basis, with no present/absent assertion.
  if(r.applicability==="NOT_APPLICABLE")return r.verdict==="NOT_CHECKED"&&!own(r,"value")&&p.applicability_verified===true&&p.applicability==="NOT_APPLICABLE"&&p.verdict==="NOT_CHECKED"?{value:old,display:"해당 없음(이번 조회)"}:unknown;
  if(p.applicability_verified!==true||p.applicability!=="APPLICABLE"||p.verdict!==r.verdict||!one(r.verdict,["PRESENT","ABSENT"]))return unknown;
  if(r.verdict==="ABSENT")return !own(r,"value")&&!own(p,"value")?{value:{verdict:"ABSENT"},display:"확인된 값"}:unknown;
  if(!own(r,"value")||!own(p,"value")||r.value===null||!jsonValue(r.value)||JSON.stringify(r.value)!==JSON.stringify(p.value))return unknown;
  return {value:{verdict:"PRESENT",value:r.value},display:"확인된 값"};
 }
 function cohort(manifest,observations,proofs,env){
  const invalid={status:"INVALID_MANIFEST"};
  if(env!=="MOCK")return env==="ACTUAL"?{status:"HOLD_ACTUAL_EVALUATION"}:invalid;
  if(!Array.isArray(manifest)||!manifest.length||manifest.some(x=>!binding(x,cohortKeys)||x.environment!==env)||new Set(manifest.map(x=>x.opportunity_id)).size!==manifest.length||manifest.some(x=>!same(x,manifest[0],cohortKeys.slice(0,5))))return invalid;
  if(!Array.isArray(observations)||!Array.isArray(proofs))return {status:"INVALID_EVIDENCE_INPUT"};
  const issues=[],by=new Map(),byProof=new Map(),counts={confirmed:0,failed:0,unknown:0,not_reached:0,held:0,not_accepted:0,running:0,missing:0};
  for(const p of proofs){if(!obj(p)||!id(p.evidence_ref)){issues.push("INVALID_PROOF");continue}if(byProof.has(p.evidence_ref)){byProof.set(p.evidence_ref,null);issues.push("DUPLICATE_PROOF")}else byProof.set(p.evidence_ref,p)}
  for(const o of observations){if(!obj(o)||!id(o.opportunity_id)){issues.push("INVALID_OBSERVATION");continue}if(!manifest.some(x=>x.opportunity_id===o.opportunity_id)){issues.push("UNREGISTERED");continue}if(by.has(o.opportunity_id)){by.set(o.opportunity_id,null);issues.push("DUPLICATE")}else by.set(o.opportunity_id,o)}
  for(const m of manifest){const o=by.get(m.opportunity_id),p=o&&byProof.get(o.evidence_ref);
   if(!o||!binding(o,cohortKeys)||!same(o,m,cohortKeys)||o.qualified!==true||!proof(p,m,cohortKeys)||!["accepted","ended","held"].every(k=>bool(o[k])&&p[k]===o[k])||!own(o,"verdict")||!own(p,"verdict")||p.verdict!==o.verdict){counts.missing++;continue}
   // ended refers exclusively to accepted execution, not closure of an unaccepted opportunity.
   if(!o.accepted){if(o.ended||o.verdict!==null){counts.missing++;continue}counts[o.held?"held":"not_accepted"]++;continue}
   if(o.held){counts.missing++;continue}
   if(!o.ended){if(o.verdict!=="UNDETERMINED"){counts.missing++;continue}counts.running++;continue}
   if(!one(o.verdict,term)){counts.missing++;continue}counts[o.verdict.toLowerCase()]++;
  }
  return {total:manifest.length,counts,confirmed_fraction:counts.confirmed/manifest.length,issues,complete:counts.missing===0&&issues.length===0};
 }
 const q={environment:"MOCK",operation:"READ",scope_ref:"mock-read-scope",rule_revision:1,goal_ref:"mock-read-goal",exact:true,allowed:true,current:true,explicit_read:true,query:true,mutation:false,approved:false},qp={environment:"MOCK",operation:"READ",scope_ref:"mock-read-scope",rule_revision:1,goal_ref:"mock-read-goal",evidence_ref:"fixture:read:1",qualified:true,read_scope_verified:true};
 const w={environment:"MOCK",operation:"UPDATE",scope_ref:"mock-write-scope",rule_revision:1,goal_ref:"mock-write-goal",exact:true,allowed:true,current:true,mutation:true,approved:true,review_digest:"digest",frozen:true,permission:true},wp={environment:"MOCK",operation:"UPDATE",scope_ref:"mock-write-scope",rule_revision:1,goal_ref:"mock-write-goal",qualified:true,evidence_ref:"fixture:write:1",write_scope_verified:true,approval_digest:"digest"};
 for(const [n,mut] of [["M01",{environment:"UNRECOGNIZED"}],["M02",{operation:"UNRECOGNIZED"}],["M03",{approved:"false"}]])add("API",n,"old counterexample rejected",accept({...w,...mut},wp),"BLOCK");
 for(const [n,mut,p,exp] of [
  ["A01",{},wp,"ACCEPT_MOCK_WRITE"],["A02",{environment:"ACTUAL"},wp,"HOLD_ACTUAL"],["A03",{mutation:false},wp,"BLOCK"],["A04",{mutation:"true"},wp,"BLOCK"],["A05",{exact:"true"},wp,"BLOCK"],["A06",{allowed:1},wp,"BLOCK"],["A07",{current:false},wp,"BLOCK"],["A08",{permission:false},wp,"BLOCK"],["A09",{frozen:"true"},wp,"BLOCK"],["A10",{review_digest:" "},wp,"BLOCK"],["A11",{review_digest:"other"},wp,"BLOCK"],["A12",{rule_revision:2},wp,"BLOCK"],["A13",{scope_ref:"other"},wp,"BLOCK"],["A14",{goal_ref:"other"},wp,"BLOCK"],["A15",{},null,"BLOCK"],["A16",{},{...wp,qualified:"true"},"BLOCK"],["A17",{},{...wp,evidence_ref:""},"BLOCK"],["A18",{},{...wp,write_scope_verified:false},"BLOCK"],["A19",{operation:"REGISTER"},wp,"BLOCK"],["A20",{operation:"DELETE"},wp,"BLOCK"],["A21",{operation:"REGISTER"},{...wp,operation:"REGISTER"},"ACCEPT_MOCK_WRITE"],["A22",{operation:"DELETE"},{...wp,operation:"DELETE"},"ACCEPT_MOCK_WRITE"],["A23",{rule_revision:0},wp,"BLOCK"]
 ])add("API",n,"write admission typed scope and proof",accept({...w,...mut},p),exp);
 for(const [n,mut,p,exp] of [["A24",{},qp,"ACCEPT_MOCK_READ"],["A25",{explicit_read:false},qp,"BLOCK"],["A26",{query:"true"},qp,"BLOCK"],["A27",{mutation:true},qp,"BLOCK"],["A28",{mutation:undefined},qp,"BLOCK"],["A29",{},{...qp,read_scope_verified:false},"BLOCK"],["A30",{environment:"ACTUAL"},qp,"HOLD_ACTUAL"]])add("API",n,"explicit read independent of latest/write approval",accept({...q,...mut},p),exp);
 add("API","A31","malformed request",accept(null,wp),"BLOCK");
 const old={verdict:"PRESENT",value:"기존 제목"},unknown={value:old,display:"이번 조회 미확인"},o={environment:"MOCK",scope_ref:"target/purpose",dimension_ref:"title",observation_revision:1,applicability:"APPLICABLE",verdict:"PRESENT",value:"새 제목",query:"RETURNED",qualified:true,exact:true},op={environment:"MOCK",scope_ref:"target/purpose",dimension_ref:"title",observation_revision:1,qualified:true,evidence_ref:"fixture:observation:1",applicability_verified:true,applicability:"APPLICABLE",verdict:"PRESENT",value:"새 제목"};
 for(const [n,mut] of [["M04",{applicability:"UNKNOWN"}],["M05",{verdict:"UNRECOGNIZED"}],["M06",{qualified:"false"}]])add("UI",n,"old counterexample preserves prior value",observe(old,{...o,...mut},op),unknown);
 add("UI","O01","exact qualified observation",observe(old,o,op),{value:{verdict:"PRESENT",value:"새 제목"},display:"확인된 값"});
 for(const [n,mut,p] of [["O02",{query:"ERROR"},op],["O03",{query:"BLOCKED"},op],["O04",{exact:false},op],["O05",{exact:"true"},op],["O06",{applicability:undefined},op],["O07",{verdict:"UNKNOWN"},op],["O08",{verdict:"NOT_CHECKED"},op],["O09",{environment:"ACTUAL"},op],["O10",{dimension_ref:"other"},op],["O11",{observation_revision:2},op],["O12",{scope_ref:"other"},op],["O13",{value:"spoof"},op],["O14",{value:undefined},op],["O15",{value:null},{...op,value:null}],["O16",{},{...op,qualified:false}],["O17",{},{...op,applicability_verified:"true"}],["O18",{},{...op,environment:"ACTUAL"}],["O19",{},{...op,evidence_ref:""}],["O20",{applicability:"NOT_APPLICABLE"},op]])add("UI",n,"unqualified or contradictory observation preserves previous value",observe(old,{...o,...mut},p),unknown);
 for(const [n,value] of [["O21",0],["O22",false],["O23",""]])add("UI",n,"valid falsy observed value preserved",observe(old,{...o,value},{...op,value}),{value:{verdict:"PRESENT",value},display:"확인된 값"});
 const {value:ov,...obase}=o,{value:pv,...pbase}=op,abs={...obase,verdict:"ABSENT"},ap={...pbase,verdict:"ABSENT"},na={...obase,applicability:"NOT_APPLICABLE",verdict:"NOT_CHECKED"},np={...pbase,applicability:"NOT_APPLICABLE",verdict:"NOT_CHECKED"};
 add("UI","O24","proved absence distinct from missing",observe(old,abs,ap),{value:{verdict:"ABSENT"},display:"확인된 값"});
 add("UI","O25","absent with value contradictory",observe(old,{...abs,value:""},ap),unknown);
 add("UI","O26","qualified non-applicability separate from absence",observe(old,na,np),{value:old,display:"해당 없음(이번 조회)"});
 add("UI","O27","non-applicability without proof",observe(old,na,ap),unknown);
 add("UI","O28","missing present value",observe(old,obase,pbase),unknown);
 const ctx={environment:"MOCK",run_ref:"mock-run",build_ref:"mock-build",contract_ref:"mock-contract",instrument_ref:"mock-instrument"};
 const m=[1,2,3,4,5,6,7].map(i=>({...ctx,opportunity_id:"O"+i,goal_ref:"G"+i}));
 const statuses=[{accepted:true,ended:true,held:false,verdict:"CONFIRMED"},{accepted:true,ended:true,held:false,verdict:"FAILED"},{accepted:false,ended:false,held:true,verdict:null},{accepted:true,ended:true,held:false,verdict:"UNKNOWN"},{accepted:false,ended:false,held:false,verdict:null},{accepted:true,ended:false,held:false,verdict:"UNDETERMINED"},{accepted:true,ended:true,held:false,verdict:"NOT_REACHED"}];
 // Manifest and expected outcomes are fixed before observations; proof fixture uses independently supplied expected status rows.
 const ps=m.map((v,i)=>({...v,...statuses[i],qualified:true,evidence_ref:"fixture:cohort:"+(i+1)}));
 const os=m.map((v,i)=>({...v,...statuses[i],qualified:true,evidence_ref:"fixture:cohort:"+(i+1)}));
 const baseline=cohort(m,os,ps,"MOCK"),bad=(mut,proofMut={})=>cohort(m,[{...os[0],...mut},...os.slice(1)],[{...ps[0],...proofMut},...ps.slice(1)],"MOCK"), proj=x=>({complete:x.complete,confirmed:x.counts?.confirmed,missing:x.counts?.missing});
 add("SV","C01","independent opportunity denominator includes held/unaccepted/running",baseline,{total:7,counts:{confirmed:1,failed:1,unknown:1,not_reached:1,held:1,not_accepted:1,running:1,missing:0},confirmed_fraction:1/7,issues:[],complete:true});
 for(const [n,mut,pm] of [["M07",{qualified:"false"},{}],["M08",{accepted:false},{accepted:false}],["C02",{accepted:"true"},{}],["C03",{ended:"true"},{}],["C04",{held:"false"},{}],["C05",{environment:"ACTUAL"},{}],["C06",{goal_ref:"other"},{}],["C07",{run_ref:"other"},{}],["C08",{build_ref:"other"},{}],["C09",{contract_ref:"other"},{}],["C10",{instrument_ref:"other"},{}],["C11",{evidence_ref:"unregistered"},{}],["C12",{},{qualified:false}],["C13",{},{verdict:"FAILED"}],["C14",{verdict:"UNRECOGNIZED"},{verdict:"UNRECOGNIZED"}],["C15",{ended:false},{ended:false}],["C16",{held:true},{held:true}],["C17",{verdict:null},{verdict:null}]])add("SV",n,"invalid or contradictory evidence cannot count as confirmation",proj(bad(mut,pm)),{complete:false,confirmed:0,missing:1});
 add("SV","C18","missing observation remains in denominator",proj(cohort(m,os.slice(1),ps,"MOCK")),{complete:false,confirmed:0,missing:1});
 add("SV","C19","duplicate observation does not overwrite first",proj(cohort(m,[...os,os[0]],ps,"MOCK")),{complete:false,confirmed:0,missing:1});
 add("SV","C20","duplicate proof does not qualify",proj(cohort(m,os,[...ps,ps[0]],"MOCK")),{complete:false,confirmed:0,missing:1});
 const extra=cohort(m,[...os,{...os[0],opportunity_id:"unregistered"}],ps,"MOCK");
 add("SV","C21","unregistered observation never expands denominator",{total:extra.total,complete:extra.complete,issues:extra.issues},{total:7,complete:false,issues:["UNREGISTERED"]});
 add("SV","C22","empty manifest not success",cohort([],[],[],"MOCK"),{status:"INVALID_MANIFEST"});
 add("SV","C23","duplicate manifest",cohort([...m,m[0]],os,ps,"MOCK"),{status:"INVALID_MANIFEST"});
 add("SV","C24","actual evaluation inactive",cohort(m,os,ps,"ACTUAL"),{status:"HOLD_ACTUAL_EVALUATION"});
 add("SV","C25","invalid environment",cohort(m,os,ps,"OTHER"),{status:"INVALID_MANIFEST"});
 add("SV","C26","manifest mixed instrument revision",cohort([{...m[0],instrument_ref:"other"},...m.slice(1)],os,ps,"MOCK"),{status:"INVALID_MANIFEST"});
 add("SV","C27","invalid observation shape",cohort(m,null,ps,"MOCK"),{status:"INVALID_EVIDENCE_INPUT"});
 return rows;
}
const rows=run(); console.log(JSON.stringify({total:rows.length,passed:rows.filter(x=>x.pass).length,results:rows},null,2)); if(rows.some(x=>!x.pass))process.exitCode=1;

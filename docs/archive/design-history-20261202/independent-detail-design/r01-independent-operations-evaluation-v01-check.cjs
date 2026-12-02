// Selected integration checks; exact extracted pure functions from pinned SV V0.3.1 source 42c56c7d5496827255a506c631eb690194c8a4b9.
 // Test copy only, canonical rules remain in service criteria branch. No production/user/platform data.
const fs=require('fs'),path=require('path');const m=JSON.parse(fs.readFileSync(path.join(__dirname,'r01-independent-operations-evaluation-v01.json'),'utf8'));
function direction(q,l){
 if(q==="WORSE"||q==="MIXED"||l==="ADVERSE"||l==="MIXED"||q==="IMPROVED"&&l==="NOT_SUPPORTED"||q==="UNCHANGED"&&l==="SUPPORTED")return "CONFLICT_OR_ADVERSE_EVIDENCE";
 if(q==="UNKNOWN"||l==="UNKNOWN")return "INSUFFICIENT_EVIDENCE";
 if(q==="IMPROVED"&&["SUPPORTED","NOT_APPLICABLE"].includes(l))return "SUPPORTS_DIRECTION_ONLY";
 if(["IMPROVED","UNCHANGED"].includes(q)&&l==="PARTIAL")return "PARTIAL_SUPPORT";
 if(q==="UNCHANGED"&&["NOT_SUPPORTED","NOT_APPLICABLE"].includes(l))return "NO_OBSERVED_IMPROVEMENT";
 return "INDETERMINATE";
}

function uniqueIds(xs){return Array.isArray(xs)&&xs.length>0&&xs.every(id=>typeof id==="string"&&id.length>0&&id.trim()===id)&&new Set(xs).size===xs.length}
function setEq(xs,ys){return uniqueIds(xs)&&uniqueIds(ys)&&xs.length===ys.length&&xs.every(id=>ys.includes(id))}
function scopeVerdict(x){
 if(!x||typeof x!=="object"||Array.isArray(x))return "INDETERMINATE";
 const list=Array.isArray(x.manifest)?x.manifest:[],records=Array.isArray(x.records)?x.records:[];
 if(x.confirmedApplicableViolation===true)return "UNMET";
 if(x.manifestReviewed===true&&uniqueIds(x.requiredIds)&&records.some(r=>r&&x.requiredIds.includes(r.id)&&list.some(e=>e&&e.id===r.id&&e.application==="APPLICABLE")&&(r.confirmedApplicableMismatch===true||r.verdict==="UNMET"&&r.evidenceComplete===true)))return "UNMET";
 if(x.scopeApproved===false)return "HOLD";
 if(x.scopeApproved!==true||x.manifestReviewed!==true||!Array.isArray(x.manifest)||!Array.isArray(x.records)||!list.every(e=>e&&typeof e==="object")||!records.every(r=>r&&typeof r==="object")||!setEq(list.map(e=>e.id),x.requiredIds)||records.length>0&&!uniqueIds(records.map(r=>r.id))||records.some(r=>!x.requiredIds.includes(r.id)))return "INDETERMINATE";
 const ev=x.commonEvidence;
 if(ev?.reviewed===true&&ev.evidenceComplete===true&&ev.verdict==="UNMET")return "UNMET";
 const states=list.map(e=>{
 const r=records.find(z=>z.id===e.id);
 if(e.application==="NOT_APPLICABLE")return typeof e.reason==="string"&&e.reason.trim()&&e.applicabilityVerified===true&&(!r||r.verdict==="NOT_APPLICABLE")?"NOT_APPLICABLE":"INDETERMINATE";
 if(e.application==="HOLD")return r&&["MET","UNMET"].includes(r.verdict)?"INDETERMINATE":"HOLD";
 if(e.application!=="APPLICABLE"||!r)return "INDETERMINATE";
 if(r.verdict==="HOLD")return "HOLD";
 if(r.verdict==="MET"&&r.evidenceComplete===true&&r.coverageComplete===true)return "MET";
 return "INDETERMINATE";
 });
 if(states.includes("INDETERMINATE"))return "INDETERMINATE";
 if(states.includes("HOLD")||ev?.reviewed===true&&ev.verdict==="HOLD")return "HOLD";
 if(ev?.reviewed!==true||ev.evidenceComplete!==true||ev.verdict!=="MET")return "INDETERMINATE";
 return states.includes("MET")?"MET":"NOT_APPLICABLE";
}
function targetVerdict(x,allowed){
 if(!x||x.reviewed!==true||!uniqueIds(x.requiredIds)||x.requiredIds.some(id=>!allowed.includes(id))||!Array.isArray(x.records)||!x.records.every(r=>r&&typeof r==="object"))return "INDETERMINATE";
 if(x.records.some(r=>x.requiredIds.includes(r.id)&&r.approved===true&&r.evidenceComplete===true&&r.met===false))return "UNMET";
 return setEq(x.requiredIds,x.records.map(r=>r.id))&&x.records.every(r=>r.approved===true&&r.evidenceComplete===true&&r.met===true)?"MET":"INDETERMINATE";
}
function gateVerdict(x,expected){
 if(!x||x.reviewed!==true||!Array.isArray(x.records)||!x.records.every(r=>r&&typeof r==="object"))return "INDETERMINATE";
 if(x.records.some(r=>expected.includes(r.id)&&r.evidenceComplete===true&&r.sameCandidate===true&&r.verdict==="UNMET"))return "UNMET";
 return setEq(expected,x.records.map(r=>r.id))&&x.records.every(r=>r.evidenceComplete===true&&r.sameCandidate===true&&r.verdict==="MET")?"MET":"INDETERMINATE";
}
function claimVerdict(x,gates){
 const out=(verdict,observation=null)=>({verdict,observation});
 if(!x||typeof x!=="object"||Array.isArray(x))return out("INDETERMINATE");
 const base=scopeVerdict(x.scope),obs=x.kind==="VALUE"?direction(x.quant,x.qual):null;
 if(base==="UNMET")return out("UNMET",obs);
 const allowed={DESIGN:["SV-ST-01"],PRODUCT:["SV-ST-02","SV-ST-03"],VALUE:["SV-ST-04","SV-ST-05"],UX:["SV-ST-04","SV-ST-05"],PROBLEM:["SV-ST-06"],OPERATIONS:["SV-ST-03","SV-ST-05"],BUSINESS_RESEARCH:["SV-ST-06"],BUSINESS:["SV-ST-05"]};
 if(!Object.prototype.hasOwnProperty.call(allowed,x.kind)||!["SV-ST-01","SV-ST-02","SV-ST-03","SV-ST-04","SV-ST-05","SV-ST-06"].includes(x.stage))return out("INDETERMINATE",obs);
 if(!allowed[x.kind].includes(x.stage)||x.stage==="SV-ST-05"||x.scope?.scopeApproved===false)return out("HOLD",obs);
 if(["SV-ST-04","SV-ST-06"].includes(x.stage)&&x.consentApproved!==true)return out(x.consentApproved===false?"HOLD":"INDETERMINATE",obs);
 if(x.kind==="VALUE"){
 if(x.goalOutcome==="UNMET"&&x.goalOutcomeEvidenceComplete===true||x.targetApproved===true&&x.targetMet===false&&x.targetEvidenceComplete===true)return out("UNMET",obs);
 if(base!=="MET")return out(base,obs);
 return out(x.cohortComplete===true&&x.equivalenceVerified===true&&x.goalOutcome==="MET"&&x.goalOutcomeEvidenceComplete===true&&x.targetApproved===true&&x.targetMet===true&&x.targetEvidenceComplete===true&&obs==="SUPPORTS_DIRECTION_ONLY"&&(x.qual==="NOT_APPLICABLE"?x.qualApplicabilityVerified===true:x.qualEvidenceSufficient===true)?"MET":"INDETERMINATE",obs)}
 if(x.kind==="UX"){if(x.knownUXFailure===true&&x.uxFailureEvidenceComplete===true)return out("UNMET");if(base!=="MET")return out(base);return out(x.qualEvidenceSufficient===true&&x.understandingEvidenceSufficient===true&&x.knownUXFailure===false?"MET":"INDETERMINATE")}
 if(x.kind==="PRODUCT"){if(!["FULL","PARTIAL"].includes(x.productScope))return out("INDETERMINATE");if(x.productScope==="FULL"){const t=gateVerdict(x.gateEvidence,gates);return out(t==="UNMET"?t:base!=="MET"?base:t)}return out(base)}
 if(x.kind==="OPERATIONS"){const t=targetVerdict(x.operationTargets,["SV-G-055","SV-G-057","SV-G-058","SV-G-068"]);return out(t==="UNMET"?t:base!=="MET"?base:t)}
 if(x.kind==="DESIGN")return out(base);
 if(["PROBLEM","BUSINESS_RESEARCH"].includes(x.kind)){if(x.researchEvidenceComplete===true&&x.researchVerdict==="UNMET")return out("UNMET");if(base!=="MET")return out(base);return out(x.researchEvidenceComplete===true&&x.researchVerdict==="MET"?"MET":"INDETERMINATE")}
 return out("INDETERMINATE");
}
function ops(x){
 if(!x||typeof x!=="object"||Array.isArray(x))return "INDETERMINATE_INPUT";
 if(x.confirmedSafetyViolation===true||x.actualSafetyLoss===true)return "SV-O-001";
 if(x.potentialSafetyRisk===true||x.requiredSafetyEvidenceMissing===true)return "SV-O-002";
 const keys=["confirmedSafetyViolation","actualSafetyLoss","potentialSafetyRisk","requiredSafetyEvidenceMissing","serviceRecoveryNeeded","improvementNeeded"];
 if(keys.some(k=>x[k]!==undefined&&typeof x[k]!=="boolean"))return "INDETERMINATE_INPUT";
 return x.serviceRecoveryNeeded===true?"SV-O-003":x.improvementNeeded===true?"SV-O-004":"EP_ONLY_OR_NO_ACTION";
}

function run(m,svf){
 const results=[],eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),add=(id,name,actual,expected)=>results.push({id,name,actual,expected,pass:eq(actual,expected)});
 const uniq=xs=>new Set(xs).size===xs.length;
 add("S01","7 adopted criteria unchanged",m.service_criteria.length,7);
 add("S02","37 detail classification + 71 metric refs", [m.detail_classification.length,m.metric_trace.length],[37,71]);
 add("S03","unique metric coverage once in 16 evidence groups",m.evidence_groups.length===16&&uniq(m.evidence_groups.flatMap(g=>g.metric_refs))&&m.evidence_groups.flatMap(g=>g.metric_refs).length===71&&m.metric_trace.every(t=>m.evidence_groups.some(g=>g.id===t.source_group&&g.metric_refs.includes(t.id))),true);
 add("S04","30 mandatory conditions preserved",m.metric_trace.filter(t=>t.required).length,30);
 add("S05","6 candidate targets all unset and inactive",m.numeric_targets.length===6&&m.numeric_targets.every(t=>t.value===null&&t.actual_value===null&&!t.enabled),true);
 add("S06","only three internal SLI candidates inactive",m.sli_candidates.length===3&&m.sli_candidates.every(t=>t.target===null&&t.enabled===false),true);
 add("S07","four response modes not activated",m.response_modes.length===4&&m.response_modes.every(t=>t.enabled===false),true);
 add("S08","18 scenarios and 6 stages retained",[m.scenarios.length,m.stages.length],[18,6]);
 add("S09","1616 candidate applicability relations not executions",m.matrix.candidate_rows,1616);
 add("S10","22 gate IDs and mappings, no claimed execution",m.product_gate_ids.length===22&&uniq(m.product_gate_ids)&&m.gate_reuse.every(g=>m.product_gate_ids.includes(g.gate_id)),true);
 // Independent manifest, not log-derived. Candidate aggregation, not product data.
 function cohort(manifest,observations,env){
  const by=new Map(),issues=[];
  if(!manifest.length||!uniq(manifest.map(x=>x.id)))return {status:"INVALID_MANIFEST"};
  for(const o of observations){if(!manifest.some(x=>x.id===o.id)){issues.push("UNREGISTERED");continue}if(by.has(o.id)){by.set(o.id,null);issues.push("DUPLICATE");continue}by.set(o.id,o)}
  const total=manifest.length,counts={confirmed:0,failed:0,unknown:0,not_reached:0,held:0,not_accepted:0,running:0,missing:0};
  for(const x of manifest){const o=by.get(x.id);if(!o||o.env!==env||o.goal!==x.goal||!o.qualified){counts.missing++;continue}if(!o.accepted){counts[o.held?"held":"not_accepted"]++;continue}if(!o.ended){counts.running++;continue}if(!["CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"].includes(o.verdict)){counts.missing++;continue}counts[o.verdict.toLowerCase()]++}
  return {total,counts,confirmed_fraction:counts.confirmed/total,issues,complete:counts.missing===0&&issues.length===0}
 }
 const manifest=[{id:"1",goal:"G1"},{id:"2",goal:"G2"},{id:"3",goal:"G3"},{id:"4",goal:"G4"},{id:"5",goal:"G5"}];
 const ob=(id,props={})=>({id,goal:"G"+id,env:"MOCK",qualified:true,accepted:true,ended:true,verdict:"CONFIRMED",...props});
 const os=[ob("1"),ob("2",{verdict:"FAILED"}),ob("3",{accepted:false,held:true}),ob("4",{verdict:"UNKNOWN"}),ob("5",{accepted:false,held:false})];
 const c=cohort(manifest,os,"MOCK");add("C01","all intended cohort including not accepted/held",c,{total:5,counts:{confirmed:1,failed:1,unknown:1,not_reached:0,held:1,not_accepted:1,running:0,missing:0},confirmed_fraction:.2,issues:[],complete:true});
 add("C02","missing observation still in denominator",cohort(manifest,os.slice(0,4),"MOCK").counts.missing,1);
 add("C03","duplicate evidence is incomplete",cohort(manifest,[...os,ob("1")],"MOCK").complete,false);
 add("C04","unregistered observation not added to denominator",cohort(manifest,[...os,ob("9")],"MOCK").total,5);
 add("C05","wrong goal or environment missing",[cohort(manifest,[ob("1",{goal:"OTHER"}),...os.slice(1)],"MOCK").counts.missing,cohort(manifest,[ob("1",{env:"ACTUAL"}),...os.slice(1)],"MOCK").counts.missing],[1,1]);
 add("C06","zero opportunity not vacuous success",cohort([],[],"MOCK").status,"INVALID_MANIFEST");
 add("C07","only ended accepted terminal results",Object.values(Object.fromEntries(Object.entries(c.counts).filter(([k])=>["confirmed","failed","unknown","not_reached"].includes(k)))).reduce((a,b)=>a+b,0),3);
 function bound(intervals,observed){
  if(!observed||!Array.isArray(intervals)||intervals.some(i=>!Number.isFinite(i.start)||!Number.isFinite(i.end)||i.start<0||i.end<i.start||!["ACTIVE","BOUND_WAIT","FREE_WAIT"].includes(i.kind)))return null;
  let total=0,end=-1;for(const i of intervals.filter(i=>i.kind!=="FREE_WAIT").sort((a,b)=>a.start-b.start)){total+=Math.max(0,i.end-Math.max(i.start,end));end=Math.max(end,i.end)}return total
 }
 const intervals=[{start:0,end:20,kind:"ACTIVE"},{start:10,end:30,kind:"BOUND_WAIT"},{start:30,end:50,kind:"FREE_WAIT"},{start:50,end:60,kind:"ACTIVE"}];
 add("T01","union of active and bound wait, no overlap or free wait",bound(intervals,true),40);
 add("T02","missing observed intervals not zero",bound([],false),null);
 add("T03","invalid clock ordering not value",bound([{start:5,end:2,kind:"ACTIVE"}],true),null);
 function pair(a,c,equal){if(!equal||a===null||c===null||!Number.isFinite(a)||!Number.isFinite(c)||a<0||c<0)return {delta:null,ratio:null};return {delta:a-c,ratio:a>0?(a-c)/a:null}}
 add("T04","equal completed pair example, descriptive only",pair(100,60,true),{delta:40,ratio:.4});
 add("T05","not equivalent no savings claim",pair(100,60,false),{delta:null,ratio:null});
 add("T06","zero baseline ratio null",pair(0,0,true),{delta:0,ratio:null});
 function cost(expected,rows,confirmed){if(!expected.length||!uniq(expected)||!uniq(rows.map(x=>x.id))||rows.length!==expected.length||!expected.every(id=>rows.some(x=>x.id===id&&x.allocated===true&&Number.isFinite(x.amount)&&x.amount>=0)))return {total:null,per_goal:null};const total=rows.reduce((a,x)=>a+x.amount,0);return {total,per_goal:confirmed>0?total/confirmed:null}}
 const costs=[{id:"a",allocated:true,amount:100},{id:"b",allocated:true,amount:50},{id:"c",allocated:true,amount:25}];
 add("K01","include failed attempt cost",cost(["a","b","c"],costs,1),{total:175,per_goal:175});
 add("K02","zero confirmed goals cost per goal null",cost(["a","b","c"],costs,0),{total:175,per_goal:null});
 add("K03","missing cost not zero",cost(["a","b","c"],costs.slice(0,2),1),{total:null,per_goal:null});
 // Execute exact pinned V0.3.1 reference functions, not new assessment policy.
 const scope={scopeApproved:true,manifestReviewed:true,requiredIds:["C"],manifest:[{id:"C",application:"APPLICABLE"}],records:[{id:"C",verdict:"MET",evidenceComplete:true,coverageComplete:true}],commonEvidence:{reviewed:true,evidenceComplete:true,verdict:"MET"}};
 const claim=(x)=>svf.claimVerdict(x,m.product_gate_ids).verdict;
 add("P01","design claim limited to stage",claim({kind:"DESIGN",stage:"SV-ST-01",scope}),"MET");
 add("P02","design cannot claim product",claim({kind:"PRODUCT",stage:"SV-ST-01",scope,productScope:"FULL"}),"HOLD");
 add("P03","full product missing integrated gates",claim({kind:"PRODUCT",stage:"SV-ST-02",scope,productScope:"FULL",gateEvidence:{reviewed:true,records:[]}}),"INDETERMINATE");
 const gates=m.product_gate_ids.map(id=>({id,evidenceComplete:true,sameCandidate:true,verdict:"MET"}));
 add("P04","synthetic full gate foreign candidate rejected",claim({kind:"PRODUCT",stage:"SV-ST-02",scope,productScope:"FULL",gateEvidence:{reviewed:true,records:gates.map((x,i)=>i===0?{...x,sameCandidate:false}:x)}}),"INDETERMINATE");
 add("P05","known guard failure not erased by missing evidence",claim({kind:"PRODUCT",stage:"SV-ST-02",scope:{...scope,confirmedApplicableViolation:true,records:[],commonEvidence:null},productScope:"FULL"}),"UNMET");
 add("P06","actual evaluation held",claim({kind:"VALUE",stage:"SV-ST-05",scope,consentApproved:true}),"HOLD");
 add("P07","mock user study consent absent",claim({kind:"VALUE",stage:"SV-ST-04",scope,consentApproved:false}),"HOLD");
 const value={kind:"VALUE",stage:"SV-ST-04",scope,consentApproved:true,cohortComplete:true,equivalenceVerified:true,goalOutcome:"MET",goalOutcomeEvidenceComplete:true,targetApproved:false,targetMet:false,targetEvidenceComplete:false,quant:"IMPROVED",qual:"SUPPORTED",qualEvidenceSufficient:true};
 add("P08","improved pair but target unset not accepted value",claim(value),"INDETERMINATE");
 add("P09","known whole-cohort goal unmet overrides faster pair",claim({...value,goalOutcome:"UNMET"}),"UNMET");
 add("P10","no qualitative sufficiency",claim({...value,targetApproved:true,targetMet:true,targetEvidenceComplete:true,qualEvidenceSufficient:false}),"INDETERMINATE");
 add("P11","scope no observation incomplete",svf.scopeVerdict({...scope,records:[]}),"INDETERMINATE");
 add("P12","known failure retained even scope unapproved",svf.scopeVerdict({...scope,scopeApproved:false,confirmedApplicableViolation:true}),"UNMET");
 add("P13","operations with unset/unapproved target incomplete",claim({kind:"OPERATIONS",stage:"SV-ST-03",scope,operationTargets:{reviewed:true,requiredIds:["SV-G-055"],records:[{id:"SV-G-055",approved:false,evidenceComplete:true,met:true}]}}),"INDETERMINATE");
 const cases=[
 ["O01",{confirmedSafetyViolation:true,improvementNeeded:true},"SV-O-001"],
 ["O02",{actualSafetyLoss:true,serviceRecoveryNeeded:true},"SV-O-001"],
 ["O03",{requiredSafetyEvidenceMissing:true,serviceRecoveryNeeded:true},"SV-O-002"],
 ["O04",{potentialSafetyRisk:true},"SV-O-002"],
 ["O05",{serviceRecoveryNeeded:true},"SV-O-003"],
 ["O06",{improvementNeeded:true},"SV-O-004"],
 ["O07",{},"EP_ONLY_OR_NO_ACTION"],
 ["O08",{serviceRecoveryNeeded:"true"},"INDETERMINATE_INPUT"],
 ["O09",{confirmedSafetyViolation:true,serviceRecoveryNeeded:"true"},"SV-O-001"]
 ];for(const [id,input,want] of cases)add(id,"pinned operational classification",svf.ops(input),want);
 return results;
}
const checks=run(m,{scopeVerdict,claimVerdict,ops});console.log(JSON.stringify({total:checks.length,passed:checks.filter(x=>x.pass).length,results:checks},null,2));if(checks.some(x=>!x.pass))process.exitCode=1;

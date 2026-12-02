// SV-W06 reference rules: synthetic evaluation only, never production authorization.
import {readFileSync} from "node:fs";
function directVerdict(x){
 if(x.confirmedMismatch===true)return "UNMET";
 if(x.applicability==="NOT_APPLICABLE")return x.reason?"NOT_APPLICABLE":"INDETERMINATE";
 if(x.applicability==="HOLD")return "HOLD";
 if(x.applicability!=="APPLICABLE")return "INDETERMINATE";
 if(!x.coverageComplete||!x.evidenceComplete||x.expectedMatch!==true)return "INDETERMINATE";
 return "MET";
}
function targetVerdict(x){
 if(x.knownTargetViolation===true&&x.targetApproved===true&&x.evidenceForViolation===true)return "UNMET";
 if(x.applicability==="NOT_APPLICABLE")return x.reason?"NOT_APPLICABLE":"INDETERMINATE";
 if(x.applicability==="HOLD")return "HOLD";
 if(x.applicability!=="APPLICABLE"||!x.targetApproved||!x.evidenceComplete||!x.comparisonValid)return "INDETERMINATE";
 return x.meetsTarget===true?"MET":x.meetsTarget===false?"UNMET":"INDETERMINATE";
}
function aggregateRequired(states, manifestComplete){
 if(states.includes("UNMET"))return "UNMET";
 if(!manifestComplete||states.length===0)return "INDETERMINATE";
 if(states.includes("INDETERMINATE"))return "INDETERMINATE";
 if(states.includes("HOLD"))return "HOLD";
 if(states.some(s=>!["MET","NOT_APPLICABLE"].includes(s)))return "INDETERMINATE";
 return states.includes("MET")?"MET":"NOT_APPLICABLE";
}
function valueEvidence(q,l){
 const validQ=["IMPROVED","UNCHANGED","WORSE","MIXED","UNKNOWN"];
 const validL=["SUPPORTED","PARTIAL","NOT_SUPPORTED","ADVERSE","MIXED","UNKNOWN","NOT_APPLICABLE"];
 if(!validQ.includes(q)||!validL.includes(l))return "INDETERMINATE";
 if(q==="WORSE"||l==="ADVERSE"||q==="MIXED"||l==="MIXED"||(q==="IMPROVED"&&l==="NOT_SUPPORTED")||(q==="UNCHANGED"&&l==="SUPPORTED"))return "CONFLICT_OR_ADVERSE_EVIDENCE";
 if(q==="UNKNOWN"||l==="UNKNOWN")return "INSUFFICIENT_EVIDENCE";
 if(q==="IMPROVED"&&["SUPPORTED","NOT_APPLICABLE"].includes(l))return "SUPPORTS_DIRECTION_ONLY";
 if(q==="IMPROVED"&&l==="PARTIAL"||q==="UNCHANGED"&&l==="PARTIAL")return "PARTIAL_SUPPORT";
 if(q==="UNCHANGED"&&["NOT_SUPPORTED","NOT_APPLICABLE"].includes(l))return "NO_OBSERVED_IMPROVEMENT";
 return "INDETERMINATE";
}
function valueAcceptance(x){
 const obs=valueEvidence(x.quantDirection,x.qualEvidence);
 const prereq=aggregateRequired(x.requiredStates,x.manifestComplete);
 const target=aggregateRequired(x.targetStates,x.targetManifestComplete);
 let verdict;
 if(prereq==="UNMET"||target==="UNMET")verdict="UNMET";
 else if(prereq==="HOLD"||target==="HOLD")verdict="HOLD";
 else if(prereq!=="MET"||target!=="MET"||!x.equivalenceVerified||!x.cohortComplete||!x.goalOutcomeAcceptable)verdict="INDETERMINATE";
 else if(obs==="CONFLICT_OR_ADVERSE_EVIDENCE"||obs==="PARTIAL_SUPPORT"||obs==="INSUFFICIENT_EVIDENCE"||obs==="INDETERMINATE"||obs==="NO_OBSERVED_IMPROVEMENT")verdict="INDETERMINATE";
 else verdict="MET";
 return {verdict,observation:obs,prerequisite:prereq,target};
}
function runFixtures(fixtures){
 return fixtures.map(f=>{const actual=f.kind==="direct"?directVerdict(f.input):f.kind==="target"?targetVerdict(f.input):f.kind==="aggregate"?aggregateRequired(f.input.states,f.input.complete):valueAcceptance(f.input).verdict;return {id:f.id,actual,pass:actual===f.expected};});
}
const data=JSON.parse(readFileSync(new URL("./acceptance-v0.2.json",import.meta.url),"utf8"));
const cases=runFixtures(data.validation.logical_fixtures);
const combos=data.value_evidence_truth_table.map(t=>valueEvidence(t.quantitative,t.qualitative)===t.interpretation);
const ok=cases.every(c=>c.pass)&&combos.length===35&&combos.every(Boolean);
console.log(JSON.stringify({ok,fixture_count:cases.length,combination_count:combos.length,failed:cases.filter(c=>!c.pass)},null,2));
if(!ok)process.exitCode=1;

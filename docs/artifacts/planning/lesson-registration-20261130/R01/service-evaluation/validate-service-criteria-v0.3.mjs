// V0.3.1 verification supplement; no product execution/authorization.
import {readFileSync} from "node:fs";
function structuralBase(s,o,c,m,a,v,oldC,oldO,sem,f){
 const eq=(x,y)=>x.length===y.length&&new Set(x).size===x.length&&new Set(y).size===y.length&&x.every(z=>y.includes(z));
 const cs=c.criteria.map(x=>x.id),ms=m.metrics.map(x=>x.id),gs=a.targets.map(x=>x.id),flat=[...s.service_criteria,...s.auxiliary_areas],roles=s.metric_roles,req=a.targets.filter(x=>x.status==="LOGICAL_CONDITION_DEFINED").map(x=>x.id),num=s.numeric_target_candidates.map(x=>x.goal_ref),dem=s.previous_numeric_candidates_demoted.map(x=>x.old_goal_ref);
 const exp=[];for(const z of m.metrics)for(const t of m.scenarios)for(const st of m.stages)if(z.scenario_refs.includes(t.id)&&z.stage_refs.includes(st.id)&&t.stage_refs.includes(st.id))exp.push([z.id,t.id,st.id].join("/"));
 const rows=m.applicability_matrix.rows;
 return {
 seven:s.service_criteria.length===7&&new Set(s.service_criteria.map(x=>x.id)).size===7&&s.service_criteria.every(x=>!cs.includes(x.id)&&x.definition&&x.acceptance&&x.response_direction),
 detail:cs.length===37&&eq(flat.flatMap(x=>x.detail_refs),cs)&&eq(s.detail_classification.map(x=>x.detail_ref),cs),
 parent:s.detail_classification.every(x=>flat.some(y=>y.detail_refs.includes(x.detail_ref)&&(y.id?x.parent===y.id&&x.kind==="SERVICE_DETAIL":x.kind===y.kind&&x.parent===null))),
 metric:ms.length===71&&eq(roles.map(x=>x.metric_ref),ms)&&roles.every(x=>m.metrics.some(y=>y.id===x.metric_ref&&y.criterion_ref===x.detail_ref)&&s.detail_classification.some(y=>y.detail_ref===x.detail_ref&&y.parent===x.service_ref&&y.kind===x.scope)),
 goal:gs.length===71&&eq(roles.map(x=>x.old_goal_ref),gs)&&roles.every(x=>a.targets.some(y=>y.id===x.old_goal_ref&&y.metric_ref===x.metric_ref&&y.criterion_ref===x.detail_ref)),
 mandatory:req.length===30&&eq(flat.flatMap(x=>x.required_condition_refs),req)&&eq(roles.filter(x=>x.role==="REQUIRED_CONDITION_WHEN_APPLICABLE").map(x=>x.old_goal_ref),req)&&flat.every(x=>x.required_condition_refs.every(id=>roles.some(y=>y.old_goal_ref===id&&x.detail_refs.includes(y.detail_ref)))),
 numeric:num.length===6&&dem.length===17&&eq([...num,...dem],a.targets.filter(x=>x.status==="UNSET_NEEDS_BASELINE").map(x=>x.id))&&s.numeric_target_candidates.every(x=>x.value===null&&roles.some(y=>y.goal_ref===x.goal_ref&&y.metric_ref===x.metric_ref&&y.role==="NUMERIC_TARGET_CANDIDATE")),
 demoted:dem.every(id=>roles.some(x=>x.old_goal_ref===id&&x.goal_ref===null&&!["REQUIRED_CONDITION_WHEN_APPLICABLE","NUMERIC_TARGET_CANDIDATE"].includes(x.role))),
 core:s.service_criteria.every(x=>x.key_metric_refs.every(id=>roles.some(y=>y.metric_ref===id&&y.service_ref===x.id)))&&eq(roles.filter(x=>x.role==="CORE_QUALITATIVE_EVIDENCE").map(x=>x.metric_ref),["SV-M-008","SV-M-021"])&&roles.some(x=>x.metric_ref==="SV-M-023"&&x.role==="CORE_UNDERSTANDING_EVIDENCE"),
 value:v.routes.length===4&&v.routes.every(x=>c.criteria.some(y=>y.value_refs.includes(x.id)&&s.service_criteria[0].detail_refs.includes(y.id)))&&v.legacy_relationships.length===10,
 features:f.features.length===34&&eq(c.trace.features.map(x=>x.feature_ref),f.features)&&c.trace.features.every(x=>x.criterion_refs.length&&x.criterion_refs.every(y=>cs.includes(y))),
 conditional:c.trace.features.filter(x=>x.feature_ref.startsWith("E")).length===5&&c.trace.features.filter(x=>x.feature_ref.startsWith("E")).every(x=>eq(x.criterion_refs,["SV-C-029"])),
 legacyCriteria:oldC.criteria.length===24&&eq(c.trace.legacy.map(x=>x.legacy_id),oldC.criteria.map(x=>x.id))&&c.trace.legacy.every(x=>x.criterion_refs.length&&x.criterion_refs.every(y=>cs.includes(y))),
 legacyOperations:oldO.standards.length===7&&oldO.standards.every(x=>o.response_modes.some(y=>y.legacy_op_refs.includes(x.id))),
 operations:o.response_modes.length===4&&eq(o.criterion_links.map(x=>x.criterion_ref),s.service_criteria.map(x=>x.id))&&o.criterion_links.every(x=>x.response_refs.every(id=>o.response_modes.some(y=>y.id===id))&&x.signal_refs.every(id=>ms.includes(id)))&&s.auxiliary_areas.every(x=>o.auxiliary_links.some(y=>y.kind===x.kind)),
 ep:eq([...new Set(o.response_modes.flatMap(x=>x.common_ep_refs))],Array.from({length:12},(_,i)=>"EP"+String(i+1).padStart(2,"0"))),
 slo:eq(o.goal_use.map(x=>x.goal_ref),num)&&eq(o.sli_candidates.map(x=>x.goal_ref),["SV-G-055","SV-G-057","SV-G-058"])&&o.goal_use.every(x=>!x.enabled&&x.target===null)&&o.sli_candidates.every(x=>!x.enabled&&x.target===null)&&o.response_modes.every(x=>!x.enabled),
 gates:f.gates.length===22&&eq(m.gate_reuse.mapped.map(x=>x.gate_id),f.gates)&&m.gate_reuse.mapped.every(x=>x.metric_refs.length&&x.metric_refs.every(y=>ms.includes(y))),
 matrix:rows.length===1616&&eq(rows.map(x=>x.slice(0,3).join("/")),exp)&&rows.every(x=>x[1]!=="SV-T-017"&&(x[2]!=="SV-ST-05"||x[3].startsWith("HOLD"))),
 boundary:roles.some(x=>x.metric_ref==="SV-M-054"&&x.scope==="PROJECT_GATE"&&x.role==="REQUIRED_CONDITION_WHEN_APPLICABLE")&&m.stages.find(x=>x.id==="SV-ST-05").status==="HOLD"&&m.scenarios.find(x=>x.id==="SV-T-017").scope_status==="HOLD_FUTURE",
 technical:eq(s.auxiliary_areas.find(x=>x.kind==="TECHNICAL_VALIDATION").required_condition_refs,["SV-G-060","SV-G-061","SV-G-063"]),
 sem:sem.findings.length===12&&eq(c.semantic_review.findings.map(x=>x.legacy_id),sem.findings.map(x=>x.id)),
 policy:f.links.length===4&&f.links.every(x=>x[2].every(y=>cs.includes(y))&&x[3]),
 noResults:a.targets.every(x=>x.evaluation_status==="NOT_EVALUATED")&&s.service_criteria.every(x=>x.status.endsWith("NOT_EVALUATED"))&&m.gate_reuse.full_case_evidence_status.includes("0/22")
 };
}

function direction(q,l){
 if(q==="WORSE"||q==="MIXED"||l==="ADVERSE"||l==="MIXED"||q==="IMPROVED"&&l==="NOT_SUPPORTED"||q==="UNCHANGED"&&l==="SUPPORTED")return "CONFLICT_OR_ADVERSE_EVIDENCE";
 if(q==="UNKNOWN"||l==="UNKNOWN")return "INSUFFICIENT_EVIDENCE";
 if(q==="IMPROVED"&&["SUPPORTED","NOT_APPLICABLE"].includes(l))return "SUPPORTS_DIRECTION_ONLY";
 if(["IMPROVED","UNCHANGED"].includes(q)&&l==="PARTIAL")return "PARTIAL_SUPPORT";
 if(q==="UNCHANGED"&&["NOT_SUPPORTED","NOT_APPLICABLE"].includes(l))return "NO_OBSERVED_IMPROVEMENT";
 return "INDETERMINATE";
}

function canon(x){if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";if(x&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";return JSON.stringify(x)??"undefined"}
function fingerprint(x){const str=canon(x);let h=14695981039346656037n;for(let i=0;i<str.length;i++){h^=BigInt(str.charCodeAt(i));h=BigInt.asUintN(64,h*1099511628211n)}return str.length+":"+h.toString(16).padStart(16,"0")}
function projection(s,o,c,m,a,v){return {service:s.service_criteria,roles:s.metric_roles,detail:c.criteria,featureTrace:c.trace.features,required:a.targets.filter(t=>t.status==="LOGICAL_CONDITION_DEFINED"),metrics:m.metrics,stageScenario:[m.stages,m.scenarios],goals:s.numeric_target_candidates,operation:[o.response_modes,o.criterion_links,o.auxiliary_links,o.goal_use,o.sli_candidates],policy:[a.purposes,a.scope_contract,a.evidence_contract,m.rules,s.rules,o.rules],value:[v.definition,v.value_conditions,v.routes]}}
function uniqueIds(xs){return Array.isArray(xs)&&xs.length>0&&xs.every(id=>typeof id==="string"&&id.length>0&&id.trim()===id)&&new Set(xs).size===xs.length}
function setEq(xs,ys){return uniqueIds(xs)&&uniqueIds(ys)&&xs.length===ys.length&&xs.every(id=>ys.includes(id))}
function structural(s,o,c,m,a,v,oldC,oldO,sem,f){
 const b=structuralBase(s,o,c,m,a,v,oldC,oldO,sem,f),metrics=m.metrics,scenarios=m.scenarios,stages=m.stages,knownT=scenarios.map(t=>t.id),knownS=stages.map(t=>t.id),p=projection(s,o,c,m,a,v);
 return {...b,
 scenarioRefs:uniqueIds(knownT)&&uniqueIds(knownS)&&metrics.every(z=>uniqueIds(z.scenario_refs)&&z.scenario_refs.every(id=>knownT.includes(id))&&uniqueIds(z.stage_refs)&&z.stage_refs.every(id=>knownS.includes(id)))&&scenarios.every(t=>uniqueIds(t.stage_refs)&&t.stage_refs.every(id=>knownS.includes(id))),
 matrixStatus:m.applicability_matrix.rows.every(r=>r[3]===stageLabel(r[2])),
 coreNonempty:s.service_criteria.every(x=>uniqueIds(x.key_metric_refs)),
 operationSignals:o.criterion_links.every(x=>uniqueIds(x.signal_refs)&&x.signal_refs.every(id=>s.metric_roles.some(y=>y.metric_ref===id&&y.service_ref===x.criterion_ref))&&uniqueIds(x.response_refs)),
 goalOwner:s.numeric_target_candidates.every(x=>s.metric_roles.some(y=>y.goal_ref===x.goal_ref&&y.metric_ref===x.metric_ref&&y.service_ref===x.service_ref)&&s.service_criteria.some(y=>y.id===x.service_ref&&y.numeric_target_candidates.includes(x.goal_ref))&&o.goal_use.some(y=>y.goal_ref===x.goal_ref&&y.metric_ref===x.metric_ref)),
 metricRevision:a.targets.every(t=>metrics.some(z=>z.id===t.metric_ref&&z.revision===t.metric_revision)),
 understandingCoverage:["SV-ST-04","SV-ST-05"].every(st=>m.applicability_matrix.rows.some(r=>r[0]==="SV-M-023"&&r[1]==="SV-T-010"&&r[2]===st))&&metrics.find(z=>z.id==="SV-M-023").revision===2,
 commonEvidence:typeof m.rules.common_evidence_rule==="string"&&m.rules.common_evidence_rule.includes("모든 평가")&&a.evidence_contract.common_evidence.includes("rules.common_evidence_rule")&&s.rules.verification_revision.includes("V0.3.1"),
 stageBoundary:stages.find(x=>x.id==="SV-ST-01").status==="DESIGN_ONLY"&&stages.find(x=>x.id==="SV-ST-02").status==="MOCK_CANDIDATE"&&stages.find(x=>x.id==="SV-ST-03").status==="FUTURE_MOCK"&&["SV-ST-04","SV-ST-06"].every(id=>stages.find(x=>x.id===id).status==="CONSENT_AND_APPROVAL_REQUIRED"),
 approvedDrift:Object.keys(p).length===Object.keys(f.integrity).length&&Object.entries(p).every(([k,x])=>fingerprint(x)===f.integrity[k])};
}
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
function fixtures(gates){
 const e=id=>({id,application:"APPLICABLE"}),ok=id=>({id,verdict:"MET",evidenceComplete:true,coverageComplete:true}),fail=id=>({id,verdict:"UNMET",evidenceComplete:true});
 const b={scopeApproved:true,manifestReviewed:true,requiredIds:["A","B"],manifest:[e("A"),e("B")],records:[ok("A"),ok("B")],commonEvidence:{reviewed:true,verdict:"MET",evidenceComplete:true}};
 const gate={reviewed:true,records:gates.map(id=>({id,verdict:"MET",evidenceComplete:true,sameCandidate:true}))};
 const q={kind:"PRODUCT",stage:"SV-ST-02",scope:b,productScope:"FULL",gateEvidence:gate};
 const v={kind:"VALUE",stage:"SV-ST-04",consentApproved:true,scope:b,cohortComplete:true,equivalenceVerified:true,goalOutcome:"MET",goalOutcomeEvidenceComplete:true,targetApproved:true,targetMet:true,targetEvidenceComplete:true,quant:"IMPROVED",qual:"SUPPORTED",qualEvidenceSufficient:true};
 const ux={...v,kind:"UX",qualEvidenceSufficient:true,understandingEvidenceSufficient:true,knownUXFailure:false},na={id:"B",application:"NOT_APPLICABLE",reason:"첨부 요구 없음",applicabilityVerified:true};
 const scopes=[
 ["필수 조건 확인",b,"MET"],["빈 목록",{...b,manifest:[],requiredIds:[],records:[]},"INDETERMINATE"],["미검토 목록",{...b,manifestReviewed:false},"INDETERMINATE"],["필수 관측 누락",{...b,records:[ok("A")]},"INDETERMINATE"],["중복 관측",{...b,records:[ok("A"),ok("A")]},"INDETERMINATE"],["미등록 관측",{...b,records:[...b.records,ok("C")]},"INDETERMINATE"],["관측에서 적용을 N/A로 변경",{...b,records:[ok("A"),{id:"B",verdict:"NOT_APPLICABLE"}]},"INDETERMINATE"],["0 위반이나 coverage 부족",{...b,records:[ok("A"),{...ok("B"),coverageComplete:false}]},"INDETERMINATE"],["미검증 비적용",{...b,manifest:[e("A"),{...na,applicabilityVerified:false}],records:[ok("A")]},"INDETERMINATE"],["검증된 비적용",{...b,manifest:[e("A"),na],records:[ok("A")]},"MET"],["전부 비적용",{...b,requiredIds:["B"],manifest:[na],records:[]},"NOT_APPLICABLE"],["필수 실패 및 다른 누락",{...b,records:[fail("A")]},"UNMET"],["현재 위반, 미래 범위 미승인",{...b,scopeApproved:false,confirmedApplicableViolation:true},"UNMET"],["미승인 범위",{...b,scopeApproved:false},"HOLD"],["필수 조건 보류",{...b,manifest:[e("A"),{id:"B",application:"HOLD"}],records:[ok("A")]},"HOLD"]];
 const claims=[
 ["기술 mock, 가치 목표와 독립",q,"MET"],["full gate 증거 없음",{...q,gateEvidence:undefined},"INDETERMINATE"],["full gate 실패",{...q,gateEvidence:{...gate,records:[{...gate.records[0],verdict:"UNMET"}]}},"UNMET"],["실제 외부 평가 HOLD",{...q,stage:"SV-ST-05"},"HOLD"],["설계 결과로 제품 주장",{...q,stage:"SV-ST-01"},"HOLD"],["사용자 동의 없음",{...v,consentApproved:false},"HOLD"],["가치 비교·목표·근거 충족",v,"MET"],["개선 관측, 목표 미정",{...v,targetApproved:false},"INDETERMINATE"],["완료 1/5만 빨라짐",{...v,cohortComplete:false,goalOutcome:"INDETERMINATE"},"INDETERMINATE"],["전체 목표 미달 확인",{...v,goalOutcome:"UNMET"},"UNMET"],["목표 미달 확인, 정성 불명",{...v,targetMet:false,qual:"UNKNOWN"},"UNMET"],["정량 개선·정성 역효과",{...v,qual:"ADVERSE"},"INDETERMINATE"],["정량 결측·정성 역효과",{...v,quant:"UNKNOWN",qual:"ADVERSE"},"INDETERMINATE"],["정성 근거 없이 제외",{...v,qual:"NOT_APPLICABLE"},"INDETERMINATE"],["승인 위반으로 시간 절감",{...v,scope:{...b,confirmedApplicableViolation:true}},"UNMET"],["UX 정성 충분성 없음",{...ux,qualEvidenceSufficient:false},"INDETERMINATE"],["UX 경험과 이해 충분",ux,"MET"]];
 const added=[
 ["미지정 판정 목적",{...q,kind:"TYPO"},"INDETERMINATE"],["존재하지 않는 단계",{...q,stage:"SV-ST-99"},"INDETERMINATE"],["설계 단계 제품 수용, 호환 플래그 true",{...q,stage:"SV-ST-01",claimStageCompatible:true},"HOLD"],["전체 제품 시험 필요 여부 생략",{...q,productScope:undefined,gateEvidence:undefined},"INDETERMINATE"],["비적용과 미충족 증거 충돌",{...q,scope:{...b,manifest:[e("A"),na],records:[ok("A"),fail("B")]}},"INDETERMINATE"],["확인 미충족과 중복 관측",{...q,scope:{...b,records:[fail("A"),ok("B"),ok("B")]}},"UNMET"],["운영 목표 근거 없음",{...q,kind:"OPERATIONS",stage:"SV-ST-03"},"INDETERMINATE"],["빈 식별자",{...q,scope:{...b,requiredIds:[""],manifest:[e("")],records:[ok("")]}},"INDETERMINATE"],
 ["공통 증거 미검토",{...v,scope:{...b,commonEvidence:undefined}},"INDETERMINATE"],["공통 증거 불충분",{...q,scope:{...b,commonEvidence:{reviewed:true,verdict:"MET",evidenceComplete:false}}},"INDETERMINATE"],["필수 실패와 공통 증거 누락",{...q,scope:{...b,records:[fail("A")],commonEvidence:undefined}},"UNMET"],["독립 목록에서 필수 항목 누락",{...q,scope:{...b,manifest:[e("A")],records:[ok("A")]}},"INDETERMINATE"],["부분 기술 수용 명시",{...q,productScope:"PARTIAL",gateEvidence:undefined},"MET"],["전체 gate 하나 누락",{...q,gateEvidence:{...gate,records:gate.records.slice(1)}},"INDETERMINATE"],["다른 후보 gate 결과 혼입",{...q,gateEvidence:{...gate,records:[{...gate.records[0],sameCandidate:false},...gate.records.slice(1)]}},"INDETERMINATE"],["정량 근거 없이 가치 미충족 주장",{...v,goalOutcome:"UNMET",goalOutcomeEvidenceComplete:false},"INDETERMINATE"],["정성 충분성 미확인",{...v,qualEvidenceSufficient:false},"INDETERMINATE"],["boolean 문자열로 전체 비교 통과 시도",{...v,cohortComplete:"true"},"INDETERMINATE"],["운영 목표 승인 및 근거",{...q,kind:"OPERATIONS",stage:"SV-ST-03",operationTargets:{reviewed:true,requiredIds:["SV-G-055"],records:[{id:"SV-G-055",approved:true,evidenceComplete:true,met:true}]}},"MET"],["운영 목표 미달",{...q,kind:"OPERATIONS",stage:"SV-ST-03",operationTargets:{reviewed:true,requiredIds:["SV-G-055"],records:[{id:"SV-G-055",approved:true,evidenceComplete:true,met:false}]}},"UNMET"],["문제 조사 근거 누락",{kind:"PROBLEM",stage:"SV-ST-06",consentApproved:true,scope:b},"INDETERMINATE"],["문제 조사 근거 충족",{kind:"PROBLEM",stage:"SV-ST-06",consentApproved:true,scope:b,researchEvidenceComplete:true,researchVerdict:"MET"},"MET"],["의향 조사로 사업 실증 주장",{kind:"BUSINESS",stage:"SV-ST-06",consentApproved:true,scope:b,researchEvidenceComplete:true,researchVerdict:"MET"},"HOLD"],["명시 설계 수용",{kind:"DESIGN",stage:"SV-ST-01",scope:b},"MET"],["사용자 평가 동의 필드 누락",{...v,consentApproved:undefined},"INDETERMINATE"],["잘못된 scope 자료형",{...q,scope:{...b,manifest:{}}},"INDETERMINATE"],["비적용 선언에도 독립 적용 위반 확인",{...q,scope:{...b,manifest:[e("A"),na],records:[ok("A"),fail("B")],confirmedApplicableViolation:true}},"UNMET"],["실제 운영 수용 HOLD",{...q,kind:"OPERATIONS",stage:"SV-ST-05"},"HOLD"]];
 return [...scopes.map(([name,input,expected])=>({group:"existing",name,expected,actual:scopeVerdict(input)})),...claims.map(([name,input,expected])=>({group:"existing",name,expected,actual:claimVerdict(input,gates).verdict})),...added.map(([name,input,expected])=>({group:"added",name,expected,actual:claimVerdict(input,gates).verdict})),... [["운영 분류 잘못된 boolean",{confirmedSafetyViolation:"false"},"INDETERMINATE_INPUT"],["입력 오류와 확인된 안전 위험 동시",{confirmedSafetyViolation:true,improvementNeeded:"false"},"SV-O-001"]].map(([name,input,expected])=>({group:"added",name,expected,actual:ops(input)}))];
}
function run(inputs,f){
 const checks=structural(...inputs,f),[s,o,c,m,a]=inputs,cases=fixtures(f.gates),interpretations=a.value_evidence_truth_table.map(t=>direction(t.quantitative,t.qualitative)===t.interpretation),opCases=o.validation.examples.map(t=>ops(t.input)===t.expected);
 const muts=[
 ["필수 가드 누락",x=>{x[0].metric_roles.find(r=>r.old_goal_ref==="SV-G-054").role="DIAGNOSTIC_SUPPORT"}],["상세 중복",x=>{x[0].service_criteria[0].detail_refs.push(x[0].service_criteria[1].detail_refs[0])}],["구 목표 재활성",x=>{x[0].metric_roles.find(r=>r.old_goal_ref==="SV-G-009").goal_ref="SV-G-009"}],["미승인 운영 활성",x=>{x[1].response_modes[0].enabled=true}],["적용 관계 누락",x=>{x[3].applicability_matrix.rows.pop()}],["기존 제품 gate 누락",x=>{x[3].gate_reuse.mapped.pop()}],["미래 피처 활성 분류",x=>{x[2].trace.features.find(r=>r.feature_ref==="E01").criterion_refs=["SV-C-013"]}],["근거 없는 수치 목표",x=>{x[0].numeric_target_candidates[0].value=0.9}],
 ["필수 승인 조건 의미 변경",x=>{x[4].targets.find(y=>y.id==="SV-G-039").condition="허용되지 않은 승인도 가능"}],["상위 기준명 반전",x=>{x[0].service_criteria[0].name="업무량 증가"}],["주요 지표 누락",x=>{x[0].service_criteria[0].key_metric_refs=[]}],["운영 관측 누락",x=>{x[1].criterion_links[0].signal_refs=[]}],["미승인 단계 관계 승인으로 변경",x=>{x[3].applicability_matrix.rows.find(z=>z[2]==="SV-ST-04")[3]="AUTHORIZED"}],["기획 피처 무관 연결",x=>{x[2].trace.features.find(y=>y.feature_ref==="F01").criterion_refs=["SV-C-037"]}],["목표 소속 오류",x=>{x[0].numeric_target_candidates[0].service_ref="SV-C-044"}],["존재하지 않는 시나리오",x=>{x[3].metrics[0].scenario_refs.push("SV-T-999")}],["중복 시나리오",x=>{x[3].metrics.find(z=>z.id==="SV-M-031").scenario_refs.push("SV-T-018")}],["공통 증거 원칙 누락",x=>{delete x[3].rules.common_evidence_rule}],["측정 revision 연결 불일치",x=>{x[4].targets.find(z=>z.metric_ref==="SV-M-023").metric_revision=1}],["사용자 동의 단계 승인 변경",x=>{x[3].stages.find(z=>z.id==="SV-ST-04").status="AUTHORIZED"}]
 ].map(([name,mut],i)=>{const x=JSON.parse(JSON.stringify(inputs));mut(x);const failed=Object.entries(structural(...x,f)).filter(([k,v])=>!v).map(([k])=>k);return {name,group:i<8?"existing":"added",detected:failed.length>0,failed}});
 return {checks,cases,interpretations:interpretations.filter(Boolean).length,ops:opCases.filter(Boolean).length,mutations:muts,ok:Object.values(checks).every(Boolean)&&cases.every(x=>x.actual===x.expected)&&interpretations.length===35&&interpretations.every(Boolean)&&opCases.length===15&&opCases.every(Boolean)&&muts.every(x=>x.detected)};
}
const stageLabel=st=>st==="SV-ST-01"?"DESIGN_REVIEW_ONLY":st==="SV-ST-05"?"HOLD_CURRENT_EXTERNAL_OR_LIVE_SCOPE":["SV-ST-04","SV-ST-06"].includes(st)?"CANDIDATE_CONSENT_APPROVAL_REQUIRED":"CANDIDATE_APPROVED_MOCK_SCOPE_ONLY";
const names=["service-criteria-v0.3.json","operations-v0.3.json","criteria-v0.2.json","measurement-v0.2.json","acceptance-v0.2.json","value-model-v0.2.json","criteria.json","operations.json","semantic-review-v0.1.json"];
const inputs=names.map(f=>JSON.parse(readFileSync(new URL(f,import.meta.url),"utf8")));
// Fixed content-drift fingerprints from reviewed sources; not cryptographic or semantic proof.
const fixed={
  "features": [
    "F01",
    "F02",
    "F03",
    "F04",
    "F05",
    "F06",
    "F07",
    "F08",
    "F09",
    "F10",
    "F11",
    "F12",
    "F13",
    "F14",
    "F15",
    "F16",
    "F17",
    "F18",
    "F19",
    "F20",
    "F21",
    "F22",
    "F23",
    "F24",
    "F25",
    "F26",
    "F27",
    "F28",
    "F29",
    "E01",
    "E02",
    "E03",
    "E04",
    "E05"
  ],
  "gates": [
    "AT-01",
    "T5-08",
    "T5-11",
    "T6-01",
    "T6-02",
    "AT-02",
    "AT-03",
    "T5-01",
    "T5-02",
    "T5-12",
    "T5-03",
    "T5-07",
    "AT-04",
    "AT-05",
    "T5-06",
    "T5-13",
    "T5-05",
    "DV-01",
    "DV-02",
    "DV-03",
    "DV-04",
    "DV-05"
  ],
  "links": [
    [
      "D08",
      "주체/역할/계정 구별",
      [
        "SV-C-017",
        "SV-C-024",
        "SV-C-026"
      ],
      "주체·계정 객체·권한 판정 및 소유/격리 검증. 운영자는 역할."
    ],
    [
      "I02",
      "용어·인스턴스 식별",
      [
        "SV-C-016",
        "SV-C-017",
        "SV-C-022",
        "SV-C-034"
      ],
      "객체/관계/상태/판정 및 증거 정합성. 용어 원장 공동 승인과 별개."
    ],
    [
      "D09",
      "이력 열람 UX 후보",
      [
        "SV-C-013",
        "SV-C-016",
        "SV-C-028"
      ],
      "UI 채택·보존 범위 미확정. 세 저장본 합의의 저장/조회만 적용. 과거 전체 본문 이력·다운로드·복원 또는 후보 화면을 필수화하지 않음."
    ],
    [
      "D10",
      "관리 연결 및 공유 영향",
      [
        "SV-C-016",
        "SV-C-017",
        "SV-C-020",
        "SV-C-028"
      ],
      "레슨과 정확 외부 대상 1:N, 공유 프로필 영향 검증. 외부 계정 활성 연결 단일 사용자 제한은 공동 확인 후보."
    ]
  ],
  "integrity": {
    "service": "4826:db56cabb8851b565",
    "roles": "16723:8fe2ef30ec59d930",
    "detail": "21042:7208378f2b124d80",
    "featureTrace": "4319:6ea99f714f8c1b4b",
    "required": "20200:148a8af47264eb4b",
    "metrics": "41050:3be5ac2107a37628",
    "stageScenario": "4815:6d0fbf66ebe85f36",
    "goals": "1709:71875746fd5752e6",
    "operation": "7643:919730975f4e079f",
    "policy": "7300:a4c4ea47b0d9c8ae",
    "value": "2495:dcf4e89af1097632"
  },
  "reviewedBaseline": "66f648d6a202abefa33aa4a10dbda338b82f2e47 + verification corrections V0.3.1"
};
const result=run(inputs,fixed);
console.log(JSON.stringify(result,null,2));
if(!result.ok)process.exitCode=1;

// SV-W08 synthetic checks only; not runtime authorization.
import {readFileSync} from "node:fs";
function structural(s,o,c,m,a,v,oldC,oldO,sem,f){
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
 matrix:rows.length===1614&&eq(rows.map(x=>x.slice(0,3).join("/")),exp)&&rows.every(x=>x[1]!=="SV-T-017"&&(x[2]!=="SV-ST-05"||x[3].startsWith("HOLD"))),
 boundary:roles.some(x=>x.metric_ref==="SV-M-054"&&x.scope==="PROJECT_GATE"&&x.role==="REQUIRED_CONDITION_WHEN_APPLICABLE")&&m.stages.find(x=>x.id==="SV-ST-05").status==="HOLD"&&m.scenarios.find(x=>x.id==="SV-T-017").scope_status==="HOLD_FUTURE",
 technical:eq(s.auxiliary_areas.find(x=>x.kind==="TECHNICAL_VALIDATION").required_condition_refs,["SV-G-060","SV-G-061","SV-G-063"]),
 sem:sem.findings.length===12&&eq(c.semantic_review.findings.map(x=>x.legacy_id),sem.findings.map(x=>x.id)),
 policy:f.links.length===4&&f.links.every(x=>x[2].every(y=>cs.includes(y))&&x[3]),
 noResults:a.targets.every(x=>x.evaluation_status==="NOT_EVALUATED")&&s.service_criteria.every(x=>x.status.endsWith("NOT_EVALUATED"))&&m.gate_reuse.full_case_evidence_status.includes("0/22")
 };
}
function scopeVerdict(x){
 const manifest=x.manifest??[], records=x.records??[];
 if(x.confirmedApplicableViolation===true||records.some(r=>r.confirmedApplicableMismatch===true))return "UNMET";
 if(x.scopeApproved!==true)return "HOLD";
 if(x.manifestReviewed!==true||!manifest.length||new Set(manifest.map(r=>r.id)).size!==manifest.length||new Set(records.map(r=>r.id)).size!==records.length||records.some(r=>!manifest.some(e=>e.id===r.id)))return "INDETERMINATE";
 const states=manifest.map(e=>{
 const r=records.find(z=>z.id===e.id);
 if(e.application==="NOT_APPLICABLE")return e.reason&&e.applicabilityVerified===true?"NOT_APPLICABLE":"INDETERMINATE";
 if(e.application==="HOLD")return "HOLD";
 if(e.application!=="APPLICABLE"||!r)return "INDETERMINATE";
 if(r.verdict==="UNMET"&&r.evidenceComplete===true)return "UNMET";
 if(r.verdict==="HOLD")return "HOLD";
 if(r.verdict==="MET"&&r.evidenceComplete===true&&r.coverageComplete===true)return "MET";
 return "INDETERMINATE";
 });
 if(states.includes("UNMET"))return "UNMET";
 if(states.includes("INDETERMINATE"))return "INDETERMINATE";
 if(states.includes("HOLD"))return "HOLD";
 return states.includes("MET")?"MET":"NOT_APPLICABLE";
}
function direction(q,l){
 if(q==="WORSE"||q==="MIXED"||l==="ADVERSE"||l==="MIXED"||q==="IMPROVED"&&l==="NOT_SUPPORTED"||q==="UNCHANGED"&&l==="SUPPORTED")return "CONFLICT_OR_ADVERSE_EVIDENCE";
 if(q==="UNKNOWN"||l==="UNKNOWN")return "INSUFFICIENT_EVIDENCE";
 if(q==="IMPROVED"&&["SUPPORTED","NOT_APPLICABLE"].includes(l))return "SUPPORTS_DIRECTION_ONLY";
 if(["IMPROVED","UNCHANGED"].includes(q)&&l==="PARTIAL")return "PARTIAL_SUPPORT";
 if(q==="UNCHANGED"&&["NOT_SUPPORTED","NOT_APPLICABLE"].includes(l))return "NO_OBSERVED_IMPROVEMENT";
 return "INDETERMINATE";
}
function claimVerdict(x){
 const base=scopeVerdict(x.scope),obs=x.kind==="VALUE"?direction(x.quant,x.qual):null;
 const out=verdict=>({verdict,observation:obs});
 if(base==="UNMET")return out("UNMET");
 if(x.stage==="SV-ST-05"||["SV-ST-04","SV-ST-06"].includes(x.stage)&&x.consentApproved!==true||x.claimStageCompatible!==true)return out("HOLD");
 if(x.kind==="VALUE"&&(x.goalOutcome==="UNMET"||x.targetApproved===true&&x.targetMet===false&&x.targetEvidenceComplete===true))return out("UNMET");
 if(x.kind==="UX"&&x.knownUXFailure===true)return out("UNMET");
 if(x.kind==="PRODUCT"&&x.fullCanonicalGateRequired===true&&x.canonicalGateMet===false&&x.canonicalGateEvidenceComplete===true)return out("UNMET");
 if(base!=="MET")return out(base);
 if(x.kind==="VALUE"&&(!x.cohortComplete||!x.equivalenceVerified||x.goalOutcome!=="MET"||!x.targetApproved||x.targetMet!==true||!x.targetEvidenceComplete||obs!=="SUPPORTS_DIRECTION_ONLY"||x.qual==="NOT_APPLICABLE"&&!x.qualApplicabilityVerified))return out("INDETERMINATE");
 if(x.kind==="UX"&&(!x.qualEvidenceSufficient||!x.understandingEvidenceSufficient))return out("INDETERMINATE");
 if(x.kind==="PRODUCT"&&x.fullCanonicalGateRequired===true&&(x.canonicalGateMet!==true||x.canonicalGateEvidenceComplete!==true))return out("INDETERMINATE");
 return out("MET");
}
function ops(x){return x.confirmedSafetyViolation||x.actualSafetyLoss?"SV-O-001":x.potentialSafetyRisk||x.requiredSafetyEvidenceMissing?"SV-O-002":x.serviceRecoveryNeeded?"SV-O-003":x.improvementNeeded?"SV-O-004":"EP_ONLY_OR_NO_ACTION"}
function fixtures(){
 const e=id=>({id,application:"APPLICABLE"}),ok=id=>({id,verdict:"MET",evidenceComplete:true,coverageComplete:true});
 const b={scopeApproved:true,manifestReviewed:true,manifest:[e("A"),e("B")],records:[ok("A"),ok("B")]};
 const q={kind:"PRODUCT",stage:"SV-ST-02",claimStageCompatible:true,scope:b,fullCanonicalGateRequired:true,canonicalGateMet:true,canonicalGateEvidenceComplete:true};
 const v={kind:"VALUE",stage:"SV-ST-04",claimStageCompatible:true,consentApproved:true,scope:b,cohortComplete:true,equivalenceVerified:true,goalOutcome:"MET",targetApproved:true,targetMet:true,targetEvidenceComplete:true,quant:"IMPROVED",qual:"SUPPORTED"};
 const cases=[
 ["필수 조건 확인",b,"MET"],
 ["빈 목록",{...b,manifest:[],records:[]},"INDETERMINATE"],
 ["미검토 목록",{...b,manifestReviewed:false},"INDETERMINATE"],
 ["필수 관측 누락",{...b,records:[ok("A")]},"INDETERMINATE"],
 ["중복 관측",{...b,records:[ok("A"),ok("A")]},"INDETERMINATE"],
 ["미등록 관측",{...b,records:[...b.records,ok("C")]},"INDETERMINATE"],
 ["관측에서 적용을 N/A로 변경",{...b,records:[ok("A"),{id:"B",verdict:"NOT_APPLICABLE"}]},"INDETERMINATE"],
 ["0 위반이나 coverage 부족",{...b,records:[ok("A"),{...ok("B"),coverageComplete:false}]},"INDETERMINATE"],
 ["미검증 비적용",{...b,manifest:[e("A"),{id:"B",application:"NOT_APPLICABLE",reason:"없음"}],records:[ok("A")]},"INDETERMINATE"],
 ["검증된 비적용",{...b,manifest:[e("A"),{id:"B",application:"NOT_APPLICABLE",reason:"첨부 요구 없음",applicabilityVerified:true}],records:[ok("A")]},"MET"],
 ["전부 비적용",{...b,manifest:[{id:"A",application:"NOT_APPLICABLE",reason:"조건 없음",applicabilityVerified:true}],records:[]},"NOT_APPLICABLE"],
 ["필수 실패 및 다른 누락",{...b,records:[{id:"A",verdict:"UNMET",evidenceComplete:true}]},"UNMET"],
 ["현재 위반, 미래 범위 미승인",{...b,scopeApproved:false,confirmedApplicableViolation:true},"UNMET"],
 ["미승인 범위",{...b,scopeApproved:false},"HOLD"],
 ["필수 조건 보류",{...b,manifest:[e("A"),{id:"B",application:"HOLD"}],records:[ok("A")]},"HOLD"]
 ].map(([name,input,expected])=>({name,expected,actual:scopeVerdict(input)}));
 const claims=[
 ["기술 mock, 가치 목표와 독립",q,"MET"],
 ["full gate 증거 없음",{...q,canonicalGateEvidenceComplete:false},"INDETERMINATE"],
 ["full gate 실패",{...q,canonicalGateMet:false},"UNMET"],
 ["실제 외부 평가 HOLD",{...q,stage:"SV-ST-05"},"HOLD"],
 ["설계 결과로 제품 주장",{...q,stage:"SV-ST-01",claimStageCompatible:false},"HOLD"],
 ["사용자 동의 없음",{...v,consentApproved:false},"HOLD"],
 ["가치 비교·목표·근거 충족",v,"MET"],
 ["개선 관측, 목표 미정",{...v,targetApproved:false},"INDETERMINATE"],
 ["완료 1/5만 빨라짐",{...v,cohortComplete:false,goalOutcome:"INDETERMINATE"},"INDETERMINATE"],
 ["전체 목표 미달 확인",{...v,goalOutcome:"UNMET"},"UNMET"],
 ["목표 미달 확인, 정성 불명",{...v,targetMet:false,qual:"UNKNOWN"},"UNMET"],
 ["정량 개선·정성 역효과",{...v,qual:"ADVERSE"},"INDETERMINATE"],
 ["정량 결측·정성 역효과",{...v,quant:"UNKNOWN",qual:"ADVERSE"},"INDETERMINATE"],
 ["정성 근거 없이 제외",{...v,qual:"NOT_APPLICABLE"},"INDETERMINATE"],
 ["승인 위반으로 시간 절감",{...v,scope:{...b,confirmedApplicableViolation:true}},"UNMET"],
 ["UX 정성 충분성 없음",{...v,kind:"UX",qualEvidenceSufficient:false,understandingEvidenceSufficient:true},"INDETERMINATE"],
 ["UX 경험과 이해 충분",{...v,kind:"UX",qualEvidenceSufficient:true,understandingEvidenceSufficient:true},"MET"]
 ].map(([name,input,expected])=>({name,expected,actual:claimVerdict(input).verdict}));
 return [...cases,...claims];
}
function run(inputs,f){
 const checks=structural(...inputs,f),[s,o,c,m,a]=inputs;
 const cases=fixtures(), interpretations=a.value_evidence_truth_table.map(t=>direction(t.quantitative,t.qualitative)===t.interpretation),opCases=o.validation.examples.map(t=>ops(t.input)===t.expected);
 const mutations=[
 ["필수 가드 누락",x=>{x[0].metric_roles.find(r=>r.old_goal_ref==="SV-G-054").role="DIAGNOSTIC_SUPPORT"},"mandatory"],
 ["상세 중복",x=>{x[0].service_criteria[0].detail_refs.push(x[0].service_criteria[1].detail_refs[0])},"detail"],
 ["구 목표 재활성",x=>{x[0].metric_roles.find(r=>r.old_goal_ref==="SV-G-009").goal_ref="SV-G-009"},"demoted"],
 ["미승인 운영 활성",x=>{x[1].response_modes[0].enabled=true},"slo"],
 ["적용 관계 누락",x=>{x[3].applicability_matrix.rows.pop()},"matrix"],
 ["기존 제품 gate 누락",x=>{x[3].gate_reuse.mapped.pop()},"gates"],
 ["미래 피처 활성 분류",x=>{x[2].trace.features.find(r=>r.feature_ref==="E01").criterion_refs=["SV-C-013"]},"conditional"],
 ["근거 없는 수치 목표",x=>{x[0].numeric_target_candidates[0].value=0.9},"numeric"]
 ].map(([name,mut,test])=>{const x=JSON.parse(JSON.stringify(inputs));mut(x);return {name,test,detected:structural(...x,f)[test]===false}});
 return {checks,cases,interpretations:interpretations.filter(Boolean).length,ops:opCases.filter(Boolean).length,mutations,ok:Object.values(checks).every(Boolean)&&cases.every(x=>x.actual===x.expected)&&interpretations.length===35&&interpretations.every(Boolean)&&opCases.length===15&&opCases.every(Boolean)&&mutations.every(x=>x.detected)};
}
const names=["service-criteria-v0.3.json","operations-v0.3.json","criteria-v0.2.json","measurement-v0.2.json","acceptance-v0.2.json","value-model-v0.2.json","criteria.json","operations.json","semantic-review-v0.1.json"];
const inputs=names.map(f=>JSON.parse(readFileSync(new URL(f,import.meta.url),"utf8")));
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
  ]
};
const result=run(inputs,fixed);
console.log(JSON.stringify(result,null,2));
if(!result.ok)process.exitCode=1;

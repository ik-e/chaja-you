# 15 · SV-W06 판정 의미 및 조합 검증

> 2026-12-01 후속 보완: [V0.3.1 검증 보완](19-SV-VERIFICATION-FOLLOWUP.md)이 현재 적용·판정 규칙이다. 이전 검수 수치는 당시 이력이며 현재 검증 결과와 구별한다.

- [수용 설계](14-SV-W06-ACCEPTANCE.md), [정형 원본](acceptance-v0.2.json), [참조 판정 함수](acceptance-rules-v0.2.mjs).
- 관측·적용·증거·목표와 판정을 독립. NOT_APPLICABLE/HOLD는 적용 상태를 보존한 보고 표기.
- 확인된 필수 위반은 다른 결과/결측/미정 목표로 상쇄하지 않는다. 0건 관측만으로 안전 수용 금지. 기존 gate 유지.

## 1. 판정 규칙

| 상황 | 처리 |
| --- | --- |
| 확인된 금지 위반 또는 필수 기대 불일치 | 해당 조건 미충족(UNMET) |
| 필수 목록·증거·정확 기대 결과 확인 | 해당 범위 충족(MET) |
| 미실행·관측/증거 부족·목표 미정 | 판정 불가(INDETERMINATE) |
| 근거 있는 비적용 | NOT_APPLICABLE; 통과 건으로 집계 금지 |
| 승인/적용 조건 미충족 | HOLD; 현재 독립 가드 위반은 별도 판정 |
| 승인된 수치 목표의 충분한 증거로 충족/미달 확인 | 해당 목표 MET/UNMET |
| 개선 방향만 관측 | 목표 충족과 구별하여 보고 |

개별 필수 조건의 UNMET 우선; 필요한 근거/목표 불충분은 수용 보류. 값의 개선 방향과 승인 목표 충족 독립. 가치 종합 주장에 전체 목표 결과/동등성/코호트 및 적용 필수 안전·품질을 연결. 상충·부분 지지·불명은 그대로 보존하며 자동 가치 성공 금지. 문제 진단·사업/운영은 해당 독립 목표/근거 판정, 사용자 가치 비교표를 무조건 적용하지 않음.

## 2. 정량 방향 × 정성 근거 (35개)

이는 비교형 가치의 관측 해석이다. 수용 판정 자체는 필수 조건·전체 목표/동등성·사전 목표/충분성까지 독립 확인한다. 정량만 필요한 사전 비적용 정성은 NOT_APPLICABLE. 정성만 필요한 독립 평가(문제/의향 등)는 별도 앵커/증거 및 충분성 판단. 알려진 역효과/상충을 결측으로 지우지 않는다.

| 정량 | SUPPORTED | PARTIAL | NOT_SUPPORTED | ADVERSE | MIXED | UNKNOWN | NOT_APPLICABLE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IMPROVED | SUPPORTS_DIRECTION_ONLY | PARTIAL_SUPPORT | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | INSUFFICIENT_EVIDENCE | SUPPORTS_DIRECTION_ONLY |
| UNCHANGED | CONFLICT_OR_ADVERSE_EVIDENCE | PARTIAL_SUPPORT | NO_OBSERVED_IMPROVEMENT | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | INSUFFICIENT_EVIDENCE | NO_OBSERVED_IMPROVEMENT |
| WORSE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE |
| MIXED | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE |
| UNKNOWN | INSUFFICIENT_EVIDENCE | INSUFFICIENT_EVIDENCE | INSUFFICIENT_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | CONFLICT_OR_ADVERSE_EVIDENCE | INSUFFICIENT_EVIDENCE | INSUFFICIENT_EVIDENCE |

## 3. 논리 반례 실행 결과

실제 JS 참조 함수의 입력/기대/결과를 대조. 아래 PASS는 **가상 판정 규칙 검증**이며 제품 시험/사용자 실측이 아니다.

| ID | 입력 상황 | 기대 | 결과 |
| --- | --- | --- | --- |
| SV-W06-CE-01 | 정확 기대·증거 모두 충족 | MET | MET (PASS) |
| SV-W06-CE-02 | 증거 누락/실행 안 함 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-03 | 확인 위반과 나머지 결측 | UNMET | UNMET (PASS) |
| SV-W06-CE-04 | 차단된 금지 시도, 실제 금지 효과 없음 및 차단 증거 | MET | MET (PASS) |
| SV-W06-CE-05 | 관측 0건이지만 적용 기회/coverage 부족 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-06 | 미래 P2 실제 시험 보류 | HOLD | HOLD (PASS) |
| SV-W06-CE-07 | 현재 경계 위반 확인, 다른 범위 HOLD | UNMET | UNMET (PASS) |
| SV-W06-CE-08 | 근거 없는 비적용 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-09 | 근거 있는 비적용 | NOT_APPLICABLE | NOT_APPLICABLE (PASS) |
| SV-W06-CE-10 | 수치 목표 미정, 개선 관측 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-11 | 승인 목표와 비교 증거 충족 | MET | MET (PASS) |
| SV-W06-CE-12 | 목표에 미달 | UNMET | UNMET (PASS) |
| SV-W06-CE-13 | 확인 목표 위반 및 다른 결측 | UNMET | UNMET (PASS) |
| SV-W06-CE-14 | 동등성 미확인 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-15 | 모든 필요 조건 충족 | MET | MET (PASS) |
| SV-W06-CE-16 | 필수 위반 하나와 보류 | UNMET | UNMET (PASS) |
| SV-W06-CE-17 | 빈 집계 통과 금지 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-18 | 대상 전부 명시 비적용 | NOT_APPLICABLE | NOT_APPLICABLE (PASS) |
| SV-W06-CE-19 | 필수 목록 미완성 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-20 | 필수 조건 미확인 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-21 | 필수 조건 보류 | HOLD | HOLD (PASS) |
| SV-W06-CE-22 | 정량 개선·정성 지지, 필수/사전 목표/전체 결과 충족 | MET | MET (PASS) |
| SV-W06-CE-23 | 승인 위반으로 시간 감소 | UNMET | UNMET (PASS) |
| SV-W06-CE-24 | 완료 1/5만 빠름, 전체 목표 성과 미확정 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-25 | 안전 보류 정상, 목표 미완료 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-26 | 정량 개선, 정성 부분 지지 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-27 | 정량 개선, 정성 역효과 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-28 | 정량 결측, 정성 역효과 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-29 | 정량 미개선, 정성 부분 지지 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-30 | 정량/정성 모두 불명 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-31 | 정성 비적용은 사전 적용 manifest 근거가 필요 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-32 | 가치 목표 미정 | INDETERMINATE | INDETERMINATE (PASS) |
| SV-W06-CE-33 | 외부 실제 평가 승인 전 | HOLD | HOLD (PASS) |
| SV-W06-CE-34 | 개별 회귀 실패, 집계 목표 충족 | UNMET | UNMET (PASS) |

| 구조·참조·논리 검사 | 결과 |
| --- | --- |
| metric_coverage | PASS |
| target_fields | PASS |
| criteria_coverage | PASS |
| no_fabricated_thresholds | PASS |
| direct_coverage | PASS |
| all_qual_anchors | PASS |
| unique_ids | PASS |
| reference_rule_truth_table | PASS |
| known_adverse_not_hidden | PASS |
| logical_fixtures | PASS |
| no_external_activation | PASS |
| purpose_links | PASS |
| fixed_baseline | PASS |
| gate_preserved | PASS |

## 4. 재현과 한계

`acceptance-rules-v0.2.mjs`에는 실행에 사용한 순수 함수와 fixture 재검증 runner를 기록했다. Node.js에서 이 디렉터리의 `node acceptance-rules-v0.2.mjs` 실행 시 JSON을 읽어 35 조합 및 34개 fixture 대조 가능. 이번 검증은 코드 모드에서 동일 함수/fixture로 실행했으며 저장 후 Node/CI 실행은 수행하지 않았다. 참조 함수는 제품 런타임 판정기 아님.

- SEM-03: 목표/metric 독립 연결 보완. 실제 case-level assertion manifest 및 측정기 필요.
- SEM-04: 35개 조합/가상 반례 참조 규칙 보완. W08 실제 명세와 결합 검증.
- SEM-06: 전체 코호트/동등성 및 증거 조건. 실제 표본/관측 기간 미결.
- SEM-07: 필수 조건과 수치/비활성 보류 구별. 실제 제품 검증 미실행.
- SEM-09: 기준선/목표 사전 승인 계획. 실제 사용자 연구 및 비교 필요.
- SEM-10~12: 운영 SLO/경보/세부 계약·증거·재현/통합 검증 후속. 전체 finding 완료 아님.

기존 공통 설계/팀원 파일/코드/TASK/main 변경 없음. 실제 목표, 승인된 시험 case/manifest, 운영 대응·SLO/알림 및 실제 성과는 미확정. W07에서 운영 기준, W08에서 전체 연결·조합·기존 finding 재검증 및 R01 채택 검토.


이 문서와 acceptance-rules-v0.2.mjs는 당시 논리 검토 이력이다. 현재 통합 판정은 V0.3.1을 따른다.

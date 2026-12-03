# 19 · 서비스 기준 V0.3.1 검증 보완

2026-12-01 · R01 · TASK-058 · 기존 설계 기준 유지 / 검증 보완 / 실제 평가 미착수

독립 검수 기준선 `66f648d6a202abefa33aa4a10dbda338b82f2e47`의 추가 가상 판정 8개 불일치, 추가 결함주입 8개 미감지 및 적용 누락·중복을 보완한다. 상위 7개 기준·6개 수치 목표 후보·4개 대응·30개 직접 필수 조건 의미와 채택 상태, 기존 ID/실행 제한 불변.

## 보완 사항

- 평가 목적/단계 호환성은 참조 함수 내부에서 확인한다. 호출자가 주는 호환 flag로 우회하지 않는다. 정의되지 않은 목적/단계 및 입력 오류는 판정 불가. ST05 HOLD, ST04/06 별도 동의·범위 승인. 의향 연구와 실제 사업 성과를 구별한다.
- 독립 검토된 필수 ID 목록과 manifest 일치, 빈 ID/누락/중복/미등록 관측/비적용 충돌 확인. 확인된 적용 필수 실패는 다른 증거 결측·중복·보류로 지우지 않는다. 근거 없는/전체 비적용으로 통과 금지.
- FULL 제품 주장은 기존 22개 gate 전부의 동일 후보·충분한 증거 필요, PARTIAL은 명시적으로 검토된 해당 범위만 판단. 전체/부분 미지정은 판정 불가. 운영 목표는 독립 검토 목록과 승인/충분한 증거 필요. 가치/UX는 전체 목표·비교·정성 충분성 등 적용 근거를 확인. 운영 분류의 boolean 문자열/숫자 입력은 검증 오류(대응 유형 추가 아님); 확인된 안전 위험의 보호 의무 유지.
- 모든 평가(설계/제품/mock 사용자/문제·대안 조사/운영/사업)의 주장에 관측 전에 독립적으로 검토한 적용 목록 및 필요한 증거와 실제 관측의 완전성·정합성을 확인한다. 정확한 평가 대상·목표·단계·기회·시점·출처 및 해당되는 build/fixture/권한/동의/측정기 revision을 연결하고 누락·중복·충돌·관측 불명을 구별한다. 해당되지 않는 증거 항목은 근거 있게 제외하되 공통 검토 자체는 비적용 처리하지 않는다. 알려진 적용 필수 위반은 다른 증거 결측이나 비적용/보류 선언으로 상쇄하지 않는다. SV-M-064/065는 자체 서비스 관측·증거 품질 항목이며 공통 증거 조건은 매트릭스에 중복 생성하지 않는다. 사용자 조사에 존재하지 않는 제품 build/owner를 요구하지 않는다. 실제 자료 수집·평가 승인 또는 새로운 운영 지표/목표/DB가 아니다.
- SV-M-023 rev2: 내부 정보 관리 SV-T-010에서 편집본/최신본/반영본 및 저장·조회 이해 검증 추가(외부 승인 해당 시만). SV-M-031 rev2: SV-T-018 중복 제거. G023/031 revision 연결 갱신. 기존 파일명과 ID 유지, measurement/acceptance 상세 현재 버전 V0.2.1. 적용 후보 1,614→1,616; 실제 시험 수 아님.
- 검증기: 비어 있는 지표/운영 신호, 잘못된 소속·시나리오/단계·승인 표시·revision·공통 증거 검사. 검토된 주요 정본의 길이+FNV-1a 방식 64비트 fingerprint로 의도하지 않은 의미/참조 변경을 감지. 암호학적 증명/자동 의미 이해가 아니며 정당한 변경은 근거 및 영향 검토 후 비교 기준 갱신. V0.2 참조 함수 및 이전 검수 결과는 당시 이력이며 현재 통합 판정으로 사용하지 않는다.

## 재검증

| 검사 | 결과 |
| --- | --- |
| 구조·참조·승인 상태 및 변경 감지 | 34/34 |
| 기존 판정 반례(입력 계약 보완) | 32/32 |
| 추가 판정·입력 반례 | 30/30 |
| 정량×정성 해석 | 35/35 |
| 운영 대응 | 15/15 |
| 결함주입 | 20/20 |
| 설계 주요 내용 보존 | 6/6 |

| 추가 반례 | 기대 | 실제 |
| --- | --- | --- |
| 미지정 판정 목적 | INDETERMINATE | INDETERMINATE |
| 존재하지 않는 단계 | INDETERMINATE | INDETERMINATE |
| 설계 단계 제품 수용, 호환 플래그 true | HOLD | HOLD |
| 전체 제품 시험 필요 여부 생략 | INDETERMINATE | INDETERMINATE |
| 비적용과 미충족 증거 충돌 | INDETERMINATE | INDETERMINATE |
| 확인 미충족과 중복 관측 | UNMET | UNMET |
| 운영 목표 근거 없음 | INDETERMINATE | INDETERMINATE |
| 빈 식별자 | INDETERMINATE | INDETERMINATE |
| 공통 증거 미검토 | INDETERMINATE | INDETERMINATE |
| 공통 증거 불충분 | INDETERMINATE | INDETERMINATE |
| 필수 실패와 공통 증거 누락 | UNMET | UNMET |
| 독립 목록에서 필수 항목 누락 | INDETERMINATE | INDETERMINATE |
| 부분 기술 수용 명시 | MET | MET |
| 전체 gate 하나 누락 | INDETERMINATE | INDETERMINATE |
| 다른 후보 gate 결과 혼입 | INDETERMINATE | INDETERMINATE |
| 정량 근거 없이 가치 미충족 주장 | INDETERMINATE | INDETERMINATE |
| 정성 충분성 미확인 | INDETERMINATE | INDETERMINATE |
| boolean 문자열로 전체 비교 통과 시도 | INDETERMINATE | INDETERMINATE |
| 운영 목표 승인 및 근거 | MET | MET |
| 운영 목표 미달 | UNMET | UNMET |
| 문제 조사 근거 누락 | INDETERMINATE | INDETERMINATE |
| 문제 조사 근거 충족 | MET | MET |
| 의향 조사로 사업 실증 주장 | HOLD | HOLD |
| 명시 설계 수용 | MET | MET |
| 사용자 평가 동의 필드 누락 | INDETERMINATE | INDETERMINATE |
| 잘못된 scope 자료형 | INDETERMINATE | INDETERMINATE |
| 비적용 선언에도 독립 적용 위반 확인 | UNMET | UNMET |
| 실제 운영 수용 HOLD | HOLD | HOLD |
| 운영 분류 잘못된 boolean | INDETERMINATE_INPUT | INDETERMINATE_INPUT |
| 입력 오류와 확인된 안전 위험 동시 | SV-O-001 | SV-O-001 |

| 추가 주입 결함 | 검출 검사 |
| --- | --- |
| 필수 승인 조건 의미 변경 | approvedDrift |
| 상위 기준명 반전 | approvedDrift |
| 주요 지표 누락 | coreNonempty, approvedDrift |
| 운영 관측 누락 | operationSignals, approvedDrift |
| 미승인 단계 관계 승인으로 변경 | matrixStatus |
| 기획 피처 무관 연결 | approvedDrift |
| 목표 소속 오류 | goalOwner, approvedDrift |
| 존재하지 않는 시나리오 | scenarioRefs, approvedDrift |
| 중복 시나리오 | scenarioRefs, approvedDrift |
| 공통 증거 원칙 누락 | commonEvidence, approvedDrift |
| 측정 revision 연결 불일치 | metricRevision |
| 사용자 동의 단계 승인 변경 | stageBoundary, approvedDrift |

재현: `node validate-service-criteria-v0.3.mjs` (V0.3.1). 작성 중 저장 예정 코드의 순수 함수를 코드 모드에서 실제 정형 원본과 가상 입력으로 실행. Node/공식 CI 및 제품 시험은 미수행. 호출자가 독립 확인했다고 선언한 사실의 진실성, 실제 필수 적용 목록의 완전성 및 증거 신뢰성은 별도 독립 검토 대상. 가상 판정을 실제 제품 수용·운영/자동 조치에 사용하지 않는다.

기존 SEM-01~12의 실제 검증/미결 의무, 제품 gate 22개 및 기준 기록 0/22, 목표값 미정·운영/알림 비활성, SV-W09 별도 승인 대기, mock-only/P2 비활성 유지. 공통 R1/팀원/TASK/main/PR/제품 코드 변경 없음.

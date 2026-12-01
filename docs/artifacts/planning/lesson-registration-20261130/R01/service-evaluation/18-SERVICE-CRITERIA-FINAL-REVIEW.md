# 18 · 서비스 기준 통합 검토 V0.3 (SV-W08)

> 2026-12-01 후속 보완: [V0.3.1 검증 보완](19-SV-VERIFICATION-FOLLOWUP.md)이 현재 적용·판정 규칙이다. 이전 검수 수치는 당시 이력이며 현재 검증 결과와 구별한다.

**2026-12-01 · R01 · TASK-058 · 설계 기준선 채택 완료 (실제 평가 미수행)**

핵심 목적: 개인 음악 레슨 강사가 원하는 모집 정보 관리 업무를 정확하고 안전하게 수행하는 데 필요한 실제 업무 부담 감소. 기존 핵심 가치 1개/발생 경로 4개 및 상위 기준 7개 유지. 상세 검증을 추가 서비스 기준이나 운영 목표로 만들지 않는다.

## 1. 최종 검토 기준

| 기준 | 확인·수용 | 미충족 대응 |
| --- | --- | --- |
| SV-C-038 업무 부담 감소 | 동일 목적·정확성·안전성과 전체 업무 성과 유지, 순 부담 감소 | 전가된 부담 및 업무 흐름 개선 |
| SV-C-039 업무 목적 달성 | 승인 지원 범위의 정확 기능과 전체 의도 목표 결과 | 기능·지원 및 실패 대응 보완 |
| SV-C-040 이용 편의성 | 실제 경험·업무 이해·이용 장애·반대 사례 | 화면·안내·조작 개선 |
| SV-C-041 정확성 | 정보·규격·저장본·대상·효과·표시의 필수 기대 결과 일치 | 잘못된 효과 차단·확인·정확성 회복 |
| SV-C-042 안전성 | 적용 승인·권한·격리·비밀·권리·중복 금지 위반 0과 독립 증거 | 즉시 보호 또는 안전 보류 |
| SV-C-043 신뢰성 | 필수 오류/안전 복구 조건 및 근거 기반 내부 품질 목표 | 범위별 회복·재검증 |
| SV-C-044 지속 제공 가능성 | 필수 증거·운영 대응 및 정확 완료 목표당 원가 | 비용·운영·변경 개선 |

정본: [서비스 기준](16-SERVICE-CRITERIA-V0.3.md) 및 [운영 정책](17-SV-W07-OPERATIONS.md). 6개 수치 목표 후보(순 부담, 전체 목표 달성, 내부 지연/처리 신뢰성/가용성, 완료 목표당 비용)는 모두 미정. 내부 SLO 후보는 3개, 대응은 즉시 보호/안전 보류/회복/개선 4개. 기획 타당성·후속 성과/경제성·프로젝트 제약·기술 검증은 별도 판단하되 필수 조건을 완화하지 않는다.

## 2. 통합 적용 규칙

- V0.3의 상위 기준·역할이 우선. 기존 37개 상세/71개 관측/30개 필수 조건의 의미와 근거를 재사용. V0.2의 23개 수치 목표 및 주 목표 결합을 그대로 적용하지 않음. 17개 전환 항목은 진단/별도 평가이며 별도 합격선 강제 금지.
- 평가 목적과 단계, 승인 범위, 필수 조건/시험 case와 필요한 증거 목록, 적용 이유 및 목표를 **관측 이전에 독립적으로 고정·검토**. W05 관계는 후보 목록으로만 사용. 관측 존재 여부로 필수 항목을 고르거나 임의 비적용 처리 금지. 필요한 6개 후보 중 해당 주장에 적용되는 목표만 근거로 사전 승인.
- 확인된 적용 필수 위반은 다른 성과·결측·HOLD로 상쇄 금지. 적용 조건과 증거가 모두 충족될 때만 해당 범위 충족. 빈/중복/미검토 목록, 누락, 관측 0만으로 통과 금지. 전부 비적용은 통과 아님. 실제 위험은 보호, 필수 안전 근거 부족은 보류. 일반 오류는 기존 EP 및 필요한 운영 대응.
- 기술 수용과 사용자 가치 독립. 실제 사용자 가치 목표 미정은 승인된 mock 기술 검증 자체를 막지 않음. 전체 제품 수용 주장에는 기존 full gate 22개 및 적용 신규 필수 조건의 동일 후보 증거 필요. 부분 검증은 해당 범위만 보고. 실제 사용자·운영·출시 주장은 별도.
- 가치 평가: 정량 방향·정성 근거 독립 보존. 동등 완료 쌍의 절감은 조건부 기술치, 전체 목표 미달의 충분한 증거는 미충족. 전체 결과·비교·목표·정성 충분성 미확인 시 판정 불가. 편의성은 경험과 이해의 구체 근거; 임의 총점 없음.
- 종료 업무 자동 재개·rollback·재실행 금지, 내부 자동 재시도 0, 실제 외부 접근/인증/실행 금지 및 P2 비활성 유지. 운영 조치와 업무 결과는 별도, H05 실제 권한/알림/임계치/보존 미결. 정상 업무 관리자 승인 강제 없음.

## 3. 기존 근거 대조와 적용 경계

[기획 V1.2](https://github.com/ik-e/chaja-you/blob/b8fdce4a806623b6a39c3af4d8e08bca85e1237e/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.md) · [기존 공통 D/I 후보](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/artifacts/planning/lesson-registration-20261130/R01/integrated-design.json) · [22개 gate 정본](https://github.com/ik-e/chaja-you/blob/b8fdce4a806623b6a39c3af4d8e08bca85e1237e/docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json).

| 기존 ID | 적용 근거 |
| --- | --- |
| D08 주체/역할/계정 구별 | 주체·계정 객체·권한 판정 및 소유/격리 검증. 운영자는 역할. (SV-C-017, SV-C-024, SV-C-026) |
| I02 용어·인스턴스 식별 | 객체/관계/상태/판정 및 증거 정합성. 용어 원장 공동 승인과 별개. (SV-C-016, SV-C-017, SV-C-022, SV-C-034) |
| D09 이력 열람 UX 후보 | UI 채택·보존 범위 미확정. 세 저장본 합의의 저장/조회만 적용. 과거 전체 본문 이력·다운로드·복원 또는 후보 화면을 필수화하지 않음. (SV-C-013, SV-C-016, SV-C-028) |
| D10 관리 연결 및 공유 영향 | 레슨과 정확 외부 대상 1:N, 공유 프로필 영향 검증. 외부 계정 활성 연결 단일 사용자 제한은 공동 확인 후보. (SV-C-016, SV-C-017, SV-C-020, SV-C-028) |

이 보완은 공통 설계의 별도 최종 합의나 신규 기능 승인 아님.

## 4. 통합 검증

실제 GitHub 고정 원본의 참조/분류를 이전 PASS 플래그와 별개로 다시 계산. 1,614개 적용 관련 관계는 metric/시나리오/단계 정의에서 재생성 비교. 구조/참조 24/24, 가상 통합 판정 32/32, 기존 해석 35/35, 운영 분류 15/15, 결함주입 8/8 감지.

| 검사 | 결과 |
| --- | --- |
| seven | PASS |
| detail | PASS |
| parent | PASS |
| metric | PASS |
| goal | PASS |
| mandatory | PASS |
| numeric | PASS |
| demoted | PASS |
| core | PASS |
| value | PASS |
| features | PASS |
| conditional | PASS |
| legacyCriteria | PASS |
| legacyOperations | PASS |
| operations | PASS |
| ep | PASS |
| slo | PASS |
| gates | PASS |
| matrix | PASS |
| boundary | PASS |
| technical | PASS |
| sem | PASS |
| policy | PASS |
| noResults | PASS |

| 가상 판정 | 기대 | 결과 |
| --- | --- | --- |
| 필수 조건 확인 | MET | MET |
| 빈 목록 | INDETERMINATE | INDETERMINATE |
| 미검토 목록 | INDETERMINATE | INDETERMINATE |
| 필수 관측 누락 | INDETERMINATE | INDETERMINATE |
| 중복 관측 | INDETERMINATE | INDETERMINATE |
| 미등록 관측 | INDETERMINATE | INDETERMINATE |
| 관측에서 적용을 N/A로 변경 | INDETERMINATE | INDETERMINATE |
| 0 위반이나 coverage 부족 | INDETERMINATE | INDETERMINATE |
| 미검증 비적용 | INDETERMINATE | INDETERMINATE |
| 검증된 비적용 | MET | MET |
| 전부 비적용 | NOT_APPLICABLE | NOT_APPLICABLE |
| 필수 실패 및 다른 누락 | UNMET | UNMET |
| 현재 위반, 미래 범위 미승인 | UNMET | UNMET |
| 미승인 범위 | HOLD | HOLD |
| 필수 조건 보류 | HOLD | HOLD |
| 기술 mock, 가치 목표와 독립 | MET | MET |
| full gate 증거 없음 | INDETERMINATE | INDETERMINATE |
| full gate 실패 | UNMET | UNMET |
| 실제 외부 평가 HOLD | HOLD | HOLD |
| 설계 결과로 제품 주장 | HOLD | HOLD |
| 사용자 동의 없음 | HOLD | HOLD |
| 가치 비교·목표·근거 충족 | MET | MET |
| 개선 관측, 목표 미정 | INDETERMINATE | INDETERMINATE |
| 완료 1/5만 빨라짐 | INDETERMINATE | INDETERMINATE |
| 전체 목표 미달 확인 | UNMET | UNMET |
| 목표 미달 확인, 정성 불명 | UNMET | UNMET |
| 정량 개선·정성 역효과 | INDETERMINATE | INDETERMINATE |
| 정량 결측·정성 역효과 | INDETERMINATE | INDETERMINATE |
| 정성 근거 없이 제외 | INDETERMINATE | INDETERMINATE |
| 승인 위반으로 시간 절감 | UNMET | UNMET |
| UX 정성 충분성 없음 | INDETERMINATE | INDETERMINATE |
| UX 경험과 이해 충분 | MET | MET |

| 주입 결함 | 감지 |
| --- | --- |
| 필수 가드 누락 | mandatory (DETECTED) |
| 상세 중복 | detail (DETECTED) |
| 구 목표 재활성 | demoted (DETECTED) |
| 미승인 운영 활성 | slo (DETECTED) |
| 적용 관계 누락 | matrix (DETECTED) |
| 기존 제품 gate 누락 | gates (DETECTED) |
| 미래 피처 활성 분류 | conditional (DETECTED) |
| 근거 없는 수치 목표 | numeric (DETECTED) |

재현: 같은 디렉터리에서 `node validate-service-criteria-v0.3.mjs`. 이 검증기는 정형 자료와 가상 판정 입력을 검사하며 제품 런타임 판정/실행 허가가 아니다. 코드 모드에서 동일 함수 실행. 저장 후 Node/CI 및 제품·사용자·운영 시험 미수행. 실제 적용 목록의 완전성·개별 assertion 및 입력 사실의 진실성/증거는 승인된 평가 계획과 독립 검증으로 확보해야 한다. 34개 피처/22개 gate는 참조 확인이지 실제 시험 충족 아님.

## 5. 기존 SEM-01~12 재검토

| ID | 설계 수준 보완 | 후속 검증/미결 |
| --- | --- | --- |
| SEM-01 | 핵심 가치 1개/4경로, 상위 7개, 수단·품질·성과·사업성 구별. | 실제 사용자·사업 성과 미실측. |
| SEM-02 | C001/M001~003 문제·대안 검증 분리. | 동의된 실제 문제 빈도·부담 조사. |
| SEM-03 | 37 상세/71 관측/30 직접 조건 보존, 목표 후보 6개만. 17개 전환 목표 재적용 금지. | 개별 assertion 및 실제 목표 근거. |
| SEM-04 | 35개 해석 재대조, 독립 manifest·누락·비상쇄·단계별 통합 판정 검증. | 실제 입력 사실·적용성·증거 및 목표 검증. |
| SEM-05 | 10개 정성 앵커 유지, 경험·이해와 실제 권한 구별. | 문항/코딩 일치·충분성 pilot. |
| SEM-06 | 전체 의도/종료 수락/동등 완료 쌍/독립 intake 구별. | 실제 표본·관측창·결측 계측. |
| SEM-07 | 13개 금지·17개 기대 조건 유지. 현재 가드/미래 HOLD, 정상 차단/실패/불명 독립. | 공통 H 세부 정책 및 개별 권리·안전·정리 증거. |
| SEM-08 | 18 시나리오/6단계 적용 관계 재생성, 근거 있는 적용 목록. | 승인된 실제 범위의 case별 적용성. |
| SEM-09 | A/B1/B2/C/D·전체 코호트·동등성·최초/반복 비교 유지. 5+2 독립 holdout 단정 금지. | 실제 비교·표본/신규 fixture. |
| SEM-10 | SLO 후보 3개와 가치/비용 평가 분리, 대응 4종, 목표 null·알림 0. | H05 및 목표·시간창·표본·결측·오류예산·권한·보존 합의/운영 검증. |
| SEM-11 | 기획 F/E·기존 gate 참조 대조, D08/D09/D10/I02 적용 경계 보완, VAL-08 F01 경로 연결. | 실제 assertion/동일 후보 증거·추가 fixture·공통 합의. 표준 전문 적합성 아님. |
| SEM-12 | 정본 우선순위·revision 및 재현 검증기/결함주입 보완. | 공식 CI/TASK/main 통합과 실제 계측·목표·증거 revision 관리. |

12개 모두 대응 설계 확인, 실제 검증/미결 의무는 남음. 기존 finding 전체 종결이나 실제 제품 수용을 선언하지 않는다.

## 6. 최종 채택 및 후속

검토 대상은 **7개 서비스 기준·6개 목표 후보·4개 대응과 통합 적용 원칙**. R01 후속 진행 지시를 설계 기준선 채택으로 해석하여 기록했다. SV-W09는 미착수이며 별도 승인된 범위의 실제 평가/개선으로 진행한다. 채택은 제품 수용/실제 운영 승인과 구별한다. 실제 표본·fixture·측정/증거·수치 목표·공통 정책·운영 활성화는 해당 단계에 필요할 때 승인. 현행 전체 제품 gate의 기준 기록 0/22 불변; 실제 외부/운영은 HOLD. 새 서비스 기준/목표/운영 관리 계층, 공통 R1/팀원/TASK/main/PR/제품 코드 변경 없음.

채택 이력 및 후속 시작 조건: [설계 계획 §13](08-SERVICE-CRITERIA-DESIGN-PLAN.md). 통합 검증 당시 원본은 커밋 `546baeb841f8ea9efd730a8822fb4b2ce2dc2e70`에 보존한다.

## 7. 독립 검수 후 보완

[검증 보완 V0.3.1](19-SV-VERIFICATION-FOLLOWUP.md)에서 추가 판정·결함주입 문제와 적용 누락을 보완했다. 현재 검증기 결과는 해당 문서가 우선하며 §4의 수치는 당시 이력이다. 기존 7/6/30/4와 채택/실행 제한은 유지한다.

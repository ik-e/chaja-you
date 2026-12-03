# 공통 설계 최종 기준선 후보 — 2026-12-01

**R01 / TASK-058 · 후보 고정 · 최종 채택 승인 대기**

[기준 입력 117772b](https://github.com/ik-e/chaja-you/commit/117772ba38db43d2253b05841c106e73caa57956) · [공동 검토 R1 pin](https://github.com/ik-e/chaja-you/commit/d218884134d937098aca07cf7160090b44b0297d) 불변 · [main 표본](https://github.com/ik-e/chaja-you/commit/c1b5b4ef940bef551d3e42e534d60498b45ba014). 공통 판단 기준 검토 후보이지 최신 팀 ACK, 제품 계약 채택이나 실행 승인 아님.

## 1. 최종 공통 판단 기준 (기존 C01~08)

| 기준 | 준수 사항 | 보류 |
| --- | --- | --- |
| C01 서비스 범위 | 등록·갱신(수정 포함)·삭제·조회. 초기 프로필 등 관련 선행 업무 및 기존 외부 미제출 초안 제출의 목적을 구별. 실제 지원·허용 없는 실행 금지. 직접 가이드와 외부 업무 완료 독립. | H06 |
| C02 주체·권한·인증 | 사용자/자체 시스템/외부 시스템. 계정·소유·연결·인증·권한·업무 승인 독립. 사용자 직접 인증. SNS 재사용은 정확 범위 명시 동의+플랫폼 허용·보안·격리·권한·지원·IF 확인 전 HOLD. 뷰어/Grant와 업무 세션 독립, 권한 상실 즉시 영향 접근·추가 효과 차단, 필요 비밀 실제 폐기. H6 same-origin, grant 메모리 전달 및 URL/로그 금지, H8 유지. | H02, H04 |
| C03 세 저장본·정보 정확성 | ADR-004: 동일 lesson_id, 편집본·최신본·반영본 각 최대 한 논리 집합, 독립 변경. 자동저장 편집본만, 최신본 명시 확정, 외부 정보 변경은 최신본 기준. 업무별 보완/승인 입력 별개. 전체 과거 본문 누적 금지, 수락 업무 최소 근거 보존. 정확 확인 범위만 반영, 마지막 확인값 유지. 출처·단위·권리·공유 영향 검증, 근거 없는 값 생성 금지. | H04 |
| C04 요청·승인·수락 | 개별/명시 선택 일괄의 정확 적용값·대상·효과·영향 검증, 외부 변경 명시 승인. 순수 조회·내부 저장·준비와 외부 변경 승인 독립. 실질 변경 재검증 및 필요한 재승인. 수락 고정 입력·범위 변경 금지, 미수락 외부 변경 금지, 수락 후 일반 취소/변경/재개/rollback 없음. 별도 승인 대기 필요 확인 시만 수락 전 철회 검토. | H03 |
| C05 결과·관측·후속 | 수락/시도/목표 결과/조회/외부 상태/마지막 확인 독립. 정확 목표·대상·범위·시점 충분한 독립 근거만 확정. 접수/승인/공개/삭제 구별, 상품 존재나 승인 전 표시만으로 이번 제출 확정 금지. 미수락 후보 목표 결과 없음; 종료 수락 목표만 집계, 부분 효과와 불명 구별. ENDED 후 새 허용 조회로 UNKNOWN 보완; 자동 재실행 없음. 상태 충족형 무변경 허용·증거·안전 확인 전 비활성, 기존 34 목표 P02 유지. | H06 |
| C06 삭제·연결·보존 | 내부 계정/레슨/저장본 삭제, 관리 연결 해제, 외부 삭제, 인증 정리 독립. 명시 확인 후 충돌 신규 수락 제한, K-025 사전 영향 검증·기존 업무 안전 종료·참조 보호 후 삭제 수락. 실제 권한 상실 즉시 차단. 수락 후 필수 정리 미확인은 DELETING, 논리 삭제와 실제 파기 독립. 운영 최소 근거와 활성 데이터/법적 필요 보존 구별, 목적 종료 후 파기; 인증 비밀 실제 폐기. 기간/백업/법적 근거 상세 미결. | H04 |
| C07 오류·중복·운영 | 검증된 동일 명령·동일 내용 기존 결과, 같은 키 다른 내용 충돌. 불명 동일 쓰기 차단, 미발생/지연 불가 근거 및 새 준비·승인·수락 후 새 쓰기; 안전 읽기 독립. 정확 오류 영향 차단, 확인된 성공 보호, 독립 안전과 계속 정책 확인된 수락 목표만 계속; 전체 안전 상실 전체 차단. 자동 재시도 0, 자동 알림 비활성. SV/EP12 비민감 최소 근거. | H01, H05, H07 |
| C08 실제 지원·계약·단계 | 기능 존재/지원/대행 허용/실행/완료 증거 각각 검증. 23/28 직접 기능 근거 및 28/34 논리 목표 후보는 실행 승인 아님. 34 목표 외부 실행 HOLD. R1 기존 합의와 최신 변경 영향 구별; 제공자·영향 소비자 직접 합의, 미합의 구간만 HOLD. 실제 실행/자동 모니터링/P2/SV-W09 비활성, 별도 승인 전 제품 변경 금지. | H02, H06, H07 |

## 2. 정본 및 적용 순서

문서 원문과 식별자를 유지하고 정확한 보완만 적용한다. 27개 고정 참조 및 blob은 [정형 후보](common-design-baseline-candidate.json) 참조.

**1.** main ADR-004 및 명시 승인, 12/1 D01~08·SC·CP 10개 유지 정책 우선. 통합·참조 CP는 가리키는 정본. 11/30 D/I 및 W04 구별 경계 D와 12/1 D namespace 구별.

[ADR-004 레슨 3종 관리](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/adr/ADR-004_%EB%A0%88%EC%8A%A8_3%EC%A2%85_%EA%B4%80%EB%A6%AC.md) · [A01 선행 결정 D01~D08](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/predecision-register.json) · [SC 서비스 범위](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w03-remediated-action-scope.json) · [CP 공통 정책 원장](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-ledger.json)

**2.** 현행 개념 w04-semantic-concepts, 동작·흐름·상태·스토리 원장 및 W04 F01~04. 기존 R1 J01 파일과 현행 개념을 구별. 원본과 ID 보존.

[J01 현행 공통 개념·관계·상태](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w04-semantic-concepts.json) · [J02 원자 동작](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w04-q06-consolidated.json) · [J03 동작 원장](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-service-action-ledger.json) · [J04 흐름 원장](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-flow-dependencies.json) · [J05 상태 전이](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-state-transition-ledger.json) · [J06 사용자 스토리](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-user-stories.json) · [W04 구별 기준과 F01~04](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w04-distinguishability-closeout.json)

**3.** AM01~08·INT01~05 및 최신 OV01~06·EP01~12 정확 보완 범위를 적용. 최신 CP 판단이 적용 기준; 관련 원본의 충돌 문구/조건만 보완. 조건부 기능 활성 아님.

[J07 AM01~08 의미 보완](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-semantic-amendments.json) · [J08 INT01~05 통합 보완](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-integration-refinements.json) · [J09 OV01~06 현행 적용 뷰](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-w06-policy-overlay.json) · [J11 EP01~12 오류 정책](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-error-response-policy.json) · [CP 공통 정책 원장](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-ledger.json)

**4.** 조사·검증·IF·SV·배정은 각 권위별 참조. 실제 지원/허용·법적 근거·팀원 ACK·실행 권한 별개. R1 고정은 검토 재현용; 최신 ACK로 승계 금지.

[J10 플랫폼 업무 근거](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-platform-work-evidence.json) · [J12 오류 사례 분류](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-r02-error-case-mapping.json) · [J15 공통 상태/판정](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/d07-state-baseline-proposal.json) · [J16 플랫폼별 완료 목표](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/d07-platform-completion-proposal.json) · [IV 통합 검증 정형 원장](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-internal-integration-review.json) · [IV-H 통합 검증 보고서](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/COMMON-DESIGN-INTERNAL-INTEGRATION-REVIEW.md) · [IF 의존 관계/IF 원장](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-dependency-review.json) · [SV 서비스 기준 정본 (version 0.3, V0.3.1 검증 보완 기준)](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/service-criteria-v0.3.json) · [ASSIGN 전원 통합 검토 배정](https://github.com/ik-e/chaja-you/blob/97df57ab15777272eb66e1f37dbbb3257bda3d4b/docs/human/responses/HRESP-20261201-01_integrated-design-review-assignment.md) · [R1 공동 검토 R1 인덱스](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-review-baseline.json)

## 3. 최신 변경 영향

| IV | 적용 | 영향 IF |
| --- | --- | --- |
| IV01 삭제 및 연결 종료의 사전 충돌 게이트 | 기존 K-025/O44.conflict_plan 및 검증 결과를 정확 확인된 삭제/해제 요청에 적용하는 사전 게이트로 확장한다. 충돌 신규 수락 차단은 G-016/G-017/G-021에서 판정; K-024는 수락/권한 상실 후 접근 차단으로 유지. 수락 전에 안전한 기존 업무 종료와 참조 보호를 확인한다. 안전한 종료 이후 불명 효과의 최소 확인 근거만 남겨야 할 경우, 논리 삭제와 해당 근거 실제 파기의 조건을 구별한다. | IF-01, IF-02, IF-05, IF-08 |
| IV02 SNS 인증 재사용 동의와 접근/업무 승인 구별 | 기존 O22 요청/O43 증거/O29 검증 결과와 O04 접근 범위를 사용해 사용자 명시 동의와 자체 시스템의 재사용 조건 검증을 구별하는 두 조건부 특수화만 정의한다. 허용/지원/권한/보안/IF 합의 전 HOLD; 직접 인증 및 일반 외부 변경 승인은 별개. | IF-04, IF-05, IF-06, IF-08 |
| IV03 정보 보완 이후 승인 범위 | 해당 검증 통과와 실제 필요한 승인만 별도로 요구하며, 기존 승인 의미가 실질 변경된 외부 변경이면 필요한 재승인을 요구하도록 EP01 exit 보완. | IF-01, IF-03, IF-07 |
| IV04 공통 판단 확정 이후의 흐름 상태 해석 | 현재 적용 뷰에서 공통 판단 방향 확정/상세 실행 조건 미확정으로 구별. 자동 재시도와 운영 알림 비활성, 계속 조건 확인 전 차단 유지. K08은 공통 사전 판단 사용, 구현 순서/잠금 미결 유지. | IF-05, IF-08 |
| IV05 6개 기존 특수화 흐름 참조 미정의 | 기존 W05-FQ01~06 참조를 이미 존재하는 G06/G09 등 흐름에 연결하는 특수화 정의를 추가한다. 기존 176개 기본 흐름 수와 소유를 유지하며 독립 업무나 중복 실행으로 만들지 않는다. | 기존 흐름/특수화 참조 |
| IV06 무변경 완료와 기존 공통 목표 검증의 시도 요건 | 현재 34개 템플릿의 P02를 보존한다. 실제 목표 유형/무변경 허용/권한/정확 상태·범위/독립 증거가 확인된 상태 충족형에만 별도 검증 대체 문맥을 적용; 기존 불명 효과·행위 발생 목표에서는 P02 유지. 미검증 적용은 H06 HOLD. 시도 상태를 ATTEMPTED로 조작하지 않음. | IF-05, IF-08 |
| IV07 기존 외부 임시저장 상품의 심사 제출 | US35의 외부 초안 관련 조건부 사용자 목적에 기존 정확 미제출 대상의 심사 제출을 명시하고 C-선택/준비·정확 대상 조회·G09·H06·X05·I05/확인 경로 재사용. 신규 생성/불필요 저장을 자동 수행하지 않음. 실제 플랫폼 목표 및 추가 ID 확정은 H06 근거 검토 후. | IF-04, IF-05, IF-08 |

## 4. 팀원별 검토 및 인계

[ASSIGN 전원 통합 검토 배정](https://github.com/ik-e/chaja-you/blob/97df57ab15777272eb66e1f37dbbb3257bda3d4b/docs/human/responses/HRESP-20261201-01_integrated-design-review-assignment.md) 및 [PR #69](https://github.com/ik-e/chaja-you/pull/69) 재사용. 기존 4개 검토 범위(공통·본인 상세·연결·서비스 기준)와 담당/기한 유지. R1 근거 재사용, 차이·미확인만 확인; 새 TASK/PR 없음.

| 담당 | 현재 근거·상세 준수 검토 |
| --- | --- |
| R01 / TASK-058 | 공통 판단·서비스 가치·기준선 채택/변경 및 영향 통합. 본인 공통 내부 검증 완료; 최종 채택/팀원 직접 검토 별도. · IF-01, IF-02, IF-03, IF-04, IF-05, IF-06, IF-07, IF-08 |
| R02 / TASK-060 | R1 표본 C03/C05/C06 ACK, C04/C07/C08 HOLD 및 과거 전체 보존 참조 CHANGE_REQUEST. 최신 main은 ADR-004에 맞는 최신본 한 건 및 업무 근거 분리·기존 외부 초안 제출 사례 반영. DB/FK/정리/보존·H4/H5·자동저장/복원·실제 관측/IF 검증 남음. 과거 전체 보존 문제 재등록하지 않음. · IF-02, IF-03, IF-04, IF-07, IF-08 |
| R03 / TASK-061 | 시스템 상태/API/수락·고정 입력·명령/시도/결과·관측·불명, 삭제 사전 게이트·권한 상실, 계속/재시도/후속 읽기·viewer, 기존 enum/필드 표현 가능성. 기존 부분 합의·mock 근거 재사용, 최신 4개 범위 공식 직접 판정 미확인. · IF-01, IF-02, IF-03, IF-05, IF-06, IF-08 |
| R04 / TASK-062 | SVO/정상·오류·복귀, 세 저장본, 필요한 승인, SNS 공유 동의·권한·업무 승인 분리, 기존 초안 제출, 삭제 경합·직접 안내·결과. 5개 화면 mock 제안 확인. SNS 1회/총 4회 가정은 실제 허용 및 명시 승인 전 보장 금지; 자동저장 수치는 후보. 최신 직접 판정 미확인. · IF-01, IF-06, IF-07, IF-08 |
| R05 / TASK-063 | 정확 플랫폼 대상·효과·지원/허용·권한/증거·세션 격리/폐기, SNS 재사용 및 기존 초안의 이번 접수, 불명 쓰기 차단. R01 전달 R1 의견에서 공통 구조 차단 미발견; R05 자체 최신 ACK/원본 미확인, 외부 IF HOLD, 기존 부재/복귀 협의 유지. · IF-04, IF-05, IF-06, IF-08 |

## 5. 상세 계약 및 보류

| IF | 제공→소비 | 최신 영향 | 상태 |
| --- | --- | --- | --- |
| IF-01 UI–API | R03 → R04 | IV01 삭제 경합, IV03 정보 보완·승인 및 결과 UI/API | 직접 구간 합의 검증 |
| IF-02 API–DB | R02 → R03 | IV01 삭제 사전 경합·명령·참조/보존, ADR-004 DB/FK와 승인 입력 | 직접 구간 합의 검증 |
| IF-03 정보 준비–API | R02 → R03 | IV03 적용값/최신본·필요 승인·H4/H5 | 직접 구간 합의 검증 |
| IF-04 플랫폼 규격–데이터 | R05 → R02 | IV02 SNS 공유 허용, IV07 기존 외부 초안 대상/공유 영향/플랫폼 규격 | 외부 HOLD |
| IF-05 Coordinator–실행기 | R05 → R03 | IV01 삭제·실행 경합, IV02 권한/세션, IV04 계속, IV06/07 목표 효과·증거 | 외부 HOLD |
| IF-06 인증 뷰어–UI/API | R05 → R04,R03 | IV02 직접 인증·공유 동의·viewer/세션·폐기 | 외부 HOLD |
| IF-07 필드–UI | R02 → R04 | IV03 보완 정보·필수/권리 및 승인 구별 | 직접 구간 합의 검증 |
| IF-08 오류·복구·P2 확장 | R03 → R02,R04,R05 | IV01/02/04/06/07 오류/불명/후속·보호, 외부 구간 | 내부 구간 검토, 외부 HOLD |

| H | 남은 작업 | 차단 범위 |
| --- | --- | --- |
| H01 내부 재시도 허용목록·횟수·타임아웃 | 기본 자동 재시도 0회 유지. 안전 내부 허용목록/횟수/시간/시험 합의 전 활성 금지. | 자동 내부 재시도 활성화만 |
| H02 새 외부 인증/공식 위임, 외부 접근 종료 | SNS 인증 공유 명시 승인+플랫폼별 허용/보안/지원, 직접 인증 원칙. E07/E08 및 수락 후 계속/정확 적용 IF 미결. | SNS 인증 상태 재사용·재인증·공식 위임·세션 종료 관련 외부 경로 |
| H03 수락 전 승인 철회 | 별도 승인 대기 단계의 존재/필요 확인 시만 수락 전 철회 검토. 수락 후 일반 취소 없음. | 별도 승인 대기 단계에서의 철회 UX/API만 |
| H04 진행 업무와 삭제 충돌·보존/파기·정리 순서 | 경합·신규 제한·안전 종료·수락/정리·권한 상실·보존 목적 분리. R02/R03의 참조/정리/기간·백업·법적 근거 검토; 관련 미확인 파기/삭제 완료 판정 차단. | 진행 업무와 삭제 충돌, 참조 정리·보존/물리 파기 및 이에 종속된 DB/API/UI 완료 판정 |
| H05 운영 알림 채널/임계치/보존 | SV-W07/EP12와 SV-W08 검토; 수신자·권한·임계치·채널·보존 미결. | 자동 운영 알림·운영 접근 활성화만 |
| H06 무변경 완료·실제 플랫폼 효과·허용·읽기 경로 | 상태 충족형과 행위 발생형 구별; 무변경 허용 목표/충족 증거 개별 검증 전 자동 CONFIRMED 금지. 실제 지원/허용/독립 readback 미확인. | 무변경 완료 및 실제 플랫폼 효과·지원·대행 허용·독립 readback이 미검증된 목표 |
| H07 DB/ERD·API/Port/UI 및 기존 계약 영향 | 직접 합의 및 영향 검증; 외부 IF-04/05/06·08 외부 구간 HOLD. 신규 정책 아님. | 미합의 IF에 실제 의존하는 구현/최종 상세 설계 |

## 6. 서비스 기준

[SV 서비스 기준 정본 (version 0.3, V0.3.1 검증 보완 기준)](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/service-criteria-v0.3.json) — SV-C-038 업무 부담 감소 · SV-C-039 업무 목적 달성 · SV-C-040 이용 편의성 · SV-C-041 정확성 · SV-C-042 안전성 · SV-C-043 신뢰성 · SV-C-044 지속 제공 가능성. 모든 담당자가 7개 기준 검토. 실제 SV-W09 평가 및 운영 활성 승인 아님.

## 7. 검증 및 채택 조건

| 검사 | 결과 | 내용 |
| --- | --- | --- |
| B01 고정 참조/권위 | PASS | 27개 고정 참조; main ADR 및 R1 유지 |
| B02 C01~08 연결 | PASS | 기존 8개 C 및 CP/H/정본 참조 |
| B03 정책/IF/HOLD | PASS | 10 공통 판단, 7 잔여, 8 IF, EP/OV06 |
| B04 기존 검증 근거 | PASS | 14/14·11/11·45/45 기록 확인 |
| B05 기존 담당/영향 범위 | PASS | TASK-058/060~063, 4개 범위, IF 참조 |
| B06 서비스 기준 권위 | PASS | 설계 기준 채택, 실제 평가 미착수 |
| B07 활성 및 ACK 경계 | PASS | 외부 HOLD, 신규 기능/대리 ACK 없음 |
| B08 기존 배정과 최종 승인 분리 | PASS | 배정 원문의 정확한 재개/별도 승인 제한 확인. 이전 특정 문구 매칭 오류를 원문에 근거하여 교정. |

기존 검증: 349개 동작 검토행·176개 기본 흐름·48 사용자 목적·16개 축/50값·7개 결함 보완. 14/14, 저장 후 11/11, 45/45 대표 모형. 기존 특수화 참조 6개 해소, 인증 조건부 특수화 2개 미활성, 34개 외부 목표 미활성.

- C01~08 및 적용 순서 R01 채택

- 공통 의미·범위·불변 조건 변경 또는 미해결 영역 충돌에 한하여 보완/영향 범위 분리

- 영향 제공자·소비자 직접 구간별 결과 및 HOLD 기록; 외부 HOLD를 전체 차단으로 확대 금지

- 기준선 채택·상세 IF 합의·실제 지원/법적 근거·구현 재개 승인 각각 구별

구별 가능한 세부 설계는 담당 자율. 공통 객체·동작·상태·범위·필수 기준의 의미 충돌이나 다른 영역 미해결 영향만 R01 환류. 모든 자연어 조합 증명/전체 상세 결정은 선결 강제하지 않음.

12/2 필수 검토·인계, 12/3 명시 재개 승인된 독립 mock 영역만, 12/4 잔여. 기존 TASK/PR 및 부재 조건 유지.

- 후보 참조·권위/정책/영향 검토. 기존 14/14, 11/11, 45/45는 앞선 설계 검사·축약 참조 모형 근거, 제품/실제 플랫폼 시험 아님.

- R02/R04 최신 main 표본 및 PR69 결과만 확인. R03/R05 최신 직접 ACK·전체 상세 교차 검증·법적 근거·공식 CI 미수행.

- 최종 채택·main 병합·신규 기능 활성·실제 외부 실행/구현 재개·SV-W09 평가 승인 아님.

[정형 후보](common-design-baseline-candidate.json)
